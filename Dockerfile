FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

RUN useradd --create-home --uid 1000 osint
WORKDIR /app

COPY pyproject.toml ./
COPY emailosint ./emailosint

RUN pip install .

USER osint
ENTRYPOINT ["emailosint"]
CMD ["--help"]
