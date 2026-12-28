"""Build feed.xml from queue.json. Playlist order = order in queue.json.
Usage: python3 build.py [FOLDER]   (no folder = the general queue at the top level)"""
import json, pathlib, sys
import xml.etree.ElementTree as E
from datetime import datetime, timedelta, timezone
from email.utils import format_datetime
here = pathlib.Path(__file__).parent / (sys.argv[1] if len(sys.argv) > 1 else "")
q = json.loads((here / "queue.json").read_text())
I = "http://www.itunes.com/dtds/podcast-1.0.dtd"
A = "http://www.w3.org/2005/Atom"
E.register_namespace("itunes", I); E.register_namespace("atom", A)
def add(p, tag, text=None, **attrs):
    e = E.SubElement(p, tag, attrs); e.text = text; return e
rss = E.Element("rss", version="2.0"); c = add(rss, "channel")
base = q["base_url"]
add(c, "title", q["title"]); add(c, "link", base); add(c, "language", "en-us")
add(c, "description", q["description"])
add(c, f"{{{A}}}link", href=base + "feed.xml", rel="self", type="application/rss+xml")
add(c, f"{{{I}}}author", q["title"]); add(c, f"{{{I}}}type", "serial")
add(c, f"{{{I}}}block", "Yes"); add(c, f"{{{I}}}explicit", "false")
add(c, f"{{{I}}}image", href=base + "cover.png"); add(c, f"{{{I}}}category", text="Education")
start = datetime.fromisoformat(q["start"]).replace(tzinfo=timezone.utc)
for n, ep in enumerate(q["episodes"], 1):
    i = add(c, "item")
    add(i, "title", f'{ep["show"]}: {ep["title"]}')
    add(i, "description", f'From {ep["show"]}. Originally published {ep["published"]}.')
    add(i, "guid", ep["guid"], isPermaLink="false")
    # Dates only set playlist order; the original date is in the description.
    add(i, "pubDate", format_datetime(start + timedelta(minutes=n)))
    add(i, "enclosure", url=ep["url"], length=ep["length"], type=ep["type"])
    add(i, f"{{{I}}}episode", str(n)); add(i, f"{{{I}}}episodeType", "full")
    if ep.get("duration"): add(i, f"{{{I}}}duration", ep["duration"])
E.indent(rss)
E.ElementTree(rss).write(here / "feed.xml", encoding="utf-8", xml_declaration=True)
print(len(q["episodes"]), "episodes written")
