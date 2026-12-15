#!/usr/bin/env python3
"""Paso 4 del pipeline de video del Destape: montaje de marca con ffmpeg.

Toma el mp4 crudo de HeyGen Avatar 4 (que llega letterboxed: banda 16:9 con
barras blancas dentro de un lienzo 9:16) y produce el video final 1080x1920:

  intro (3s: escudo + título) → cuerpo (banda recortada y reescalada sobre
  lienzo de marca, escudo arriba, barra roja, pie) → outro ("Los observo.")

Sin drawtext (el ffmpeg de brew no trae libfreetype): los textos se generan
como SVG y se rasterizan con `sips`, que sí usa las fuentes del sistema.
La banda de contenido se detecta con negate+cropdetect (las barras son
blancas; cropdetect pelón solo ve bordes negros).

Uso: python3 scripts/destape_montaje.py <heygen.mp4> <salida.mp4>
         [--subtitulo "Edición post-draft · La Gallamijos"]
         [--escaleta cues.json] [--vertical] [--ticker "texto de la cinta"]
         [--outro-puente A-B]  (outro = himno[A:B] encadenado al final del track)
         [--pie "LA DINASTÍA"]

--vertical (2026-10-13, video de Seedance/Higgsfield ya en 9:16): Miroslava a
pantalla completa con gráficos de noticiero encima — cabezal con escudo y
"EN VIVO", cintillo rojo de sección y barra de datos en el tercio inferior,
y una CINTA de marcadores corriendo abajo (--ticker, o "ticker" en la
escaleta como objeto {"tipo": "ticker", "grande": "…"}).

La ESCALETA hace el video "de noticiero": un cintillo rojo que nombra la
sección en curso y una zona de datos bajo el video (estadística + emoji de
lo que Miroslava está diciendo). Formato del JSON: lista de
  {"t0": seg, "t1": seg, "tipo": "seccion"|"dato",
   "grande": "…", "chico": "…"}   (tiempos relativos al CUERPO del video)
Los tiempos los estima el pase editorial semanal por proporción de palabras
del guion — ver la escaleta del piloto como ejemplo.
"""
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ESCUDO_SVG = ROOT / "data" / "intel" / "brand" / "gallamijos-escudo.svg"
HIMNO = ROOT / "data" / "intel" / "brand" / "himno-gallamijos.mp3"
# El himno entra en LAS DOS cartas, con fragmentos DISTINTOS (repetir el
# mismo pedazo dos veces en un video de un minuto se siente pobre):
#   intro 3s  → la apertura: drumline + porra "¡GA! ¡LA! ¡MI! ¡JOS!"
#   outro 10s → el FINAL del track: clímax + "¡GA-LA-MI-JOS!", de modo que
#               el video termina exactamente cuando termina la canción.
# Sin el archivo, cartas mudas (intro 3s / outro 3.5s) como antes.
# OJO: el mp3 trae carátula embebida (stream mjpeg) — todo filtro de audio
# sobre él necesita selector explícito `[N:a]`, o la cadena falla en
# silencio (así se perdió media hora midiendo niveles).
NAVY, ROJO, GRIS, GRISOSC = "#0A1428", "#D50A0A", "#AFBBD0", "#5B6B85"
FF = 'font-family="Arial Black, Arial" font-weight="900"'
FR = 'font-family="Arial" font-weight="bold"'
ENC = ("-c:v libx264 -crf 20 -preset medium -pix_fmt yuv420p -r 25 "
       "-c:a aac -b:a 128k -ar 48000 -ac 2").split()


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        sys.exit(f"FALLÓ: {' '.join(map(str, cmd))}\n{r.stderr[-2000:]}")
    return r


def rasterizar(svg, png, alto=None):
    cmd = ["sips", "-s", "format", "png"]
    if alto:
        cmd += ["-Z", str(alto)]
    run(cmd + [str(svg), "--out", str(png)])


