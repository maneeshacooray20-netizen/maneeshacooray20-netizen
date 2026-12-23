# GitHub Pet 🐱

xp = 0

#Calculate the pet's level
level = (xp // 100) + 1

#Give the pet a mood
if xp >= 500:
  mood = "Excited"
elif xp >= 200:
  mood = "Happy"
else:
  mood = "Sleepy"

print("🐱 My GitHub Pet")
print("Level:", level)
print("XP", xp)
print("Mood:", mood)
