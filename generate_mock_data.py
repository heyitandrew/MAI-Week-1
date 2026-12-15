"""Generate daily ad performance for a fictional online running store."""
import csv
import random
from datetime import date, timedelta
from pathlib import Path

# Platform, daily budget in dollars, cost per click, purchase probability, click rate
PLATFORMS = [
    ("Google Ads", 260, 2.20, .041, .048),
    ("Facebook", 190, 1.32, .019, .014),
    ("Instagram", 165, 1.06, .016, .012),
    ("TikTok", 140, .74, .008, .009),
]
# Campaign theme, budget multiplier, purchase multiplier
THEMES = [("New Arrivals", 1.2, .7), ("Trail Running", 1, 1), ("Cart Recovery", .55, 1.65)]


def generate():
    rng = random.Random(42)
    for day in range(181):
        current = date(2026, 1, 1) + timedelta(days=day)
        sale = date(2026, 5, 22) <= current <= date(2026, 5, 25)
        for platform, budget, cpc, rate, ctr in PLATFORMS:
            for theme, scale, intent in THEMES:
                weekend = current.weekday() >= 5
                traffic = (1.15 if weekend else 1) * (1.6 if sale else 1)
                spend = round(budget * scale * traffic * rng.uniform(.8, 1.2), 2)
                clicks = round(spend / (cpc * rng.uniform(.85, 1.15)))
                impressions = round(clicks / (ctr * rng.uniform(.75, 1.25)))
                chance = rate * intent * (1.55 if sale else 1)
                if theme == "Trail Running":
                    chance *= .75 + day / 300
                purchases = sum(rng.random() < chance for _ in range(clicks))
                revenue = sum(rng.randint(4500, 15900) for _ in range(purchases)) / 100
                yield [current, platform, f"{platform} - {theme}", impressions,
                       clicks, purchases, f"{spend:.2f}", f"{revenue:.2f}",
                       f"{100 * (revenue - spend) / spend:.2f}"]


if __name__ == "__main__":
    path = Path(__file__).parent / "data" / "mock_campaigns.csv"
    path.parent.mkdir(exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(["date", "platform", "campaign", "impressions", "clicks",
                         "conversions", "spend", "revenue", "roi_pct"])
        writer.writerows(generate())
