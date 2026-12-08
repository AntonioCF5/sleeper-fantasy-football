#!/usr/bin/env python3
"""Escenarios de clasificación a playoffs por liga (cualquier liga de config.json).

Para las semanas de temporada regular que faltan (semana actual hasta
playoff_week_start-1) lee el calendario de Sleeper, proyecta a cada equipo con
su lineup ÓPTIMO bajo el scoring exacto de la liga (proyecciones semanales
re-scoreadas, IDP incluido) y corre:

1. **Montecarlo** (score ~ Normal(proy, SD)) → % de clasificar, % de cada
   seed, % de clasificar SI GANA / SI PIERDE su partido de la semana actual,
   y el "apalancamiento" de cada partido (cuánto se mueve la lista por él).
2. **Enumeración exacta** de todos los resultados W/L posibles → quién ya
   amarró, quién ya está eliminado, y quién amarra ganando / muere perdiendo
   pase lo que pase en los demás partidos. El desempate (puntos a favor, el
   default de Sleeper con playoff_seed_type 0) se trata de forma adversa:
   un empate de récord solo cuenta como seguro si la brecha de puntos es
   mayor que PF_SWING por semana restante.

Uso: python3 scripts/playoff_scenarios.py [nombre-o-id-de-liga ...] [--sims N] [--sd S]
Sin argumentos corre las ligas del Destape (Gallamijos League y Dynasty).
Escribe reports/<season>/roast/playoffs-<slug>-<fecha>.md e imprime.
"""
import argparse
import itertools
import json
import os
import random
import sys
from datetime import datetime, timezone

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from sleeper import analysis, api, scoring  # noqa: E402

PF_SWING = 150.0   # brecha de puntos que una semana NO puede cerrar (adverso)
ALL_POS = ("QB", "RB", "WR", "TE", "K", "DEF", "DL", "LB", "DB")


def _slug(name):
    return "gallamijos" if name == "Gallamijos League" else (
        "dynasty" if name == "Gallamijos Dynasty" else
        "".join(c.lower() if c.isalnum() else "-" for c in name).strip("-"))


def team_week_projection(roster, league, players, proj):
    lineup, _ = analysis.optimal_lineup(roster.get("players") or [],
                                        league["roster_positions"], players, proj)
    return sum(p for _, _, p in lineup)


def rank_order(teams, wins, pf):
    return sorted(teams, key=lambda t: (-wins[t], -pf[t]))


