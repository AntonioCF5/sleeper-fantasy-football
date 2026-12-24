#!/usr/bin/env python3
"""Motion graphics del VIDEO RECAP de la temporada regular (Gallamijos 2026).

Dibuja cuadro por cuadro con PIL (sin dependencias nuevas) y los manda a
ffmpeg por stdin. Una toma de voz por escena (voz2/n/<toma>.wav, ya con las
pausas apretadas); los textos entran en los arranques de frase que midió
silencedetect sobre cada toma, así que el dato sale cuando ella lo dice.

Escenas: los caídos (homenaje de cañonazos, sin voz) → recap (rey, MVP,
sorpresa, Zenitsu, Alacrán, Cano, la guerra) → cuartos de final con la
alineación perfecta de cada equipo y el veredicto.

Diseño pensado para pasar después por `destape_montaje.py --vertical`: deja
libre el cabezal (0-330 px) y la cinta de abajo (1752+ px).

Uso: python3 scripts/recap_temporada_mg.py <dir_del_video> [segundos,...]
     (lee <dir>/voz2/n/*.wav y <dir>/assets/, escribe <dir>/mg2.mp4;
      con segundos separados por coma solo guarda cuadros de prueba)
"""
import math
import random
import subprocess
import sys
import tempfile
from functools import lru_cache
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parent.parent
BRAND = ROOT / "data" / "intel" / "brand"
W, H, FPS = 1080, 1920, 30
NAVY, NAVY2, ROJO, BLANCO = (10, 20, 40), (19, 36, 72), (222, 62, 72), (255, 255, 255)
# ROJO suavizado (user 2026-12-15: el rojo puro sobre navy se veía chillón). Barras y
# veredictos ya no van en bloque rojo: degradado azul cielo y tarjeta con filo dorado.
CIELO1, CIELO2 = (64, 112, 196), (126, 182, 246)
GRIS, VERDE, ORO, NOCHE = (175, 187, 208), (34, 170, 90), (240, 190, 50), (6, 9, 20)
FB = "/System/Library/Fonts/Supplemental/Arial Black.ttf"
FR = "/System/Library/Fonts/Supplemental/Arial Bold.ttf"
GAP = 0.35          # silencio entre tomas (la escena visual lo absorbe)
XF = 0.4            # disolvencia entre escenas (antes: barrido rojo)
CAIDOS_DUR = 18.1   # bloque de cañonazos, sin voz (CAIDO_FIN + sello final)
ASSETS = None


@lru_cache(maxsize=None)
def fuente(ruta, tam):
    return ImageFont.truetype(ruta, tam)


def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def ease(t):
    t = clamp(t)
    return 1 - (1 - t) ** 3


def back(t):
    """Ease-out con rebote (pop)."""
    t = clamp(t)
    c1, c3 = 1.70158, 2.70158
    return 1 + c3 * (t - 1) ** 3 + c1 * (t - 1) ** 2


@lru_cache(maxsize=None)
def sprite_texto(txt, ruta, tam, color, stroke=0, stroke_color=(0, 0, 0), maxw=None):
    f = fuente(ruta, tam)
    if maxw:
        while f.getlength(txt) > maxw and tam > 20:
            tam -= 2
            f = fuente(ruta, tam)
    l, t, r, b = f.getbbox(txt, stroke_width=stroke)
    im = Image.new("RGBA", (r - l + 8, b - t + 8), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.text((4 - l, 4 - t), txt, font=f, fill=color + (255,), stroke_width=stroke,
           stroke_fill=stroke_color + (255,))
    return im


def pegar(base, spr, cx, cy, alpha=1.0, escala=1.0, rot=0.0):
    """Pega un sprite centrado en (cx, cy) con opacidad, escala y rotación."""
    if alpha <= 0.01 or escala <= 0.01:
        return
    s = spr
    if abs(escala - 1) > 0.01:
        s = s.resize((max(1, int(s.width * escala)), max(1, int(s.height * escala))), Image.BICUBIC)
    if rot:
        s = s.rotate(rot, resample=Image.BICUBIC, expand=True)
    if alpha < 0.99:
        a = s.getchannel("A").point(lambda v: int(v * alpha))
        s = s.copy()
        s.putalpha(a)
    base.alpha_composite(s, (int(cx - s.width / 2), int(cy - s.height / 2)))


def texto(base, t, t0, txt, ruta, tam, color, cx, cy, modo="pop", dur=0.45, stroke=0,
          maxw=980, hasta=None):
    if t < t0 or (hasta is not None and t > hasta):
        return
    p = (t - t0) / dur
    a_out = 1.0 if hasta is None else clamp((hasta - t) / 0.25)
    spr = sprite_texto(txt, ruta, tam, color, stroke, (0, 0, 0), maxw)
    if modo == "pop":
        pegar(base, spr, cx, cy, min(a_out, clamp(p * 2)), max(0.02, back(p)))
    elif modo == "der":
        pegar(base, spr, cx + (1 - ease(p)) * 700, cy, min(a_out, clamp(p * 1.5)))
    elif modo == "izq":
        pegar(base, spr, cx - (1 - ease(p)) * 700, cy, min(a_out, clamp(p * 1.5)))
    elif modo == "sube":
        pegar(base, spr, cx, cy + (1 - ease(p)) * 80, min(a_out, clamp(p)))
    elif modo == "fade":
        pegar(base, spr, cx, cy, min(a_out, clamp(p)))


@lru_cache(maxsize=None)
def tarjeta(w, h, color, radio=28, borde=None, alfa=235):
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w - 1, h - 1), radio, fill=color + (alfa,),
                        outline=(borde + (255,)) if borde else None, width=6 if borde else 0)
    return im