def texto_png(tmp, nombre, cuerpo):
    svg = tmp / f"{nombre}.svg"
    svg.write_text('<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="1920">'
                   + cuerpo + "</svg>")
    png = tmp / f"{nombre}.png"
    rasterizar(svg, png)
    return png


def detectar_banda(video):
    r = subprocess.run(["ffmpeg", "-ss", "30", "-t", "4", "-i", str(video), "-vf",
                        "negate,cropdetect=limit=24:round=2", "-f", "null", "-"],
                       capture_output=True, text=True)
    votos = {}
    for m in re.finditer(r"crop=(\d+):(\d+):(\d+):(\d+)", r.stderr):
        votos[m.group(0)] = votos.get(m.group(0), 0) + 1
    if not votos:
        sys.exit("No pude detectar la banda de contenido (¿video sin barras?)")
    return max(votos, key=votos.get).split("=")[1]


def _esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def _ancho(base, texto, tope):
    """Tamaño de fuente que cabe en ~980px (Arial Black ≈ 0.75em/char)."""
    return min(tope, max(34, int(1306 / max(1, len(texto)))))


def cue_pngs(tmp, cues):
    """Un PNG 1080x1920 transparente por cue, para overlay con enable."""
    out = []
    for i, c in enumerate(cues):
        g, ch = _esc(c.get("grande", "")), _esc(c.get("chico", ""))
        if c["tipo"] == "seccion":
            fs = _ancho(46, c.get("grande", ""), 46)
            cuerpo = (f'<rect x="0" y="575" width="1080" height="76" fill="{ROJO}"/>'
                      f'<text x="540" y="628" text-anchor="middle" {FF} '
                      f'font-size="{fs}" fill="#FFF">{g}</text>')
        else:
            fs = _ancho(68, c.get("grande", ""), 68)
            cuerpo = (f'<text x="540" y="1500" text-anchor="middle" {FF} '
                      f'font-size="{fs}" fill="#FFF">{g}</text>')
            if ch:
                cuerpo += (f'<text x="540" y="1600" text-anchor="middle" {FR} '
                           f'font-size="42" fill="{GRIS}">{ch}</text>')
        out.append(texto_png(tmp, f"cue{i}", cuerpo))
    return out


def cue_pngs_vertical(tmp, cues):
    """Gráficos de noticiero sobre video a pantalla completa (1080x1920)."""
    out = []
    for i, c in enumerate(cues):
        g, ch = _esc(c.get("grande", "")), _esc(c.get("chico", ""))
        if c["tipo"] == "seccion":
            fs = min(50, max(30, int(1150 / max(1, len(c.get("grande", ""))))))
            cuerpo = (f'<rect x="0" y="1360" width="1080" height="84" fill="{ROJO}"/>'
                      f'<rect x="0" y="1360" width="14" height="84" fill="#FFF"/>'
                      f'<text x="44" y="1418" {FF} font-size="{fs}" fill="#FFF">{g}</text>')
        else:
            fs = min(56, max(32, int(1250 / max(1, len(c.get("grande", ""))))))
            alto = 150 if ch else 104
            cuerpo = (f'<rect x="0" y="1444" width="1080" height="{alto}" fill="{NAVY}" fill-opacity="0.92"/>'
                      f'<text x="44" y="1514" {FF} font-size="{fs}" fill="#FFF">{g}</text>')
            if ch:
                cuerpo += (f'<text x="44" y="1570" {FR} font-size="36" '
                           f'fill="{GRIS}">{ch}</text>')
        out.append(texto_png(tmp, f"cue{i}", cuerpo))
    return out


