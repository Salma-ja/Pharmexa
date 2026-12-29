from fastapi import FastAPI

app = FastAPI(title="Pharmexa")


@app.get("/")
def root() -> dict[str, str]:
    return {"project": "Pharmexa", "status": "running"}


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}
