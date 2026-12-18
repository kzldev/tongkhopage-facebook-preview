import json
import re
import sys
from urllib.request import urlopen
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import parse_qs, urlparse

class Cell(HTMLParser):
    def __init__(self, content, is_red=False):
        super().__init__()
        self.parts = []
        self.links = []
        self.red_stack = [is_red]
        self.feed(content)

    def handle_starttag(self, tag, attrs):
        attr = dict(attrs)
        if tag == "a":
            self.links.append(attr.get("href", ""))
        if tag == "span":
            color = re.search(r"(?:^|;)\s*color\s*:\s*(#[\da-f]+)\s*(?:;|$)", attr.get("style", ""), re.I)
            self.red_stack.append(color[1].lower() == "#ff0000" if color else self.red_stack[-1])
        if tag == "br":
            self.handle_data("\n")

    def handle_endtag(self, tag):
        if tag == "span" and len(self.red_stack) > 1:
            self.red_stack.pop()

    def handle_data(self, data):
        if self.parts and self.parts[-1][1] == self.red_stack[-1]:
            self.parts[-1][0] += data
        else:
            self.parts.append([data, self.red_stack[-1]])

    @property
    def text(self):
        return "".join(part for part, _ in self.parts)

def direct_link(href):
    parsed = urlparse(href)
    if parsed.hostname == "www.google.com" and parsed.path == "/url":
        href = parse_qs(parsed.query).get("q", [""])[0]
        parsed = urlparse(href)
    return href if parsed.scheme in ("https", "http") and parsed.hostname else ""

def page_key(url):
    parsed = urlparse(url if url.startswith(("https://", "http://")) else "https://" + url)
    if parsed.hostname not in ("fb.com", "facebook.com", "www.facebook.com"):
        return ""
    return (parsed.path.rstrip("/") + ("?" + parsed.query if parsed.query else "")).lower()

published_url = (
    "https://docs.google.com/spreadsheets/d/e/"
    "2PACX-1vTnG1GHsSpbD-0Zl48oUGA8I4UhmEBXzZXRQiSQqvJPPRWgPq3yLOZaxYbu588j_Y837zqc0Ig07TI4/"
    "pubhtml?gid=1070253891&single=true&widget=false&headers=false&chrome=false"
)
with urlopen(published_url, timeout=20) as response:
    sheet = response.read().decode("utf-8")

header_seen = False
fanpage_rows = 0
red_classes = set(re.findall(r"\.(s\d+)\{[^}]*?(?<![\w-])color:\s*#ff0000\s*[;}]", sheet, re.I))
insights = {}
notes = {}
for row in re.findall(r"<tr\b[^>]*>(.*?)</tr>", sheet, re.S):
    cells = re.findall(r"<td\b([^>]*)>(.*?)</td>", row, re.S)
    if len(cells) != 11:
        continue
    first = Cell(cells[0][1]).text.strip()
    if first == "#" and Cell(cells[5][1]).text.strip().upper() == "INSIGHTS":
        header_seen = True
    if not header_seen or not Cell(cells[1][1]).text.strip():
        continue
    fanpage_rows += 1
    page = Cell(cells[2][1])
    link = Cell(cells[5][1])
    key = page_key(page.text.strip()) or (page_key(direct_link(page.links[0])) if page.links else "")
    if key and link.links:
        target = direct_link(link.links[0])
        if target:
            insights[key] = target
    note_class = re.search(r'class="([^"]+)"', cells[10][0])
    note = Cell(cells[10][1], bool(note_class and set(note_class[1].split()) & red_classes))
    if any(red for _, red in note.parts):
        notes[note.text] = [part for part, red in note.parts if red and part]
if not header_seen or not fanpage_rows:
    raise SystemExit("Fanpage sheet content was missing or invalid.")
encode = lambda value: json.dumps(value, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")

path = Path(sys.argv[1])
html = path.read_text(encoding="utf-8")
for name, data in (("insightLinks", insights), ("redNotes", notes)):
    begin = f"/* {name} data:begin */"
    end = f"/* {name} data:end */"
    if html.count(begin) != 1 or html.count(end) != 1 or html.index(begin) >= html.index(end):
        raise SystemExit(f"Missing or invalid HTML markers for {name}.")
    prefix, remainder = html.split(begin, 1)
    _, suffix = remainder.split(end, 1)
    html = prefix + begin + encode(data) + end + suffix
path.write_text(html, encoding="utf-8")
print(f"Synced {len(insights)} Insights URLs and {len(notes)} red note patterns from {fanpage_rows} rows.")
