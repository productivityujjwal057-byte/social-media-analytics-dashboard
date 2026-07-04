"""Convert reviewed Xquik or TweetClaw exports into the raw analytics CSV."""

from __future__ import annotations

import argparse
import csv
import json
from collections.abc import Iterable
from datetime import datetime
from pathlib import Path
from typing import Any


OUTPUT_COLUMNS = [
    "post_id",
    "platform",
    "content_type",
    "post_date",
    "hashtag",
    "location",
    "age_group",
    "gender",
    "interest_category",
    "campaign",
    "influencer",
    "post_status",
    "followers",
    "reach",
    "impressions",
    "likes",
    "comments",
    "shares",
    "saves",
    "video_views",
    "engagement_rate",
    "click_through_rate",
    "conversion_rate",
    "follower_growth_pct",
    "reach_growth_pct",
    "sentiment",
    "sentiment_score",
    "comment_text",
    "influencer_score",
    "roi_percent",
]


def first_value(row: dict[str, Any], names: Iterable[str], default: Any = "") -> Any:
    for name in names:
        value = row.get(name)
        if value not in (None, ""):
            return value
    return default


def number(value: Any) -> float:
    if value in (None, ""):
        return 0.0
    try:
        return float(str(value).replace(",", ""))
    except ValueError:
        return 0.0


def date_value(value: Any) -> str:
    if value in (None, ""):
        return datetime.now().date().isoformat()
    text = str(value).replace("Z", "+00:00")
    try:
        return datetime.fromisoformat(text).date().isoformat()
    except ValueError:
        return str(value).split("T", maxsplit=1)[0].split(" ", maxsplit=1)[0]


def hashtag_value(value: Any) -> str:
    if isinstance(value, list):
        return " ".join(f"#{str(item).lstrip('#')}" for item in value if str(item).strip())
    if value in (None, ""):
        return "#xquik"
    text = str(value).strip()
    return text if text.startswith("#") else f"#{text}"


def sentiment_label(value: Any) -> str:
    text = str(value or "Neutral").strip().title()
    if text in {"Positive", "Negative", "Neutral"}:
        return text
    return "Neutral"


def sentiment_score(value: Any, label: str) -> float:
    score = number(value)
    if score != 0:
        return round(max(min(score, 1.0), -1.0), 3)
    return {"Positive": 0.6, "Negative": -0.6}.get(label, 0.0)


def read_rows(path: Path) -> list[dict[str, Any]]:
    if path.suffix.lower() == ".csv":
        with path.open(newline="", encoding="utf-8") as file:
            return list(csv.DictReader(file))

    text = path.read_text(encoding="utf-8").strip()
    if not text:
        return []
    if path.suffix.lower() == ".json":
        payload = json.loads(text)
        if isinstance(payload, list):
            return [row for row in payload if isinstance(row, dict)]
        if isinstance(payload, dict):
            data = payload.get("data", payload.get("results", []))
            if isinstance(data, list):
                return [row for row in data if isinstance(row, dict)]
            return [payload]
    return [json.loads(line) for line in text.splitlines() if line.strip()]


def normalize(row: dict[str, Any], index: int) -> dict[str, Any]:
    likes = number(first_value(row, ["likes", "like_count", "favorite_count"]))
    comments = number(first_value(row, ["comments", "comment_count", "reply_count", "replies"]))
    shares = number(first_value(row, ["shares", "retweet_count", "repost_count", "quote_count"]))
    saves = number(first_value(row, ["saves", "bookmark_count", "bookmarks"]))
    impressions = number(first_value(row, ["impressions", "impression_count", "views"]))
    reach = number(first_value(row, ["reach"]))
    if impressions == 0:
        impressions = max((likes + comments + shares + saves) * 6, 1)
    if reach == 0:
        reach = max(impressions * 0.7, 1)
    engagement_rate = round((likes + comments + shares + saves) / reach * 100, 2)
    label = sentiment_label(first_value(row, ["sentiment", "sentiment_label"], "Neutral"))
    post_id = first_value(row, ["post_id", "id", "id_str", "tweet_id"], f"xquik-{index:05d}")

    return {
        "post_id": post_id,
        "platform": first_value(row, ["platform", "source"], "Twitter"),
        "content_type": first_value(row, ["content_type", "type"], "Post"),
        "post_date": date_value(first_value(row, ["post_date", "date", "created_at", "timestamp"])),
        "hashtag": hashtag_value(first_value(row, ["hashtag", "hashtags", "tags"])),
        "location": first_value(row, ["location", "place"], "Unknown"),
        "age_group": first_value(row, ["age_group"], "Unknown"),
        "gender": first_value(row, ["gender"], "Unknown"),
        "interest_category": first_value(row, ["interest_category", "topic_category", "topic"], "Social Media"),
        "campaign": first_value(row, ["campaign", "campaign_name"], "Xquik Import"),
        "influencer": first_value(row, ["influencer", "author_username", "username", "handle"], "Unknown"),
        "post_status": first_value(row, ["post_status", "status"], "Published"),
        "followers": int(number(first_value(row, ["followers", "followers_count"]))),
        "reach": round(reach, 2),
        "impressions": round(impressions, 2),
        "likes": int(likes),
        "comments": int(comments),
        "shares": int(shares),
        "saves": int(saves),
        "video_views": int(number(first_value(row, ["video_views", "view_count"]))),
        "engagement_rate": engagement_rate,
        "click_through_rate": number(first_value(row, ["click_through_rate", "ctr"])),
        "conversion_rate": number(first_value(row, ["conversion_rate"])),
        "follower_growth_pct": number(first_value(row, ["follower_growth_pct"])),
        "reach_growth_pct": number(first_value(row, ["reach_growth_pct"])),
        "sentiment": label,
        "sentiment_score": sentiment_score(first_value(row, ["sentiment_score", "score"]), label),
        "comment_text": first_value(row, ["comment_text", "post_text", "text", "full_text", "tweet_text", "content"]),
        "influencer_score": number(first_value(row, ["influencer_score"])),
        "roi_percent": number(first_value(row, ["roi_percent"])),
    }


def convert(input_path: Path, output_path: Path) -> int:
    rows = [normalize(row, index) for index, row in enumerate(read_rows(input_path), start=1)]
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=OUTPUT_COLUMNS)
        writer.writeheader()
        writer.writerows(rows)
    return len(rows)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path, help="Xquik or TweetClaw CSV, JSON, JSONL, or NDJSON export")
    parser.add_argument(
        "-o",
        "--output",
        type=Path,
        default=Path("data/social_media_data.csv"),
        help="Raw CSV to write before running the analytics pipeline",
    )
    args = parser.parse_args()
    count = convert(args.input, args.output)
    print(f"Wrote {count} posts to {args.output}")


if __name__ == "__main__":
    main()