@lru_cache(maxsize=None)
def sello(txt, color, tam=78):
    f = fuente(FB, tam)
    tw = int(f.getlength(txt))
    im = Image.new("RGBA", (tw + 80, tam + 70), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((6, 6, im.width - 7, im.height - 7), 18, outline=color + (255,), width=10)
    d.text((40, 26), txt, font=f, fill=color + (255,))
    return im


@lru_cache(maxsize=None)
def sello_lleno(txt, tam=62):
    """Sello con fondo oscuro: se lee encima de una foto (los caídos)."""
    f = fuente(FB, tam)
    tw = int(f.getlength(txt))
    im = Image.new("RGBA", (tw + 80, tam + 70), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((6, 6, im.width - 7, im.height - 7), 18, fill=(12, 16, 32, 230),
                        outline=ROJO + (255,), width=8)
    d.text((40, 26), txt, font=f, fill=(255, 120, 120, 255))
    return im


def estampar(base, t, t0, txt, color, cx, cy, rot=-12, tam=78, hasta=None):
    if t < t0 or (hasta is not None and t > hasta):
        return
    p = clamp((t - t0) / 0.35)
    esc = 2.4 - 1.4 * ease(p)
    a_out = 1.0 if hasta is None else clamp((hasta - t) / 0.25)
    pegar(base, sello(txt, color, tam), cx, cy, min(a_out, clamp(p * 2)), esc, rot)


@lru_cache(maxsize=None)
def polaroid(nombre, y_pct, x_pct, ancho=330, alto=400):
    im = Image.open(BRAND / f"miroslava-{nombre}.jpg").convert("RGB")
    r = ancho / alto
    cw = min(im.width, int(im.height * r * 0.75))
    ch = int(cw / r)
    cx = im.width * x_pct / 100
    cy = im.height * y_pct / 100 + ch * 0.25
    left = int(clamp(cx - cw / 2, 0, im.width - cw))
    tp = int(clamp(cy - ch / 2, 0, im.height - ch))
    foto = im.crop((left, tp, left + cw, tp + ch)).resize((ancho, alto), Image.LANCZOS)
    marco = Image.new("RGBA", (ancho + 30, alto + 90), (250, 248, 240, 255))
    marco.paste(foto, (15, 15))
    sombra = Image.new("RGBA", (marco.width + 40, marco.height + 40), (0, 0, 0, 0))
    sombra.paste((0, 0, 0, 120), (20, 26, 20 + marco.width, 26 + marco.height))
    sombra = sombra.filter(ImageFilter.GaussianBlur(12))
    sombra.alpha_composite(marco, (20, 20))
    return sombra


def foto_miroslava(base, t, t0, t1, nombre, y, x, cx=860, cy=1500, rot=6):
    if t < t0 or t > t1:
        return
    p_in = clamp((t - t0) / 0.5)
    p_out = clamp((t1 - t) / 0.35)
    pegar(base, polaroid(nombre, y, x), cx, cy + (1 - ease(p_in)) * 600,
          min(1, p_out * 1.2), 0.62, rot + math.sin(t * 1.3) * 1.5)


@lru_cache(maxsize=None)
def headshot(pid):
    im = Image.open(ASSETS / f"p{pid}.jpg").convert("RGBA").resize((170, 128), Image.LANCZOS)
    m = Image.new("L", im.size, 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, im.width - 1, im.height - 1), 22, fill=255)
    im.putalpha(m)
    return im


@lru_cache(maxsize=None)
def avatar(rid, d, aro=BLANCO, grosor=8, gris=False):
    """Avatar de Sleeper recortado en círculo con aro."""
    im = Image.open(ASSETS / f"av{rid}.img").convert("RGBA").resize((d, d), Image.LANCZOS)
    if gris:
        g = im.convert("L").convert("RGBA")
        im = Image.blend(g, Image.new("RGBA", im.size, (0, 0, 0, 255)), 0.25)
    m = Image.new("L", (d, d), 0)
    ImageDraw.Draw(m).ellipse((0, 0, d - 1, d - 1), fill=255)
    out = Image.new("RGBA", (d + 2 * grosor, d + 2 * grosor), (0, 0, 0, 0))
    ImageDraw.Draw(out).ellipse((0, 0, out.width - 1, out.height - 1), fill=aro + (255,))
    im.putalpha(m)
    out.alpha_composite(im, (grosor, grosor))
    return out


@lru_cache(maxsize=None)
def ficha(letra):
    color = VERDE if letra == "W" else ROJO
    im = Image.new("RGBA", (112, 112), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((4, 4, 108, 108), 22, fill=color + (255,), outline=(255, 255, 255, 255), width=4)
    d.text((56, 54), "G" if letra == "W" else "P", font=fuente(FB, 58), fill=BLANCO + (255,), anchor="mm")
    return im


def fichas(base, t, record, tiempos, y0=800):
    """14 fichas (7 x 2) que aparecen cada una en su tiempo."""
    for i, letra in enumerate(record):
        ti = tiempos[i]
        if t < ti:
            continue
        cx, cy = 120 + (i % 7) * 140, y0 + (i // 7) * 190
        p = clamp((t - ti) / 0.3)
        pegar(base, ficha(letra), cx, cy, clamp(p * 2), back(p))
        pegar(base, sprite_texto(f"J{i + 1}", FR, 26, GRIS), cx, cy + 82, clamp(p * 2))


def marcador(record, hasta):
    w = sum(1 for c in record[:hasta] if c == "W")
    return f"{w}-{hasta - w}"


def contador(base, t, t0, t1, desde, a, fmt, cx, cy, tam=140, color=BLANCO, ruta=FB):
    if t < t0:
        return
    p = ease((t - t0) / max(0.01, t1 - t0))
    v = desde + (a - desde) * p
    pegar(base, sprite_texto(fmt(v), ruta, tam, color), cx, cy, clamp((t - t0) / 0.2))


def tiempos_seq(pasos):
    """pasos = [(n_fichas, inicio, separacion)] → lista de tiempos por ficha."""
    out = []
    for n, t0, sep in pasos:
        out += [t0 + i * sep for i in range(n)]
    return out


# ---------------------------------------------------------------- fondos
@lru_cache(maxsize=1)
def fondo_base():
    im = Image.new("RGBA", (W, H), NAVY + (255,))
    d = ImageDraw.Draw(im)
    for y in range(H):
        k = y / H
        d.line((0, y, W, y), fill=tuple(int(NAVY[i] * (1 - k) + NAVY2[i] * k) for i in range(3)) + (255,))
    esc = Image.open(ASSETS / "escudo.png").convert("RGBA").resize((900, 900), Image.LANCZOS)
    esc.putalpha(esc.getchannel("A").point(lambda v: int(v * 0.05)))
    im.alpha_composite(esc, ((W - 900) // 2, 640))
    return im


def fondo(t):
    im = fondo_base().copy()
    capa = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(capa)
    off = (t * 90) % 160
    for i in range(-4, 16):
        x = i * 160 + off
        d.polygon([(x, 330), (x + 40, 330), (x - 360, 1750), (x - 400, 1750)], fill=(255, 255, 255, 9))
    im.alpha_composite(capa)
    return im


@lru_cache(maxsize=1)
def cielo_base():
    im = Image.new("RGBA", (W, H), NOCHE + (255,))
    d = ImageDraw.Draw(im)
    for y in range(H):
        k = y / H
        d.line((0, y, W, y), fill=(int(6 + 14 * k), int(9 + 16 * k), int(20 + 30 * k), 255))
    return im


_rnd = random.Random(15)
ESTRELLAS = [(_rnd.uniform(0, W), _rnd.uniform(330, 1740), _rnd.uniform(1.0, 3.2), _rnd.uniform(0, 6.28))
             for _ in range(140)]


def cielo(t):
    im = cielo_base().copy()
    d = ImageDraw.Draw(im)
    for x, y, r, fase in ESTRELLAS:
        a = int(110 + 120 * (0.5 + 0.5 * math.sin(t * 2.2 + fase)))
        d.ellipse((x - r, y - r, x + r, y + r), fill=(255, 255, 255, a))
    return im


def confeti(base, t, t0, n=70, seed=3):
    if t < t0:
        return
    rnd = random.Random(seed)
    d = ImageDraw.Draw(base)
    for _ in range(n):
        x0 = rnd.uniform(0, W)
        vy = rnd.uniform(250, 520)
        y = 300 + (t - t0) * vy - rnd.uniform(0, 400)
        if y < 330 or y > 1740:
            continue
        x = x0 + math.sin((t - t0) * 3 + x0) * 30
        c = rnd.choice([ROJO, ORO, VERDE, BLANCO])
        s = rnd.uniform(10, 20)
        d.rectangle((x, y, x + s, y + s * 0.5), fill=c + (255,))


def titulo_seccion(base, t, t0, kicker, nombre, color=ROJO, t_nombre=None):
    texto(base, t, t0, kicker, FB, 46, GRIS, 540, 420, "der", maxw=1000)
    texto(base, t, t_nombre if t_nombre is not None else t0 + 0.25, nombre, FB, 92, color,
          540, 520, "pop", maxw=1000)


# ---------------------------------------------------------------- los caídos
CAIDOS = [  # 9º → 18º (récord y causa verificados contra la API, 2026-12-15)
    # el apodo-sello: 6 los dictó el user (2026-12-15; "salado" es de Dave), 4 de canon/causa
    (11, "EL GENERAL", "8-6", "Perdió la que lo metía: 114.9 a 150.3", "PULERIFLES"),
    (3, "MY SON CHARLY", "8-6", "Afuera por puntos: le faltaron 212.6", "TRAGADAGAS"),
    (9, "SCORPIONS 2.0", "7-7", "3º en puntos. Lo mató el sobrino", "SE LA COME"),
    (7, "SCARY TERRY", "7-7", "Ni frío ni caliente: tibio, 7-7", "TRAGASABLES"),
    (2, "PULPO POWER", "6-8", "Proyectado 7º. Terminó 13º", "MECO"),
    (10, "TAQUITO CON CATSUP", "5-9", "Cerró con 3 titulares en bye", "PENDEJO"),
    (14, "TDMANIACS", "5-9", "4 derrotas seguidas para despedirse", "TRAIDOR"),
    (17, "NENES CONSENTIDOS", "3-11", "Despertó del coma en la jornada 7. Recayó", "COMATOSO"),
    (18, "JRO91", "3-11", "Josh Allen, 312.5 puntos. Y aun así", "MANCO"),
    (15, "RYOMEN SUKUNA", "1-13", "No gana desde la jornada 3", "SALADO"),
]
CAIDO_POS0 = 9    # lugar en la tabla del primer caído (otras ligas lo cambian)
CAIDO_T0, CAIDO_PASO = 1.1, 1.5   # 1.5 s por caído: da tiempo de leer el sello
CAIDO_FIN = CAIDO_T0 + 10 * CAIDO_PASO  # 16.1


def tiempos_canon():
    return [CAIDO_T0 + i * CAIDO_PASO for i in range(len(CAIDOS))]


@lru_cache(maxsize=1)
def halo():
    im = Image.new("RGBA", (560, 560), (0, 0, 0, 0))
    ImageDraw.Draw(im).ellipse((60, 60, 500, 500), fill=(120, 150, 255, 80))
    return im.filter(ImageFilter.GaussianBlur(40))


def escena_caidos(b, t):
    texto(b, t, 0.2, "UN MOMENTO DE SILENCIO", FB, 44, GRIS, 540, 420, "fade", dur=0.6, hasta=CAIDO_FIN)
    texto(b, t, 0.5, "POR LOS CAÍDOS", FB, 70, BLANCO, 540, 500, "fade", dur=0.6, hasta=CAIDO_FIN)
    for i, (rid, nombre, rec, causa, apodo) in enumerate(CAIDOS):
        t0 = CAIDO_T0 + i * CAIDO_PASO
        t1 = t0 + CAIDO_PASO
        if not (t0 <= t < t1):
            continue
        p = (t - t0) / CAIDO_PASO
        if t - t0 < 0.18:  # destello del cañonazo
            b.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, int(90 * (1 - (t - t0) / 0.18)))))
        a = clamp((t - t0) / 0.12) * clamp((t1 - t) / 0.22)
        pegar(b, halo(), 540, 860, a)
        pegar(b, avatar(rid, 330, BLANCO, 6, True), 540, 860, a, 0.92 + 0.08 * ease(p * 3))
        pegar(b, sprite_texto(f"{CAIDO_POS0 + i}º", FB, 44, GRIS), 540, 640, a)
        pegar(b, sprite_texto(nombre, FB, 70, BLANCO, maxw=960), 540, 1110, a)
        pegar(b, sprite_texto(rec, FB, 58, ORO), 540, 1200, a)
        pegar(b, sprite_texto(causa, FR, 40, GRIS, maxw=980), 540, 1290, a)
        if t - t0 >= 0.35:  # el sello de carrilla, encima del avatar
            q = clamp((t - t0 - 0.35) / 0.3)
            pegar(b, sello_lleno(apodo), 560, 930, min(a, clamp(q * 2)), 2.2 - 1.2 * ease(q), -11)
    texto(b, t, CAIDO_FIN + 0.15, "QUE LA SUERTE ESTÉ…", FB, 62, BLANCO, 540, 860, "fade", dur=0.4)
    estampar(b, t, CAIDO_FIN + 0.65, "YA NO.", ROJO, 540, 1010, rot=-8, tam=96)


# ---------------------------------------------------------------- recap
def escena_puente(b, t):
    """Toma 2a: Miroslava presenta lo que sigue después del silencio."""
    texto(b, t, 0.0, "Bueno, ya, ya…", FB, 64, BLANCO, 540, 760, "fade", dur=0.4, hasta=3.0)
    texto(b, t, 1.4, "sécate las lágrimas", FR, 46, GRIS, 540, 860, "sube", hasta=3.0)
    texto(b, t, 3.2, "AHORA SÍ", FB, 46, GRIS, 540, 420, "der")
    texto(b, t, 4.49, "EL RECAP DE LA TEMPORADA", FB, 78, BLANCO, 540, 520, "pop", maxw=1000)
    for i, (ti, txt, col) in enumerate([(6.49, "QUIÉN REINÓ", BLANCO),
                                        (7.62, "QUIÉN CARGÓ LA LIGA", BLANCO),
                                        (8.96, "QUIÉN NOS SORPRENDIÓ", BLANCO),
                                        (10.58, "Y CÓMO TERMINÓ LA GUERRA", ORO)]):
        if t < ti:
            continue
        y = 760 + i * 190
        pegar(b, tarjeta(860, 150, NAVY2, borde=ORO if col == ORO else GRIS), 540, y, clamp((t - ti) / 0.3))
        texto(b, t, ti, txt, FB, 52, col, 540, y, "izq", maxw=800)
    foto_miroslava(b, t, 0.4, 99, "redaccion", 30, 50, cx=900, cy=1610, rot=-6)


def escena_rey(b, t):
    titulo_seccion(b, t, 0.0, "TEMPORADA REGULAR 2026", "EL REY DE LA TEMPORADA", BLANCO)
    texto(b, t, 1.5, "MATASANOS FC", FB, 118, ROJO, 540, 680, "der")
    if t >= 2.85:
        pegar(b, tarjeta(440, 300, NAVY2, borde=ROJO), 300, 960, clamp((t - 2.85) / 0.3))
        texto(b, t, 2.85, "RÉCORD", FB, 40, GRIS, 300, 860, "sube")
        contador(b, t, 2.85, 3.6, 0, 10, lambda v: f"{int(round(v))}-{int(round(v * 0.4))}", 300, 985, 130)
    if t >= 3.94:
        pegar(b, tarjeta(440, 300, NAVY2, borde=ROJO), 780, 960, clamp((t - 3.94) / 0.3))
        texto(b, t, 3.94, "PUNTOS", FB, 40, GRIS, 780, 860, "sube")
        contador(b, t, 3.94, 5.6, 0, 2049.2, lambda v: f"{v:,.1f}", 780, 985, 104)
    texto(b, t, 5.87, "NADIE METIÓ MÁS", FB, 64, ORO, 540, 1190, "pop")
    estampar(b, t, 7.33, "PREMIO", ORO, 330, 1370, rot=-8, tam=74)
    estampar(b, t, 8.85, "CUOTA: PENDIENTE", ROJO, 430, 1560, rot=-10, tam=58)
    foto_miroslava(b, t, 0.6, 99, "podio", 22, 50, cx=880, cy=1430, rot=7)


@lru_cache(maxsize=None)
def barra_png(largo, alto=56):
    """Barra redondeada con degradado azul cielo (sustituye al bloque rojo)."""
    grad = Image.new("RGBA", (largo, alto))
    d = ImageDraw.Draw(grad)
    for x in range(largo):
        k = x / max(1, largo - 1)
        d.line((x, 0, x, alto), fill=tuple(int(CIELO1[i] + (CIELO2[i] - CIELO1[i]) * k) for i in range(3)) + (255,))
    m = Image.new("L", (largo, alto), 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, largo - 1, alto - 1), alto // 2, fill=255)
    grad.putalpha(m)
    return grad


def barra(b, t, t0, fila, pid, nombre, pts, dueno, maxpts=360.0):
    if t < t0:
        return
    y = 820 + fila * 250
    p = clamp((t - t0) / 0.35)
    pegar(b, headshot(pid), 130, y, clamp(p * 2), back(p))
    pegar(b, sprite_texto(nombre, FB, 46, BLANCO, maxw=760), 230 + 380, y - 58, clamp(p * 2))
    largo = int(560 * (pts / maxpts) * ease((t - t0) / 1.2))
    if largo > 30:
        b.alpha_composite(barra_png(largo), (230, y - 20))
    contador(b, t, t0, t0 + 1.2, 0, pts, lambda v: f"{v:.1f}", 230 + 560 + 95, y + 8, 46)
    texto(b, t, t0 + 0.6, dueno, FR, 34, GRIS, 230 + 380, y + 66, "sube")


def escena_mvp(b, t):
    titulo_seccion(b, t, 0.0, "LOS QUE CARGARON LA LIGA", "JUGADORES MÁS VALIOSOS")
    barra(b, t, 1.67, 0, 9221, "JAHMYR GIBBS", 359.9, "para el Doctor · Matasanos FC")
    barra(b, t, 4.75, 1, 9488, "JAXON SMITH-NJIGBA", 348.3, "para el Alacrán · Scorpions 2.0")
    barra(b, t, 8.65, 2, 4984, "JOSH ALLEN", 312.5, "para Buz · Jro91")
    estampar(b, t, 11.24, "Y BUZ: 3-11", ROJO, 380, 1460, rot=-10, tam=64)
    texto(b, t, 14.4, "El talento no se contagia.", FB, 44, ORO, 400, 1620, "sube", maxw=620)
    foto_miroslava(b, t, 0.3, 99, "medallas-oscar", 25, 53, cx=910, cy=1560, rot=-6)


def escena_sorpresa(b, t):
    titulo_seccion(b, t, 0.0, "LA SORPRESA DEL AÑO", "FILL UP, RIVERS", t_nombre=1.37)
    if t >= 2.72:
        pegar(b, tarjeta(440, 330, NAVY2, borde=GRIS), 290, 900, clamp((t - 2.72) / 0.3))
        texto(b, t, 2.72, "SEGÚN SLEEPER", FB, 32, GRIS, 290, 790, "sube")
        texto(b, t, 2.9, "18º", FB, 150, BLANCO, 290, 915, "pop")
        texto(b, t, 3.1, "de 18 en proyección", FR, 32, GRIS, 290, 1015, "sube")
    estampar(b, t, 5.91, "¡EL PEOR!", ROJO, 290, 1110, rot=-9, tam=58)
    if t >= 7.22:
        pegar(b, tarjeta(440, 330, NAVY2, borde=VERDE), 790, 900, clamp((t - 7.22) / 0.3))
        texto(b, t, 7.22, "TERMINÓ", FB, 32, GRIS, 790, 790, "sube")
        texto(b, t, 7.4, "10-4", FB, 150, VERDE, 790, 915, "pop")
        texto(b, t, 7.6, "3er sembrado", FR, 34, GRIS, 790, 1015, "sube")
        flecha = clamp((t - 7.3) / 0.5)
        d = ImageDraw.Draw(b)
        if flecha > 0:
            x1 = 520 + 50 * ease(flecha)
            d.line((520, 900, x1, 900), fill=ORO + (255,), width=14)
            d.polygon([(x1 + 30, 900), (x1 - 4, 876), (x1 - 4, 924)], fill=ORO + (255,))
    for i in range(7):
        ti = 8.91 + i * 0.13
        if t >= ti:
            p = clamp((t - ti) / 0.25)
            pegar(b, ficha("W"), 120 + i * 140, 1270, clamp(p * 2), back(p) * 0.9)
    texto(b, t, 9.8, "7 VICTORIAS SEGUIDAS", FB, 64, ORO, 540, 1420, "pop")
    foto_miroslava(b, t, 0.3, 99, "exclusiva-news", 28, 50, cx=940, cy=1630, rot=5)


def escena_record(b, t, rec, tiempos, verde_si):
    fichas(b, t, rec, tiempos, y0=760)
    vistos = sum(1 for x in tiempos if t >= x)
    if vistos:
        col = VERDE if verde_si(vistos) else ROJO
        pegar(b, sprite_texto(marcador(rec, vistos), FB, 150, col), 540, 1240, 1.0)


def escena_zenitsu(b, t):
    titulo_seccion(b, t, 0.0, "LA HISTORIA DEL AÑO", "ZENITSU", ORO)
    tiempos = tiempos_seq([(4, 2.6, 0.22), (2, 4.43, 0.35), (5, 5.97, 0.28), (3, 8.0, 0.25)])
    escena_record(b, t, "LLLLWLWWWWWLWW", tiempos, lambda v: v > 6)
    texto(b, t, 7.6, "ENTRÓ 7º A PLAYOFFS", FB, 60, BLANCO, 540, 1390, "pop")
    estampar(b, t, 9.9, "¡DESPERTÓ!", ORO, 400, 1570, rot=-8, tam=80)
    confeti(b, t, 9.9)
    foto_miroslava(b, t, 0.3, 99, "boxeo", 28, 52, cx=900, cy=1580, rot=8)


def escena_alacran(b, t):
    titulo_seccion(b, t, 0.0, "DEL OTRO LADO", "EL ALACRÁN")
    tiempos = tiempos_seq([(5, 1.73, 0.2), (9, 3.75, 0.22)])
    escena_record(b, t, "WWWWWLLWLLWLLL", tiempos, lambda v: v <= 5)
    texto(b, t, 6.48, "3º EN PUNTOS DE LA LIGA", FB, 54, BLANCO, 540, 1390, "pop")
    estampar(b, t, 7.96, "FUERA DE LA FIESTA", ROJO, 390, 1590, rot=-8, tam=54)
    texto(b, t, 9.51, "El veneno se acabó en octubre.", FB, 44, ORO, 540, 1470, "sube", maxw=980)
    foto_miroslava(b, t, 0.3, 99, "muerto", 32, 56, cx=910, cy=1580, rot=7)


def escena_cano(b, t):
    # tiempos de la toma 2g3 ("Y el Licenciado…"): 2.72 iba 5-6 · 5.03 un pie · 7.37 cerró con 3 · 10.71 Alacrán
    titulo_seccion(b, t, 0.0, "EL CIERRE MILAGROSO", "PEPESILVIA: RESURRECTION")
    texto(b, t, 1.13, "EL LICENCIADO", FB, 40, ORO, 540, 620, "sube")
    tiempos = tiempos_seq([(11, 2.72, 0.13), (3, 7.37, 0.3)])
    escena_record(b, t, "LWWWLLWLLWLWWW", tiempos, lambda v: v > 11)
    texto(b, t, 5.03, "un pie en la consolación…", FR, 44, GRIS, 540, 1380, "sube", hasta=7.25)
    texto(b, t, 8.1, "3 SEGUIDAS · ENTRÓ 8º", FB, 54, VERDE, 540, 1380, "pop")
    if t >= 10.71:
        pegar(b, tarjeta(640, 210, NAVY2, borde=ORO), 400, 1580, clamp((t - 10.71) / 0.3))
        texto(b, t, 10.71, "JORNADA 14", FB, 34, GRIS, 400, 1515, "sube")
        texto(b, t, 10.81, "CANO 152.0", FB, 52, VERDE, 400, 1575, "pop", maxw=600)
        texto(b, t, 11.01, "ALACRÁN 140.2", FB, 40, ROJO, 400, 1640, "pop", maxw=600)
    confeti(b, t, 8.1, n=50, seed=9)
    foto_miroslava(b, t, 0.3, 99, "palpitote-tarot", 30, 50, cx=900, cy=1560, rot=6)


BANDOS = [  # (nombre, récord, %, en playoffs, total, color, t_fila, t_record, t_puntos)
    ("LOS SIN BANDERA", "45-25", 45 / 70, 4, 5, VERDE, 1.5, 3.52, 5.28),
    ("LOS MIJOS", "33-23", 33 / 56, 2, 4, ORO, 7.52, 8.52, 10.26),
    ("LOS GALLAGHERS", "48-78", 48 / 126, 2, 9, ROJO, 11.76, 13.12, 14.95),
]
APAGON = 16.32  # "…y solo dos llegaron vivos"


def escena_guerra(b, t):
    titulo_seccion(b, t, 0.0, "TEMPORADA REGULAR", "LA GUERRA DE BANDOS")
    d = ImageDraw.Draw(b)
    for i, (nom, rec, pct, vivos, total, col, tf, tr, tp) in enumerate(BANDOS):
        if t < tf:
            continue
        y = 700 + i * 250
        pegar(b, tarjeta(1000, 220, NAVY2, borde=col), 540, y + 40, clamp((t - tf) / 0.3))
        texto(b, t, tf, nom, FB, 50, col, 330, y - 10, "izq", maxw=520)
        texto(b, t, tr, rec, FB, 84, BLANCO, 850, y + 10, "pop")
        texto(b, t, tr + 0.2, f"{round(pct * 100)} % de victorias", FR, 30, GRIS, 850, y + 82, "sube")
        if t < tp:
            continue
        for k in range(total):
            if t < tp + k * 0.1:
                continue
            cx = 80 + k * 56
            vivo = k < vivos or (total == 9 and t < APAGON)
            c = col if vivo else (70, 80, 100)
            d.ellipse((cx - 20, y + 50, cx + 20, y + 90), fill=c + (255,))
        etiqueta = "9 soldados" if (total == 9 and t < APAGON) else f"{vivos} de {total} en playoffs"
        spr = sprite_texto(etiqueta, FR, 30, GRIS)
        pegar(b, spr, 60 + spr.width / 2, y + 122, 1.0)
    estampar(b, t, 3.9, "GANARON LA GUERRA", VERDE, 560, 1490, rot=-4, tam=48, hasta=18.4)
    estampar(b, t, 18.61, "vs SIN BANDERA: 11-30", ROJO, 540, 1490, rot=-6, tam=56)
    estampar(b, t, 23.3, "ES UN DESFILE", ORO, 540, 1640, rot=-10, tam=64)
    foto_miroslava(b, t, 19.5, 99, "guerra-trinchera", 30, 50, cx=950, cy=1600, rot=7)


# ---------------------------------------------------------------- cuartos
LLAVES = [(8, 6, "#1", "#8"), (16, 5, "#2", "#7"), (12, 4, "#3", "#6"), (13, 1, "#4", "#5")]


def escena_apertura(b, t):
    # toma 3a3: 0.86 ¡El Palpitote del Escote! · 3.07 ronda uno · 5.18 alineación perfecta · 8.26 aprenden
    if t < 3.0:
        texto(b, t, 0.0, "Y AHORA…", FB, 52, GRIS, 540, 700, "fade", dur=0.4, hasta=2.9)
        texto(b, t, 0.86, "EL PALPITOTE", FB, 108, ORO, 540, 860, "pop", hasta=2.9)
        texto(b, t, 1.25, "DEL ESCOTE", FB, 108, ORO, 540, 990, "pop", hasta=2.9)
        foto_miroslava(b, t, 1.0, 2.9, "palpitote", 30, 50, cx=540, cy=1380, rot=-4)
        return
    tt = t - 2.47  # el tablero de llaves arranca con "Ronda uno" (3.07 - 0.6)
    titulo_seccion(b, t, 3.0, "EL PALPITOTE · RONDA 1 · SEMANA 15", "CUARTOS DE FINAL", BLANCO)
    for i, (a, c, sa, sc) in enumerate(LLAVES):
        ti = 0.6 + i * 0.3
        if tt < ti:
            continue
        y = 720 + i * 200
        p = clamp((tt - ti) / 0.35)
        pegar(b, tarjeta(900, 170, NAVY2, borde=GRIS), 540, y, p)
        pegar(b, avatar(a, 120, BLANCO, 5), 240, y, p, back(p))
        pegar(b, avatar(c, 120, BLANCO, 5), 840, y, p, back(p))
        pegar(b, sprite_texto(sa, FB, 40, GRIS), 360, y, p)
        pegar(b, sprite_texto(sc, FB, 40, GRIS), 720, y, p)
        pegar(b, sprite_texto("VS", FB, 56, ROJO), 540, y, p)
    texto(b, t, 5.18, "SU ALINEACIÓN PERFECTA", FB, 56, ORO, 540, 1560, "pop")
    texto(b, t, 8.26, "a ver si así aprenden", FR, 40, GRIS, 540, 1640, "sube")


def lado(b, t, cx, rid, apodo, equipo, sembrado, t0, gana_t, gana):
    if t < t0:
        return
    p = clamp((t - t0) / 0.4)
    decidido = t >= gana_t
    pegar(b, avatar(rid, 230, ORO if (decidido and gana) else BLANCO, 10, decidido and not gana),
          cx, 720, p, back(p))
    pegar(b, sprite_texto(apodo, FB, 56, BLANCO, maxw=460), cx, 890, p)
    pegar(b, sprite_texto(equipo, FR, 30, GRIS, maxw=460), cx, 945, p)
    pegar(b, sprite_texto(sembrado, FB, 32, GRIS, maxw=460), cx, 995, p)


def proyeccion(b, t, cx, t0, valor, col=BLANCO):
    if t < t0:
        return
    texto(b, t, t0, "PROYECCIÓN", FB, 28, GRIS, cx, 1065, "sube")
    contador(b, t, t0, t0 + 0.9, 0, valor, lambda v: f"{v:.1f}", cx, 1150, 104, col)


def nota(b, t, cx, t0, txt, col=GRIS, y=1240, tam=32, hasta=None):
    texto(b, t, t0, txt, FR, tam, col, cx, y, "sube", maxw=470, hasta=hasta)


def veredicto(b, t, t0, quien, prob):
    if t < t0:
        return
    p = clamp((t - t0) / 0.3)
    ancho = int(1000 * ease(p))
    if ancho > 60:
        pegar(b, tarjeta(ancho, 110, NAVY2, radio=55, borde=ORO, alfa=250), 540, 1395)
    texto(b, t, t0 + 0.15, f"VEREDICTO: {quien}", FB, 62, BLANCO, 540, 1395, "pop", maxw=960)
    texto(b, t, t0 + 0.5, prob, FR, 34, GRIS, 540, 1490, "sube", maxw=980)


def vs(b, t, t0):
    texto(b, t, t0, "VS", FB, 80, ROJO, 540, 720, "pop")


def escena_doctor(b, t):
    titulo_seccion(b, t, 0.0, "CUARTOS · #1 vs #8", "DOCTOR vs CANO")
    lado(b, t, 270, 8, "DOCTOR", "Matasanos FC", "#1 · 10-4", 0.2, 13.53, True)
    lado(b, t, 810, 6, "CANO", "PepeSilvia: Resurrection", "#8 · 8-6", 0.4, 13.53, False)
    vs(b, t, 0.6)
    if 1.55 <= t < 7.5:
        pegar(b, tarjeta(980, 170, NAVY2, borde=ORO), 540, 1180,
              clamp((t - 1.55) / 0.3) * clamp((7.5 - t) / 0.25))
    texto(b, t, 1.55, "JORNADA 9", FB, 32, GRIS, 540, 1130, "sube", hasta=7.5)
    texto(b, t, 2.92, "131.88  –  131.62", FB, 64, BLANCO, 540, 1205, "pop", hasta=7.5)
    estampar(b, t, 6.03, "¡NI PARA UN CHICLE!", ORO, 540, 1310, rot=-6, tam=46, hasta=7.5)
    proyeccion(b, t, 270, 7.68, 136.5)
    proyeccion(b, t, 810, 9.0, 122.3)
    nota(b, t, 270, 11.35, "GIBBS: OUT (tobillo)", ROJO)
    nota(b, t, 270, 11.8, "sin él: 117.4", GRIS, y=1290)
    nota(b, t, 810, 9.4, "sin DB disponible", GRIS)
    veredicto(b, t, 13.53, "DOCTOR", "64 % con Gibbs · 45 % sin él")
    texto(b, t, 15.62, "Si Gibbs no juega…", FB, 46, ORO, 540, 1580, "sube")
    estampar(b, t, 17.67, "AQUÍ ESTÁ LA SORPRESA", ORO, 540, 1680, rot=-5, tam=48)


def escena_frijol(b, t):
    titulo_seccion(b, t, 0.0, "CUARTOS · #2 vs #7", "FRIJOL vs ZENITSU")
    lado(b, t, 270, 16, "FRIJOL", "Frijolinsky", "#2 · 10-4", 0.2, 9.26, False)
    lado(b, t, 810, 5, "ZENITSU", "Zenitsu", "#7 · 8-6", 0.4, 9.26, True)
    vs(b, t, 0.6)
    proyeccion(b, t, 270, 1.96, 133.8)
    nota(b, t, 270, 4.02, "QB: KIRK COUSINS", ORO)
    estampar(b, t, 5.57, "EN DICIEMBRE", ROJO, 270, 1310, rot=-8, tam=40, hasta=9.1)
    proyeccion(b, t, 810, 6.79, 136.8)
    nota(b, t, 810, 7.3, "2º en puntos de la liga", GRIS)
    veredicto(b, t, 9.26, "ZENITSU", "54 % de ganar")
    texto(b, t, 11.41, "El 7º le gana al 2º…", FB, 46, ORO, 540, 1580, "sube")
    texto(b, t, 13.65, "y a mí no me sorprende nada", FR, 38, GRIS, 540, 1660, "sube")


def escena_george(b, t):
    titulo_seccion(b, t, 0.0, "CUARTOS · #3 vs #6", "GEORGE vs GALLAGHER")
    lado(b, t, 270, 12, "GEORGE", "Fill Up, Rivers", "#3 · 10-4", 0.2, 5.29, True)
    lado(b, t, 810, 4, "GALLAGHER", "Gallagher", "#6 · 9-5", 0.4, 5.29, False)
    vs(b, t, 0.6)
    proyeccion(b, t, 270, 0.3, 123.8)
    proyeccion(b, t, 810, 1.99, 120.3)
    estampar(b, t, 3.83, "UNA MONEDA AL AIRE", ORO, 540, 1300, rot=-5, tam=48, hasta=5.2)
    nota(b, t, 270, 5.6, "sin Loveland (CHI)", GRIS)
    nota(b, t, 810, 5.6, "sin Godwin (TB)", GRIS)
    nota(b, t, 810, 7.29, "HUECO EN LA DEFENSA", ROJO, y=1290)
    veredicto(b, t, 5.29, "GEORGE", "55 % de ganar")
    texto(b, t, 9.77, "Si Gallagher llena ese hueco…", FB, 44, ORO, 540, 1580, "sube")
    estampar(b, t, 10.93, "CUIDADO", ROJO, 540, 1680, rot=-6, tam=56)


def escena_rorro(b, t):
    titulo_seccion(b, t, 0.0, "CUARTOS · #4 vs #5 · EL PLATO FUERTE", "RORRO vs PYTHONS")
    lado(b, t, 270, 13, "RORRO", "Los hijos de pooh", "#4 · 9-5", 0.3, 16.83, True)
    lado(b, t, 810, 1, "PYTHONS", "Pythons", "#5 · 9-5", 0.5, 16.83, False)
    vs(b, t, 0.7)
    nota(b, t, 270, 1.38, "CAMPEÓN DEFENSOR", ORO, y=1065, hasta=12.6)
    nota(b, t, 810, 2.76, "TETRACAMPEÓN", ORO, y=1065, hasta=12.6)
    if 4.43 <= t < 12.6:
        a = clamp((t - 4.43) / 0.3) * clamp((12.6 - t) / 0.25)
        d = ImageDraw.Draw(b)
        for k in range(5):
            if t < 4.43 + k * 0.15:
                continue
            cx = 300 + k * 120
            d.ellipse((cx - 44, 1130, cx + 44, 1218), outline=ORO + (int(255 * a),), width=14)
        texto(b, t, 4.9, "5 ANILLOS EN LA MISMA CANCHA", FB, 46, BLANCO, 540, 1275, "pop", hasta=12.6)
    estampar(b, t, 6.91, "MIJO vs MIJO", ROJO, 540, 1400, rot=-6, tam=58, hasta=12.6)
    proyeccion(b, t, 270, 12.79, 143.4, ORO)
    nota(b, t, 270, 15.11, "la más alta de los 8", ORO)
    proyeccion(b, t, 810, 13.6, 128.5)
    nota(b, t, 810, 14.0, "sin Swift · Woody Marks RB2", GRIS)
    veredicto(b, t, 16.83, "RORRO", "68 % de ganar")
    texto(b, t, 18.85, "La corona no se presta…", FB, 46, ORO, 540, 1580, "sube")
    texto(b, t, 20.68, "ni en familia.", FB, 46, BLANCO, 540, 1660, "sube")


# ---------------------------------------------------------------- línea de tiempo
TOMAS = [  # (escena, toma de voz)
    ("puente", "2a"), ("rey", "2b"), ("mvp", "2c"), ("sorpresa", "2d"), ("zenitsu", "2e"),
    ("alacran", "2f"), ("cano", "2g3"), ("guerra", "2h"),
    ("apertura", "3a3"), ("doctor", "3b2"), ("frijol", "3c2"), ("george", "3d2"), ("rorro", "3e2"),
]
FUNC = {"caidos": escena_caidos, "puente": escena_puente, "rey": escena_rey, "mvp": escena_mvp, "sorpresa": escena_sorpresa,
        "zenitsu": escena_zenitsu, "alacran": escena_alacran, "cano": escena_cano,
        "guerra": escena_guerra, "apertura": escena_apertura, "doctor": escena_doctor,
        "frijol": escena_frijol, "george": escena_george, "rorro": escena_rorro}


def duracion(p):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                 "-of", "csv=p=0", str(p)], capture_output=True, text=True).stdout)


