import concurrent.futures, urllib.request, re, sys, html, os

FEEDS = {
 "local": [
   ("El Progreso", "https://www.elprogreso.es/rss"),
   ("El Correo Gallego", "https://www.elcorreogallego.es/rss"),
 ],
 "national": [
   ("El Pais", "https://elpais.com/rss/elpais/portada.xml"),
   ("El Mundo", "https://e00-elmundo.uecdn.es/elmundo/rss/portada.xml"),
   ("RTVE", "https://www.rtve.es/rss/temas_noticias.xml"),
   ("20minutos", "https://www.20minutos.es/rss/"),
   ("Europa Press", "https://www.europapress.es/rss/rss.aspx"),
 ],
 "northernIreland": [
   ("BBC NI", "http://feeds.bbci.co.uk/news/northern_ireland/rss.xml"),
   ("Belfast Telegraph", "https://www.belfasttelegraph.co.uk/news/northern-ireland/rss"),
   ("News Letter", "https://www.newsletter.co.uk/rss"),
   ("Derry Journal", "https://www.derryjournal.com/rss"),
 ],
 "global": [
   ("BBC World", "http://feeds.bbci.co.uk/news/world/rss.xml"),
   ("Guardian World", "https://www.theguardian.com/world/rss"),
 ],
 "tech": [
   ("Hacker News", "https://news.ycombinator.com/rss"),
   ("TechCrunch", "https://techcrunch.com/feed/"),
   ("Wired", "https://www.wired.com/feed/rss"),
   ("The Verge", "https://www.theverge.com/rss/index.xml"),
   ("VentureBeat", "https://venturebeat.com/feed/"),
   ("OpenSourceForU", "https://www.opensourceforu.com/feed/"),
 ],
 "ai": [
   ("Simon Willison", "https://simonwillison.net/atom/everything/"),
   ("HumanityRedefined", "https://www.humanityredefined.com/feed"),
   ("AlexMercer dev.to", "https://dev.to/feed/alexmercedcoder"),
   ("arXiv cs.AI", "http://export.arxiv.org/rss/cs.AI"),
 ],
}

UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36"

def fetch(item):
    sec, name, url = item
    try:
        req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/rss+xml,application/xml,text/xml,*/*"})
        raw = urllib.request.urlopen(req, timeout=18).read().decode("utf-8", "replace")
    except Exception as e:
        return sec, name, url, None, f"ERR {type(e).__name__}: {e}"
    items = []
    blocks = [m.group(0) for m in re.finditer(r"<(item|entry)\b.*?</\1>", raw, re.S)]
    for b in blocks[:30]:
        t = re.search(r"<title[^>]*>(.*?)</title>", b, re.S)
        l = re.search(r"<link[^>]*href=\"([^\"]+)\"", b)
        if not l:
            l = re.search(r"<link[^>]*>(.*?)</link>", b, re.S)
        d = re.search(r"<(pubDate|updated|published)[^>]*>(.*?)</\1>", b, re.S)
        title = re.sub(r"<[^>]+>", "", html.unescape(t.group(1))).strip() if t else ""
        title = title.replace("<![CDATA[", "").replace("]]>", "").strip()
        link = html.unescape(l.group(1)).strip() if l else ""
        link = link.replace("<![CDATA[", "").replace("]]>", "").strip()
        items.append((title, link, d.group(2).strip() if d else ""))
    return sec, name, url, items, None

tasks = [(s, n, u) for s, lst in FEEDS.items() for (n, u) in lst]
out = {}
with concurrent.futures.ThreadPoolExecutor(max_workers=20) as ex:
    for sec, name, url, items, err in ex.map(fetch, tasks):
        out.setdefault(sec, []).append((name, url, items, err))

os.makedirs("scratch", exist_ok=True)
buf = []
for sec in ["local","national","northernIreland","global","tech","ai"]:
    buf.append(f"\n########## {sec.upper()} ##########")
    for name, url, items, err in out.get(sec, []):
        if err:
            buf.append(f"\n== {name} [{err}]")
            continue
        buf.append(f"\n== {name} ({len(items)} items)")
        for t, l, d in items[:18]:
            buf.append(f"- {d[:22]} | {t[:130]} | {l[:150]}")
txt = "\n".join(buf)
open("scratch/feeds.txt","w").write(txt)
print(txt)
