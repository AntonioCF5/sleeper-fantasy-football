#!/usr/bin/env python3
"""Motion graphics de los videos de PLAYOFFS (2026): cuartos de la Gallamijos
y recap + semifinales de la Dinastía. Reusa el motor de `recap_temporada_mg.py`.

La sincronía sale del guion: `c("frase")` busca la frase en el texto de la toma
(el .md es la fuente única), estima su segundo por proporción de caracteres y
pausas, y lo ajusta al arranque de frase más cercano que mida silencedetect.
Si cambia una línea del guion solo hay que regenerar esa toma.

Uso: python3 scripts/playoffs_mg.py <gallamijos|dynasty> <dir> <guion.md> [seg,...]
     (con segundos separados por coma solo guarda cuadros de prueba)
     python3 scripts/playoffs_mg.py entrada <dir> [seg,...]
     (arma cA1.mp4 → cA1b.mp4: Miroslava en cabina y, desde CORTE_A1, la gráfica
     de los 8 calificados sobre la misma voz; Wan rompió el plano a los 4.47 s)
"""
import re
import subprocess
import sys
from functools import lru_cache
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import recap_temporada_mg as M  # noqa: E402
from recap_temporada_mg import (BLANCO, FB, FR, GRIS, NAVY2, ORO, ROJO, VERDE, avatar, back,  # noqa: E402
                                clamp, confeti, contador, estampar, foto_miroslava, headshot, lado,
                                pegar, sprite_texto, tarjeta, texto, titulo_seccion, veredicto, vs)

GUION, VOZ, ACTUAL = {}, None, None
PAUSA = {"…": 7, ".": 6, "!": 5, "?": 5, ":": 4, ";": 4, ",": 3}


def leer_guion(ruta):
    for bloque in re.split(r"\n(?=\*\*)", Path(ruta).read_text()):
        m = re.match(r"\*\*([AD]\d+)\b", bloque)
        if not m:
            continue
        lineas = [x for x in bloque.split("\n")[1:] if x and x[0] not in "_*|#("]
        GUION[m.group(1)] = re.sub(r"\s+", " ", re.sub(r"\[.*?\]", "", " ".join(lineas))).strip()


@lru_cache(maxsize=None)
def arranques(toma):
    r = subprocess.run(["ffmpeg", "-i", str(VOZ / f"{toma}.wav"), "-af", "silencedetect=n=-36dB:d=0.18",
                        "-f", "null", "-"], capture_output=True, text=True).stderr
    return [float(x) for x in re.findall(r"silence_end: ([\d.]+)", r)]


@lru_cache(maxsize=None)
def cue(toma, frase):
    txt = GUION[toma]
    i = txt.index(frase)
    peso = lambda s: sum(1 + PAUSA.get(ch, 0) for ch in s)  # noqa: E731
    est = M.duracion(VOZ / f"{toma}.wav") * peso(txt[:i]) / peso(txt)
    if i == 0:
        return 0.0
    if txt[:i].rstrip()[-1] in PAUSA:
        cerca = min(arranques(toma), key=lambda a: abs(a - est), default=est)
        if abs(cerca - est) <= 0.9:
            return cerca
    return est


def c(frase, mas=0.0):
    return cue(ACTUAL, frase) + mas


def toma(clave):
    def deco(f):
        def g(b, t):
            global ACTUAL
            ACTUAL = clave
            f(b, t)
        g.clave = clave
        return g
    return deco


# ---------------------------------------------------------------- piezas
def jugador(b, t, t0, cx, y, pid, nombre, pts, col=BLANCO):
    """Foto + puntos en una tarjeta angosta."""
    if t < t0:
        return
    p = clamp((t - t0) / 0.35)
    pegar(b, tarjeta(300, 250, NAVY2, borde=GRIS), cx, y, p)
    pegar(b, headshot(pid), cx, y - 50, p, back(p))
    pegar(b, sprite_texto(nombre, FB, 28, BLANCO, maxw=270), cx, y + 38, p)
    pegar(b, sprite_texto(pts, FB, 46, col), cx, y + 88, p)


