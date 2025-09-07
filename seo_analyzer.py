import argparse, json, time, re, sys
from urllib.parse import urlparse, urljoin
import requests
from bs4 import BeautifulSoup

def is_absolute(url):
    return bool(urlparse(url).netloc)

def main():
    p = argparse.ArgumentParser(description="Basit SEO Analyzer")
    p.add_argument("url", help="İncelenecek URL")
    p.add_argument("--timeout", type=int, default=10)
    p.add_argument("--json", dest="json_out", help="JSON çıktı dosyası")
    p.add_argument("--headers", action="append", default=[], help='Özel header (key=value)')
    args = p.parse_args()

    headers = {}
    for h in args.headers:
        if "=" in h:
            k,v = h.split("=",1)
            headers[k.strip()] = v.strip()

    session = requests.Session()
    try:
        start = time.time()
        r = session.get(args.url, timeout=args.timeout, headers=headers)
        elapsed_ms = int((time.time() - start) * 1000)
    except Exception as e:
        print(json.dumps({"error": str(e)}, ensure_ascii=False, indent=2))
        sys.exit(1)

    result = {
        "url": args.url,
        "status_code": r.status_code,
        "elapsed_ms": elapsed_ms,
        "final_url": r.url,
        "content_length": len(r.text) if r.text else 0
    }

    soup = BeautifulSoup(r.text, "lxml")

    title_tag = soup.find("title")
    title = title_tag.get_text(strip=True) if title_tag else ""
    result["title"] = title
    result["title_len"] = len(title)

    meta_desc = ""
    md = soup.find("meta", attrs={"name":"description"})
    if md and md.get("content"):
        meta_desc = md["content"].strip()
    result["meta_description"] = meta_desc
    result["meta_description_len"] = len(meta_desc)

    result["h1_count"] = len(soup.find_all("h1"))

    canonical = ""
    link_canon = soup.find("link", rel=lambda x: x and "canonical" in x.lower())
    if link_canon and link_canon.get("href"):
        canonical = link_canon["href"].strip()
        if not is_absolute(canonical):
            canonical = urljoin(r.url, canonical)
    result["canonical"] = canonical

    robots_meta = ""
    rm = soup.find("meta", attrs={"name":"robots"})
    if rm and rm.get("content"):
        robots_meta = rm["content"].strip().lower()
    result["robots_meta"] = robots_meta

    og_tags = [m.get("property") for m in soup.find_all("meta") if m.get("property","").startswith("og:")]
    result["og_tags"] = sorted(set([t for t in og_tags if t]))

    for s in soup(["script","style","noscript"]):
        s.extract()
    text = re.sub(r"\s+", " ", soup.get_text(separator=" ").strip())
    words = [w for w in text.split(" ") if w]
    result["word_count"] = len(words)

    internal = 0
    external = 0
    base_host = urlparse(r.url).netloc
    for a in soup.find_all("a", href=True):
        href = a["href"].strip()
        abs_url = href if is_absolute(href) else urljoin(r.url, href)
        if urlparse(abs_url).netloc == base_host:
            internal += 1
        else:
            external += 1
    result["internal_links"] = internal
    result["external_links"] = external

    hints = []
    if not title:
        hints.append("Title etiketi eksik.")
    elif not (10 <= len(title) <= 60):
        hints.append("Title uzunluğunu 10-60 karakter aralığında tutun.")
    if not meta_desc:
        hints.append("Meta description eksik.")
    elif not (50 <= len(meta_desc) <= 160):
        hints.append("Meta description uzunluğunu ~50-160 aralığında tutun.")
    if result["h1_count"] == 0:
        hints.append("En az bir H1 başlık kullanın.")
    if not result["og_tags"]:
        hints.append("Open Graph etiketleri eklemeyi düşünün.")
    if result["elapsed_ms"] > 2000:
        hints.append("Sayfa yanıt süresi yüksek görünüyor (>2s).")
    result["hints"] = hints

    if args.json_out:
        with open(args.json_out, "w", encoding="utf-8") as f:
            json.dump(result, f, ensure_ascii=False, indent=2)
    print(json.dumps(result, ensure_ascii=False, indent=2))

if __name__ == "__main__":
    main()
