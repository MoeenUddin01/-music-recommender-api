FROM python:3.12-slim

# Install system dependencies
RUN apt-get update && apt-get install -y \
    libgomp1 \
    ffmpeg \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Copy requirements and install
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy project files
# We only copy the necessary files for inference
COPY src/ ./src/
COPY data/processed/features.json ./data/processed/features.json
COPY main.py .

# Create an empty data/raw to avoid errors if scripts look for it
RUN mkdir -p data/raw

# Expose the default Hugging Face Spaces port
EXPOSE 7860

# Run the application
CMD ["python3", "main.py"]
