"""Raw 4096 px AIA frames of the 31 Aug 2012 filament eruption from Helioviewer (NASA SDO, public domain). sun_get.py source out from to step_s"""
import sys, os, urllib.request, datetime as d, concurrent.futures as c, time
S, O, a, b, st = int(sys.argv[1]), sys.argv[2], sys.argv[3], sys.argv[4], int(sys.argv[5]); os.makedirs(O, exist_ok=True)
t0 = d.datetime.fromisoformat(a); n = int((d.datetime.fromisoformat(b) - t0).total_seconds() // st)
def get(i):
    p = f"{O}/{i:04d}.jp2"; t = (t0 + d.timedelta(seconds=i * st)).strftime("%Y-%m-%dT%H:%M:%SZ")
    if os.path.exists(p) and os.path.getsize(p) > 1e5: return 0
    for k in range(4):
        try:
            r = urllib.request.urlopen(urllib.request.Request(f"https://api.helioviewer.org/v2/getJP2Image/?date={t}&sourceId={S}", headers={"User-Agent": "Mozilla/5.0"}), timeout=60).read()
            if len(r) > 1e5: open(p, "wb").write(r); return len(r)
        except Exception as e: err = e; time.sleep(2 + 3 * k)
    print("miss", i, t); return 0
with c.ThreadPoolExecutor(4) as ex: r = list(ex.map(get, range(n)))
print(S, n, "asked", len(os.listdir(O)), "held", round(sum(r) / 1e6), "MB")
