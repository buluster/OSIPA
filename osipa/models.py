from dataclasses import dataclass
from typing import Optional

@dataclass
class Repository:
    full_name: str
    html_url: str
    description: str = ""
    stars: int = 0
    forks: int = 0
    language: str = ""
    license_name: str = ""
    pushed_at: str = ""
    topics: str = ""
    default_branch: str = ""
    category: str = "Uncategorized"
    status: str = "Discovered"
    notes: str = ""
    score: Optional[float] = None
