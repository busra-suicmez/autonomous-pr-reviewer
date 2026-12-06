from contextlib import asynccontextmanager
from fastapi import FastAPI, Request, Header
from app.core.config import settings
from app.core.security import verify_github_signature
from app.db.database import init_db
from app.worker.tasks import analyze_pull_request_task


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield


app = FastAPI(
    title="Otonom Kod İnceleme ve Güvenlik Ajanı",
    description="GitHub Pull Request'lerini çok ajanlı (LangGraph) mimariyle analiz eden sistem.",
    version="0.3.0",
    lifespan=lifespan,
)


@app.get("/")
def read_root():
    return {
        "status": "aktif",
        "mesaj": "Otonom PR İnceleme Ajanı sunucusu çalışıyor!",
        "webhook_guvenligi": "ayarlandı" if settings.GITHUB_WEBHOOK_SECRET else "eksik",
    }


@app.get("/health")
def health_check():
    return {"status": "healthy"}


@app.post("/webhook/github")
async def github_webhook(
    request: Request,
    x_hub_signature_256: str | None = Header(default=None),
    x_github_event: str | None = Header(default=None),
):
    payload_body = await request.body()
    verify_github_signature(payload_body, x_hub_signature_256)

    if x_github_event == "ping":
        return {"mesaj": "Pong! GitHub Webhook bağlantısı başarılı."}

    if x_github_event == "pull_request":
        data = await request.json()
        action = data.get("action")
        if action in ("opened", "synchronize", "reopened"):
            repo_name = data["repository"]["full_name"]
            pr_number = data["pull_request"]["number"]
            head_sha = data["pull_request"]["head"]["sha"]

            task = analyze_pull_request_task.delay(repo_name, pr_number, head_sha)

            return {
                "durum": "kuyruga_alindi",
                "task_id": task.id,
                "repo": repo_name,
                "pr_no": pr_number,
            }

    return {"durum": "yoksayildi", "olay": x_github_event}