def linea_de_tiempo(voz):
    escenas = [("caidos", 0.0, CAIDOS_DUR)] if CAIDOS else []
    t = CAIDOS_DUR if CAIDOS else 0.0
    for nombre, toma in TOMAS:
        d = duracion(voz / f"{toma}.wav") + GAP
        escenas.append((nombre, t, t + d))
        t += d
    return escenas


def escena_en(escenas, i, t):
    """Cuadro RGBA de la escena i al tiempo absoluto t (recortado a su rango)."""
    nombre, t0, t1 = escenas[i]
    tl = min(max(t - t0, 0.0), t1 - t0 - 1e-3)
    b = cielo(t) if nombre in ("caidos",) else fondo(t)
    FUNC[nombre](b, tl)
    if nombre == "caidos" and tl < 0.5:  # entra desde negro
        b.alpha_composite(Image.new("RGBA", (W, H), (0, 0, 0, int(255 * (1 - tl / 0.5)))))
    return b


def cuadro(escenas, t):
    """Disolvencia suave entre escenas (user 2026-12-15: el barrido rojo se veía feo)."""
    for i, (nombre, t0, t1) in enumerate(escenas):
        if t0 <= t < t1:
            break
    else:
        i = len(escenas) - 1
        nombre, t0, t1 = escenas[i]
    b = escena_en(escenas, i, t)
    if i > 0 and t - t0 < XF:
        prev = escena_en(escenas, i - 1, t)
        b = Image.blend(prev, b, ease((t - t0) / XF))
    return b.convert("RGB")


