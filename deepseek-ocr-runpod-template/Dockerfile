FROM runpod/pytorch:1.0.2-cu1281-torch271-ubuntu2204

# Set working directory
WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    git \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements first for better caching
COPY requirements.txt .

# Install Python dependencies
# Install vLLM nightly for DeepSeek-OCR support (until v0.11.1 release)
RUN pip install --no-cache-dir -r requirements.txt && \
    pip install --no-cache-dir hf-transfer && \
    pip install --no-cache-dir -U vllm --pre --extra-index-url https://wheels.vllm.ai/nightly

# Copy handler
COPY handler.py .

# Set environment variables
ENV PYTHONUNBUFFERED=1

# Start the handler
CMD ["python", "-u", "handler.py"]
