# Start from NVIDIA's pytorch image (torch=2.1)
FROM nvcr.io/nvidia/pytorch:23.10-py3

# Set noninteractive installation
ENV DEBIAN_FRONTEND=noninteractive

# Install system dependencies
RUN apt-get update && apt-get install -y \
    git \
    build-essential \
    ninja-build \
    && rm -rf /var/lib/apt/lists/*

# Set working directory
WORKDIR /app

# need the packaging package
RUN pip install packaging

# install torch first
RUN pip install \
    packaging

# Copy requirements
COPY requirements.txt .

# Install Python packages
RUN pip install -r requirements.txt

# Copy the rest of your application
COPY . .

# Set Python path
ENV PYTHONPATH=/app
ENV CUDA_VISIBLE_DEVICES=0
# Store the downloaded/cached models
ENV TRANSFORMERS_CACHE=/app/base_models
ENV HF_HOME=/app/base_models

# Command to run when starting the container
CMD ["bash"]