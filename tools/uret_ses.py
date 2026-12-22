#!/usr/bin/env python3
"""ders.json -> audio/<id>.mp3 + audio/timings.json (Microsoft Edge neural kadin sesi, edge-tts).
Cumle basina mp3 uretir (onbellekli), bolum basina birlestirir, cumle baslangic sureleri kaydeder."""
import asyncio, hashlib, json, os, subprocess, sys
import edge_tts
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from orj_harita import cevir
ORJ = os.environ.get("ORJ") == "1"

VOICE = os.environ.get("SES", "tr-TR-EmelNeural")
RATE = os.environ.get("HIZ", "+4%")
BOSLUK = float(os.environ.get("BOSLUK", "0.12"))  # cumleler arasi sabit bosluk (sn)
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
    if ORJ: text = cevir(text)
    h = hashlib.sha1(("v2"+VOICE+RATE+str(BOSLUK)+text).encode()).hexdigest()[:16]
    p = os.path.join(CACHE, h+".mp3")
    if os.path.exists(p) and os.path.getsize(p) > 500:
        return p
    async with SEM:
        for k in range(4):
            try:
                await edge_tts.Communicate(text, VOICE, rate=RATE).save(p+".tmp")
                if os.path.getsize(p+".tmp") > 500:
                    # bastaki/sondaki sessizligi kirp, sabit kisa bosluk ekle, tek bicime getir
                    sil = "silenceremove=start_periods=1:start_threshold=-48dB:start_silence=0.03"
                    af = sil+",areverse,"+sil+",areverse,apad=pad_dur=%s" % BOSLUK
                    subprocess.run(["ffmpeg","-y","-loglevel","error","-i",p+".tmp","-af",af,"-ar","24000","-ac","1","-b:a","48k","-f","mp3",p+".trim"],check=True)
                    os.replace(p+".trim", p); os.remove(p+".tmp"); return p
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
