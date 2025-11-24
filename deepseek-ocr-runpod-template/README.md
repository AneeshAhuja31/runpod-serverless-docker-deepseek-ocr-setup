# DeepSeek-OCR RunPod Serverless Template

Custom RunPod Serverless template for deploying **DeepSeek-OCR** with vLLM, optimized for OCR and document processing tasks.

## Documentation References

- [DeepSeek-OCR vLLM Usage Guide](https://docs.vllm.ai/projects/recipes/en/latest/DeepSeek/DeepSeek-OCR.html)
- [DeepSeek-OCR GitHub Repository](https://github.com/deepseek-ai/DeepSeek-OCR)
- [DeepSeek-OCR Model on HuggingFace](https://huggingface.co/deepseek-ai/DeepSeek-OCR)
- [vLLM Documentation](https://docs.vllm.ai/en/stable/)
- [vLLM Vision Models Guide](https://docs.vllm.ai/en/stable/models/vlm.html)
- [vLLM OpenAI Compatibility](https://docs.vllm.ai/en/stable/serving/openai_compatible_server.html)
- [RunPod Serverless vLLM Documentation](https://docs.runpod.io/serverless/workers/vllm/overview)
- [RunPod Serverless API Reference](https://docs.runpod.io/serverless/endpoints/send-requests)
- [RunPod Worker vLLM Template](https://github.com/runpod-workers/worker-vllm)

## Features

- ✅ Full DeepSeek-OCR support with required vLLM configurations
- ✅ OpenAI-compatible API endpoints
- ✅ Base64 image input support
- ✅ Optimized for serverless deployment
- ✅ Handles multimodal vision-language inputs

## Why This Custom Template?

DeepSeek-OCR requires specific vLLM initialization parameters that aren't available in the standard `runpod-workers/worker-vllm` template:

```python
enable_prefix_caching=False
mm_processor_cache_gb=0
logits_processors=[NGramPerReqLogitsProcessor]
```

This template ensures these critical settings are properly configured.

## Deployment on RunPod

### 1. Build and Push Docker Image

```bash
docker build -t your-dockerhub-username/deepseek-ocr-runpod:latest .
docker push your-dockerhub-username/deepseek-ocr-runpod:latest
```

### 2. Create Serverless Endpoint

1. Go to [RunPod Console](https://console.runpod.io/)
2. Navigate to **Serverless** → **+ New Endpoint**
3. Configure:
   - **Container Image**: `your-dockerhub-username/deepseek-ocr-runpod:latest`
   - **GPU Type**: A100-40GB or higher recommended
   - **Container Disk**: 50GB minimum
   - **Environment Variables**:

```bash
MODEL_NAME=deepseek-ai/DeepSeek-OCR
TENSOR_PARALLEL_SIZE=1
GPU_MEMORY_UTILIZATION=0.90
MAX_MODEL_LEN=8192
MAX_NUM_SEQS=256
DTYPE=auto
LIMIT_MM_PER_PROMPT=image=10
```

4. Set **Active Workers**: 0 min, 3 max (adjust based on needs)
5. Click **Deploy**

### 3. Wait for Model Download

First cold start will download the model (~14GB). Monitor logs in RunPod console.

## API Usage

### Endpoint Format

```
POST https://api.runpod.ai/v2/{ENDPOINT_ID}/run
POST https://api.runpod.ai/v2/{ENDPOINT_ID}/runsync
```

### Request Format

```typescript
const response = await fetch(`https://api.runpod.ai/v2/${ENDPOINT_ID}/run`, {
  method: "POST",
  headers: {
    "Authorization": `Bearer ${RUNPOD_API_KEY}`,
    "Content-Type": "application/json",
  },
  body: JSON.stringify({
    input: {
      model: "deepseek-ai/DeepSeek-OCR",
      messages: [
        {
          role: "user",
          content: [
            { type: "text", text: "Free OCR." },
            {
              type: "image_url",
              image_url: {
                url: `data:image/jpeg;base64,${imageBase64}`,
              },
            },
          ],
        },
      ],
      temperature: 0.0,
      max_tokens: 8192,
    },
  }),
});
```

### Response Format

```json
{
  "id": "job-id",
  "status": "IN_QUEUE" | "IN_PROGRESS" | "COMPLETED" | "FAILED"
}
```

For `/run` (async), poll the status endpoint:
```
GET https://api.runpod.ai/v2/{ENDPOINT_ID}/status/{job_id}
```

Completed response:
```json
{
  "id": "job-id",
  "status": "COMPLETED",
  "output": {
    "choices": [
      {
        "message": {
          "role": "assistant",
          "content": "Extracted OCR text..."
        }
      }
    ],
    "model": "deepseek-ai/DeepSeek-OCR"
  }
}
```

## Prompts

### Basic OCR
```
<image>
Free OCR.
```

### Document to Markdown
```
<image>
<|grounding|>Convert the document to markdown.
```

### Custom Instructions
```
<image>
Extract all text from this invoice and format as JSON.
```

## Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `MODEL_NAME` | `deepseek-ai/DeepSeek-OCR` | HuggingFace model path |
| `TENSOR_PARALLEL_SIZE` | `1` | Number of GPUs for tensor parallelism |
| `GPU_MEMORY_UTILIZATION` | `0.90` | Fraction of GPU memory to use |
| `MAX_MODEL_LEN` | `8192` | Maximum context length |
| `MAX_NUM_SEQS` | `256` | Max sequences per iteration |
| `DTYPE` | `auto` | Data type (auto, float16, bfloat16) |
| `LIMIT_MM_PER_PROMPT` | `image=10` | Max images per prompt |

## Hardware Requirements

- **Minimum**: 1x A100-40GB
- **Recommended**: 1x A100-80GB or 2x A100-40GB
- **Container Disk**: 50GB minimum
- **RAM**: 32GB minimum

## Limitations

- First request has cold start (~30-60s for model loading)
- Large images increase processing time
- Base64 encoding increases request size

## Troubleshooting

### Endpoint Crashes
- Increase `GPU_MEMORY_UTILIZATION` to 0.95 if model fits
- Decrease to 0.85 if OOM errors occur
- Check model downloaded successfully in logs

### Jobs Stay IN_QUEUE
- Check if active workers > 0
- Verify GPU availability
- Check Docker image is accessible

### Poor OCR Quality
- Try different prompts (see Prompts section)
- Ensure image is clear and high resolution
- Convert to RGB format before base64 encoding

## License

MIT

## Credits

- [DeepSeek-OCR](https://github.com/deepseek-ai/DeepSeek-OCR) by DeepSeek AI
- [vLLM](https://github.com/vllm-project/vllm) inference engine
- [RunPod](https://runpod.io/) serverless platform
