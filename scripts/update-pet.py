# GitHub Pet 🐱
import base64
import json
import os
import urllib.error
import urllib.request
from collections import Counter
from datetime import datetime, timedelta, timezone
from html import escape

# ---- Settings ----
PET_NAME = "Mochi"
REPO = "maneeshacooray20-netizen/maneeshacooray20-netizen"

token = os.environ.get("GH_PAT")
if not token:
    raise RuntimeError("GH_PAT secret was not found")

now = datetime.now(timezone(timedelta(hours=5, minutes=30)))  # Sri Lanka time
today = now.date().isoformat()
year_start = datetime(now.year, 1, 1, tzinfo=now.tzinfo)

HEADERS = {
    "Authorization": f"Bearer {token}",
    "Accept": "application/vnd.github+json",
    "Content-Type": "application/json",
    "User-Agent": "github-pet",
}


def call(url, data=None, method="GET"):
    body = json.dumps(data).encode("utf-8") if data else None
    request = urllib.request.Request(url, data=body, headers=HEADERS, method=method)
    with urllib.request.urlopen(request) as response:
        return json.loads(response.read().decode("utf-8"))


# ---- GitHub data ----
query = """
query($from: DateTime!, $to: DateTime!) {
  viewer {
    year: contributionsCollection(from: $from, to: $to) {
      contributionCalendar { totalContributions }
    }
    recent: contributionsCollection {
      contributionCalendar { weeks { contributionDays { date contributionCount } } }
    }
    repositories(first: 100, ownerAffiliations: OWNER, isFork: false) {
      nodes { primaryLanguage { name } }
    }
  }
}
"""
result = call("https://api.github.com/graphql", {
    "query": query,
    "variables": {"from": year_start.isoformat(), "to": now.isoformat()},
}, "POST")

if "errors" in result:
    raise RuntimeError(f"GitHub returned a GraphQL error: {result['errors']}")

viewer = result["data"]["viewer"]
contributions = viewer["year"]["contributionCalendar"]["totalContributions"]
days = [
    day["contributionCount"]
    for week in viewer["recent"]["contributionCalendar"]["weeks"]
    for day in week["contributionDays"]
    if day["date"] <= today
]

# Streak: an empty "today" doesn't break it yet
streak = 0
for count in reversed(days if days and days[-1] else days[:-1]):
    if not count:
        break
    streak += 1

languages = Counter(
    repo["primaryLanguage"]["name"]
    for repo in viewer["repositories"]["nodes"] if repo["primaryLanguage"]
)
food = languages.most_common(1)[0][0] if languages else "Mystery snacks"

