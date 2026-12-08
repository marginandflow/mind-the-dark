"""Search Wikimedia Commons; print title, license, author, size, url."""
import sys, json, re, urllib.request, urllib.parse
UA = {"User-Agent": "ShortsResearchBot/0.1 (educational video pipeline)"}
def api(params):
    q = urllib.parse.urlencode({**params, "format": "json"})
    req = urllib.request.Request("https://commons.wikimedia.org/w/api.php?" + q, headers=UA)
    return json.load(urllib.request.urlopen(req, timeout=30))
def search(term, n=12):
    r = api({"action": "query", "generator": "search", "gsrsearch": f"filetype:bitmap {term}",
             "gsrnamespace": 6, "gsrlimit": n, "prop": "imageinfo",
             "iiprop": "url|size|extmetadata", "iiurlwidth": 1080})
    out = []
    for p in (r.get("query", {}).get("pages", {}) or {}).values():
        ii = p["imageinfo"][0]; m = ii.get("extmetadata", {})
        g = lambda k: re.sub("<[^>]+>", "", m.get(k, {}).get("value", ""))[:60]
        out.append(dict(title=p["title"], lic=g("LicenseShortName"), author=g("Artist"),
                        w=ii["width"], h=ii["height"], thumb=ii.get("thumburl"), url=ii["url"]))
    return out
if __name__ == "__main__":
    for r in search(" ".join(sys.argv[1:])):
        print(f'{r["lic"]:<18} {r["w"]}x{r["h"]:<6} {r["title"][:70]} | {r["author"][:30]}')
