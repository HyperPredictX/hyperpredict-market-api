## Overview

This codebase is for fetching and aggregating cryptocurrency price data using FastAPI and ClickHouse.

## connect to fastapi

```bash
docker exec -it  hyperpredict-market-api-web bash
source .venv/bin/activate
```

#### code formatter

```
black .
ruff check . --fix
```

#### code checker

```
ruff check .
mypy --config-file mypy.ini .
```

#### OpenAPI

html
http://0.0.0.0:8000/app/v1/docs#/

json
http://0.0.0.0:8000/app/v1/openapi.json

#### aggregator

```
docker compose up -d
docker exec -it hyperpredict-market-api-web bash
source .venv/bin/activate
python app/aggregator.py
```
