"""Download Commons files by name straight from upload.wikimedia.org (md5 path)."""
import sys, hashlib, urllib.request, urllib.parse, os, time
UA = {"User-Agent": "ShortsResearchBot/0.1 (educational video pipeline; low volume)"}
def url_for(name, width=None):
    n = name.replace(" ", "_"); h = hashlib.md5(n.encode()).hexdigest()
    q = urllib.parse.quote(n)
    if width:
        return f"https://upload.wikimedia.org/wikipedia/commons/thumb/{h[0]}/{h[:2]}/{q}/{width}px-{q}"
    return f"https://upload.wikimedia.org/wikipedia/commons/{h[0]}/{h[:2]}/{q}"
def get(name, dest):
    for w in (1920, 1280, 960, None):
        try:
            u = url_for(name, w)
            if w and name.lower().endswith((".png",)): pass
            data = urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=60).read()
            open(dest, "wb").write(data); return f"ok {len(data)//1024}KB {'thumb' if w else 'orig'}"
        except Exception as e:
            err = str(e)
    return "FAIL " + err
if __name__ == "__main__":
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    for i, name in enumerate(sys.argv[2:]):
        ext = os.path.splitext(name)[1].lower()
        dest = f"{out}/{i:02d}{ext}"
        print(dest, name, get(name, dest)); time.sleep(1)
