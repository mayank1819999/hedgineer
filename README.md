# Dockerized Project with SQLite and Redis

This project provides a basic Docker setup with containers for a Python app (using SQLite) and Redis.

## Usage

1. Build and start containers:
   ```sh
   docker-compose up --build
   ```
2. The Python app container includes SQLite (via Python stdlib) and the Redis client library.
3. Redis runs in a separate container and is accessible on port 6379.

## Files
- `Dockerfile`: Python app container setup
- `docker-compose.yml`: Multi-container orchestration
- `.github/copilot-instructions.md`: Project setup checklist
