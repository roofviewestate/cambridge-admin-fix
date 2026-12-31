#!/usr/bin/env python3
"""Build videos/feed.xml from videos/videos.json, listing only videos whose release date has arrived.

Runs inside the site's daily GitHub Actions deploy, so one new video appears in the feed each morning.
An automation service watches the feed and posts each new item to YouTube.
"""
import datetime, json, os
from email.utils import format_datetime
from xml.sax.saxutils import escape

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = "https://cambridgeadminfix.co.uk/videos/"
now = datetime.datetime.now(datetime.timezone.utc)
SLOT_HOURS = {1: 7, 2: 12, 3: 17}   # UTC release time for each of the day's three videos


def release(v):
    return datetime.datetime.combine(datetime.date.fromisoformat(v["date"]), datetime.time(SLOT_HOURS.get(v.get("slot", 1), 7)), datetime.timezone.utc)

videos = json.load(open(os.path.join(HERE, "videos.json")))
live = [v for v in videos if release(v) <= now and os.path.exists(os.path.join(HERE, v["file"]))]
live.sort(key=release, reverse=True)

items = []
for v in live[:20]:
    when = release(v)
    url = BASE + v["file"]
    size = os.path.getsize(os.path.join(HERE, v["file"]))
    items.append(f"""  <item>
    <title>{escape(v['title'])}</title>
    <description>{escape(v['description'])}</description>
    <link>{url}</link>
    <guid isPermaLink="false">{escape(v['file'])}</guid>
    <pubDate>{format_datetime(when)}</pubDate>
    <enclosure url="{url}" length="{size}" type="video/mp4"/>
  </item>""")

feed = f"""<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0">
<channel>
  <title>Cambridge Admin Fix videos</title>
  <link>https://cambridgeadminfix.co.uk/</link>
  <description>One short video a day from Cambridge Admin Fix.</description>
  <lastBuildDate>{format_datetime(datetime.datetime.now(datetime.timezone.utc))}</lastBuildDate>
{chr(10).join(items)}
</channel>
</rss>
"""
open(os.path.join(HERE, "feed.xml"), "w").write(feed)
print(f"feed.xml: {len(items)} items live as of {now:%Y-%m-%d %H:%M} UTC ({len(videos)} known)")