def audio(d, tmp):
    """Bloque de cañonazos (silencio total + un estruendo por caído) + las tomas con su pausa."""
    voz = d / "voz2" / "n"
    partes = [canonazos(tmp)] if CAIDOS else []
    for _, toma in TOMAS:
        p = tmp / f"{toma}.wav"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(voz / f"{toma}.wav"),
                        "-af", f"apad=pad_dur={GAP},aformat=sample_rates=44100:channel_layouts=mono",
                        str(p)], check=True)
        partes.append(p)
    lista = tmp / "lista.txt"
    lista.write_text("".join(f"file '{p}'\n" for p in partes))
    salida = tmp / "pista.wav"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(lista),
                    str(salida)], check=True)
    return salida


def canonazos(tmp):
    boom = tmp / "boom.wav"
    subprocess.run(["ffmpeg", "-v", "error", "-y",
                    "-f", "lavfi", "-i", "anoisesrc=color=brown:d=1.6:a=0.9",
                    "-f", "lavfi", "-i", "sine=f=48:d=1.6",
                    "-filter_complex",
                    "[0]lowpass=f=260,afade=t=out:st=0.05:d=1.5[n];"
                    "[1]volume=1.6,afade=t=out:st=0.02:d=1.2[s];"
                    "[n][s]amix=inputs=2:normalize=0,volume=1.4,"
                    "aformat=sample_rates=44100:channel_layouts=mono",
                    str(boom)], check=True)
    tiempos = tiempos_canon()
    ins = ["-f", "lavfi", "-i", f"sine=f=55:d={CAIDOS_DUR}"]
    fc = "[0]volume=0[dr];"
    for i, ti in enumerate(tiempos):
        ins += ["-i", str(boom)]
        fc += f"[{i + 1}]adelay={int(ti * 1000)}[b{i}];"
    fc += "[dr]" + "".join(f"[b{i}]" for i in range(len(tiempos)))
    fc += (f"amix=inputs={len(tiempos) + 1}:normalize=0,atrim=0:{CAIDOS_DUR},"
           "aformat=sample_rates=44100:channel_layouts=mono[a]")
    caidos = tmp / "caidos.wav"
    subprocess.run(["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", fc, "-map", "[a]",
                    str(caidos)], check=True)
    return caidos


def main():
    global ASSETS
    d = Path(sys.argv[1])
    ASSETS = d / "assets"
    escenas = linea_de_tiempo(d / "voz2" / "n")
    total = escenas[-1][2]
    if len(sys.argv) > 2:  # cuadros de prueba: segundos absolutos separados por coma
        for s in sys.argv[2].split(","):
            cuadro(escenas, float(s)).save(d / f"prueba-{s}.jpg", quality=85)
        return
    for nombre, t0, t1 in escenas:
        print(f"  {nombre:10s} {t0:7.2f} → {t1:7.2f}")
    with tempfile.TemporaryDirectory() as tmp:
        pista = audio(d, Path(tmp))
        n = int(total * FPS)
        ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
                               "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", str(pista),
                               "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-crf", "19",
                               "-pix_fmt", "yuv420p", "-c:a", "aac", "-ar", "48000", "-ac", "2",
                               "-shortest", str(d / "mg2.mp4")], stdin=subprocess.PIPE)
        for i in range(n):
            ff.stdin.write(cuadro(escenas, i / FPS).tobytes())
        ff.stdin.close()
        ff.wait()
    print(f"[mg] {d / 'mg2.mp4'} ({n} cuadros, {total:.1f}s)")


if __name__ == "__main__":
    main()
