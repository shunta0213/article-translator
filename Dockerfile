FROM astral/uv:python3.12-bookworm-slim

WORKDIR /app

RUN apt-get update && apt-get upgrade -y

RUN apt-get install -y \
    git \
    curl \
    libgl1-mesa-dev \
    libglib2.0-0 \
    && rm -rf /var/lib/apt/lists/*

# Copy project files
COPY pyproject.toml uv.lock ./
COPY src/ ./src/

# Install Python dependencies
RUN uv sync --frozen

RUN uv tool install pdf2zh

# Create directories for input/output
RUN mkdir -p /app/input /app/output


# Expose port for potential web interface
EXPOSE 8000

# Set environment variables
ENV PYTHONUNBUFFERED=1

CMD ["uv", "run", "-m", "src.app"]