def cabezal_vertical(tmp, sub, pie):
    """Cabezal (gradiente + título + EN VIVO) y base de la cinta."""
    return texto_png(tmp, "cabezal", f'''
<defs><linearGradient id="g" x1="0" y1="0" x2="0" y2="1">
<stop offset="0" stop-color="{NAVY}" stop-opacity="0.95"/>
<stop offset="1" stop-color="{NAVY}" stop-opacity="0"/></linearGradient>
<linearGradient id="b" x1="0" y1="0" x2="0" y2="1">
<stop offset="0" stop-color="{NAVY}" stop-opacity="0"/>
<stop offset="1" stop-color="{NAVY}" stop-opacity="0.9"/></linearGradient></defs>
<rect x="0" y="0" width="1080" height="330" fill="url(#g)"/>
<rect x="0" y="1300" width="1080" height="620" fill="url(#b)"/>
<text x="222" y="118" {FF} font-size="54" fill="#FFF">EL DESTAPE</text>
<text x="222" y="178" {FF} font-size="54" fill="{ROJO}">DE MIROSLAVA</text>
<text x="224" y="226" {FR} font-size="30" fill="{GRIS}">{_esc(sub)}</text>
<rect x="812" y="70" width="228" height="62" rx="8" fill="{ROJO}"/>
<circle cx="848" cy="101" r="11" fill="#FFF"/>
<text x="872" y="115" {FF} font-size="38" fill="#FFF">EN VIVO</text>
<rect x="0" y="1760" width="1080" height="92" fill="{NAVY}"/>
<rect x="0" y="1752" width="1080" height="8" fill="{ROJO}"/>
<text x="540" y="1900" text-anchor="middle" {FR} font-size="28" fill="{GRISOSC}">{_esc(pie)}</text>''')


def cinta_png(tmp, texto):
    """Texto largo de la cinta (alto 92) + la etiqueta fija de la izquierda."""
    largo = int(len(texto) * 22) + 200
    svg = tmp / "cinta.svg"
    svg.write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="{largo}" height="92">'
                   f'<rect width="{largo}" height="92" fill="{NAVY}"/>'
                   f'<text x="20" y="60" {FR} font-size="40" fill="#FFF">{_esc(texto)}</text></svg>')
    cinta = tmp / "cinta.png"
    rasterizar(svg, cinta)
    etiqueta = tmp / "etiqueta.svg"
    etiqueta.write_text('<svg xmlns="http://www.w3.org/2000/svg" width="250" height="92">'
                        f'<rect width="250" height="92" fill="{ROJO}"/>'
                        f'<text x="125" y="60" text-anchor="middle" {FF} font-size="34" '
                        f'fill="#FFF">MARCADOR</text></svg>')
    et = tmp / "etiqueta.png"
    rasterizar(etiqueta, et)
    return cinta, et, largo


