FROM python:3.13-slim
WORKDIR /app
RUN pip install --no-cache-dir uv
COPY pyproject.toml uv.lock README.md ./
COPY src ./src
RUN uv sync --frozen --no-dev
ENV PATH="/app/.venv/bin:$PATH"
COPY . .
EXPOSE 8000 8501
CMD ["uvicorn", "veri_bilimi.api:app", "--host", "0.0.0.0", "--port", "8000"]
