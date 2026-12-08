import urllib.request, urllib.parse, re, time, json, sys
UA={"User-Agent":"MindTheDarkPipeline/1.0"}
files = sys.argv[1:]
out = {}
for f in files:
    u = "https://commons.wikimedia.org/w/index.php?" + urllib.parse.urlencode({"title": "File:"+f, "action": "raw"})
    try:
        t = urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=30).read().decode()
    except Exception as e:
        print(f, "ERR", e); continue
    m = re.search(r"\|\s*[Aa]uthor\s*=\s*(.+)", t); author = m.group(1).strip()[:120] if m else "?"
    lic = re.findall(r"\{\{\s*((?:PD|Cc-|CC-|cc-|self|GFDL|NASA|Attribution|FAL|Public domain|PD-)[^}\n]{0,80})\}\}", t)
    lic2 = re.findall(r"== \{\{int:license-header\}\} ==\s*(.{0,300})", t, re.S)
    print(f"--- {f}\n author: {author}\n lic: {lic[:4]}\n hdr: {(lic2[0] if lic2 else '').strip()[:250]!r}")
    time.sleep(1)