def fichas(b, t, rec, tiempos, y0=760):
    for i, letra in enumerate(rec):
        if t < tiempos[i]:
            continue
        cx, cy = 85 + (i % 8) * 130, y0 + (i // 8) * 180
        p = clamp((t - tiempos[i]) / 0.3)
        pegar(b, M.ficha(letra), cx, cy, clamp(p * 2), back(p))
        pegar(b, sprite_texto(f"J{i + 1}", FR, 26, GRIS), cx, cy + 78, clamp(p * 2))


def rafaga(n, t0, sep):
    return [t0 + i * sep for i in range(n)]


def dato(b, t, t0, cx, y, titulo, valor, col=BLANCO, w=460, h=250, tam=104, borde=None):
    if t < t0:
        return
    pegar(b, tarjeta(w, h, NAVY2, borde=borde or GRIS), cx, y, clamp((t - t0) / 0.3))
    texto(b, t, t0, titulo, FB, 32, GRIS, cx, y - 80, "sube", maxw=w - 40)
    texto(b, t, t0 + 0.12, valor, FB, tam, col, cx, y + 20, "pop", maxw=w - 40)


def frases(b, t, *pares, y=1590):
    """Frases de remate al pie, a la izquierda de la polaroid."""
    for i, (t0, txt, col) in enumerate(pares):
        texto(b, t, t0, txt, FB, 42, col, 400, y + i * 62, "sube", maxw=680)


def marcador_final(b, t, t0, cx, valor, gana):
    contador(b, t, t0, t0 + 0.9, 0, valor, lambda v: f"{v:.1f}", cx, 1100, 112, VERDE if gana else BLANCO)


def duelo(b, t, titulo, izq, der, gana_izq, t_gana, t_izq, t_der, kicker):
    """izq/der = (rid, apodo, equipo, sembrado, puntos)."""
    titulo_seccion(b, t, 0.0, kicker, titulo, BLANCO)
    lado(b, t, 270, *izq[:4], 0.2, t_gana, gana_izq)
    lado(b, t, 810, *der[:4], 0.4, t_gana, not gana_izq)
    vs(b, t, 0.6)
    marcador_final(b, t, t_izq, 270, izq[4], gana_izq)
    marcador_final(b, t, t_der, 810, der[4], not gana_izq)


def apertura(b, t, corte, kicker, llaves, pie):
    """Entrada del Palpitote y luego el tablero de semifinales."""
    if t < corte:
        fin = corte - 0.05
        texto(b, t, 0.0, "Y AHORA…", FB, 52, GRIS, 540, 700, "fade", dur=0.4, hasta=fin)
        texto(b, t, c("¡El Palpitote"), "EL PALPITOTE", FB, 108, ORO, 540, 860, "pop", hasta=fin)
        texto(b, t, c("¡El Palpitote", 0.4), "DEL ESCOTE", FB, 108, ORO, 540, 990, "pop", hasta=fin)
        foto_miroslava(b, t, 0.9, fin, "palpitote", 30, 50, cx=540, cy=1380, rot=-4)
        return
    titulo_seccion(b, t, corte, kicker, "SEMIFINALES", BLANCO)
    for i, (a, na, ra, d, nd, rd) in enumerate(llaves):
        ti = corte + 0.4 + i * 0.35
        if t < ti:
            continue
        y, p = 820 + i * 330, clamp((t - ti) / 0.35)
        pegar(b, tarjeta(980, 290, NAVY2, borde=GRIS), 540, y, p)
        for cx, rid, n, r in ((230, a, na, ra), (850, d, nd, rd)):
            pegar(b, avatar(rid, 150, BLANCO, 6), cx, y - 40, p, back(p))
            pegar(b, sprite_texto(n, FB, 42, BLANCO, maxw=360), cx, y + 68, p)
            pegar(b, sprite_texto(r, FR, 30, GRIS), cx, y + 113, p)
        pegar(b, sprite_texto("VS", FB, 64, ROJO), 540, y - 20, p)
    texto(b, t, c(pie[0]), pie[1], FB, 56, ORO, 540, 1430, "pop")


def semifinal(b, t, kicker, titulo, izq, der, gana_izq, tiempos, h2h, prob, notas=()):
    """izq/der = (rid, apodo, equipo, sembrado, proyección). h2h = (t0, t1, líneas)."""
    ti, td, tv = tiempos
    titulo_seccion(b, t, 0.0, kicker, titulo, BLANCO)
    lado(b, t, 270, *izq[:4], 0.2, tv, gana_izq)
    lado(b, t, 810, *der[:4], 0.4, tv, not gana_izq)
    vs(b, t, 0.6)
    alta = max(izq[4], der[4])
    M.proyeccion(b, t, 270, ti, izq[4], ORO if izq[4] == alta else BLANCO)
    M.proyeccion(b, t, 810, td, der[4], ORO if der[4] == alta else BLANCO)
    for cx, t0, txt, col in notas:
        M.nota(b, t, cx, t0, txt, col)
    veredicto(b, t, tv, *prob)
    t0, t1, lineas = h2h
    if t0 <= t < t1:
        alto = 90 + 70 * len(lineas)
        a = clamp((t - t0) / 0.3) * clamp((t1 - t) / 0.25)
        y0 = 1395 - (0 if len(lineas) == 1 else 10)
        pegar(b, tarjeta(980, alto, NAVY2, borde=ORO, alfa=250), 540, y0, a)
        for i, (jor, marc) in enumerate(lineas):
            y = y0 - alto / 2 + 80 + i * 74
            pegar(b, sprite_texto(jor, FB, 28, GRIS), 170, y, a)
            pegar(b, sprite_texto(marc, FB, 44, BLANCO, maxw=660), 675, y, a)


# ================================================================ GALLAMIJOS
DOC = (8, "DOCTOR", "Matasanos FC", "#1 · 10-4")
CANO = (6, "CANO", "PepeSilvia: Resurrection", "#8 · 8-6")
FRIJOL = (16, "FRIJOL", "Frijolinsky", "#2 · 10-4")
ZENI = (5, "ZENITSU", "Zenitsu", "#7 · 8-6")
GEORGE = (12, "GEORGE", "Fill Up, Rivers", "#3 · 10-4")
GALLA = (4, "GALLAGHER", "Gallagher", "#6 · 9-5")
RORRO = (13, "RORRO", "Los hijos de pooh", "#4 · 9-5")
PYT = (1, "PYTHONS", "Pythons", "#5 · 9-5")


@toma("A2")
def g_doctor(b, t):
    fin = c("El Doctor, ciento")
    duelo(b, t, "DOCTOR vs CANO", DOC + (154.7,), CANO + (130.0,), True, fin, fin, c("el Licenciado, ciento"),
          "CUARTOS DE FINAL · RESULTADO")
    jugador(b, t, c("Treinta y un"), 270, 1330, 9221, "GIBBS", "31.2", VERDE)
    jugador(b, t, c("Y Micah Parsons"), 810, 1330, 7640, "PARSONS", "0.0", ROJO)
    estampar(b, t, fin + 0.9, "LO DIJE", VERDE, 540, 1330, rot=-10, tam=44)
    texto(b, t, c("El Licenciado ya"), "Ya puede ir apelando.", FB, 48, ORO, 400, 1610, "pop", maxw=680)
    foto_miroslava(b, t, 0.4, 99, "medallas-oscar", 25, 53, cx=920, cy=1600, rot=6)


@toma("A3")
def g_zenitsu(b, t):
    fin = c("Ciento cuarenta y uno")
    duelo(b, t, "FRIJOL vs ZENITSU", FRIJOL + (114.0,), ZENI + (141.3,), False, c("¡Ganó Zenitsu!"),
          fin + 0.9, fin, "CUARTOS DE FINAL · RESULTADO")
    jugador(b, t, c("Jonathan Taylor"), 270, 1330, 6813, "J. TAYLOR", "9.6", ROJO)
    texto(b, t, c("para dieciséis"), "11 acarreos · 16 yardas", FR, 32, GRIS, 270, 1485, "sube", maxw=470)
    jugador(b, t, fin + 0.8, 810, 1330, 8134, "SHAKIR", "26.0", VERDE)
    estampar(b, t, c("También se los dije"), "LO DIJE", VERDE, 540, 1330, rot=-10, tam=44)
    confeti(b, t, c("¡Ganó Zenitsu!"), n=50)
    texto(b, t, c("Mi abuelita"), "Mi abuelita corre más.", FB, 46, ORO, 400, 1620, "sube", maxw=680)
    foto_miroslava(b, t, 0.4, 99, "boxeo", 28, 52, cx=920, cy=1610, rot=7)


@toma("A4")
def g_gallagher(b, t):
    fin = c("ciento veintiséis")
    duelo(b, t, "GEORGE vs GALLAGHER", GEORGE + (117.4,), GALLA + (126.2,), False, c("y ganó Gallagher"),
          fin + 0.9, fin, "CUARTOS DE FINAL · RESULTADO")
    estampar(b, t, c("Aquí sí me falló", 0.5), "ME EQUIVOQUÉ", ROJO, 540, 1230, rot=-6, tam=50, hasta=c("¡Y lo llenó!"))
    t0 = c("¡Y lo llenó!")
    for i, (pid, n, pts) in enumerate(((13363, "BAILEY", "1.5"), (8659, "LANDMAN", "4.0"),
                                       (13371, "THIENEMAN", "7.5"))):
        jugador(b, t, t0 + i * 0.25, 210 + i * 330, 1340, pid, n, pts, VERDE)
    texto(b, t, c("Sus tres defensivos"), "SUS 3 DEFENSIVOS: 13.0", FB, 50, ORO, 390, 1535, "pop", maxw=700)
    texto(b, t, c("y ganó por nueve"), "Ganó por 8.8", FB, 44, BLANCO, 390, 1610, "sube")
    foto_miroslava(b, t, 0.4, 99, "salado", 28, 50, cx=930, cy=1640, rot=6)


@toma("A5")
def g_rorro(b, t):
    fin = c("Rorro: ciento")
    duelo(b, t, "RORRO vs PYTHONS", RORRO + (196.5,), PYT + (141.6,), True, fin, fin,
          c("Pythons hizo"), "CUARTOS · EL PLATO FUERTE")
    t1 = c("¡Cincuenta y cinco")
    texto(b, t, c("la tercera mejor"), "3ª mejor marca de la jornada", FR, 34, GRIS, 810, 1185, "sube", maxw=480)
    for i, (pid, n, pts) in enumerate(((11560, "C. WILLIAMS", "33.5"), (8151, "K. WALKER", "25.8"),
                                       (9756, "ADDISON", "23.6"))):
        jugador(b, t, fin + 0.7 + i * 0.25, 210 + i * 330, 1350, pid, n, pts, VERDE)
    estampar(b, t, t1, "+55", ORO, 540, 1000, rot=-8, tam=64)
    texto(b, t, c("Con moño"), "Con moño, con tarjeta…", FB, 42, BLANCO, 390, 1550, "sube", maxw=690)
    texto(b, t, c("y sin ticket"), "y sin ticket de cambio.", FB, 42, ORO, 390, 1620, "sube", maxw=690)
    foto_miroslava(b, t, 0.4, 99, "navidad", 25, 50, cx=930, cy=1640, rot=7)


@toma("A6")
def g_vivos(b, t):
    titulo_seccion(b, t, 0.0, "EL ESCOTE EN CUARTOS", "3 DE 4", ORO)
    for i, (r, ok) in enumerate(((8, 1), (5, 1), (12, 0), (13, 1))):
        ti = 0.4 + i * 0.25
        if t < ti:
            continue
        p = clamp((t - ti) / 0.3)
        pegar(b, avatar(r, 130, VERDE if ok else ROJO, 9, not ok), 180 + i * 240, 700, p, back(p))
    for i, (frase, nom, vivos, tot, col) in enumerate((
            ("Dos Sin Bandera", "LOS SIN BANDERA", (8, 5), 5, VERDE),
            ("Un Mijo", "LOS MIJOS", (13,), 4, ORO),
            ("Y un Gallagher", "LOS GALLAGHERS", (4,), 9, ROJO))):
        t0 = c(frase)
        if t < t0:
            continue
        y, p = 920 + i * 215, clamp((t - t0) / 0.3)
        pegar(b, tarjeta(1000, 190, NAVY2, borde=col), 540, y, p)
        texto(b, t, t0, nom, FB, 46, col, 300, y - 30, "izq", maxw=460)
        texto(b, t, t0 + 0.2, f"{len(vivos)} de {tot} siguen vivos", FR, 34, GRIS, 300, y + 35, "sube")
        for k, r in enumerate(vivos):
            pegar(b, avatar(r, 130, BLANCO, 6), 900 - k * 170, y, p, back(p))
    texto(b, t, c("Cuídenlo mucho"), "Ya no hay refacciones.", FB, 48, ORO, 390, 1610, "sube", maxw=690)
    foto_miroslava(b, t, c("Y un Gallagher"), 99, "guerra-trinchera", 30, 50, cx=940, cy=1630, rot=6)


@toma("A7")
def g_apertura(b, t):
    apertura(b, t, c("Semifinales"), "EL PALPITOTE · SEMANA 16",
             [(8, "DOCTOR", "#1 · 10-4", 13, "RORRO", "#4 · 9-5"),
              (4, "GALLAGHER", "#6 · 9-5", 5, "ZENITSU", "#7 · 8-6")],
             ("con la alineación", "SU ALINEACIÓN PERFECTA"))


@toma("A8")
def g_semi1(b, t):
    tv = c("Veredicto: Rorro")
    semifinal(b, t, "SEMIFINAL · #1 vs #4", "DOCTOR vs RORRO", DOC + (146.0,), RORRO + (135.2,), False,
              (c("el Doctor proyecta"), c("y Rorro, ciento"), tv),
              (c("Pero en la jornada seis"), tv - 0.1, [("JORNADA 6", "RORRO 153.0 – DOCTOR 87.4")]),
              ("RORRO", "Contra la proyección: Doctor 59 % · Rorro 41 %"))
    frases(b, t, (c("La proyección sabe"), "La proyección sabe de números…", GRIS),
           (c("el escote sabe"), "el escote sabe de hombres.", ORO))
    foto_miroslava(b, t, 0.4, 99, "palpitote-tarot", 30, 50, cx=940, cy=1690, rot=6)


@toma("A9")
def g_semi2(b, t):
    tv = c("Veredicto: Zenitsu")
    semifinal(b, t, "SEMIFINAL · #6 vs #7", "GALLAGHER vs ZENITSU", GALLA + (126.0,), ZENI + (125.1,), False,
              (c("Ciento veintiséis"), c("contra ciento veinticinco"), tv),
              (c("Pero en la jornada diez"), tv - 0.1, [("JORNADA 10", "ZENITSU 179.2 – GALLAGHER 122.1")]),
              ("ZENITSU", "Un volado: Gallagher 51 % · Zenitsu 49 %"),
              ((270, c("¡un punto!"), "Tuten en duda; sin él: 118.4", GRIS),))
    frases(b, t, (c("Aunque Gallagher"), "Gallagher ya me falló una vez…", GRIS), (c("cuidado"), "cuidado.", ORO))
    foto_miroslava(b, t, 0.4, 99, "palpitote", 30, 50, cx=940, cy=1690, rot=-6)


# ================================================================ DINASTÍA
CAIDOS_D = [
    (7, "GALLAGHER", "9-6", "Tenía a Gibbs: 389.1 puntos. Ni así", "SE LA COME"),
    (3, "LAVIBORADELAMAR", "8-7", "Ganó las 2 últimas. Ya para qué", "TRAGASABLES"),
    (4, "LA DINASTÍA DE PITONES", "6-9", "Cerró con la casilla de defensa vacía", "PULERIFLES"),
    (11, "MAYAGOITIAS", "6-9", "Judkins, titular en 0. Dos jornadas seguidas", "PENDEJO"),
    (9, "LOS HIJOS DE POOH", "6-9", "Arrancó 0-6. Se despertó tarde", "MECO"),
    (1, "BRONCOS LOCOS", "6-9", "El campeón cerró con 71.6", "DESTRONADO"),
    (8, "PAN OCHA CRUZ", "5-9-1", "7 derrotas seguidas y un empate", "MOMIA"),
    (5, "SAME OLD JETS", "0-15", "15 domingos. 15 derrotas", "VIRGEN"),
]
DAVE = (10, "DAVE", "King in the North", "#1 · 12-3")
DONA = (6, "LA DONA", "Aquiles Brinco", "#3 · 10-5")
RUL = (12, "RUL", "Dinastía Lombardi", "#2 · 11-4")
BEBE = (2, "EL BEBÉ", "House RW", "#4 · 10-4-1")


@toma("D2")
def d_puente(b, t):
    corte = c("Ahora sí")
    texto(b, t, 0.0, "Ya, ya…", FB, 72, BLANCO, 540, 760, "fade", dur=0.4, hasta=corte - 0.1)
    texto(b, t, c("suénense"), "suénense", FR, 50, GRIS, 540, 860, "sube", hasta=corte - 0.1)
    texto(b, t, corte, "AHORA SÍ", FB, 46, GRIS, 540, 420, "der")
    texto(b, t, corte + 0.5, "EL RECAP DE LA DINASTÍA", FB, 78, BLANCO, 540, 520, "pop", maxw=1000)
    for i, (f, txt, col) in enumerate((("Quién reinó", "QUIÉN REINÓ", BLANCO),
                                       ("quién cargó", "QUIÉN CARGÓ LA LIGA", BLANCO),
                                       ("quién se desinfló", "QUIÉN SE DESINFLÓ", BLANCO),
                                       ("y cómo terminó", "Y CÓMO TERMINÓ LA GUERRA", ORO))):
        ti = c(f)
        if t < ti:
            continue
        y = 740 + i * 185
        pegar(b, tarjeta(860, 150, NAVY2, borde=col if col == ORO else GRIS), 540, y, clamp((t - ti) / 0.3))
        texto(b, t, ti, txt, FB, 52, col, 540, y, "izq", maxw=800)
    foto_miroslava(b, t, 0.4, 99, "redaccion", 30, 50, cx=900, cy=1620, rot=-6)


@toma("D3")
def d_rey(b, t):
    titulo_seccion(b, t, 0.0, "TEMPORADA REGULAR 2026", "EL REY DE LA DINASTÍA", BLANCO)
    if t >= 1.0:
        p = clamp((t - 1.0) / 0.4)
        pegar(b, avatar(10, 250, ORO, 10), 540, 760, p, back(p))
    texto(b, t, 1.4, "KING IN THE NORTH", FB, 80, ORO, 540, 950, "der")
    t1 = c("¡Doce y tres")
    dato(b, t, t1, 290, 1140, "RÉCORD", "12-3", VERDE, tam=120)
    dato(b, t, c("y cerró con"), 790, 1140, "PARA CERRAR", "6 AL HILO", BLANCO, tam=76)
    estampar(b, t, c("en primer lugar"), "EL MÁS SALADO: 1º", ORO, 470, 1370, rot=-6, tam=58)
    texto(b, t, c("En septiembre"), "La proyección en septiembre: 9º", FR, 40, GRIS, 390, 1510, "sube", maxw=690)
    texto(b, t, c("Se ve que la sal"), "La sal también conserva.", FB, 46, BLANCO, 390, 1600, "sube", maxw=690)
    foto_miroslava(b, t, 0.6, 99, "podio", 22, 50, cx=930, cy=1610, rot=7)


@toma("D4")
def d_mvp(b, t):
    titulo_seccion(b, t, 0.0, "LOS QUE CARGARON LA LIGA", "JUGADORES MÁS VALIOSOS", BLANCO)
    M.barra(b, t, c("Jahmyr Gibbs"), 0, 9221, "JAHMYR GIBBS", 389.1, "para Gallagher · 9-6", 390.0)
    M.barra(b, t, c("Jaxon Smith"), 1, 9488, "JAXON SMITH-NJIGBA", 364.8, "para Rul · Dinastía Lombardi · 11-4", 390.0)
    M.barra(b, t, c("Y Josh Allen"), 2, 4984, "JOSH ALLEN", 329.1, "para Dave · King in the North · 12-3", 390.0)
    estampar(b, t, c("y es el único"), "GALLAGHER: FUERA", ROJO, 400, 1490, rot=-7, tam=56)
    texto(b, t, c("Eso también"), "Eso también es un talento.", FB, 42, ORO, 390, 1640, "sube", maxw=680)
    foto_miroslava(b, t, 0.3, 99, "medallas-oscar", 25, 53, cx=930, cy=1600, rot=-6)


@toma("D5")
def d_dona(b, t):
    titulo_seccion(b, t, 0.0, "LA TELENOVELA DEL AÑO", "LA DONA", ORO)
    ti = (rafaga(7, c("Empezó siete"), 0.13) + rafaga(3, c("llegó a nueve"), 0.2)
          + rafaga(4, c("¡y perdió cuatro"), 0.25) + [c("y acabó sudando")])
    fichas(b, t, "WWWWWWWLWWLLLLW", ti)
    n = sum(1 for x in ti if t >= x)
    if n:
        pegar(b, sprite_texto(M.marcador("WWWWWWWLWWLLLLW", n), FB, 140, VERDE if n <= 10 else ROJO), 540, 1160)
    texto(b, t, c("Nadie metió"), "2,185.9 PUNTOS: Nº 1 DE LA LIGA", FB, 52, BLANCO, 540, 1300, "pop")
    texto(b, t, c("y acabó sudando"), "Jornada 15: 121.2 – 113.1 al Faraón", FR, 40, GRIS, 540, 1385, "sube")
    estampar(b, t, c("se aventó"), "SE AVENTÓ", ORO, 420, 1590, rot=-7, tam=68)
    foto_miroslava(b, t, 0.3, 99, "elevador", 30, 50, cx=930, cy=1610, rot=7)


@toma("D6")
def d_rorro(b, t):
    titulo_seccion(b, t, 0.0, "AL REVÉS", "RORRO", BLANCO)
    ti = rafaga(6, c("arrancó cero"), 0.17) + rafaga(9, c("y luego ganó"), 0.17)
    fichas(b, t, "LLLLLLWWLWWLWWL", ti)
    n = sum(1 for x in ti if t >= x)
    if n:
        pegar(b, sprite_texto(M.marcador("LLLLLLWWLWWLWWL", n), FB, 140, ROJO if n <= 6 else VERDE), 540, 1160)
    texto(b, t, c("y luego ganó", 0.6), "6 DE LAS ÚLTIMAS 9", FB, 56, VERDE, 540, 1310, "pop")
    texto(b, t, c("Llegó a la fiesta"), "Llegó a la fiesta…", FB, 46, GRIS, 390, 1530, "sube", maxw=680)
    texto(b, t, c("cuando ya"), "cuando ya estaban trapeando.", FB, 44, ORO, 390, 1610, "sube", maxw=690)
    foto_miroslava(b, t, 0.3, 99, "final-sofa", 30, 50, cx=930, cy=1610, rot=-6)


@toma("D7")
def d_campeon(b, t):
    titulo_seccion(b, t, 0.0, "¿Y EL CAMPEÓN?", "BRONCOS LOCOS", BLANCO)
    t1, t2 = c("setenta y dos"), c("contra ciento noventa")
    lado(b, t, 270, 1, "AMARANTE", "Campeón vigente", "10º · 6-9", 0.4, t2, False)
    lado(b, t, 810, 10, "DAVE", "King in the North", "#1 · 12-3", t2 - 0.2, t2, True)
    vs(b, t, t2)
    contador(b, t, t1, t1 + 0.8, 0, 71.6, lambda v: f"{v:.1f}", 270, 1110, 112, ROJO)
    contador(b, t, t2, t2 + 0.9, 0, 191.7, lambda v: f"{v:.1f}", 810, 1110, 112, VERDE)
    texto(b, t, c("¡Ciento veinte"), "+120.1", FB, 130, ORO, 540, 1290, "pop")
    texto(b, t, c("La paliza"), "LA PALIZA MÁS GRANDE DEL AÑO", FB, 44, BLANCO, 540, 1400, "sube")
    texto(b, t, c("la dejó en"), "La dejó en recepción,", FB, 46, BLANCO, 390, 1540, "sube", maxw=680)
    texto(b, t, c("con todo y"), "con todo y llaves.", FB, 46, ORO, 390, 1612, "sube", maxw=680)
    foto_miroslava(b, t, 0.3, 99, "muerto", 32, 56, cx=930, cy=1610, rot=7)


@toma("D8")
def d_comisionado(b, t):
    titulo_seccion(b, t, 0.0, "EL PARTIDO DEL COMISIONADO", "EL BEBÉ vs EL FARAÓN", BLANCO)
    lado(b, t, 270, 2, "EL BEBÉ", "House RW", "comisionado", 0.2, 99, True)
    lado(b, t, 810, 8, "EL FARAÓN", "Pan Ocha Cruz", "11º · 5-9-1", 0.4, 99, True)
    vs(b, t, 0.6)
    for i, (f, jor, marc, col) in enumerate((("La primera", "JORNADA 1", "120.76 – 121.36", BLANCO),
                                             ("La segunda", "JORNADA 12", "124.54 – 124.54", ORO))):
        t0 = c(f)
        if t < t0:
            continue
        y = 1130 + i * 190
        pegar(b, tarjeta(900, 165, NAVY2, borde=GRIS if i == 0 else ORO), 540, y, clamp((t - t0) / 0.3))
        texto(b, t, t0, jor, FB, 32, GRIS, 540, y - 45, "sube")
        texto(b, t, t0 + 0.5, marc, FB, 68, col, 540, y + 22, "pop")
    estampar(b, t, c("El único empate"), "EL ÚNICO EMPATE DEL AÑO", ORO, 400, 1500, rot=-5, tam=38)
    texto(b, t, c("Qué raro"), "Qué raro, ¿no?", FB, 56, BLANCO, 390, 1630, "sube")
    foto_miroslava(b, t, 0.3, 99, "exclusiva", 28, 50, cx=930, cy=1610, rot=6)


@toma("D9")
def d_guerra(b, t):
    M.BANDOS = [
        ("LOS GALLAGHERS", "48-26", 48.5 / 75, 3, 5, VERDE, c("La ganaron"), c("cuarenta y ocho"), c("y metieron tres")),
        ("LOS MIJOS", "35-39", 35.5 / 75, 1, 5, ORO, c("Los Mijos"), c("treinta y cinco"), c("nomás entró")),
        ("LOS SIN BANDERA", "6-24", 6 / 30, 0, 2, ROJO, c("¿Y los Sin"), c("Seis y veinticuatro"), c("Seis y veinticuatro", 0.6)),
    ]
    titulo_seccion(b, t, 0.0, "TEMPORADA REGULAR", "LA GUERRA DE BANDOS", BLANCO)
    d = M.ImageDraw.Draw(b)
    for i, (nom, rec, pct, vivos, total, col, tf, tr, tp) in enumerate(M.BANDOS):
        if t < tf:
            continue
        y = 700 + i * 250
        pegar(b, tarjeta(1000, 220, NAVY2, borde=col), 540, y + 40, clamp((t - tf) / 0.3))
        texto(b, t, tf, nom, FB, 50, col, 330, y - 10, "izq", maxw=520)
        texto(b, t, tr, rec, FB, 84, BLANCO, 850, y + 10, "pop")
        texto(b, t, tr + 0.2, f"{round(pct * 100)} % ganados" + ("" if i == 2 else " · 1 empate"),
              FR, 26, GRIS, 840, y + 82, "sube")
        if t < tp:
            continue
        for k in range(total):
            if t >= tp + k * 0.1:
                cx = 80 + k * 56
                d.ellipse((cx - 20, y + 50, cx + 20, y + 90), fill=(col if k < vivos else (70, 80, 100)) + (255,))
        spr = sprite_texto(f"{vivos} de {total} en playoffs", FR, 30, GRIS)
        pegar(b, spr, 60 + spr.width / 2, y + 122)
    estampar(b, t, c("Contra los Gallas"), "CONTRA LOS GALLAS: 1-14", ROJO, 400, 1500, rot=-4, tam=38)
    texto(b, t, c("eso es voluntariado"), "Voluntariado.", FB, 60, ORO, 390, 1640, "pop")
    foto_miroslava(b, t, c("¿Y los Sin"), 99, "guerra-trinchera", 30, 50, cx=940, cy=1620, rot=7)


@toma("D10")
def d_apertura(b, t):
    apertura(b, t, c("Semifinales"), "EL PALPITOTE · SEMANA 16",
             [(10, "DAVE", "#1 · 12-3", 6, "LA DONA", "#3 · 10-5"),
              (12, "RUL", "#2 · 11-4", 2, "EL BEBÉ", "#4 · 10-4-1")],
             ("y dos boletos", "2 BOLETOS A LA FINAL"))


@toma("D11")
def d_semi1(b, t):
    tv = c("Veredicto: Dave")
    semifinal(b, t, "SEMIFINAL · #1 vs #3", "DAVE vs LA DONA", DAVE + (141.3,), DONA + (148.0,), True,
              (c("Dave, ciento cuarenta"), c("La Dona proyecta"), tv),
              (c("Este año van"), c("La Dona proyecta") - 0.1,
               [("JORNADA 1", "DAVE 142.9 – LA DONA 205.2"), ("JORNADA 12", "DAVE 148.5 – LA DONA 107.2")]),
              ("DAVE", "Contra la proyección: La Dona 57 % · Dave 43 %"),
              ((810, c("la más alta"), "la más alta de los 4", ORO),
               (270, c("Dave, ciento cuarenta", 0.8), "Tate en duda (tobillo)", GRIS)))
    frases(b, t, (c("el escote le va"), "El escote le va al hijo.", ORO),
           (c("¿La sorpresa?"), "¿Sorpresa? La rodilla de Bijan.", GRIS))
    foto_miroslava(b, t, 0.4, 99, "palpitote-tarot", 30, 50, cx=940, cy=1690, rot=6)


@toma("D12")
def d_semi2(b, t):
    tv = c("Veredicto: el Bebé")
    semifinal(b, t, "SEMIFINAL · #2 vs #4", "RUL vs EL BEBÉ", RUL + (142.1,), BEBE + (144.5,), False,
              (c("Ciento cuarenta y dos"), c("contra ciento cuarenta"), tv),
              (c("En la jornada ocho"), tv - 0.1, [("JORNADA 8", "EL BEBÉ 146.5 – RUL 133.6")]),
              ("EL BEBÉ", "Un volado: el Bebé 53 % · Rul 47 %"),
              ((270, c("un volado"), "Watson en duda; sin él: 135.8", GRIS),))
    frases(b, t, (c("Lleva tres"), "3 seguidas… y tiempo extra.", ORO),
           (c("¿La sorpresa?"), "¿Sorpresa? Smith-Njigba.", GRIS))
    foto_miroslava(b, t, 0.4, 99, "palpitote", 30, 50, cx=940, cy=1690, rot=-6)


CORTE_A1 = 4.05   # segundo de cA1.mp4 donde entra la gráfica (antes del brinco de Wan)


def entrada(b, t):
    """Los 8 de cuartos; t = segundos del clip A1 (tiempos medidos con silencedetect)."""
    ocho, cuatro, otros, danos = 5.1, 6.66, 8.1, 9.69
    titulo = "ENTRARON OCHO" if t < cuatro - 0.1 else "QUEDAN CUATRO"
    texto(b, t, CORTE_A1, "CUARTOS DE FINAL", FB, 46, GRIS, 540, 420, "fade", maxw=1000)
    texto(b, t, ocho if t < cuatro - 0.1 else cuatro - 0.1, titulo, FB, 92,
          BLANCO if t < cuatro - 0.1 else ORO, 540, 520, "pop", maxw=1000)
    duelos = ((DOC, CANO), (FRIJOL, ZENI), (GEORGE, GALLA), (RORRO, PYT))
    vivos = {8, 5, 4, 13}
    for col, par in enumerate(duelos):
        for fila, (rid, nom, _, _) in enumerate(par):
            i = col * 2 + fila
            ti = CORTE_A1 + 0.35 + i * 0.13
            if t < ti:
                continue
            p, cx, cy = clamp((t - ti) / 0.35), 150 + col * 260, 800 + fila * 330
            fuera = rid not in vivos and t >= cuatro + 0.1 * i
            gana = rid in vivos and t >= cuatro + 0.1 * i
            pegar(b, avatar(rid, 190, ORO if gana else GRIS if fuera else BLANCO, 8, fuera), cx, cy, p, back(p))
            pegar(b, sprite_texto(nom, FB, 32, GRIS if fuera else BLANCO, maxw=240), cx, cy + 135, p)
            if rid not in vivos:
                estampar(b, t, otros + col * 0.18, "FUERA", ROJO, cx, cy + 20, rot=-10, tam=40)
    texto(b, t, danos, "El recuento de los daños", FB, 58, ORO, 540, 1395, "sube")
    foto_miroslava(b, t, ocho, 99, "guerra-trinchera", 30, 50, cx=540, cy=1620, rot=-4)


def main_entrada():
    d = Path(sys.argv[2])
    M.ASSETS = d / "assets"
    cuadro = lambda t: (lambda b: (entrada(b, t), b.convert("RGB"))[1])(M.fondo(t))  # noqa: E731
    if len(sys.argv) > 3:
        for s in sys.argv[3].split(","):
            cuadro(float(s)).save(d / f"prueba-e{s}.jpg", quality=85)
        return
    n, xf = int((M.duracion(d / "cA1.mp4") - CORTE_A1) * M.FPS), 0.3
    ff = subprocess.Popen(
        ["ffmpeg", "-v", "error", "-y", "-i", str(d / "cA1.mp4"), "-f", "rawvideo", "-pix_fmt", "rgb24",
         "-s", f"{M.W}x{M.H}", "-r", str(M.FPS), "-i", "-", "-filter_complex",
         f"[0:v]trim=0:{CORTE_A1 + xf},setpts=PTS-STARTPTS,fps={M.FPS},format=yuv420p,settb=AVTB[a];"
         f"[1:v]format=yuv420p,settb=AVTB[b];[a][b]xfade=transition=fade:duration={xf}:offset={CORTE_A1}[v]",
         "-map", "[v]", "-map", "0:a", "-c:v", "libx264", "-crf", "17", "-pix_fmt", "yuv420p",
         "-c:a", "copy", str(d / "cA1b.mp4")], stdin=subprocess.PIPE)
    for i in range(n):
        ff.stdin.write(cuadro(CORTE_A1 + i / M.FPS).tobytes())
    ff.stdin.close()
    if ff.wait():
        sys.exit("ffmpeg falló")
    print(f"[entrada] {d / 'cA1b.mp4'}")


VIDEOS = {
    "gallamijos": ([], [g_doctor, g_zenitsu, g_gallagher, g_rorro, g_vivos, g_apertura, g_semi1, g_semi2]),
    "dynasty": (CAIDOS_D, [d_puente, d_rey, d_mvp, d_dona, d_rorro, d_campeon, d_comisionado, d_guerra,
                           d_apertura, d_semi1, d_semi2]),
}


def main():
    global VOZ
    if sys.argv[1] == "entrada":
        return main_entrada()
    liga, d, guion = sys.argv[1], Path(sys.argv[2]), sys.argv[3]
    leer_guion(guion)
    VOZ = d / "voz2" / "n"
    M.CAIDOS, escenas = VIDEOS[liga]
    M.CAIDO_POS0 = 5
    M.CAIDO_FIN = M.CAIDO_T0 + len(M.CAIDOS) * M.CAIDO_PASO
    M.CAIDOS_DUR = M.CAIDO_FIN + 2.0
    M.TOMAS = [(f.clave, f.clave) for f in escenas]
    M.FUNC = {"caidos": M.escena_caidos, **{f.clave: f for f in escenas}}
    sys.argv = [sys.argv[0], str(d)] + sys.argv[4:5]
    M.main()


if __name__ == "__main__":
    main()
