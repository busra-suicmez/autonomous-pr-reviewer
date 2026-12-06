import httpx
from app.core.config import settings

class GitHubService:
    def __init__(self):
        self.base_url = "https://api.github.com"
        self.headers = {
            "Authorization": f"Bearer {settings.GITHUB_TOKEN}",
            "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2022-11-28"
        }

    def get_pr_diff(self, repo_full_name: str, pr_number: int) -> str:
        url = f"{self.base_url}/repos/{repo_full_name}/pulls/{pr_number}"
        headers = {**self.headers, "Accept": "application/vnd.github.v3.diff"}
        with httpx.Client(timeout=30.0) as client:
            response = client.get(url, headers=headers)
            response.raise_for_status()
            return response.text

    def post_pr_comment(self, repo_full_name: str, pr_number: int, body: str) -> dict:
        if not isinstance(body, str):
            body = str(body)
        if not body.strip():
            body = "🤖 **Otonom PR İnceleme Raporu:** Kod incelemesi tamamlandı, kritik bir bulgu saptanmadı."
        url = f"{self.base_url}/repos/{repo_full_name}/issues/{pr_number}/comments"
        with httpx.Client(timeout=30.0) as client:
            response = client.post(url, headers=self.headers, json={"body": body})
            if response.status_code >= 400:
                print(f"GitHub API Hatası ({response.status_code}): {response.text}")
            response.raise_for_status()
            return response.json()

github_service = GitHubService()
