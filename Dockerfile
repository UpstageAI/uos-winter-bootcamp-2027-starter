FROM python:3.12-slim

# HuggingFace Spaces Docker 런타임은 비루트 UID 1000 권한으로 실행됩니다.
RUN useradd -m -u 1000 user

WORKDIR /app
RUN pip install --no-cache-dir uv

COPY pyproject.toml README.md ./
COPY app/ ./app/
COPY data/ ./data/

RUN uv pip install --system --no-cache . && \
    mkdir -p /app/chroma_data /home/user/.cache && \
    chown -R user:user /app /home/user

USER user
ENV HOME=/home/user \
    XDG_CACHE_HOME=/home/user/.cache \
    PYTHONUNBUFFERED=1

EXPOSE 7860
CMD ["uvicorn", "app.server:app", "--host", "0.0.0.0", "--port", "7860"]
