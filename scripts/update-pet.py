# GitHub Pet 🐱

import os
import json
import urllib.request
import urllib.error

#Get the token securely from GitHub actions
token = os.environ.get("GH_PAT")

if not token:
  raise RuntimeError("GH_PAT secret was not found")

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
payload = json.dumps({"query": query}).encode("utf-8")

request = urllib.request.Request (
  "https://api.github.com/graphql" ,
  data = payload,
  headers = {
    "Authorization": f"Bearer {token}",
    "Content-Type": "application/json",
    "User-Agent": "github-pet"
  },

  methods = "POST"

)

with urllib.request.urlopen(request) as response:
  result = json.loads(response.read().decode("utf-8"))

if "errors" in result:
  raise RuntimeError("GitHub returned a GraphQL error. Check the token permissions.")

total = result["data"]["vieweer"]["contributionsCollection"]["contributionCalendar"]["totalContributions"]

print("🐱 GitHub Pet contribution check")
print("Total Contributions:", total)
