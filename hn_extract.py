import re, csv, sys
from html.parser import HTMLParser
from urllib.parse import urljoin
from bs4 import BeautifulSoup

BASE = "https://news.ycombinator.com/"
html = open(sys.argv[1], encoding="utf8").read()
soup = BeautifulSoup(html, "html.parser")

KW = re.compile(r"\b(ai|a\.i\.|llms?|gpt|gpt-?\d\S*|openai|anthropic|claude|gemini|llama|qwen\w*|deepseek|mistral|copilot|cursor|agents?|agentic|mcp|rag|machine learning|neural|transformers?|diffusion|model|models|inference|chatbots?|prompt\w*|"
                r"developer tools?|dev ?tools?|devops|ide|cli|compiler|debugger|sdk|api|framework|git|github|open[- ]source|programming|coding|code|rust|python|typescript|javascript|linux|database|sqlite|postgres\w*|docker|kubernetes)\b", re.I)
AI_CORE = re.compile(r"\b(ai|llms?|gpt\S*|openai|anthropic|claude|gemini|llama|qwen\w*|\w+ai|deepseek|mistral|copilot|agents?|agentic|mcp|machine learning|neural|chatbots?|prompt\w*|inference|models?)\b", re.I)
DEV = re.compile(r"\b(nix|bazel|build systems?|developer tools?|dev ?tools?|devops|ide|cli|compiler|debugger|sdk|api|framework|git|github|programming|coding|code|rust|python|typescript|javascript|sqlite|postgres\w*|docker|kubernetes|open[- ]source|database|linux)\b", re.I)

rows, total = [], 0
for tr in soup.select("tr.athing.submission"):
    total += 1
    a = tr.select_one("span.titleline > a")
    sub = tr.find_next_sibling("tr")
    score = sub.select_one("span.score") if sub else None
    if not a or not score:
        continue  # jobs/no score
    pts = int(re.search(r"\d+", score.text).group())
    links = sub.select("span.subline > a")
    cm = 0
    if links and "comment" in links[-1].get_text():
        cm = int(re.match(r"\d+", links[-1].get_text().replace("\xa0", " ")).group())
    url = urljoin(BASE, a["href"])
    item_url = BASE + f"item?id={tr['id']}"
    title = a.get_text(strip=True)
    cat = []
    if AI_CORE.search(title): cat.append("AI/LLM/Agents")
    if DEV.search(title): cat.append("Developer Tools")
    # also check domain
    if not cat: continue
    rows.append(dict(rank=tr.select_one(".rank").text.strip("."), title=title, url=url,
        hn_discussion_url=item_url, points=pts, comments=cm,
        engagement_ratio=round(cm/pts, 3) if pts else 0, category="; ".join(cat),
        is_relative_link_fixed=not a["href"].startswith("http")))
print("total stories:", total, "| keyword matches:", len(rows))
rows = [r for r in rows if r["points"] >= 50]
rows.sort(key=lambda r: r["points"], reverse=True)
print("after >=50 points:", len(rows))
with open("hn_ai_trends.csv", "w", newline="", encoding="utf-8-sig") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys()) if rows else ["title"])
    w.writeheader(); w.writerows(rows)
