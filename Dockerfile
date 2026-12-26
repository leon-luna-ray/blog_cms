# Stage 1: Frontend Builder
FROM node:26-trixie-slim AS frontend-builder
WORKDIR /app
COPY . .
WORKDIR /app/frontend
RUN npm install --global yarn@1 --force && yarn install && yarn build

# Stage 2: Main Image
FROM python:3.15-slim-trixie
ENV PYTHONUNBUFFERED=1
ENV PYTHONDONTWRITEBYTECODE=1

RUN apt-get update --yes --quiet && apt-get install --yes --quiet --no-install-recommends \
    build-essential \
    libpq-dev \
    libjpeg62-turbo-dev \
    zlib1g-dev \
    libwebp-dev \
 && rm -rf /var/lib/apt/lists/*

RUN addgroup --system django \
    && adduser --system --ingroup django django

COPY ./pyproject.toml ./pyproject.toml
RUN pip install poetry && \
    poetry config virtualenvs.create false && \
    poetry install --only main --no-root --no-interaction --no-ansi

COPY ./compose/production/web/entrypoint /entrypoint
RUN sed -i 's/\r$//g' /entrypoint
RUN chmod +x /entrypoint
RUN chown django /entrypoint

WORKDIR /app

RUN mkdir /app/staticfiles
# RUN mkdir /app/media

COPY . .
COPY --from=frontend-builder /app/frontend/build /app/frontend/build

RUN chown -R django:django /app
USER django

ENTRYPOINT ["/entrypoint"]
