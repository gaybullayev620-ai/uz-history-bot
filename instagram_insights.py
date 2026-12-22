"""Fetch first-party Instagram account/media insights for the bot's learning loop.

Required GitHub Actions secrets:
  INSTAGRAM_USER_ID
  INSTAGRAM_ACCESS_TOKEN

Optional variable:
  META_GRAPH_API_VERSION (defaults to v26.0; set to the version enabled in your Meta app)

Uses only the account connected to the user's Meta app. It does not scrape other accounts.
"""
from __future__ import annotations

import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import requests

BASE_DIR = Path(__file__).resolve().parent
OUT_DIR = BASE_DIR / "output"
REPORT_PATH = OUT_DIR / "instagram_insights.json"
USER_ID = (os.getenv("INSTAGRAM_USER_ID") or "").strip()
ACCESS_TOKEN = (os.getenv("INSTAGRAM_ACCESS_TOKEN") or "").strip()
API_VERSION = (os.getenv("META_GRAPH_API_VERSION") or "v26.0").strip()
API_ROOT = f"https://graph.facebook.com/{API_VERSION}"
TIMEOUT = (15, 45)


class InstagramAPIError(RuntimeError):
    pass


def api_get(path: str, params: dict[str, Any] | None = None) -> dict[str, Any]:
    headers = {"Authorization": f"Bearer {ACCESS_TOKEN}"}
    response = requests.get(
        f"{API_ROOT}/{path.lstrip('/')}",
        params=params or {},
        headers=headers,
        timeout=TIMEOUT,
    )
    try:
        body = response.json()
    except ValueError:
        body = {"error": {"message": response.text[:300]}}
    if not response.ok or "error" in body:
        error = body.get("error") or {}
        message = error.get("message") or f"HTTP {response.status_code}"
        raise InstagramAPIError(f"Instagram API: {message}")
    return body


def metric_value(body: dict[str, Any]) -> Any:
    rows = body.get("data") or []
    if not rows:
        return None
    row = rows[0]
    if "total_value" in row:
        value = row["total_value"]
        return value.get("value") if isinstance(value, dict) else value
    values = row.get("values") or []
    if values:
        value = values[-1].get("value")
        return value
    return row.get("value")


def fetch_media_insights(media_id: str) -> dict[str, Any]:
    # Request supported metrics together first. If Meta rejects one metric,
    # retry individually so the remaining metrics are still collected.
    metrics = [
        "views", "reach", "saved", "shares", "total_interactions",
        "ig_reels_avg_watch_time", "reels_skip_rate",
    ]
    result: dict[str, Any] = {}
    try:
        body = api_get(f"{media_id}/insights", {"metric": ",".join(metrics)})
        for row in body.get("data", []):
            result[row.get("name", "unknown")] = metric_value({"data": [row]})
        return result
    except InstagramAPIError:
        pass

    for metric in metrics:
        try:
            body = api_get(f"{media_id}/insights", {"metric": metric})
            result[metric] = metric_value(body)
        except InstagramAPIError:
            # A metric may not be available for every media type/account/version.
            continue
    return result


def fetch_recent_media(limit: int = 15) -> list[dict[str, Any]]:
    fields = "id,caption,media_type,media_product_type,timestamp,permalink,like_count,comments_count"
    body = api_get(f"{USER_ID}/media", {"fields": fields, "limit": min(limit, 25)})
    items = body.get("data") or []
    output: list[dict[str, Any]] = []
    for item in items[:limit]:
        row = {
            "id": item.get("id"),
            "caption": item.get("caption", ""),
            "media_type": item.get("media_type"),
            "media_product_type": item.get("media_product_type"),
            "timestamp": item.get("timestamp"),
            "permalink": item.get("permalink"),
            "likes": item.get("like_count"),
            "comments": item.get("comments_count"),
        }
        media_id = row.get("id")
        if media_id:
            row.update(fetch_media_insights(str(media_id)))
        output.append(row)
    return output


def main() -> int:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    if not USER_ID or not ACCESS_TOKEN:
        print("Instagram insights o'tkazib yuborildi: INSTAGRAM_USER_ID yoki INSTAGRAM_ACCESS_TOKEN sozlanmagan.")
        return 0

    try:
        profile = api_get(
            USER_ID,
            {"fields": "id,username,account_type,media_count,followers_count"},
        )
        media = fetch_recent_media()
        report = {
            "generated_at": datetime.now(timezone.utc).isoformat(),
            "account": profile,
            "media": media,
            "note": "Only metrics returned by Meta for this connected professional account are included.",
        }
        REPORT_PATH.write_text(
            json.dumps(report, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
        print(f"Instagram statistikasi saqlandi: {len(media)} ta post/Reels.")
        print(f"Hisobot: {REPORT_PATH}")
        return 0
    except (requests.RequestException, InstagramAPIError, OSError, ValueError) as exc:
        print(f"Instagram statistikasi olinmadi: {exc}", file=sys.stderr)
        # Analytics must not stop video creation or publishing.
        return 0


if __name__ == "__main__":
    raise SystemExit(main())
