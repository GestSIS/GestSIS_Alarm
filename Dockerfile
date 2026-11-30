FROM python:3.13-slim

COPY --from=ghcr.io/astral-sh/uv:0.13.10 /uv /uvx /bin/

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
# venv hors du bind mount /app : les dépendances restent dans le conteneur
ENV UV_PROJECT_ENVIRONMENT=/opt/venv

WORKDIR /app

CMD ["sh"]
