FROM python:3.13-slim

COPY --from=ghcr.io/astral-sh/uv:0.13.10 /uv /uvx /bin/

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
# venv hors du bind mount /app : les dépendances restent dans le conteneur
ENV UV_PROJECT_ENVIRONMENT=/opt/venv

# Utilisateur non-root avec l'UID/GID de l'hôte : les fichiers créés dans le bind mount lui appartiennent
ARG UID=1000
ARG GID=1000
RUN groupadd -g $GID dev && useradd -m -u $UID -g $GID dev
RUN mkdir -p /opt/venv && chown dev:dev /opt/venv
USER dev

WORKDIR /app

CMD ["sh"]
