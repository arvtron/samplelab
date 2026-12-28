# fake students for testing. each class year gets a different average
import csv, random

rng = random.Random(7)
with open("students.csv", "w", newline="") as f:
    out = csv.writer(f)
    out.writerow(["id", "year", "study_hours"])
    groups = [("freshman", 1600, 11), ("sophomore", 1300, 14),
              ("junior", 1100, 17), ("senior", 1000, 21)]
    i = 0
    for year, size, mean in groups:
        for _ in range(size):
            i += 1
            out.writerow([i, year, round(max(0, rng.gauss(mean, 4)), 1)])
