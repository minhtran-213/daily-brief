#!/usr/bin/env python3
import email.utils
import html
import json
import re
import sys
import urllib.request
import xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CONFIG_PATH = ROOT / "config" / "sources.json"
RAW_DIR = ROOT / "raw"
ICT = timezone(timedelta(hours=7))


def strip_html(text: str) -> str:
    if not text:
        return ""
    text = html.unescape(text)
    text = re.sub(r"<[^>]+>", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text[:400]


def parse_date(raw: str):
    if not raw:
        return None
    raw = raw.strip()
    try:
        dt = email.utils.parsedate_to_datetime(raw)
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        return dt.astimezone(ICT)
    except Exception:
        pass
    try:
        iso = raw.replace("Z", "+00:00")
        dt = datetime.fromisoformat(iso)
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        return dt.astimezone(ICT)
    except Exception:
        return None


def fetch_source(topic_id: str, source: dict, cutoff: datetime):
    name = source["name"]
    url = source["url"]
    items = []
    try:
        req = urllib.request.Request(
            url,
            headers={"User-Agent": "Mozilla/5.0 (compatible; AtomDailyBrief/1.0)"},
        )
        with urllib.request.urlopen(req, timeout=12) as resp:
            data = resp.read()
        root = ET.fromstring(data)
        atom_ns = "{http://www.w3.org/2005/Atom}"

        entries = root.findall(".//item")
        is_atom = False
        if not entries:
            entries = root.findall(f".//{atom_ns}entry")
            is_atom = True

        for el in entries[:25]:
            if is_atom:
                title = (el.findtext(f"{atom_ns}title") or "").strip()
                link_el = el.find(f"{atom_ns}link[@rel='alternate']") or el.find(f"{atom_ns}link")
                link = link_el.attrib.get("href", "").strip() if link_el is not None else ""
                pub = el.findtext(f"{atom_ns}published") or el.findtext(f"{atom_ns}updated") or ""
                summary = el.findtext(f"{atom_ns}summary") or el.findtext(f"{atom_ns}content") or ""
            else:
                title = (el.findtext("title") or "").strip()
                link = (el.findtext("link") or "").strip()
                pub = el.findtext("pubDate") or el.findtext("{http://purl.org/dc/elements/1.1/}date") or ""
                summary = el.findtext("description") or ""

            if not title or not link:
                continue

            dt = parse_date(pub)
            if dt and dt < cutoff:
                continue

            items.append({
                "topic": topic_id,
                "source": name,
                "title": strip_html(title),
                "url": link,
                "published": dt.isoformat() if dt else "",
                "snippet": strip_html(summary),
            })
        return {"topic": topic_id, "source": name, "ok": True, "count": len(items), "items": items}
    except Exception as e:
        return {"topic": topic_id, "source": name, "ok": False, "error": str(e), "count": 0, "items": []}


def main():
    hours = int(sys.argv[1]) if len(sys.argv) > 1 else 48
    config = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
    now = datetime.now(ICT)
    cutoff = now - timedelta(hours=hours)

    tasks = []
    for topic in config["topics"]:
        for src in topic["sources"]:
            tasks.append((topic["id"], src))

    with ThreadPoolExecutor(max_workers=12) as ex:
        results = list(ex.map(lambda t: fetch_source(t[0], t[1], cutoff), tasks))

    seen_urls = set()
    seen_titles = set()
    by_topic = {t["id"]: [] for t in config["topics"]}
    errors = []

    for res in results:
        if not res["ok"]:
            errors.append({"topic": res["topic"], "source": res["source"], "error": res["error"]})
            continue
        for item in res["items"]:
            norm_url = item["url"].split("?")[0].rstrip("/").lower()
            norm_title = re.sub(r"\W+", "", item["title"].lower())[:60]
            if norm_url in seen_urls or norm_title in seen_titles:
                continue
            seen_urls.add(norm_url)
            seen_titles.add(norm_title)
            by_topic[res["topic"]].append(item)

    for tid in by_topic:
        by_topic[tid].sort(key=lambda x: x["published"], reverse=True)
        by_topic[tid] = by_topic[tid][:30]

    RAW_DIR.mkdir(parents=True, exist_ok=True)
    date_str = now.strftime("%Y-%m-%d")
    out_path = RAW_DIR / f"{date_str}.json"
    payload = {
        "date": date_str,
        "generated_at": now.isoformat(),
        "window_hours": hours,
        "errors": errors,
        "counts": {k: len(v) for k, v in by_topic.items()},
        "topics": by_topic,
    }
    out_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({"out": str(out_path), "counts": payload["counts"], "errors": errors}, ensure_ascii=False))


if __name__ == "__main__":
    main()
