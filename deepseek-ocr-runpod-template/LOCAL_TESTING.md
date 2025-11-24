# Local Testing on RTX4090

Guide for testing DeepSeek-OCR locally on RTX4090 before deploying to RunPod.

## Documentation References

- [DeepSeek-OCR vLLM Usage Guide](https://docs.vllm.ai/projects/recipes/en/latest/DeepSeek/DeepSeek-OCR.html)
- [DeepSeek-OCR GitHub Repository](https://github.com/deepseek-ai/DeepSeek-OCR)
- [DeepSeek-OCR Model on HuggingFace](https://huggingface.co/deepseek-ai/DeepSeek-OCR)
- [vLLM Documentation](https://docs.vllm.ai/en/stable/)
- [vLLM Vision Models Guide](https://docs.vllm.ai/en/stable/models/vlm.html)
- [RunPod Serverless Documentation](https://docs.runpod.io/serverless/workers/vllm/overview)

## System Requirements

- **GPU**: RTX4090 (24GB VRAM)
- **CUDA**: 12.1 or higher
- **Python**: 3.10 or 3.11
- **RAM**: 32GB+ recommended
- **Disk**: 30GB free space (for model download)

## Installation

### 1. Create Virtual Environment

```bash
python3.10 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 2. Install Dependencies

```bash
# Install PyTorch with CUDA 12.1
pip install torch torchvision --index-url https://download.pytorch.org/whl/cu121

# Install vLLM nightly (required for DeepSeek-OCR)
pip install -U vllm --pre --extra-index-url https://wheels.vllm.ai/nightly

# Install other dependencies
pip install Pillow transformers
```

### 3. Verify CUDA Installation

```bash
python -c "import torch; print(f'CUDA available: {torch.cuda.is_available()}'); print(f'CUDA version: {torch.version.cuda}'); print(f'GPU: {torch.cuda.get_device_name(0)}')"
```

Expected output:
```
CUDA available: True
CUDA version: 12.1
GPU: NVIDIA GeForce RTX 4090
```

## Running Tests

### Basic OCR Test

```bash
python test_local.py path/to/image.jpg
```

### Custom Prompt

```bash
python test_local.py invoice.png "Extract all text from this invoice"
```

### Markdown Conversion

```bash
python test_local.py document.jpg "<image>\n<|grounding|>Convert the document to markdown."
```

## Memory Optimization

If you encounter **OOM (Out of Memory)** errors:

### 1. Reduce GPU Memory Utilization

Edit `test_local.py`:
```python
GPU_MEMORY_UTILIZATION = 0.80  # Try 0.85, 0.80, or 0.75
```

### 2. Reduce Max Model Length

```python
MAX_MODEL_LEN = 4096  # Reduce from 8192
```

### 3. Use Quantization (if supported)

```python
llm = LLM(
    model=MODEL_NAME,
    quantization="awq",  # or "gptq"
    # ... other params
)
```

Note: Check if DeepSeek-OCR has quantized versions available on HuggingFace.

### 4. Enable CPU Offloading

If still OOM, consider using:
```bash
export PYTORCH_CUDA_ALLOC_CONF=max_split_size_mb:128
```

## Performance Tips

### 1. Monitor GPU Usage

```bash
# In another terminal
watch -n 1 nvidia-smi
```

### 2. Batch Processing

For multiple images:

```python
from test_local import test_ocr

images = ["image1.jpg", "image2.jpg", "image3.jpg"]
results = []

for img in images:
    result = test_ocr(img)
    results.append(result)
```

### 3. Expected Performance

- **First run**: 30-60 seconds (model loading)
- **Subsequent runs**: 2-5 seconds per image (depending on resolution)
- **Memory usage**: 14-18GB VRAM

## Troubleshooting

### Model Download Issues

If model download fails or is slow:

```bash
# Set HuggingFace mirror (optional)
export HF_ENDPOINT=https://hf-mirror.com

# Or pre-download manually
huggingface-cli download deepseek-ai/DeepSeek-OCR
```

### CUDA Errors

```bash
# Check CUDA compatibility
nvcc --version

# Reinstall PyTorch with matching CUDA version
pip uninstall torch torchvision
pip install torch torchvision --index-url https://download.pytorch.org/whl/cu121
```

### Import Errors

```bash
# If NGramPerReqLogitsProcessor not found
pip install -U vllm --pre --extra-index-url https://wheels.vllm.ai/nightly --force-reinstall
```

### Slow Inference

- Close other GPU applications
- Check GPU temperature (throttling at 83°C+)
- Update GPU drivers

## Example Workflow

```bash
# 1. Activate environment
source venv/bin/activate

# 2. Test single image
python test_local.py test_image.jpg

# 3. Test with markdown conversion
python test_local.py document.pdf "<image>\n<|grounding|>Convert to markdown."

# 4. Monitor performance
watch -n 1 nvidia-smi
```

## Comparing with RunPod

| Aspect | RTX4090 Local | RunPod A100-40GB |
|--------|---------------|------------------|
| **VRAM** | 24GB | 40GB |
| **Speed** | ~3s/image | ~2s/image |
| **Cost** | $0 (after hardware) | ~$0.50-1/hr |
| **Setup** | Manual | Automated |
| **Scaling** | Single GPU | Auto-scale |

## Next Steps

After successful local testing:

1. ✅ Verify OCR quality meets requirements
2. ✅ Test with various document types
3. ✅ Measure performance metrics
4. 🚀 Deploy to RunPod Serverless (see [README.md](README.md))

## Notes

- RTX4090 has 24GB VRAM vs A100's 40GB/80GB
- Some very large documents may require reducing `MAX_MODEL_LEN`
- Consider A100 deployment for production workloads
- Local testing is perfect for development and validation
