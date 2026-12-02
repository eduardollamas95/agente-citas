"""Configuración del gateway. Los secretos vienen de env (Cloud Run --set-secrets) o de Secret Manager (local)."""

import os
from dataclasses import dataclass
from functools import lru_cache

SECRET_NAMES = ("WHATSAPP_TOKEN", "WHATSAPP_APP_SECRET", "WHATSAPP_VERIFY_TOKEN")


@dataclass(frozen=True)
class Settings:
    project: str
    phone_number_id: str
    graph_api_version: str
    agent_mode: str  # "local" | "remote"
    local_agent_url: str
    agent_runtime_resource: str  # projects/.../locations/.../reasoningEngines/ID
    app_name: str
    whatsapp_token: str
    app_secret: str
    verify_token: str


def _secret(name: str, project: str) -> str:
    if value := os.environ.get(name):
        return value
    from google.cloud import secretmanager

    client = secretmanager.SecretManagerServiceClient()
    path = f"projects/{project}/secrets/{name}/versions/latest"
    return client.access_secret_version(name=path).payload.data.decode().strip()


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    project = os.environ.get("GOOGLE_CLOUD_PROJECT", "citas-medicas-516517")
    s = {n: _secret(n, project) for n in SECRET_NAMES}
    return Settings(
        project=project,
        phone_number_id=os.environ["WHATSAPP_PHONE_NUMBER_ID"],
        graph_api_version=os.environ.get("GRAPH_API_VERSION", "v24.0"),
        agent_mode=os.environ.get("AGENT_MODE", "local"),
        local_agent_url=os.environ.get("LOCAL_AGENT_URL", "http://127.0.0.1:8000"),
        agent_runtime_resource=os.environ.get("AGENT_RUNTIME_RESOURCE", ""),
        app_name=os.environ.get("AGENT_APP_NAME", "app"),
        whatsapp_token=s["WHATSAPP_TOKEN"],
        app_secret=s["WHATSAPP_APP_SECRET"],
        verify_token=s["WHATSAPP_VERIFY_TOKEN"],
    )
