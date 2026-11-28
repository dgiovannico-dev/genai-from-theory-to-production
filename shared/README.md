# Shared — cross-module infrastructure

Horizontal layer used by every module (Docker Ollama, Python tools image, helpers).

```
shared/
├── docker-compose.yml
├── docker/
│   └── Dockerfile.python
└── scripts/
    └── docker-run.sh
```

## Quick start

From the **course root**:

```bash
./shared/scripts/docker-run.sh up
./shared/scripts/docker-run.sh pull-models
./shared/scripts/docker-run.sh build-python
```

Or from this folder:

```bash
cd shared
docker compose up -d ollama
docker compose run --rm ollama-init
docker compose --profile tools build ex-python
```

The Compose project name is fixed so existing volumes (`ollama_data`, `hf_cache`) keep working after this move.
