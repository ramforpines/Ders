#!/usr/bin/env python3
"""ders.json -> audio/<id>.mp3 + audio/timings.json (Microsoft Edge neural kadin sesi, edge-tts).
Cumle basina mp3 uretir (onbellekli), bolum basina birlestirir, cumle baslangic sureleri kaydeder."""
import asyncio, hashlib, json, os, subprocess, sys
import edge_tts

VOICE = os.environ.get("SES", "tr-TR-EmelNeural")
RATE = os.environ.get("HIZ", "-3%")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CACHE = os.path.join(ROOT, ".ses-cache")  # cumle onbellegi (ses+hiz+metin ozetiyle adlanir)
KEY = os.environ.get("ANAHTAR", "emel")
OUT = os.path.join(ROOT, "audio", KEY)
os.makedirs(CACHE, exist_ok=True); os.makedirs(OUT, exist_ok=True)
SEM = asyncio.Semaphore(4)

def dur(p):
    r = subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",p],capture_output=True,text=True)
    return float(r.stdout.strip())

async def sentence(text):
    h = hashlib.sha1((VOICE+RATE+text).encode()).hexdigest()[:16]
    p = os.path.join(CACHE, h+".mp3")
    if os.path.exists(p) and os.path.getsize(p) > 500:
        return p
    async with SEM:
        for k in range(4):
            try:
                await edge_tts.Communicate(text, VOICE, rate=RATE).save(p+".tmp")
                if os.path.getsize(p+".tmp") > 500:
                    os.replace(p+".tmp", p); return p
            except Exception as e:
                print("  deneme", k+1, "hata:", repr(e)[:120], flush=True)
                await asyncio.sleep(2+3*k)
    return None

async def main():
    data = json.load(open(os.path.join(ROOT, "ders.json"), encoding="utf-8"))
    timings = {}; bad = []
    for sec in data:
        files = await asyncio.gather(*[sentence(s) for s in sec["konusma"]])
        if any(f is None for f in files):
            bad.append(sec["id"]); print("ATLANDI:", sec["id"], flush=True); continue
        starts, t = [], 0.0
        for f in files:
            starts.append(round(t, 2)); t += dur(f)
        lst = os.path.join(CACHE, KEY+"_"+sec["id"]+".txt")
        open(lst, "w").write("".join("file '%s'\n" % f for f in files))
        out = os.path.join(OUT, sec["id"]+".mp3")
        subprocess.run(["ffmpeg","-y","-loglevel","error","-f","concat","-safe","0","-i",lst,"-c","copy",out+".tmp.mp3"],check=True)
        os.replace(out+".tmp.mp3", out)
        timings[sec["id"]] = {"t": starts, "d": round(dur(out), 2)}
        print("tamam:", sec["id"], len(files), "cumle", round(timings[sec["id"]]["d"]), "sn", flush=True)
    json.dump(timings, open(os.path.join(OUT, "timings.json"), "w"))
    print("Basarili bolum:", len(timings), "/", len(data), "| atlanan:", bad)

asyncio.run(main())
