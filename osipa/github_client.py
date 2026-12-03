import os
import requests
from .config import GITHUB_API

class GitHubClient:
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2022-11-28",
            "User-Agent": "OSIPA-Desktop/0.1"
        })
        token = os.environ.get("GITHUB_TOKEN")
        if token:
            self.session.headers["Authorization"] = f"Bearer {token}"

    def search_repositories(self, query: str, sort: str = "stars", per_page: int = 30):
        if not query.strip():
            return []
        response = self.session.get(
            f"{GITHUB_API}/search/repositories",
            params={"q": query, "sort": sort, "order": "desc", "per_page": min(per_page, 100)},
            timeout=25
        )
        response.raise_for_status()
        payload = response.json()
        results = []
        for item in payload.get("items", []):
            license_info = item.get("license") or {}
            results.append({
                "full_name": item.get("full_name", ""),
                "html_url": item.get("html_url", ""),
                "description": item.get("description") or "",
                "stars": item.get("stargazers_count", 0),
                "forks": item.get("forks_count", 0),
                "language": item.get("language") or "",
                "license_name": license_info.get("spdx_id") or license_info.get("name") or "Not detected",
                "pushed_at": item.get("pushed_at") or "",
                "topics": ", ".join(item.get("topics") or []),
                "default_branch": item.get("default_branch") or "",
            })
        return results
