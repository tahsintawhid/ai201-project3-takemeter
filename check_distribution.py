import csv
from collections import Counter

rows = []
with open('data/soccer_posts.csv', newline='', encoding='utf-8') as f:
    reader = csv.DictReader(f)
    for row in reader:
        rows.append(row)

total = len(rows)
counts = Counter(row['label'] for row in rows)

print(f"Total examples: {total}")
print("\nLabel distribution:")
for label, count in counts.items():
    pct = count / total * 100
    print(f"  {label}: {count} ({pct:.1f}%)")

if counts.most_common(1)[0][1] / total > 0.70:
    print("\n⚠️  WARNING: One label exceeds 70% — collect more examples from underrepresented labels.")
else:
    print("\n✅ Distribution looks good.")

borderline = [row for row in rows if row['notes'].strip()]
print(f"\nBorderline cases flagged: {len(borderline)}")
for row in borderline:
    print(f"  [{row['label']}] {row['notes']} — \"{row['text'][:60]}\"")
