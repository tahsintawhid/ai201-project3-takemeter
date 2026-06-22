import pandas as pd
from sklearn.metrics import cohen_kappa_score

your_labels = [
    "reaction",
    "reaction",
    "reaction",
    "reaction",
    "reaction",
    "reaction",
    "reaction",
    "reaction",
    "reaction",
    "reaction",
    "analysis",
    "analysis",
    "analysis",
    "analysis",
    "analysis",
    "analysis",
    "analysis",
    "analysis",
    "analysis",
    "analysis",
    "hot_take",
    "hot_take",
    "hot_take",
    "hot_take",
    "hot_take",
    "hot_take",
    "hot_take",
    "hot_take",
    "hot_take",
    "hot_take",
]

friend_labels = [
    "reaction",
    "reaction",
    "reaction",
    "reaction",
    "reaction",
    "reaction",
    "reaction",
    "reaction",
    "reaction",
    "reaction",
    "analysis",
    "analysis",
    "analysis",
    "analysis",
    "analysis",
    "analysis",
    "analysis",
    "analysis",
    "analysis",
    "analysis",
    "hot_take",
    "hot_take",
    "hot_take",
    "hot_take",
    "hot_take",
    "hot_take",
    "hot_take",
    "hot_take",
    "hot_take",
    "hot_take",
]

kappa = cohen_kappa_score(your_labels, friend_labels)
agreement = sum(y == f for y, f in zip(your_labels, friend_labels)) / len(your_labels)

print(f"Total examples compared: {len(your_labels)}")
print(f"Simple agreement: {agreement:.1%}")
print(f"Cohen's kappa: {kappa:.3f}")

print("\nDisagreements:")
posts = [
    "What a finish. That was unreal.",
    "That keeper just saved them the entire match.",
    "No way that was not a penalty.",
    "Absolutely embarrassing defending there.",
    "What a goal from outside the box.",
    "I cannot believe they bottled that lead.",
    "That red card changed everything.",
    "Pure chaos in stoppage time.",
    "That was one of the worst misses I have seen all season.",
    "He had to score from there.",
    "The midfield struggled because they kept leaving too much space between the lines.",
    "The winger was isolated all match because the fullback received almost no defensive support.",
    "They lost control after switching to a back five because they stopped pressing the ball.",
    "The goal came from the same pattern they had been exploiting all match.",
    "The striker did not score, but his movement dragged the center backs out of position.",
    "The red card mattered, but they were already losing the midfield battle before that.",
    "The high line worked early, but once the press slowed down, there was too much space in behind.",
    "They looked better after the substitution because the extra midfielder helped them.",
    "The problem was not just the defense. The midfield gave the ball away too cheaply.",
    "The fullbacks pushed too high at the same time, which left the center backs exposed.",
    "This manager is completely clueless.",
    "That club is finished for the next decade.",
    "He is the most overrated player in Europe.",
    "They are never winning a major trophy with this squad.",
    "This league is washed compared to the Premier League.",
    "That player should never start another important match.",
    "He is already better than every striker in the world.",
    "The whole team has no mentality.",
    "This was the worst performance by a top club all season.",
    "They should sack the manager tonight.",
]

for post, mine, theirs in zip(posts, your_labels, friend_labels):
    if mine != theirs:
        print(f"  Post: \"{post}\"")
        print(f"  You: {mine} | Friend: {theirs}")
        print()
