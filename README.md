# OSIPA v0.1

**Open Source Intelligence & Product Acceleration** is a Windows desktop MVP for discovering, evaluating, and tracking public GitHub repositories.

## Features
- Search public GitHub repositories through the GitHub REST API.
- Inspect repository metadata: stars, forks, language, license, topics, and last push.
- Save repositories in a local SQLite database.
- Evaluate repositories using seven weighted assessment dimensions.
- Track decisions: Discovered, Assessing, Shortlisted, Adopt, Watchlist, and Rejected.

OSIPA is a research tool, not an automated security auditor. Security, license compatibility, dependency health, and commercial rights require human review.

## Requirements
- Windows 10 or 11
- Python 3.13 recommended
- Internet connection

## Installation

Open PowerShell in the project folder:

    py -3.13 -m venv .venv
    .\.venv\Scripts\Activate.ps1
    python -m pip install --upgrade pip
    pip install -r requirements.txt
    python -m osipa

If activation is blocked:

    .\.venv\Scripts\python.exe -m pip install -r requirements.txt
    .\.venv\Scripts\python.exe -m osipa

## Optional GitHub Token

For higher GitHub API rate limits, set a personal access token in the current PowerShell session:

    $env:GITHUB_TOKEN = "YOUR_TOKEN"
    python -m osipa

Never hardcode or commit tokens or secrets.

## Data Storage

SQLite database location:

    %LOCALAPPDATA%\OSIPA\osipa.db

## Assessment Model

| Dimension | Weight |
|---|---:|
| VCAI relevance | 20 |
| Technical quality | 20 |
| License/commercial suitability | 15 |
| Security posture | 15 |
| Maintenance | 10 |
| Integration ease | 10 |
| Operating cost | 10 |
| Total | 100 |

Each dimension is scored from 0 to 5. The weighted score supports evaluation; it does not automatically approve or reject a repository.

## Roadmap
- v0.2: Repository detail panel, category taxonomy, assessment notes, CSV/JSON export.
- v0.3: Release/dependency signals, license policy checks, duplicate detection.
- v0.4: GitLab and Hugging Face connectors.
- v0.5: Product opportunity analysis and VCAI workflow integration.
