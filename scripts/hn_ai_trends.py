import re, sys
from urllib.parse import urljoin
from bs4 import BeautifulSoup
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, PatternFill

BASE = "https://news.ycombinator.com/"
KW = [r"\bai\b", r"\bllms?\b", r"\bagents?\b", r"\bagentic\b", r"\bgpt", r"openai", r"anthropic",
      r"claude", r"gemini", r"copilot", r"cursor", r"\bmcp\b", r"machine learning", r"neural",
      r"model", r"\bcli\b", r"\bsdk\b", r"\bapi\b", r"compiler", r"\bide\b", r"editor",
      r"developer", r"devtool", r"debugg", r"\bgit\b", r"github", r"programming", r"\bcode\b",
      r"rust", r"python", r"typescript", r"framework", r"open.source", r"database", r"\bsql"]
rx = re.compile("|".join(KW), re.I)

soup = BeautifulSoup(open(sys.argv[1], encoding="utf8"), "html.parser")
rows, total = [], 0
for tr in soup.select("tr.athing.submission"):
    total += 1
    a = tr.select_one("span.titleline > a")
    sub = tr.find_next_sibling("tr").select_one("td.subtext")
    sc = sub.select_one("span.score") if sub else None
    pts = int(sc.text.split()[0]) if sc else 0
    com = 0
    if sub:
        for l in sub.select("span.subline > a"):
            m = re.match(r"(\d+)\s*comment", l.text.replace("\xa0", " "))
            if m: com = int(m.group(1))
    title, href = a.text.strip(), a["href"]
    url = urljoin(BASE, href)  # normalizes relative item?id= links
    site = tr.select_one("span.sitestr")
    if pts >= 50 and rx.search(title):
        rows.append([title, url, site.text if site else "news.ycombinator.com", pts, com,
                     round(com / pts, 2), urljoin(BASE, f"item?id={tr['id']}")])
rows.sort(key=lambda r: r[5], reverse=True)
print(f"parsed {total} stories, kept {len(rows)}")

wb = Workbook(); ws = wb.active; ws.title = "AI & Dev Tools"
hdr = ["Rank", "Title", "URL", "Source", "Points", "Comments", "Engagement Ratio", "HN Discussion"]
ws.append(hdr)
for i, r in enumerate(rows, 1): ws.append([i] + r)
fill = PatternFill("solid", fgColor="1F4E78")
for c in ws[1]:
    c.font = Font(bold=True, color="FFFFFF"); c.fill = fill
    c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
for row in ws.iter_rows(min_row=2):
    for c in row:
        h = hdr[c.column - 1]
        c.alignment = Alignment(horizontal="center" if h in ("Rank","Points","Comments","Engagement Ratio") else "left",
                                vertical="top", wrap_text=(h == "Title"))
    row[6].number_format = "0.00"
for col, w in zip("ABCDEFGH", [7, 60, 50, 24, 10, 12, 18, 40]): ws.column_dimensions[col].width = w
ws.freeze_panes = "A2"; ws.auto_filter.ref = ws.dimensions
wb.save("hn_ai_trends.xlsx")
