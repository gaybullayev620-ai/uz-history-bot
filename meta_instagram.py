"""Official Instagram Graph API helpers for Creator/Business accounts.

Required environment:
  IG_USER_ID
  META_ACCESS_TOKEN   (Page access token with approved Instagram permissions)
  REELS_VIDEO_URL     (public HTTPS MP4 URL; upload to object storage first)

This module never prints access tokens.
"""
import os
import time
import requests

GRAPH_VERSION = os.getenv("META_GRAPH_API_VERSION", "v27.0")
GRAPH_BASE = f"https://graph.facebook.com/{GRAPH_VERSION}"
IG_USER_ID = (os.getenv("IG_USER_ID") or "").strip()
ACCESS_TOKEN = (os.getenv("META_ACCESS_TOKEN") or "").strip()
TIMEOUT = (20, 90)


class MetaInstagramError(RuntimeError):
    pass


def _ready():
    missing = [name for name, value in (
        ("IG_USER_ID", IG_USER_ID),
        ("META_ACCESS_TOKEN", ACCESS_TOKEN),
    ) if not value]
    if missing:
        raise MetaInstagramError(
            "Meta sozlamalari yetishmaydi: " + ", ".join(missing)
        )


def _request(method, path, **kwargs):
    _ready()
    headers = kwargs.pop("headers", {})
    headers["Authorization"] = f"Bearer {ACCESS_TOKEN}"
    response = requests.request(
        method, f"{GRAPH_BASE}/{path.lstrip('/')}",
        headers=headers, timeout=TIMEOUT, **kwargs
    )
    try:
        payload = response.json()
    except ValueError:
        payload = {"error": {"message": response.text[:500]}}
    if not response.ok or "error" in payload:
        error = payload.get("error", {})
        raise MetaInstagramError(
            f"Meta API {response.status_code}: "
            f"{error.get('message', 'Noma’lum xato')}"
        )
    return payload


def publish_reel(video_url, caption="", share_to_feed=True,
                 poll_seconds=10, max_wait_seconds=900):
    """Publish a Reel from a publicly reachable HTTPS MP4 URL."""
    if not video_url or not video_url.startswith("https://"):
        raise MetaInstagramError("Reels video uchun ochiq HTTPS URL kerak.")

    container = _request(
        "POST", f"{IG_USER_ID}/media",
        data={
            "media_type": "REELS",
            "video_url": video_url,
            "caption": (caption or "")[:2200],
            "share_to_feed": str(bool(share_to_feed)).lower(),
        },
    )
    creation_id = container.get("id")
    if not creation_id:
        raise MetaInstagramError("Meta container ID qaytarmadi.")

    deadline = time.time() + max_wait_seconds
    while time.time() < deadline:
        status = _request(
            "GET", creation_id,
            params={"fields": "status_code,status"},
        )
        code = status.get("status_code")
        if code == "FINISHED":
            break
        if code in ("ERROR", "EXPIRED"):
            raise MetaInstagramError(
                f"Reels tayyorlash xatosi: {status.get('status', code)}"
            )
        time.sleep(poll_seconds)
    else:
        raise MetaInstagramError("Reels tayyorlanishini kutish vaqti tugadi.")

    result = _request(
        "POST", f"{IG_USER_ID}/media_publish",
        data={"creation_id": creation_id},
    )
    if not result.get("id"):
        raise MetaInstagramError("Instagram media ID qaytmadi.")
    return result["id"]


def get_recent_reels(limit=20):
    """Return recent Reel media IDs and basic public metadata."""
    data = _request(
        "GET", f"{IG_USER_ID}/media",
        params={
            "fields": "id,caption,media_type,permalink,timestamp",
            "limit": max(1, min(int(limit), 50)),
        },
    )
    return [
        item for item in data.get("data", [])
        if item.get("media_type") == "REEL"
    ]


def get_reel_insights(media_id):
    """Fetch supported insights for one Reel; unavailable metrics are skipped."""
    metrics = os.getenv(
        "IG_REEL_METRICS",
        "views,reach,likes,comments,shares,saved,total_interactions"
    )
    try:
        result = _request(
            "GET", f"{media_id}/insights",
            params={"metric": metrics},
        )
        return {
            item.get("name"): item.get("values", [{}])[0].get("value")
            for item in result.get("data", [])
            if item.get("name")
        }
    except MetaInstagramError as exc:
        # Metric availability varies by API version and media/account state.
        return {"insights_error": str(exc)}


def collect_recent_reel_insights(limit=20):
    rows = []
    for reel in get_recent_reels(limit):
        rows.append({
            "id": reel.get("id"),
            "caption": reel.get("caption", ""),
            "permalink": reel.get("permalink"),
            "timestamp": reel.get("timestamp"),
            "insights": get_reel_insights(reel["id"]),
        })
    return rows
