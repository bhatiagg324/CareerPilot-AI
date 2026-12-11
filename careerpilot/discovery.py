"""Read public job feeds and normalize provider-specific fields."""
from dataclasses import dataclass, asdict
from html import unescape
from html.parser import HTMLParser
import json
import re
from urllib.request import Request, urlopen
from urllib.parse import urlsplit


@dataclass(frozen=True)
class Job:
    id: str
    company: str
    title: str
    location: str
    description: str
    url: str


class TextParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.parts = []

    def handle_data(self, data):
        self.parts.append(data)


def plain(value):
    parser = TextParser()
    parser.feed(unescape(value or ""))
    return " ".join(" ".join(parser.parts).split())


def safe_url(value):
    parsed = urlsplit(value or "")
    if parsed.scheme != "https" or not parsed.hostname or parsed.username or parsed.password:
        raise ValueError("Expected an HTTPS job link")
    return value


def endpoint(board):
    slug = board["slug"]
    if not re.fullmatch(r"[A-Za-z0-9_-]+", slug):
        raise ValueError("Invalid board slug")
    if board["provider"] == "greenhouse":
        return f"https://boards-api.greenhouse.io/v1/boards/{slug}/jobs?content=true"
    if board["provider"] == "lever":
        return f"https://api.lever.co/v0/postings/{slug}?mode=json"
    raise ValueError("Unsupported provider")


def fetch_json(url):
    request = Request(url, headers={"User-Agent": "CareerPilot/0.1 personal job discovery", "Accept": "application/json"})
    with urlopen(request, timeout=20) as response:
        data = response.read(20_000_001)
        if len(data) > 20_000_000:
            raise ValueError("Feed exceeds size limit")
        return json.loads(data)


def normalize(board, payload):
    provider, slug, company = (board[k] for k in ("provider", "slug", "company"))
    if provider not in ("greenhouse", "lever"):
        raise ValueError("Unsupported provider")
    rows = payload["jobs"] if provider == "greenhouse" else payload
    result = []
    for row in rows:
        if provider == "greenhouse":
            title, location = row["title"], (row.get("location") or {}).get("name", "")
            description, url = plain(row.get("content")), row["absolute_url"]
        else:
            title, location = row["text"], (row.get("categories") or {}).get("location", "")
            sections = [row.get("descriptionPlain") or plain(row.get("description"))]
            sections += [plain(s.get("text")) + " " + plain(s.get("content")) for s in row.get("lists", [])]
            sections.append(row.get("additionalPlain") or plain(row.get("additional")))
            description, url = "\n".join(sections), row.get("applyUrl") or row["hostedUrl"]
        result.append(Job(f"{provider}:{slug}:{row['id']}", company, title, location, description, safe_url(url)))
    return result


def discover(board):
    return normalize(board, fetch_json(endpoint(board)))


def demo_jobs():
    return [Job("demo:1", "Example Labs", "Software Engineering Intern", "Remote", "Work with React, JavaScript, Python, Git, Docker and AWS. Eligibility and location restrictions must be checked.", "https://example.com/jobs/1"),
            Job("demo:2", "Example Studio", "iOS Developer Intern", "India", "Build apps with Swift, SwiftUI and Git.", "https://example.com/jobs/2")]
