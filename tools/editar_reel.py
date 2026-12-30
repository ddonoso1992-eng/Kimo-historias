#!/usr/bin/env python3
"""Arma un reel vertical 1080x1920 con clips reales del celular.

Uso: python3 tools/editar_reel.py plan.json salida.mp4 [voz.mp3]

plan.json: {"carpeta": "...", "frases": [{"dur": 3.0, "subs": ["texto *resaltado*", ...],
  "tomas": [{"clip": "5.mp4", "ini": 0.3, "fin": 1.6, "peso": 1, "zoom": 1.0, "cx": 0.5, "cy": 0.5}],
  "precio": "$20" (opcional), "sello": "texto chico" (opcional), "cierre": {"palabra","whatsapp"} (opcional)}]}
Cada frase dura "dur"; sus tomas se aceleran o frenan para llenar su parte ("peso").
Sin voz, el video sale con pista de audio en silencio.
"""
import json, os, subprocess, sys, tempfile
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W, H, FPS = 1080, 1920, 30
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BOLD = os.path.join(RAIZ, "reels/fonts/Poppins-Bold.ttf")
AMARILLO, BLANCO, OSCURO, VERDE = "#FFE14D", "#FFFFFF", "#1E1E28", "#25D366"

def ff(*a): subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *map(str, a)], check=True)
def f(t): return ImageFont.truetype(BOLD, t)

def renglones(d, texto, fuente, ancho):
    filas, fila = [], []
    marcado = False
    for p in texto.split():
        ini = p.startswith("*"); fin = p.rstrip(".,!?").endswith("*")
        marcado = marcado or ini
        limpio = p.replace("*", "")
        if fila and d.textlength(" ".join(x for x, _ in fila + [(limpio, 0)]), font=fuente) > ancho:
            filas.append(fila); fila = []
        fila.append((limpio, marcado))
        if fin: marcado = False
    return filas + [fila]

def capa(ruta, sub=None, precio=None, sello=None, cierre=None):
    im = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(im)
    if cierre:
        d.rectangle([0, 0, W, H], fill=(20, 20, 30, 150))
        logo = Image.open(os.path.join(RAIZ, "tools/LOGOTIPO.png")).convert("RGBA")
        logo = logo.resize((560, int(560 * logo.height / logo.width)))
        d.rounded_rectangle([240, 330, 840, 330 + logo.height + 20], 50, fill=BLANCO)
        im.alpha_composite(logo, (260, 340))
        d.text((W/2, 740), "Escríbenos la palabra", font=f(62), fill=BLANCO, anchor="mm")
        d.text((W/2, 890), cierre["palabra"], font=f(170), fill=AMARILLO, anchor="mm")
        d.rounded_rectangle([110, 1040, 970, 1190], 75, fill=VERDE)
        d.text((W/2, 1115), "WhatsApp " + cierre["whatsapp"], font=f(56), fill=BLANCO, anchor="mm")
        d.text((W/2, 1270), cierre["pie"], font=f(44), fill=BLANCO, anchor="mm")
    if precio:
        d.rounded_rectangle([300, 330, 780, 570], 60, fill=AMARILLO)
        d.text((W/2, 452), precio, font=f(190), fill=OSCURO, anchor="mm")
    if sello:
        fu = f(44); a = d.textlength(sello, font=fu) + 70
        d.rounded_rectangle([(W-a)/2, 600, (W+a)/2, 680], 40, fill=OSCURO)
        d.text((W/2, 640), sello, font=fu, fill=BLANCO, anchor="mm")
    if sub:
        fu = f(82); filas = renglones(d, sub, fu, 900); y = 1330 - 52 * len(filas)
        for fila in filas:
            x = (W - d.textlength(" ".join(p for p, _ in fila), font=fu)) / 2
            for p, m in fila:
                d.text((x, y), p, font=fu, fill=AMARILLO if m else BLANCO, stroke_width=9, stroke_fill=OSCURO)
                x += d.textlength(p + " ", font=fu)
            y += 104
    im.save(ruta)

def main():
    plan = json.load(open(sys.argv[1], encoding="utf-8")); salida = sys.argv[2]
    voz = sys.argv[3] if len(sys.argv) > 3 else None
    tmp = tempfile.mkdtemp(); partes = []
    for i, fr in enumerate(plan["frases"]):
        total = sum(t.get("peso", 1) for t in fr["tomas"]); trozos = []
        for j, t in enumerate(fr["tomas"]):
            dur = round(fr["dur"] * t.get("peso", 1) / total * FPS) / FPS
            vel = dur / (t["fin"] - t["ini"]); z = t.get("zoom", 1.0)
            out = f"{tmp}/t{i}_{j}.mp4"
            ff("-ss", t["ini"], "-t", t["fin"] - t["ini"], "-i", os.path.join(plan["carpeta"], t["clip"]), "-an", "-vf",
               f"setpts={vel:.5f}*(PTS-STARTPTS),fps={FPS},"
               f"crop=iw/{z}:ih/{z}:(iw-iw/{z})*{t.get('cx', .5)}:(ih-ih/{z})*{t.get('cy', .5)},"
               f"scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H},"
               f"hqdn3d=2:2:3:3,eq=brightness=0.05:contrast=1.08:saturation=1.2:gamma=1.12,unsharp=7:7:0.7,"
               f"tpad=stop_mode=clone:stop_duration=1,format=yuv420p,setsar=1",
               "-t", dur, "-c:v", "libx264", "-preset", "fast", "-crf", "16", out)
            trozos.append(out)
        lista = f"{tmp}/l{i}.txt"; open(lista, "w").write("".join(f"file '{x}'\n" for x in trozos))
        base = f"{tmp}/b{i}.mp4"; ff("-f", "concat", "-safe", 0, "-i", lista, "-c", "copy", base)
        subs = fr.get("subs") or [None]; ent, fil, ant = ["-i", base], [], "0:v"
        for k, s in enumerate(subs):
            png = f"{tmp}/c{i}_{k}.png"
            capa(png, s, fr.get("precio"), fr.get("sello"), fr.get("cierre")); ent += ["-i", png]
            a, b = fr["dur"] * k / len(subs), fr["dur"] * (k + 1) / len(subs)
            fil.append(f"[{ant}][{k+1}:v]overlay=enable='gte(t,{a:.3f})*lt(t,{b + (1 if k == len(subs)-1 else 0):.3f})'[v{k}]"); ant = f"v{k}"
        out = f"{tmp}/p{i}.mp4"
        ff(*ent, "-filter_complex", ";".join(fil), "-map", f"[{ant}]", "-c:v", "libx264", "-preset", "fast",
           "-crf", "18", "-pix_fmt", "yuv420p", out)
        partes.append(out)
    lista = f"{tmp}/final.txt"; open(lista, "w").write("".join(f"file '{x}'\n" for x in partes))
    audio = ["-i", voz] if voz else ["-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo"]
    ff("-f", "concat", "-safe", 0, "-i", lista, *audio, "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "medium",
       "-crf", "22", "-maxrate", "7M", "-bufsize", "14M", "-pix_fmt", "yuv420p",
       "-af", ("loudnorm=I=-15:TP=-1.5," if voz else "") + "aresample=44100,apad", "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", salida)

if __name__ == "__main__":
    main()
