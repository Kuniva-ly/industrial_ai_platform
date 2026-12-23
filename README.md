# Industrial AI Platform

Plateforme de maintenance prédictive intelligente, en cours de construction.

![Python](https://img.shields.io/badge/Python-3.11-3776AB?logo=python&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-Compose-2496ED?logo=docker&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-17-4169E1?logo=postgresql&logoColor=white)
![SeaweedFS](https://img.shields.io/badge/SeaweedFS-S3-2E8B57)

## État

- [x] Phase 1 : socle Docker, tests et CI
- [ ] Phase 2 : ingestion AI4I vers Bronze

## Démarrage (Windows PowerShell)

```powershell
Copy-Item .env.example .env
docker compose up -d --wait
python -m venv .venv
.\.venv\Scripts\python -m pip install -e ".[dev]"
.\.venv\Scripts\python -m pytest -v
```