def run(league_id, season, sims, sd, players):
    league = api.get_league(league_id)
    st = league["settings"]
    n_po = st["playoff_teams"]
    first_po = st["playoff_week_start"]
    state = api.get_state() if hasattr(api, "get_state") else {}
    cur = int(st.get("last_scored_leg") or state.get("leg") or 1) + 1
    weeks = list(range(cur, first_po))
    users = {u["user_id"]: u for u in api.get_league_users(league_id)}
    rosters = api.get_rosters(league_id)
    name = {}
    wins0, pf0, rec = {}, {}, {}
    for r in rosters:
        u = users.get(r.get("owner_id"), {})
        rid = r["roster_id"]
        name[rid] = u.get("display_name", str(rid))
        s = r.get("settings", {})
        wins0[rid] = s.get("wins", 0) + 0.5 * s.get("ties", 0)
        pf0[rid] = s.get("fpts", 0) + s.get("fpts_decimal", 0) / 100.0
        rec[rid] = f"{s.get('wins', 0)}-{s.get('losses', 0)}" + (f"-{s['ties']}" if s.get("ties") else "")
    teams = list(name)
    by_rid = {r["roster_id"]: r for r in rosters}

    # calendario + proyección por semana
    sched = {}   # week -> [(a, b)]
    mu = {}      # (week, rid) -> proy
    for wk in weeks:
        raw = api.get_week_projections(season, wk, positions=ALL_POS)
        proj = {r["player_id"]: scoring.score_stat_line(r.get("stats") or {}, league["scoring_settings"])
                for r in raw if r.get("player_id")}
        pairs = {}
        for m in api.get_matchups(league_id, wk) or []:
            pairs.setdefault(m.get("matchup_id"), []).append(m["roster_id"])
        sched[wk] = [tuple(v) for k, v in pairs.items() if k is not None and len(v) == 2]
        for rid in teams:
            mu[(wk, rid)] = team_week_projection(by_rid[rid], league, players, proj)

    # ---------- Montecarlo ----------
    rng = random.Random(20261208)
    made = {t: 0 for t in teams}
    seed_ct = {t: [0] * (n_po + 1) for t in teams}
    cond = {t: {"W": [0, 0], "L": [0, 0]} for t in teams}   # [made, n]
    game_lev = {}
    wk0 = weeks[0] if weeks else None
    opp0 = {}
    if wk0:
        for a, b in sched[wk0]:
            opp0[a], opp0[b] = b, a
    for _ in range(sims):
        w = dict(wins0)
        pf = dict(pf0)
        res0 = {}
        for wk in weeks:
            sc = {t: max(0.0, rng.gauss(mu[(wk, t)], sd)) for t in teams}
            for t in teams:
                pf[t] += sc[t]
            for a, b in sched[wk]:
                win = a if sc[a] > sc[b] else b
                w[win] += 1
                if wk == wk0:
                    res0[a] = "W" if win == a else "L"
                    res0[b] = "W" if win == b else "L"
        order = rank_order(teams, w, pf)
        top = set(order[:n_po])
        for i, t in enumerate(order[:n_po]):
            seed_ct[t][i + 1] += 1
        for t in teams:
            if t in top:
                made[t] += 1
            if t in res0:
                c = cond[t][res0[t]]
                c[1] += 1
                c[0] += t in top
    pct = {t: 100.0 * made[t] / sims for t in teams}

    def cpct(t, k):
        m, n = cond[t][k]
        return 100.0 * m / n if n else float("nan")

    # ---------- Enumeración exacta (adversa en desempates) ----------
    games = [(wk, a, b) for wk in weeks for a, b in sched[wk]]
    rw = len(weeks)

    def status(t, w):
        """'in' seguro, 'out' seguro o '?' para el equipo t con victorias w."""
        above_sure = below_sure = 0
        for u in teams:
            if u == t:
                continue
            if w[u] > w[t]:
                above_sure += 1
            elif w[u] < w[t]:
                below_sure += 1
            else:
                gap = pf0[t] - pf0[u]
                if gap > PF_SWING * rw:
                    below_sure += 1
                elif gap < -PF_SWING * rw:
                    above_sure += 1
        if above_sure >= n_po:
            return "out"
        if (len(teams) - 1 - below_sure) < n_po:
            return "in"
        return "?"

    always_in = {t: True for t in teams}
    always_out = {t: True for t in teams}
    win_in = {t: True for t in teams}      # gana su partido de wk0 → adentro pase lo que pase
    lose_out = {t: True for t in teams}    # pierde su partido de wk0 → afuera pase lo que pase
    can_in = {t: False for t in teams}
    if len(games) > 20:
        raise SystemExit("demasiados partidos para enumerar")
    for outcome in itertools.product((0, 1), repeat=len(games)):
        w = dict(wins0)
        r0 = {}
        for (wk, a, b), o in zip(games, outcome):
            win = a if o == 0 else b
            w[win] += 1
            if wk == wk0:
                r0[a] = "W" if win == a else "L"
                r0[b] = "W" if win == b else "L"
        for t in teams:
            s = status(t, w)
            if s != "in":
                always_in[t] = False
                if r0.get(t) == "W":
                    win_in[t] = False
            if s != "out":
                always_out[t] = False
                can_in[t] = True
                if r0.get(t) == "L":
                    lose_out[t] = False

    # ---------- Reporte ----------
    order_now = rank_order(teams, wins0, pf0)
    out = [f"# ESCENARIOS DE PLAYOFFS — {league['name']} — {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%MZ')}",
           "",
           f"Clasifican **{n_po}** de {len(teams)}. Playoffs desde la semana {first_po}. "
           f"Semanas de temporada regular por jugar: {', '.join(map(str, weeks)) or 'ninguna'}. "
           "Desempate de Sleeper (playoff_seed_type 0): récord, luego PUNTOS A FAVOR.",
           f"Montecarlo: {sims:,} simulaciones, score ~ Normal(proyección del lineup óptimo con el scoring de la liga, SD {sd:.0f}).",
           ""]
    out.append("## Tabla y probabilidades")
    out.append("| # | Manager | Récord | PF | Proy " + "/".join(f"S{w}" for w in weeks) +
               " | % playoffs | si GANA | si PIERDE | Estado exacto |")
    out.append("|---|---|---|---|---|---|---|---|---|")
    for i, t in enumerate(order_now, 1):
        if always_in[t]:
            est = "✅ CLASIFICADO"
        elif always_out[t]:
            est = "❌ ELIMINADO"
        else:
            bits = []
            if win_in[t]:
                bits.append("gana y amarra")
            if lose_out[t]:
                bits.append("pierde y muere")
            est = "; ".join(bits) or "depende de otros / puntos"
        prj = "/".join(f"{mu[(w, t)]:.1f}" for w in weeks)
        out.append(f"| {i} | {name[t]} | {rec[t]} | {pf0[t]:.1f} | {prj} | {pct[t]:.1f}% | "
                   f"{cpct(t, 'W'):.0f}% | {cpct(t, 'L'):.0f}% | {est} |")
        if i == n_po:
            out.append("| — | **— línea de corte —** | | | | | | | |")
    out.append("")
    out.append("## Distribución de seeds (%)")
    out.append("| Manager | " + " | ".join(f"#{k}" for k in range(1, n_po + 1)) + " |")
    out.append("|---|" + "---|" * n_po)
    for t in order_now:
        if pct[t] < 0.05:
            continue
        out.append(f"| {name[t]} | " + " | ".join(f"{100.0 * seed_ct[t][k] / sims:.0f}" for k in range(1, n_po + 1)) + " |")
    out.append("")
    if wk0:
        out.append(f"## Partidos de la semana {wk0}, ordenados por cuánto mueven la lista")
        out.append("*Apalancamiento = (% si gana − % si pierde) del equipo A + lo mismo del B. "
                   "Prob. de ganar = Normal con la diferencia de proyecciones.*")
        rows = []
        from math import erf, sqrt
        for a, b in sched[wk0]:
            lev = (cpct(a, "W") - cpct(a, "L")) + (cpct(b, "W") - cpct(b, "L"))
            d = mu[(wk0, a)] - mu[(wk0, b)]
            pa = 0.5 * (1 + erf(d / (sd * sqrt(2)) / 1.0))
            rows.append((lev, a, b, pa))
        rows.sort(key=lambda x: -x[0])
        for lev, a, b, pa in rows:
            out.append(f"- **{name[a]}** ({rec[a]}, {pct[a]:.0f}%) vs **{name[b]}** ({rec[b]}, {pct[b]:.0f}%) — "
                       f"proy {mu[(wk0, a)]:.1f}–{mu[(wk0, b)]:.1f} · gana {name[a]} {100 * pa:.0f}% · "
                       f"apalancamiento {lev:.0f} pts · "
                       f"{name[a]}: {cpct(a, 'W'):.0f}%/{cpct(a, 'L'):.0f}% · {name[b]}: {cpct(b, 'W'):.0f}%/{cpct(b, 'L'):.0f}%")
        out.append("")
    if len(weeks) > 1:
        out.append("## Calendario restante")
        for wk in weeks:
            out.append(f"- **S{wk}**: " + " · ".join(f"{name[a]} vs {name[b]}" for a, b in sched[wk]))
        out.append("")
    out.append("## Brechas de puntos a favor (desempate) entre equipos con el mismo récord")
    groups = {}
    for t in order_now:
        groups.setdefault(wins0[t], []).append(t)
    for w, g in sorted(groups.items(), key=lambda x: -x[0]):
        if len(g) > 1:
            out.append(f"- {rec[g[0]]}: " + " > ".join(f"{name[t]} {pf0[t]:.1f}" for t in g))
    out.append("")
    return league["name"], "\n".join(out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("leagues", nargs="*")
    ap.add_argument("--sims", type=int, default=40000)
    ap.add_argument("--sd", type=float, default=26.0)
    args = ap.parse_args()
    root = os.path.join(os.path.dirname(__file__), "..")
    cfg = json.load(open(os.path.join(root, "config.json")))
    want = args.leagues or ["Gallamijos League", "Gallamijos Dynasty"]
    players = api.get_players()
    for lg in cfg["leagues"]:
        if lg["name"] in want or lg["league_id"] in want:
            nm, md = run(lg["league_id"], str(cfg.get("season", "2026")), args.sims, args.sd, players)
            d = os.path.join(root, "reports", str(cfg.get("season", "2026")), "roast")
            os.makedirs(d, exist_ok=True)
            fn = os.path.join(d, f"playoffs-{_slug(nm)}-{datetime.now().strftime('%Y-%m-%d')}.md")
            open(fn, "w").write(md + "\n")
            print(md)
            print(f"\n→ {fn}\n")


if __name__ == "__main__":
    main()
