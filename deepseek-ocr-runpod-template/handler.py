"""
RunPod Serverless Handler for DeepSeek-OCR
Optimized for OCR tasks with vision-language model support
"""

import os
import base64
import runpod
from vllm import LLM, SamplingParams
from vllm.model_executor.models.deepseek_ocr import NGramPerReqLogitsProcessor
from PIL import Image
from io import BytesIO

# Environment variables
MODEL_NAME = os.environ.get("MODEL_NAME", "deepseek-ai/DeepSeek-OCR")
TENSOR_PARALLEL_SIZE = int(os.environ.get("TENSOR_PARALLEL_SIZE", "1"))
GPU_MEMORY_UTILIZATION = float(os.environ.get("GPU_MEMORY_UTILIZATION", "0.90"))
MAX_MODEL_LEN = int(os.environ.get("MAX_MODEL_LEN", "8192"))
MAX_NUM_SEQS = int(os.environ.get("MAX_NUM_SEQS", "256"))
DTYPE = os.environ.get("DTYPE", "auto")
LIMIT_MM_PER_PROMPT = os.environ.get("LIMIT_MM_PER_PROMPT", "image=10")

# Initialize vLLM with DeepSeek-OCR specific configuration
print(f"Initializing vLLM with model: {MODEL_NAME}")
llm = LLM(
    model=MODEL_NAME,
    tensor_parallel_size=TENSOR_PARALLEL_SIZE,
    gpu_memory_utilization=GPU_MEMORY_UTILIZATION,
    max_model_len=MAX_MODEL_LEN,
    max_num_seqs=MAX_NUM_SEQS,
    dtype=DTYPE,
    # DeepSeek-OCR specific settings
    enable_prefix_caching=False,
    mm_processor_cache_gb=0,
    logits_processors=[NGramPerReqLogitsProcessor],
    limit_mm_per_prompt={"image": int(LIMIT_MM_PER_PROMPT.split("=")[1])},
)
print("vLLM initialized successfully")


def decode_base64_image(base64_string: str) -> Image.Image:
    """Decode base64 string to PIL Image"""
    if base64_string.startswith("data:image"):
        base64_string = base64_string.split(",", 1)[1]

    image_data = base64.b64decode(base64_string)
    image = Image.open(BytesIO(image_data)).convert("RGB")
    return image


def handler(job):
    """
    RunPod handler function

    Expected input format (OpenAI-compatible):
    {
        "input": {
            "model": "deepseek-ai/DeepSeek-OCR",
            "messages": [
                {
                    "role": "user",
                    "content": [
                        {"type": "text", "text": "Free OCR."},
                        {
                            "type": "image_url",
                            "image_url": {"url": "data:image/jpeg;base64,..."}
                        }
                    ]
                }
            ],
            "temperature": 0.0,
            "max_tokens": 8192
        }
    }

    Returns:
    {
        "choices": [
            {
                "message": {
                    "content": "OCR result text..."
                }
            }
        ]
    }
    """
    try:
        job_input = job["input"]

        # Extract parameters
        messages = job_input.get("messages", [])
        temperature = job_input.get("temperature", 0.0)
        max_tokens = job_input.get("max_tokens", 8192)

        if not messages:
            return {"error": "No messages provided"}

        # Process the last user message
        user_message = None
        for msg in reversed(messages):
            if msg.get("role") == "user":
                user_message = msg
                break

        if not user_message:
            return {"error": "No user message found"}

        content = user_message.get("content", [])
        if isinstance(content, str):
            content = [{"type": "text", "text": content}]

        # Extract text prompt and image
        prompt_text = ""
        image_data = None

        for item in content:
            if item.get("type") == "text":
                prompt_text = item.get("text", "")
            elif item.get("type") == "image_url":
                image_url = item.get("image_url", {}).get("url", "")
                if image_url:
                    image_data = decode_base64_image(image_url)

        if not image_data:
            return {"error": "No image provided"}

        # Prepare prompt with <image> token
        if "<image>" not in prompt_text:
            prompt = f"<image>\n{prompt_text}" if prompt_text else "<image>\nFree OCR."
        else:
            prompt = prompt_text

        # Prepare input for vLLM
        model_input = {
            "prompt": prompt,
            "multi_modal_data": {"image": image_data}
        }

        # Sampling parameters
        sampling_params = SamplingParams(
            temperature=temperature,
            max_tokens=max_tokens,
        )

        # Generate
        outputs = llm.generate([model_input], sampling_params)

        # Extract result
        result_text = outputs[0].outputs[0].text

        # Return in OpenAI-compatible format
        return {
            "choices": [
                {
                    "message": {
                        "role": "assistant",
                        "content": result_text
                    }
                }
            ],
            "model": MODEL_NAME,
        }

    except Exception as e:
        return {"error": str(e)}


# Start the serverless function
runpod.serverless.start({"handler": handler})
