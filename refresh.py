#!/usr/bin/env python3
"""Rebuild videos.js from the Katsebi channel's public playlists (no API key)."""
import json, re, sys, urllib.request, pathlib

CHANNEL = "DIFeIrsuYy9ymmYFZy-OVA"  # channel id without the leading "UC"
LISTS = {"video": "UULF" + CHANNEL}  # full-length uploads only; Shorts are left out
UA = {"User-Agent": "Mozilla/5.0", "Accept-Language": "en"}

def get(url, data=None):
    headers = dict(UA)
    if data is not None:
        headers["Content-Type"] = "application/json"
        data = json.dumps(data).encode()
    with urllib.request.urlopen(urllib.request.Request(url, data, headers), timeout=30) as r:
        return r.read().decode("utf-8")

def walk(node, key):
    if isinstance(node, dict):
        if key in node:
            yield node[key]
        for v in node.values():
            yield from walk(v, key)
    elif isinstance(node, list):
        for v in node:
            yield from walk(v, key)

def playlist(list_id):
    html = get("https://www.youtube.com/playlist?list=" + list_id)
    m = re.search(r"var ytInitialData = (\{.*?\});</script>", html, re.S)
    if not m:
        return []
    data = json.loads(m.group(1))
    key = re.search(r'"INNERTUBE_API_KEY":"([^"]+)"', html).group(1)
    ver = re.search(r'"INNERTUBE_CLIENT_VERSION":"([^"]+)"', html).group(1)
    out = []
    while True:
        page = 0
        for v in walk(data, "lockupViewModel"):
            if v.get("contentType", "LOCKUP_CONTENT_TYPE_VIDEO") != "LOCKUP_CONTENT_TYPE_VIDEO" or "contentId" not in v:
                continue
            title = v.get("metadata", {}).get("lockupMetadataViewModel", {}).get("title", {}).get("content", "")
            badges = [b.get("text", "") for b in walk(v.get("contentImage", {}), "thumbnailBadgeViewModel")]
            length = next((b for b in badges if re.fullmatch(r"[\d:]+", b)), "")
            out.append({"id": v["contentId"], "title": title, "len": length})
            page += 1
        tokens = [c["token"] for c in walk(data, "continuationCommand") if "token" in c]
        if not page or not tokens:
            return out
        data = json.loads(get("https://www.youtube.com/youtubei/v1/browse?key=" + key, {
            "context": {"client": {"clientName": "WEB", "clientVersion": ver, "hl": "en"}},
            "continuation": tokens[-1]}))

videos, seen = [], set()
for kind, list_id in LISTS.items():
    items = playlist(list_id)
    print(f"{kind}: {len(items)}", file=sys.stderr)
    for it in items:
        if it["id"] not in seen:
            seen.add(it["id"])
            videos.append({**it, "kind": kind})

if len(videos) < 10:
    sys.exit("Too few videos found - YouTube's page format may have changed. videos.js left untouched.")
path = pathlib.Path(__file__).with_name("videos.js")
# A partial scrape must never shrink the published list: keep the old file if the new one is much shorter.
if path.exists():
    old_count = path.read_text(encoding="utf-8").count('"id":')
    if len(videos) < old_count * 0.9:
        sys.exit(f"Only {len(videos)} videos found, the current list has {old_count}. videos.js left untouched.")
path.write_text("window.KATSEBI_VIDEOS = " + json.dumps(videos, ensure_ascii=False, separators=(",", ":")) + ";\n", encoding="utf-8")
print(f"wrote {len(videos)} videos to {path}", file=sys.stderr)
