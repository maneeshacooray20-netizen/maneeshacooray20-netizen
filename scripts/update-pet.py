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
query {
  viewer {
    contributionsCollection {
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

payload = json.dumps({"query": query}).encode("utf-8")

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
if level >= 500:
  mood = "Excited"
elif level >= 200:
  mood = "Happy"
else:
  mood = "Sleepy"

print("🐱 GitHub Pet")
print("Year:", now.year)
print("Contributions:", contributions)
print("Level:", level)
print("XP:", xp)
print("Mood:", mood)
