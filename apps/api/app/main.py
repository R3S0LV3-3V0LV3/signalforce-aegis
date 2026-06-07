from common.config import load_settings
from fastapi import FastAPI
from signal_lifecycle import SignalLifecycleStore

app = FastAPI(title="SignalForge Aegis API")


@app.get("/healthz")
def healthz() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/status")
def status() -> dict[str, object]:
    settings = load_settings()
    distribution = SignalLifecycleStore().distribution()
    return {
        "project": settings.project_name,
        "autonomy_tier": settings.broker.autonomy_tier,
        "primary_model": settings.models.primary_reasoner,
        "signals": {status.value: count for status, count in distribution.items()},
    }
