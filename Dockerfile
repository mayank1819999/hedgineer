# Use an official Python image as base
FROM python:3.11-slim

# Set working directory
WORKDIR /app

# Copy project files
COPY . /app


# Install dependencies and sqlite3 CLI
RUN apt-get update && apt-get install -y sqlite3 && rm -rf /var/lib/apt/lists/* \
	&& pip install --no-cache-dir -r app/requirements.txt

# Expose FastAPI port
EXPOSE 8000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