# ---- Pet logic ----
xp = contributions * 10
level = (xp // 100) + 1
week_total = sum(days[-7:])

if week_total >= 15:
    mood = "Excited"
elif week_total >= 3:
    mood = "Happy"
else:
    mood = "Sleepy"

messages = {
    "Excited": ["We're on fire! 🔥", "Best human ever!", "Ship it! 🚀"],
    "Happy": ["Purr... nice commits!", "One more commit?", "I like it here 💕"],
    "Sleepy": ["Feed me commits!", "Zzz... wake me up", "Nap time..."],
}
speech = messages[mood][now.toordinal() % 3]

# Outfit: Santa hat in December, otherwise it evolves with level
if now.month == 12:
    outfit = "-santa"
elif level >= 10:
    outfit = "-crown"
elif level >= 5:
    outfit = "-bow"
else:
    outfit = ""

# TEST ONLY - delete afterwards
mood = "Sleepy"      # "Sleepy", "Happy" or "Excited"
outfit = "-crown"    # "", "-bow", "-crown" or "-santa"
food = "Python"      # any text
speech = "Testing!"  # any text
now = now.replace(month=5, hour=20)  # May lanterns + night sky

# ---- Draw the card ----
with open(f"assets/pixel-cat-{mood.lower()}{outfit}.gif", "rb") as f:
    gif = base64.b64encode(f.read()).decode("ascii")

is_day = 6 <= now.hour < 18
if is_day:
    bg, border, ink = "#e8f6ff", "#ff9ebb", "#4a3b47"
    sky = '<circle cx="42" cy="42" r="18" fill="#ffd34d"/>'
else:
    bg, border, ink = "#25224a", "#b9a6ff", "#f4f0ff"
    sky = '<path d="M48 24a20 20 0 1 0 14 30a17 17 0 0 1-14-30z" fill="#ffe9a3"/>'
    sky += "".join(
        f'<circle cx="{x}" cy="{y}" r="2" fill="#fff"/>'
        for x, y in [(90, 30), (200, 80), (30, 110), (225, 150), (130, 22)]
    )

# Vesak lanterns in May
lanterns = ""
if now.month == 5:
    for x, color in [(380, "#ffb347"), (420, "#ff6f9c"), (460, "#6fc3ff")]:
        lanterns += (
            f'<line x1="{x}" y1="4" x2="{x}" y2="22" stroke="{ink}"/>'
            f'<path d="M{x} 22l13 13-13 13-13-13z" fill="{color}"/>'
            f'<path d="M{x-6} 45v14M{x} 48v16M{x+6} 45v14" stroke="{color}" stroke-width="2"/>'
        )

progress = xp % 100
card = f"""<svg xmlns="http://www.w3.org/2000/svg" width="520" height="300" viewBox="0 0 520 300">
  <rect x="2" y="2" width="516" height="296" rx="20" fill="{bg}" stroke="{border}" stroke-width="4"/>
  {sky}{lanterns}
  <rect x="20" y="62" width="220" height="32" rx="14" fill="#fff" stroke="{border}" stroke-width="2"/>
  <path d="M118 93l12 12 12-12z" fill="#fff"/>
  <text x="130" y="83" text-anchor="middle" font-family="Verdana, sans-serif" font-size="13" fill="#4a3b47">{escape(speech)}</text>
  <image href="data:image/gif;base64,{gif}" x="20" y="88" width="220" height="200"/>
  <g font-family="Verdana, sans-serif" font-size="14" fill="{ink}">
    <text x="265" y="88" font-size="22" font-weight="bold">🐱 {escape(PET_NAME)}</text>
    <text x="265" y="120">🐾 Level: {level}</text>
    <text x="265" y="143">⭐ XP: {xp}</text>
    <text x="265" y="166">❤️ Mood: {mood}</text>
    <text x="265" y="189">🔥 Streak: {streak} {"day" if streak == 1 else "days"}</text>
    <text x="265" y="212">📅 {now.year} Contributions: {contributions}</text>
    <text x="265" y="235">🐟 Fav food: {escape(food)}</text>
    <rect x="265" y="249" width="220" height="12" rx="6" fill="#ffd6e3"/>
    <rect x="265" y="249" width="{progress * 220 // 100}" height="12" rx="6" fill="#ff6f9c"/>
    <text x="265" y="280" font-size="12">{progress}/100 XP to level {level + 1}</text>
  </g>
</svg>"""

# ---- Upload the card and update the README ----
base_url = f"https://api.github.com/repos/{REPO}/contents/"


def save_file(path, text, old=None):
    body = {
        "message": "Update GitHub Pet 🐱",
        "content": base64.b64encode(text.encode("utf-8")).decode("ascii"),
    }
    if old:
        body["sha"] = old["sha"]
    call(base_url + path, body, "PUT")


def get_file(path):
    try:
        return call(base_url + path)
    except urllib.error.HTTPError as error:
        if error.code == 404:
            return None
        raise


card_path = f"assets/pet-card-{int(now.timestamp())}.svg"
save_file(card_path, card)

readme = get_file("README.md")
content = base64.b64decode(readme["content"]).decode("utf-8")
start, end = "<!-- GITHUB-PET-START -->", "<!-- GITHUB-PET-END -->"
if start not in content or end not in content:
    raise RuntimeError("GitHub Pet markers were not found in README.md.")

before, rest = content.split(start, 1)
_, after = rest.split(end, 1)
updated = f"{before}{start}\n![My GitHub Pet]({card_path})\n{end}{after}"
save_file("README.md", updated, readme)

# Delete old cards
for item in get_file("assets"):
    if item["name"].startswith("pet-card") and item["path"] != card_path:
        call(base_url + item["path"],
             {"message": "Remove old pet card", "sha": item["sha"]}, "DELETE")

print(f"Pet updated! Level {level}, {mood}, streak {streak}")
