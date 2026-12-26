FROM python:3.13-slim
RUN pip install --no-cache-dir uv==0.11.32
WORKDIR /app
COPY pyproject.toml uv.lock README.md ./
COPY src src
RUN uv sync --frozen --no-dev
COPY data data
COPY docs docs
COPY experiments experiments
COPY ads ads
COPY evals evals
RUN useradd --create-home app && mkdir /data && chown app /data
USER app
EXPOSE 7860
HEALTHCHECK CMD ["python", "-c", "import urllib.request as r; r.urlopen('http://127.0.0.1:7860/health')"]
CMD [".venv/bin/lunchlever", "serve", "--host", "0.0.0.0", "--db", "/data/lunchlever.db"]
