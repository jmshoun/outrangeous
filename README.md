# Outrangeous

A CRUD API built with [FastAPI](https://fastapi.tiangolo.com/), managed with [uv](https://docs.astral.sh/uv/).

## Setup

```bash
uv sync
```

## Run

```bash
uv run outrangeous
```

Or with uvicorn directly:

```bash
uv run uvicorn outrangeous.app:app --reload
```

The API will be available at http://localhost:8000. Interactive docs are at http://localhost:8000/docs.
