# GitHub Pet 🐱

import os
import json
import urllib.request
from datetime import datetime, timezone

#Get the token securely from GitHub actions
token = os.environ.get("GH_PAT")

if not token:
  raise RuntimeError("GH_PAT secret was not found")

now = datetime.now(timezone.utc)
year_start = datetime(now.year, 1, 1, tzinfo=timezone.utc)

#Ask GitHub for your contribution calendar
query = """
query($from: DateTime!, $to: DateTime!) {
  viewer {
    contributionsCollection(from: $from, to: $to) {
      contributionCalendar {
        totalContributions
      }
    }
  }
}
"""

variables = {
  "from": year_start.isoformat(),
  "to": now.isoformat()
}

payload = json.dumps({
    "query": query,
    "variables": variables
}).encode("utf-8")

request = urllib.request.Request (
  "https://api.github.com/graphql" ,
  data = payload,
  headers = {
    "Authorization": f"Bearer {token}",
    "Content-Type": "application/json",
    "User-Agent": "github-pet"
  },

  method = "POST"

)

with urllib.request.urlopen(request) as response:
  result = json.loads(response.read().decode("utf-8"))

if "errors" in result:
  raise RuntimeError("GitHub returned a GraphQL error. Check the token permissions.")

contributions = result["data"]["viewer"]["contributionsCollection"]["contributionCalendar"]["totalContributions"]

#Calculate the pet's XP and level
xp = contributions * 10
level = (xp // 100) + 1

#calculate the pet's mood
if xp >= 500:
  mood = "Excited"
elif xp >= 200:
  mood = "Happy"
else:
  mood = "Sleepy"

print("🐱 GitHub Pet")
print("Year:", now.year)
print("Contributions:", contributions)
print("Level:", level)
print("XP:", xp)
print("Mood:", mood)

# Update the GitHub profile readme
readme_url = "https://api.github.com/repos/maneeshacooray20-netizen/maneeshacooray20-netizen/contents/README.md"

readme_request = urllib.request.Request(
    readme_url,
    headers={
        "Authorization": f"Bearer {token}",
        "Accept": "application/vnd.github+json",
        "User-Agent": "github-pet"
    }
)

with urllib.request.urlopen(readme_request) as response:
    readme_data = json.loads(response.read().decode("utf-8"))

import base64

readme_content = base64.b64decode(readme_data["content"]).decode("utf-8")

start_marker = "<!-- GITHUB-PET-START -->"
end_marker = "<!-- GITHUB-PET-END -->"

if mood == "Sleepy":
    cat_image = "assets/pixel-cat-sleepy.gif"
elif mood == "Happy":
    cat_image = "assets/pixel-cat-happy.gif"
else:
    cat_image = "assets/pixel-cat-excited.gif"

# Build the pet card (the GIF is embedded inside the SVG)
with open(cat_image, "rb") as f:
    gif = base64.b64encode(f.read()).decode("ascii")

progress = xp % 100  # XP towards the next level

card = f"""<svg xmlns="http://www.w3.org/2000/svg" width="500" height="240" viewBox="0 0 500 240">
  <rect x="2" y="2" width="496" height="236" rx="20" fill="#fff0f5" stroke="#ff9ebb" stroke-width="4"/>
  <image href="data:image/gif;base64,{gif}" x="15" y="10" width="220" height="220"/>
  <g font-family="Verdana, sans-serif" font-size="15" fill="#4a3b47">
    <text x="255" y="48" font-size="20" font-weight="bold">🐱 My GitHub Pet</text>
    <text x="255" y="85">🐾 Level: {level}</text>
    <text x="255" y="112">⭐ XP: {xp}</text>
    <text x="255" y="139">❤️ Mood: {mood}</text>
    <text x="255" y="166">📅 {now.year} Contributions: {contributions}</text>
    <rect x="255" y="182" width="210" height="12" rx="6" fill="#ffd6e3"/>
    <rect x="255" y="182" width="{progress * 210 // 100}" height="12" rx="6" fill="#ff6f9c"/>
    <text x="255" y="214" font-size="12">{progress}/100 XP to level {level + 1}</text>
  </g>
</svg>"""

card_path = "assets/pet-card.svg"
card_url = readme_url.replace("README.md", card_path)
headers = {
    "Authorization": f"Bearer {token}",
    "Accept": "application/vnd.github+json",
    "Content-Type": "application/json",
    "User-Agent": "github-pet"
}

body = {
    "message": "Update GitHub Pet card 🐱",
    "content": base64.b64encode(card.encode("utf-8")).decode("ascii")
}

# GitHub needs the old file's sha to overwrite it
try:
    with urllib.request.urlopen(urllib.request.Request(card_url, headers=headers)) as response:
        body["sha"] = json.loads(response.read())["sha"]
except urllib.error.HTTPError as error:
    if error.code != 404:
        raise

urllib.request.urlopen(urllib.request.Request(
    card_url, data=json.dumps(body).encode("utf-8"), headers=headers, method="PUT"
)).close()

pet_card = f"![My GitHub Pet]({card_path})"

if start_marker not in readme_content or end_marker not in readme_content:
    raise RuntimeError("GitHub Pet markers were not found in README.md.")

before, remaining = readme_content.split(start_marker, 1)
_, after = remaining.split(end_marker, 1)

updated_readme = (
    before
    + start_marker
    + "\n"
    + pet_card
    + "\n"
    + end_marker
    + after
)

update_payload = json.dumps({
    "message": "Update GitHub Pet stats 🐱",
    "content": base64.b64encode(updated_readme.encode("utf-8")).decode("utf-8"),
    "sha": readme_data["sha"]
}).encode("utf-8")

update_request = urllib.request.Request(
    readme_url,
    data=update_payload,
    headers={
        "Authorization": f"Bearer {token}",
        "Accept": "application/vnd.github+json",
        "Content-Type": "application/json",
        "User-Agent": "github-pet"
    },
    method="PUT"
)

with urllib.request.urlopen(update_request) as response:
    print("README updated successfully! 🐱")