def main():
    argv = sys.argv[1:]
    sub = "El Destape · La Gallamijos"
    escaleta = None
    if "--escaleta" in argv:
        i = argv.index("--escaleta")
        escaleta = json.load(open(argv[i + 1]))
        del argv[i:i + 2]
    vertical = "--vertical" in argv
    if vertical:
        argv.remove("--vertical")
    pie = "GALLAMIJOS · EST. 2015"
    if "--pie" in argv:
        i = argv.index("--pie")
        pie = argv[i + 1]
        del argv[i:i + 2]
    ticker = None
    if "--ticker" in argv:
        i = argv.index("--ticker")
        ticker = argv[i + 1]
        del argv[i:i + 2]
    puente = None  # --outro-puente A-B: el outro toca himno[A:B] y luego el final del track
    if "--outro-puente" in argv:
        i = argv.index("--outro-puente")
        puente = tuple(float(x) for x in argv[i + 1].split("-"))
        del argv[i:i + 2]
    if "--subtitulo" in argv:
        i = argv.index("--subtitulo")
        sub = argv[i + 1]
        del argv[i:i + 2]
    if len(argv) != 2:
        sys.exit(__doc__)
    video, salida = Path(argv[0]), Path(argv[1])
    dur = float(run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                     "-of", "csv=p=0", str(video)]).stdout.strip())
    if escaleta:
        for c in [c for c in escaleta if c.get("tipo") == "ticker"]:
            ticker = ticker or c.get("grande")
        escaleta = [c for c in escaleta if c.get("tipo") != "ticker"]
    crop = None if vertical else detectar_banda(video)
    print(f"[montaje] {'vertical' if vertical else f'banda {crop}'}, duración {dur:.1f}s")

    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        escudo = tmp / "escudo.png"
        rasterizar(ESCUDO_SVG, escudo, 1440)

        t_intro = texto_png(tmp, "intro", f'''
<text x="540" y="1330" text-anchor="middle" {FF} font-size="104" fill="#FFF">EL DESTAPE</text>
<text x="540" y="1460" text-anchor="middle" {FF} font-size="104" fill="{ROJO}">DE MIROSLAVA</text>
<text x="540" y="1590" text-anchor="middle" {FR} font-size="42" fill="{GRIS}">{sub}</text>''')
        sub_estatico = "" if escaleta else (f'<text x="540" y="640" text-anchor="middle" '
                                            f'{FR} font-size="38" fill="{GRIS}">{_esc(sub)}</text>')
        t_body = texto_png(tmp, "body", f'''
<text x="540" y="545" text-anchor="middle" {FF} font-size="58" fill="#FFF">EL DESTAPE DE MIROSLAVA</text>
{sub_estatico}
<rect x="0" y="1290" width="1080" height="8" fill="{ROJO}"/>
<text x="540" y="1790" text-anchor="middle" {FR} font-size="34" fill="{GRISOSC}">GALLAMIJOS · EST. 2015</text>''')
        con_himno = HIMNO.exists()
        d_in, d_out = 3, (10 if con_himno else 3.5)
        if con_himno:
            h_dur = float(run(["ffprobe", "-v", "error", "-show_entries",
                               "format=duration", "-of", "csv=p=0",
                               str(HIMNO)]).stdout.strip())
            audio_intro = ["-i", str(HIMNO)]
            fa_intro = (f";[1:a]atrim=0:{d_in},asetpts=PTS-STARTPTS,volume=0.85,"
                        f"afade=t=out:st={d_in - 0.6}:d=0.6[a]")
            audio_outro = ["-ss", f"{max(0, h_dur - d_out):.2f}", "-i", str(HIMNO)]
            fa_outro = (f";[1:a]atrim=0:{d_out},asetpts=PTS-STARTPTS,volume=0.9,"
                        f"afade=t=out:st={d_out - 0.6}:d=0.6[a]")
            if puente:  # puente del himno ("¿Quiénes somos?… ¡Trust!") + el final, encadenados
                a, b_ = puente
                xf = 0.8
                d_out = round((b_ - a) + 10 - xf, 2)
                audio_outro = ["-i", str(HIMNO)]
                fa_outro = (f";[1:a]atrim={a}:{b_},asetpts=PTS-STARTPTS,afade=t=in:d=0.3[p1];"
                            f"[1:a]atrim={h_dur - 10:.2f}:{h_dur:.2f},asetpts=PTS-STARTPTS[p2];"
                            f"[p1][p2]acrossfade=d={xf},volume=0.65,"
                            f"afade=t=out:st={d_out - 0.6}:d=0.6[a]")
        else:
            mudo = ["-f", "lavfi", "-t", str(d_in), "-i", "anullsrc=r=48000:cl=stereo"]
            audio_intro, fa_intro = mudo, ""
            audio_outro = ["-f", "lavfi", "-t", str(d_out), "-i", "anullsrc=r=48000:cl=stereo"]
            fa_outro = ""
        if vertical:
            cues_png = cue_pngs_vertical(tmp, escaleta) if escaleta else []
            cabezal = cabezal_vertical(tmp, sub, pie)
            cinta = cinta_png(tmp, ticker) if ticker else None
        else:
            cues_png = cue_pngs(tmp, escaleta) if escaleta else []
        t_outro = texto_png(tmp, "outro", f'''
<text x="540" y="1200" text-anchor="middle" {FF} font-size="96" fill="#FFF">Los observo.</text>
<text x="540" y="1350" text-anchor="middle" {FR} font-size="48" fill="{ROJO}">— Miroslava</text>''')

        base = f"color=c=0x{NAVY[1:]}:s=1080x1920:r=25"
        if vertical:
            n_c = len(escaleta or [])
            ins_v = ["-i", str(video), "-i", str(escudo), "-i", str(cabezal),
                     *sum([["-i", str(p)] for p in cues_png], [])]
            fc_v = ("[0:v]scale=1080:1920:force_original_aspect_ratio=increase,"
                    "crop=1080:1920,setsar=1[bg];[1:v]scale=-1:190[e];"
                    "[bg][2:v]overlay[h0];[h0][e]overlay=30:40[c0];" + "".join(
                        f"[c{j}][{3 + j}:v]overlay=0:0:enable='between(t,{c['t0']},{c['t1']})'[c{j + 1}];"
                        for j, c in enumerate(escaleta or [])))
            ultimo = f"c{n_c}"
            if cinta:
                ci, et, largo = cinta
                k = 3 + n_c
                ins_v += ["-loop", "1", "-i", str(ci), "-loop", "1", "-i", str(et)]
                fc_v += (f"[{ultimo}][{k}:v]overlay=x='1080-mod(t*150\\,{largo}+830)':y=1760:shortest=1[t1];"
                         f"[t1][{k + 1}:v]overlay=0:1760:shortest=1[t2];")
                ultimo = "t2"
            fc_v += f"[{ultimo}]fade=t=in:st=0:d=0.3[v]"
            cuerpo_seg = (dur, ins_v, fc_v)
        else:
            cuerpo_seg = None
        segs = []
        for n, (d, ins, fc) in enumerate([
            (d_in, ["-f", "lavfi", "-i", f"{base}:d={d_in}", *audio_intro,
                    "-i", str(escudo), "-i", str(t_intro)],
             "[2:v]scale=-1:760[e];[0:v][e]overlay=(W-w)/2:330[v1];[v1][3:v]overlay,"
             f"fade=t=in:st=0:d=0.5,fade=t=out:st={d_in - 0.5}:d=0.5[v]" + fa_intro),
            cuerpo_seg or (dur, ["-i", str(video), "-i", str(escudo), "-i", str(t_body),
                   *sum([["-i", str(p)] for p in cues_png], [])],
             f"{base}:d={dur}[bg];[1:v]scale=-1:300[e];"
             f"[0:v]crop={crop},scale=1080:600:flags=lanczos[band];"
             "[bg][e]overlay=(W-w)/2:130[b1];[b1][band]overlay=0:690[b2];"
             "[b2][2:v]overlay[c0];" + "".join(
                 f"[c{j}][{3 + j}:v]overlay=0:0:enable='between(t,{c['t0']},{c['t1']})'[c{j + 1}];"
                 for j, c in enumerate(escaleta or [])) +
             f"[c{len(escaleta or [])}]fade=t=in:st=0:d=0.3[v]"),
            (d_out, ["-f", "lavfi", "-i", f"{base}:d={d_out}", *audio_outro,
                     "-i", str(escudo), "-i", str(t_outro)],
             "[2:v]scale=-1:520[e];[0:v][e]overlay=(W-w)/2:400[v1];[v1][3:v]overlay,"
             f"fade=t=in:st=0:d=0.4,fade=t=out:st={d_out - 1}:d=1[v]" + fa_outro),
        ]):
            seg = tmp / f"seg{n}.mp4"
            amap = "0:a" if n == 1 else ("[a]" if con_himno else "1:a")
            run(["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", fc,
                 "-map", "[v]", "-map", amap, *ENC, str(seg)])
            segs.append(seg)

        lista = tmp / "lista.txt"
        lista.write_text("".join(f"file '{s}'\n" for s in segs))
        salida.parent.mkdir(parents=True, exist_ok=True)
        run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0",
             "-i", str(lista), "-c", "copy", str(salida)])
    mb = salida.stat().st_size / 1e6
    print(f"[montaje] {salida} listo ({mb:.1f} MB, {dur + d_in + d_out:.0f}s"
          f"{', himno en intro y outro' if con_himno else ''})")


if __name__ == "__main__":
    main()
