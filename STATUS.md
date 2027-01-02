# Project Status

*Living document — update at the end of any session that changes strategy,
tooling, or league state. Last updated: **2026-09-29** (martes de la semana 4,
corrida automática del boletín; la corrida del 9/25 destiló 4 videos pero no
escribió edición, no marcó ni hizo commit — recuperada hoy).*

**Lo grande de hoy: NADA DE LO ORDENADO AYER SE EJECUTÓ Y EL MERCADO SE MOVIÓ.**
Las dos casillas vacías de la Gallamijos siguen en 0.0 por tercera semana y
**Edgerrin Cooper** —la recomendación #1 de ayer— se lo llevó My Son Dave hoy
a las 15:05 como agente libre; en Guillotine **Emanuel Wilson** se fue en **$10**
(el plan decía $231) sin que se metiera ninguna puja. Lección de proceso, no de
análisis: en esa liga los claims ganadores cierran en $0-$16, así que las pujas
se dimensionan contra ese mercado observado y no contra la escalera cruda.

**Dos fallos del boletín del 23 revertidos con información nueva:** (1) **Zach
Ertz se QUEDA** — firmó con Philadelphia el 22 y Sleeper ya lo lista TE dc1 con
Goedert en Doubtful, así que la orden de tirarlo estaba mal (la regla de
"resolver POR QUÉ un jugador es trending antes de descartarlo" era justo la que
faltaba aplicar); (2) el LB de la Gallamijos ya no es Cooper sino **Terrel
Bernard**, que además ya pasó waivers.

**Estado del portafolio (verificado en vivo hoy):** Gallamijos Lg sigue con LB
y DB en cero (17/17, y `allow_out`/`allow_doubtful` en 0 = NADIE de ese roster
es elegible de IR); MEXICA sigue con DL vacío (19/19, `reserve_slots=0`, sin IR
en absoluto) y con riesgo de una segunda casilla muerta si Devin Lloyd sale OUT
el viernes. DYNASTY TRC tiene 7.8 puntos en la banca que no dependen de sus dos
receptores lesionados. MEXICA y LoR 2-0; las otras cuatro 1-1.

## What this project is

Claude acts as the user's (elmijo, user_id 214122236888477696) fantasy
football expert across 8 Sleeper leagues. Sleeper's API is read-only, so the
loop is always: **Claude analyzes → user executes in the Sleeper app.**
`CLAUDE.md` holds the operating playbook; this file holds current state.

## League portfolio (2026)

| League | Format | Status | Strategy |
|---|---|---|---|
| FANTASY MEXICA | 18t, half PPR, 6pt paTD, IDP, keeper | **in_season — DRAFTED (slot 10)** | Post-draft: Kenneth Walker (1.10) + Bowers (2.27) + Garrett Wilson (3.46); Shough kept at R10 as the starting QB with Daniel Jones behind him. Pre-draft plan preserved at `reports/2026/draft/fantasy-mexica-draft-plan.md`. K. Walker's foot (Q) is the live risk. |
| Gallamijos League | 18t, full PPR + bonos de yardaje (100/200 rush-rec, 300/400 pase — NO es PPFD), IDP · **waivers por PRIORIDAD DE TABLA desde 2026-09-23** (antes rodantes) | **in_season — DRAFTED from slot 2**. Took Ja'Marr Chase at 1.02 (the user's call over the checklist's RB anchor), then Swift/Egbuka/Dobbins/MHJ. ⚠️ **DL starting slot left EMPTY** — see pending actions. | Post-draft: WR-anchored (Chase / Egbuka / MHJ) with a five-deep RB room (Swift, Dobbins, Corum, Marks, Mitchell) and Mayfield at QB. Two DEFs carried for two-week-ahead streaming, per the 18-team rule. Egbuka's turf toe is the live Week-1 risk. |
| 🪓 Guillotine MX | 18t, superflex, 6pt paTD | ⚠️ **USER NOT IN LEAGUE** — drafted 2026-09-06 with 18 rosters, none his (found 9/9). config.json still lists it; re-run setup_user.py or confirm intentional. | — |
| 🪓 Guillotine TRC | 18t, full PPR, 1QB, $1000 FAAB | **in_season — DRAFTED 2026-09-08** (14/14: Lamar, Gibbs, G.Wilson, Godwin, Likely, MHJ, Shakir, Marks, Willis, Tucker, Dotson, Kolar, Saylors, Kaleb Johnson) | Survive weekly; $1000 FAAB untouched — hoard for the post-Week-1 cut wire. Week 1: Tre Tucker over MHJ in the flex (+1.2). |
| Dynasty Mexica | 12t, half PPR | in_season, **#1 of 12** | Win-now. Burrow UNTRADEABLE (Bengals fan) — he's Maye insurance; TE surplus (LaPorta) is the RB2 trade capital |
| DYNASTY TRC | 10t, full PPR (co-owned w/ charlyae17) | in_season, #7 of 10 | One move away: **Lloyd-for-Odunze to RGV95 (rebuilt 9/9, +36.5; Goff version is the fallback — RGV95 carries three QBs)**; Burrow untouchable |
| League of Record | 12t, **dynasty**, TE-prem, 6pt paTD | in_season, #8 of 12 | Stroud is the trade chip; Bowers untouchable; RB is the hole. (Confirmed settings.type=2 — apply dynasty rules here, incl. dynasty-value waivers and trade-posture framing.) |
| Gallamijos Dynasty | 12t, full PPR | in_season, #10 of 12 | Rebuild: sell Mahomes/Montgomery for youth + 2027 firsts (offer out to ElGeneral4 for Jeanty) |

## Key decisions & standing rules (chronological)

1. **FANTASY MEXICA scoring override**: RESOLVED 2026-08-25 — Sleeper now
   returns `idp_tkl_ast: 0.5` natively (commissioner fixed the 5.0 typo);
   the config.json override was removed per this rule. The 5-pt-assist IDP
   edge no longer exists; the IDP board exclusion stands on its own merits.
   `get_league_corrected()` remains the read path (no-op without overrides).
2. **Shough keeper locked** (user confirmed unchangeable) — R10 pick #171.
3. **Ranking rules R1-R15 agreed with user** (see conversation-derived rules
   in CLAUDE.md): projections re-scored per league, VORP via league-wide
   greedy fill, intel caps (±5% environment, -2% cold-Dec, ±15% research
   with written reason), ECR tripwire at 15+ spots, tiers at 12+pt cliffs.
4. **NO ad-hoc individual player adjustments** — user explicitly banned
   nudging single players to match consensus (e.g. McBride was left T2
   despite expert buzz). Only systematic rules, or explicit user request.
   The coaching-scheme adjustments (Shough, McConkey, Herbert, Flowers,
   Andrews, Ward, Egbuka, Godwin, D.Smith) predate/comply. Aug 22: user
   approved a batch of 10 expert-layer FACT-based adjustments (JCM +6%,
   Golden +5%, Walker/Watson/Odunze +4%, Hall +3%, Gadsden -6%,
   Hubbard/Pierce -5%, Shough trimmed +6%→+3% on the Tyson injury) — all
   in `player_adjust.json` with written reasons. Standard: real-world
   info (usage/role/injury) only, never opinion.
5. **Risk index is systematic** (age curves + durability + injury +
   volatility), shaves ≤12% of positive VORP before ranking. Never hand-tune.
6. **Elite = capped top-3 by VORP within tier 1 per position**, excludes K
   everywhere and DEF in dynasty leagues (2026-08-24: DEF is a streaming
   commodity there — a crown invites paying up for one).
7. **Travis Hunter positional fix**: `analysis.canonical_pos()` prefers
   offensive tags for two-way players — never take `fantasy_positions[0]` raw.
8. **IDP excluded from all boards** (2026-08-24, user decision): DL/LB/DB
   are single-starter slots with bottomless depth — ranking them alongside
   offense distorted the offensive board and the Value column (all-position
   rank vs offense-only ADP; Tre' Harris was "rank 508" in MEXICA with 314
   defenders above him, rank 225 after). `analysis.IDP_BOARD_EXCLUDE` filters
   board rows + starter-fill slots; weekly lineup optimization still covers
   IDP starters. Fill IDP slots with final-round picks/waivers. If MEXICA's
   assist scoring ever really plays at 5.0, re-enable deliberately for that
   league (see draft plan standing rules).

### Decisiones nuevas del 2026-09-23

1. **Waivers de la Gallamijos por tabla** (user, es el comisionado): el orden
   se resetea cada semana al inverso de la tabla. Verificado que
   `waiver_type` 2 = FAAB contrastando las 8 ligas (las 6 de tipo 2 tienen
   bids reales, las 2 de tipo 1 tienen cero), y que el 0 era rodante porque
   la simulación con esa regla reprodujo **19 de 19** ganadores reales.
2. **"Puntos dejados en la banca" = RECUPERABLES, no la suma de la banca**
   (user): es *lineup óptimo − marcador real*. El cálculo viejo sumaba dos QB
   cuando solo se alinea uno e inflaba las cifras al doble o triple (la
   Dinastía: 1,155 inflado vs **390.5** real). `roast_facts.py` publica el
   campo RECUPERABLE con quién debió entrar.
3. **Mapa de bandos fijado** (`BANDOS` en roast_facts.py + tabla en
   miroslava.md): el dato estaba disperso en tres lugares del canon y por eso
   una edición salió sin Marcador de la Guerra. Validado contra los conteos
   del canon (4/9/5 y 5/5/2) y contra los récords ya publicados.
4. **Prohibido el ángulo "sale con foto"** en el Destape (user); las
   metáforas de cinematografía SÍ pasan. Con chequeo mecánico en el linter.
5. **No mezclar ligas** en el Destape: roles y plantillas son por liga (el
   Bebé es commish de la Dinastía, no de la redraft; Pancho solo juega
   Dinastía).

## Tooling state (all working, audited across all 8 leagues)

**Full-system audit 2026-08-25 (4 parallel agents: library code, scripts/
dashboard, data-vs-API facts, doc consistency) — all findings fixed same
night**: optimal_lineup is now EXACT (DP assignment; greedy mis-slotted
dual-eligible players) and weekly reports exclude taxi/IR from lineups and
bench math; draft reports run the same risk pipeline as the dashboard
(`analysis.apply_standard_risk` — one pipeline, coherent ranks); power
rankings align all-play strictly by week; ADP-999 sentinel filtered;
send_newsletter rejects unknown flags (a bare `--help` used to SEND the
email); dashboard waiver rulings now ALWAYS render (injected when auto
signals miss them, name-matching normalized) and league-switch races can't
poison caches or paint stale boards; live_draft honors draft type
(linear/reversal_round) and attributes picks by picked_by; roast_facts
falls back to the last played week and prints Spanish dates; expert_watch
--mark refuses unfetched ids. Data fixes: Gainwell take re-teamed PIT→TB,
Waddle take re-teamed MIA→DEN (its Nix caveat was itself the stale part),
80 takes got player_ids and 30 got dates backfilled, two moot skip-rulings
removed (Strand, Davis-DMX both since claimed), team_env now carries
hc+oc+play_caller for ALL 32 teams. KNOWN LIMITATION (accepted): the live
draft pick SCHEDULE ignores traded future picks (attribution is correct);
revisit before the 2027 rookie drafts. Jeanty data flag: Sleeper's
injury field says Knee while its own news wire says low-ankle — offer file
tells the user to re-check news once before accepting.


- **Command center** (`scripts/draft_dashboard.py`, port 8787): Draft Room
  (3-column desktop app-shell, mobile segmented tabs), Rankings
  (search/sort/filter, ownership, tier-break lines, risk column), My Team
  (category filter cards + **🤝 Trade center**: standing offers from
  `data/intel/trade_offers.json` + algorithmic partner ideas), and
  **🔥 Moves tab** (in-season: FAAB state, drop-it-like-it's-hot scan,
  waiver targets, weakest active bench; pre-draft shows an empty state).
  **👥 Rival roster viewer** (header button lists all teams by projected
  lineup; every manager-name mention anywhere — rankings owner pills,
  drops, trade cards — is a link opening their roster: starters/bench/IR/
  taxi with projections, /api/rosters cached 10 min). Also a **👥 Rivals tab**: rival dropdown
  (record + projected lineup in each option, per-league selection
  remembered) with the full roster inline. **Breadcrumb path bar**
  (terminal-style, monospace): `← League / View / Rival` under the tabs —
  segments clickable (league = that league's Draft Room), ← is true
  history-back, and the URL carries the full path incl. selected rival so
  browser back/forward restores everything.
  League switcher, glossary, custom tooltips, on-clock beep + auto-jump,
  collapsible sections. `/api/moves` caches 10 min (force=1 to refresh).
  Launch config: `.claude/launch.json`. NOTE for the daily task + future
  sessions: `data/intel/trade_offers.json` is the single source of truth
  for standing offers — update states there (the newsletter and dashboard
  both read it).
- **Live draft engine** (`scripts/live_draft.py`): recs w/ urgency +
  tier-scarcity + balance nudge, round plan (upside/sleeper/safe lanes),
  sleeper queue w/ closing windows, league-winner stashes, risk-adjusted
  boards. CLI + JSON (`compute_advice`).
- **In-season scavenging**: `api.get_player_news(pids)` — Sleeper's own news
  wire (undocumented GraphQL, rotowire/rotoballer; same feed the app shows);
  `analysis.recent_drops(league_id, players, season_proj)` — valuable
  players dropped by other managers still sitting as FAs ("drop it like
  it's hot" — first live scan found Hutchinson dropped in DYNASTY TRC 5
  days before the Higgins ACL news made him the #1 add in fantasy).
- **Intel layer** (`sleeper/intel.py` + `data/intel/*.json`): 32-team Vegas
  win totals, offense tiers, venue/cold-Dec flags, full 2026 coaching map
  (21 new OCs), 19 documented player adjustments.
- **Reports** (`reports/2026/draft/`): VORP boards per league,
  MEXICA draft plan + keeper analysis, archetype playbook.
- **Survivor pool** (`scripts/survivor_plan.py`, 2026-09-17): calendario
  restante con líneas de lookahead de DraftKings vía ESPN, probabilidades
  (moneyline sin vig / spread), y asignación EXACTA equipo-semana sin repetir
  (Hungarian) que maximiza la supervivencia. Regresión del edge por distancia
  y tope de fades al mismo rival. Estado en `data/intel/survivor.json`
  (3 vidas, S1 PIT, S2 pendiente de confirmar).
- **Podcast prep** (`scripts/podcast_prep.py` + skill `podcast-prep`,
  2026-10-28): hoja por partido de la semana NFL para el podcast del user —
  líneas DraftKings (apertura→ahora, totales implícitos), chequeo de línea
  con dos modelos (SRS propio + FPI de ESPN; 🚩 solo si ambos se desvían ≥2
  pts al mismo lado), récords SU/ATS/O-U con líneas de cierre de ESPN core
  API, stats de equipo rankeadas 1-32, descanso/bye/divisional/lookahead,
  lesiones, y capa fantasy (PPR re-calificado, share de targets/acarreos L3
  vs temporada, puntos permitidos por posición). Módulo `sleeper/espn.py`
  (cache en data/cache/espn/). Picks al aire en
  `data/intel/podcast_picks.json`, calificadas solas en la siguiente corrida.
  Semana 8: rundown escrito y picks registradas (MIN +3, CHI +3, TEN-CIN under
  ★★). 2026-10-28: capa histórica con `sleeper/history.py` (games.csv de
  nflverse desde 1999): coach en esta situación, head-to-head entre coaches,
  QB vs rival, splits local/visita, Pythagorean + juegos de una posesión, serie
  de los últimos 10. Las tendencias ATS de coach/serie se marcan como color.
  **El podcast es en español** (user 2026-10-28): el rundown se escribe en
  español de México (apodos de equipos, altas/bajas, horario CDMX + ET), y la
  hoja de datos (`podcast_prep.py`) también sale en español. Convenciones en el skill.
  2026-10-28: tabla de uso por equipo (snaps, targets, yardas aéreas completadas,
  zona roja, toques del backfield) y "Roles más grandes"; rutas corridas no tienen
  fuente gratuita en 2026. **App local** `python3 scripts/podcast_app.py` (:8790,
  launch config `podcast-app`): elegir partido y ver línea/modelos, equipos, historia,
  fantasy, uso, lesiones, el segmento del guion y la hoja; botón Actualizar re-corre
  podcast_prep.py. Lee data.json + rundown.md + podcast_picks.json en cada carga.
  2026-11-02: **recap + waivers** (`scripts/podcast_recap.py`, skill §8): la semana
  jugada contra la línea de cierre, picks calificadas, caja por partido, top PPR,
  cambios de uso (con alerta de paliza ≥17), lesiones desde la patada inicial con
  rol previo y heredero, y waivers por posición (≤50% en ligas redraft de Sleeper vía
  `api.get_ownership`; proyección = promedio Sleeper + implícita por uso; nivel A/B/C
  del FAAB) + los más agregados. Pestaña "Recap y waivers" en la app; Claude escribe
  `recap.md` (hablado). Semana 8: 0-5 en picks (CHI +3 pendiente del MNF).
  **Un programa = recap de la semana N + guion de la N+1** (user 2026-11-02): el
  día del recap también se prepara la siguiente semana completa. Semana 9 lista
  el 2026-11-02 (lunes, sin reportes de práctica): ★★ TB +5.5; ★ CIN -3, Bajas
  GB/NE 47.5, Bajas BUF/MIN 46.5; la alerta de IND +6 NO se juega (venta de
  jugadores + sin mariscal). Coaches de nflverse corregidos con `team_env.json`
  (`fix_coaches`). **Actualizado el mié 4 nov para grabar**: récord 1-5 (CHI +3 ganó
  34-17); TB bajó de ★★ a ★ +6 porque el MNF quitó la alerta; picks ★ CIN -3,
  TB +6, Bajas GB/NE 46.5, Bajas BUF/MIN 45.5; survivor cambió a SEA (ARI sin
  Love/Bourne/Knight). Fagnano titular de BAL, Jones de IND, Watson (CLE) en
  protocolo de conmoción. Cache corregido: el scoreboard y las stats de la
  semana pasada se refrescan hasta que el MNF es final.
  **Mié 4 nov, tarde** (user: noticias por partido + clima en el banner):
  - Cada partido del guion lleva un bullet `Noticias` (cambios, lesiones,
    reserva, mariscales, coaches), investigado por 3 agentes con fecha y fuente.
  - Pronóstico a la hora del partido por estadio: `sleeper/weather.py`, con
    Open-Meteo, viento y ráfagas.
  - Cambios con las noticias:
    - Darnold fuera, así que SEA pasó de -12.5 a -8.5 y el **survivor cambió a
      JAX (jueves)**; SEA queda para la semana 15.
    - Las Bajas GB/NE se cayeron: el total está en 45.5, pasado nuestro tope de
      46, y el viento bajó. Se borró de `podcast_picks.json`.
    - La alerta de IND se cayó con la línea en +5.5.
    - PHI arranca a Joe Milton.
    - Stafford practicó completo.
    - Montgomery (HOU) fuera.
  - Picks finales: ★ CIN -3, ★ TB +6, ★ Bajas BUF/MIN 45.5.
  **Jugadores clave con ranking + calendario ROS** (user 2026-11-04):
  - Lugar en PPR total, PPR/partido y ½ PPR/partido.
  - Tira de rivales hasta la semana 17, coloreada por puntos permitidos a la
    posición.
  - Panel lateral 📊 Rankings (tecla R) para comparar a los cercanos.
  - `team_env.json` → `qb_start` fija al titular cuando Sleeper se atrasa.
    Semana 9: ARI Minshew, PHI Milton, SEA Lock y BAL Fagnano. **Hay que
    limpiarlo cuando regresen los titulares.**
  **App compartible (artifact), semana 9:**
  https://claude.ai/artifact/2YfyRnnKu3o3yWmJ6p3Mek (slug
  0c8536a2-fd05-4a45-9067-a71ff09cb2fd). Es privada hasta que el user la
  comparta desde claude.ai. Se reconstruye con `scripts/podcast_static.py` y
  se republica con el mismo slug.
  **Recap semana 9 (lun 9 nov, antes del MNF):**
  - Picks 2-0 (CIN -3, TB +6); las Bajas BUF/MIN 45.5 siguen pendientes.
    Temporada 3-5. Survivor JAX ganó.
  - `recap.md` lleva un "El dato" por partido, que se ve en cada tarjeta de
    la pestaña Recap.
  - Waivers por posición, el primero de cada una:
    - RB: Estime 19%, Kaleb Johnson 17% (31% si Jacobs va a la reserva).
    - WR: Caleb Douglas 15%, Mumpfield 13% (tenía 44% de snaps y 5% de
      targets: es apuesta por lo que deja Puka).
    - Kiner bajó a 9% (17% de snaps).
    - Cada recomendado lleva % de snaps y % de toques (backfield, acarreos,
      targets), y la tabla de la app los tiene como columnas.
    - TE: Okonkwo 7%.
    - QB: Lock 7%.
    - DST: BAL.
  - Los que NO: Singletary, Shedeur, Waller, Justice Hill, Sutton y Perine.
  - **Re-correr `podcast_recap.py 9` después del MNF** para calificar las
    bajas y el partido de BUF@MIN.
  - Después del MNF quedó **3-0** (las bajas de BUF/MIN salieron con 29
    puntos), 4-5 en la temporada.
  **Semana 10 (mié 11 nov, dos episodios el mismo día):** News & TNF y La
  Previa, desde el run-of-show y el dossier de predictapp más el addendum de
  Late-Round.
  - `rundown.md` tiene las secciones de los dos episodios, los 14 partidos
    con Noticias y una sección de correcciones para el productor.
  - Picks:
    - ★★ CAR +2.5 (la alerta, con los tres modelos);
    - ★ NE +2.5;
    - ★ Bajas MIN/GB 42.5;
    - ★ Bajas JAX/TEN 46.5.
  - Survivor: LAR. JAX se usó en la semana 9, pero `survivor.json` no lo
    registra y el plan lo propone para la 12: hay que marcarlo.
  - Titulares en `qb_start`: ARI Beck, MIA McCord, LV Mendoza, MIN Cousins
    (esperado, sin confirmar), BAL Brissett, CLE Watson y SEA Lock.
  - Nuevo `scripts/usage_lookup.py` para verificar números de newsletters.
  - Múnich (FC Bayern Munich Stadium) ya se reconoce como estadio abierto en
    `weather.py`.
  - Pendiente el viernes: los reportes oficiales de práctica, la reserva de
    Puka y la de Jacobs (el sábado), si Cousins arranca, Pickens, Evans y
    Deebo.
  **Recap semana 10 (lun 16 nov, antes del MNF LAC@BAL):**
  - Picks 2-2: ganaron CAR +2.5 y las Bajas MIN/GB; perdieron NE +2.5 (Maye
    se lastimó en el primer cuarto) y las Bajas JAX/TEN. Temporada 6-7.
    Survivor LAR ganó.
  - `recap.md` lleva un "El dato" por partido con "Qué pasó" y "Qué
    significa".
  - Waivers de la semana 11 escritos; es una semana flaca, sin ningún nivel
    A real.
    - RB: Kaelon Black 7%, Ekeler 5%.
    - WR: Tyson 19%, Keenan Allen 13%.
    - TE: Okonkwo 7%.
    - QB: Cam Ward 5%.
    - DST: BUF.
    - Bajé a Demercado de A (Montgomery volvió a practicar) y saqué a
      Klubnik, DeVito y Lock.
  - MNF agregado el 18 nov: LAC 23-20 en BAL (LAC +4.5 cubrió, altas). Dato
    de LAC@BAL escrito: Hampton 77% del backfield, Tre' Harris 31% de los
    targets, Andrews 8/8.
  **Previa semana 11 (mié 18 nov):** `week11/rundown.md`, 13 partidos.
  - Picks (5): ★★ JAX -6; ★ CIN -6.5, CAR -2.5, TB +7 (solo si juega
    Mayfield, decisión el viernes), Bajas NO/CHI 48.5. Se pasó la 🚩 de
    IND@HOU: los modelos no saben que IND juega sin sus dos tackles.
  - Survivor: BUF vs MIA. `survivor.json` sigue sin las semanas 6-10 (JAX
    en la 9, LAR en la 10); el plan no sirve más allá de esta semana hasta
    que el user las anote.
  - Pendiente el viernes: Mayfield (si cae, el pick TB +7 queda sin valor),
    Walker, Bowers, Evans, Geno Smith, Garrett Wilson y McConkey. TB sigue
    sin `qb_start`: Sleeper pone a Mayfield.
  **Recap semana 11 (lun 23 nov):**
  - Resultado: 1-4 (CIN -6.5 perdió 22-20 en WSH en el MNF); temporada 7-11.
    Survivor BUF ganó.
  - `recap.md` lleva "El dato" con Contra el casino por partido.
  - Waivers semana 12: Antonio Williams 11%, Croskey-Merritt 9% si está libre, Rodriguez 7%, Dike 9%, Felton 7%, Mumpfield 7% (juega
    el miércoles), Engram 3%, Geno 5%.
  - Los que NO: Knox, Mayer, Mitchell, Perine, Hurst.
  **Previa semana 12, solo miércoles y Thanksgiving (lun 23 nov):**
  `week12/rundown.md` cubre GB@LAR, CHI@DET, PHI@DAL y KC@BUF.
  - Picks: ★ DET +2.5 (🚩), ★ Bajas CHI/DET 55.5, ★ Bajas KC/BUF 47.5
    (nieve).
  - Survivor: CIN vs NO el domingo. JAX ya se usó en la semana 9.
  **Previa semana 12, fin de semana (mié 25 nov):** `week12/rundown.md` tiene ya
  los 16 partidos, con Episodio 2 para viernes a lunes.
  - Picks: ★ HOU -6.5, ★ TB -3, ★ Bajas ATL/MIN 41.5.
  - Pendientes del viernes: SF -3 si practica Purdy, e IND +6 si Richardson
    se ve bien.
  - `qb_start`: IND Anthony Richardson (cortaron a Jones) y PIT Mason Rudolph
    (sentaron y cortaron a Rodgers).
  - Survivor: CIN -10 vs NO.
  - **Falta:** anotar en `survivor.json` las semanas 6-11, y correr de nuevo
    la hoja el viernes con los estatus finales (Purdy, Henry, Herbert,
    Tuten, Beck, Murray).
  **Recap semana 12 (lun 30 nov):** 1-5 (TB -3 perdió 38-20 vs CAR en el MNF);
  temporada 8-16. Survivor CIN ganó.
  - Error de la semana: las Bajas de CHI/DET usaron las capturas de
    temporada de DET con Hutchinson incluido.
  - Waivers de la semana 13: Shipley 13%, Fields 11%, C. Rodriguez 11%,
    Mumpfield 9% (juega el jueves), Milton 9%, Roush 5%.
  - La hoja de la semana 13 está generada, pero falta escribir su
    `rundown.md` (TNF KC@LAR).
  **Previa semana 13 (mié 2 dic):** `week13/rundown.md`, 14 partidos (TNF
  KC@LAR).
  - Picks: ★ PIT +2.5, ★ TB -6.5, ★ Bajas WSH/TEN 44.5, ★ Bajas DET/ATL 54.5.
  - Survivor: DEN vs MIA.
  - `qb_start`:
    - CLE Shedeur Sanders, NO Spencer Rattler, ARI Kedon Slovis.
    - SF Brock Purdy, tentative: practiced limited; Mac Jones if he can't
      go.
    - SEA's override is gone (Darnold is back).
  - Pendiente el viernes: Purdy, Herbert, Tuten, Parker Washington, Nabers,
    Skattebo, Jacobs, Golden.
  **Resultado semana 13:** 3-1 (PIT, TB y Bajas DET/ATL ganaron; Bajas
  WSH/TEN perdió con 47). Temporada 11-17. Hay `recap-prep.md` y
  `recap.json`; el `recap.md` hablado no se escribió (no se pidió).
  **Previa semana 17 (mié 30 dic, 10pm):** `week17/rundown.md`, 16 partidos (TNF
  BAL@CIN jue 31; WSH@JAX y KC@LAC sáb 2; doce el dom 3; MNF HOU@GB lun 4).
  Picks ★: JAX -6.5 (hasta -7), BAL +11.5 (hasta +10.5), Altas 46.5 LV/ARI
  (hasta 47). Con condición: SEA a -3, TEN a +3, KC a -6.5, NYG a +3.5, DET a
  +6.5. Survivor: SF vs PHI (91%), dom 3:25pm CDMX; sem 18 NE.
  Auditoría de la temporada (sem 8-16, hojas generadas antes de los partidos):
  alertas 🚩 8-11, nuestras bajas 5-9, favoritos 3-7; las altas cuando el modelo
  de puntos ve 3+ arriba de la línea van 30-16 (1-3 la sem 16): pista, no sistema.
  `qb_start`: PIT Allar, MIA McCord, NYG Winston. Por revisar si se graba después
  del miércoles: Lamb, Diggs, tackle Coleman (WSH), Geno/Klubnik, DJ Moore, y si
  GB queda eliminado el domingo (gana o empata SEA). BUF juega con titulares
  aunque amarre el sábado (Brady).
  **Recap semana 16 (lun 28 dic, 9:45pm):** `week16/recap.md`, 3 takeaways por
  partido con jugada por jugada de nflverse, waivers por posición (RB Estimé,
  Hill, Harvey; WR Tyson, Mumpfield; TE Andrews; QB Shedeur; DST Búfalo) y
  "Los que NO" (Klubnik, TeSlaa, Douglas, Perine). Picks **0-2-1** (Cafés +3
  empate, Patriotas +2.5 y Bajas CIN/IND perdidos); temporada **13-22-1**.
  Lección: los modelos calificaron al equipo, no a la ofensiva de DeVito.
  Incluye Gigantes-Leones (DET 17-10, datos de ESPN; sin snaps hasta el martes).
  Trampa: `espn.scoreboard` guarda 3 h; si se corre durante el MNF, vencer
  `data/cache` antes de volver a correr. Survivor: HOU ✓ (asumido), sigue SF.
  Condiciones de waivers que cambian el miércoles: Bijan, London, Charbonnet,
  Chase Brown.
  **Previa semana 16 (mié 23 dic, 9pm):** `week16/rundown.md`, 16 partidos (TNF
  HOU@PHI jue 24; tres el vie 25; dos el sáb; MNF NYG@DET). Picks ★: CLE +3 @ BAL
  (solo hasta +3), NE +2.5 @ NYJ (🚩, hasta +1.5, se cae si DeVito no juega),
  Bajas 53.5 CIN/IND (hasta 51.5). Con condición: BUF a -2.5, CHI a -3.
  Survivor **HOU, juega JUEVES** (75%; alternas NO 71%, DET 70%); plan 17 SF, 18 CAR.
  qb_start: McKee, Howard, Beck, Willis, D. Jones.
  Pendiente si se graba o actualiza después: Lawrence (falta alta), DeVito (pecho),
  Bijan/London, Charbonnet, Chase Brown/Perine, Irving, Tate, St. Brown (lunes),
  activación de J. Love (vence jue 24), secundaria de BAL, virus en DEN.
  **Recap semana 15 (lun 21 dic, 9:40pm):** `week15/recap.md`, 3 takeaways por
  partido con estadísticas de jugada por jugada (nflverse). Picks 1-2 (LAR -3.5 ✅,
  Bajas CHI/BUF ❌ 62 pts, PIT -2.5 ❌ empate 13-13), temporada 13-20. Survivor GB
  sobrevivió (28-7, pick asumido). NE@KC cerrado (NE 23-20, KC -11.5).
  **Bug corregido (sleeper/espn.py):** el recap leía como "cierre" la línea que la
  previa había guardado días antes (misma URL en caché, TTL de 7 días). Ahora los
  finales usan su propia caché. Los recaps de las semanas 8-13 ya grabados traen el
  mismo error en casi todos los partidos (la 14 está limpia); no se corrigieron.
  Los picks no se afectan: se califican con la línea al momento del pick.
  Waivers hablados: Tucker 31%, Restrepo
  17%, Emanuel Wilson / Juwan Johnson / Mendoza 15%. Antes de la previa 16 (TNF
  HOU@PHI jueves 24; tres juegos el viernes 25): actualizar qb_start de PHI
  (McKee), PIT (Howard), ARI (Beck) y JAX (Lawrence/Ewers).
  **Previa semana 15 (mié 16 dic, 9:45pm):** `week15/rundown.md`, 16 partidos,
  nadie descansa (TNF SF@LAC; sábado SEA@PHI y CHI@BUF; MNF NE@KC). Picks ★:
  Bajas 56.5 CHI/BUF (hasta 54.5), PIT -2.5 vs BAL (🚩, hasta -3), LAR -3.5 vs
  DAL (🚩, paso en -4). DET/MIN 🚩 = PASO (modelos no ven Sewell ni Blake Miller).
  Las líneas de 10+ pts (SF, SEA, GB) eran lookahead de mayo, sin noticia.
  Survivor GB vs MIA (86%), alterna SEA el sábado. survivor.json: semanas 9-14
  asumidas = recomendación del podcast (confirmar con el user; 6-8 sin dato).
  qb_start actualizado (Milton, McCord, Slovis, Rattler, Dalton, DeVito…).
  Pendiente día de grabación: Irving (TB), Lawrence/Ewers (JAX), Willis/McCord,
  Pollard, Judkins, Mahomes; re-correr hoja y revisar los "sirve hasta".
  **Recap semana 14 (lun 14 dic):** `week14/recap.md`, en formato ágil: 3
  takeaways numerados por partido (cada conductor dice uno). Picks 1-1 (TB +2.5 ✅,
  Bajas KC/CIN ❌ 50 pts), temporada 12-18. Survivor CHI sobrevivió (29-23).
  PIT@JAX (MNF) cerrado el 16 dic: JAX 27-9, cubrió -6 por 12, bajas 36.
  Waivers hablados agregados: Raheim Sanders 15-25%, Deebo 15%, Okonkwo/Helm 15%,
  Richardson streaming; Los que NO: Hurst (vuelve Godwin), DeVito, Tracy, Perine, Bryant.
  **Previa semana 14 (mié 9 dic):** `week14/rundown.md`, 15 partidos (TNF
  MIN@NE, MNF PIT@JAX; descansan ARI y DAL).
  - Picks: ★ TB +2.5 en BAL (🚩 los dos modelos ven ganador a TB) y
    ★ Bajas KC/CIN 46.5 (Burrow con tobillo y costillas, lluvia).
  - Alerta que pasamos: TEN@DET; los modelos no saben de Gibbs ni de Sewell.
  - Survivor: CHI en MIA (~89%). El plan generado decía DET.
  - `qb_start`: WAS Jayden Daniels (limitado; Mariota si no juega).
    ATL arranca Dalton (Penix a la reserva), MIA McCord o Willis (decidir el
    viernes).
  - Pendiente el viernes: Daniels, Gibbs, Judkins, Willis, Burrow, Higgins,
    Bowers, Kyren, Deebo, Nabers, Skattebo, Golden, Jacobs, DeVonta Smith.
  - `survivor.json` sigue sin las semanas 6 a 13 (lo anota el user).
  - Actualización del mié 9 dic, 9:45 pm: se agregaron dos secciones al guion, "Lesiones" y "Para
    guardar: playoffs de fantasy". Los jugadores para guardar están en 50% o menos de las ligas y
    se eligieron por el calendario de las semanas 15 a 17 con rankings con peso: Mendoza, Geno,
    McCarthy, Marks, Tracy, Sampson, Bernard, Ayomanor, A. Mitchell, Freiermuth, y las defensas
    de los Saints y los Cardinals.
    Se corrigieron los rankings de balones (TB 6º, BAL 31º, MIN 2º): la primera hoja tenía
    box scores viejos de la semana 13.
- **Videos de recap y playoffs** (dic 2026): `recap_temporada_mg.py` (motor) y
  `playoffs_mg.py <gallamijos|dynasty> <dir> <guion.md>` (gráficas sincronizadas
  con la voz a partir del guion). Proceso en el skill `destape-video`.
- **Capa gráfica del Destape** (todo con SVG→`sips`+ffmpeg; el ffmpeg de brew
  NO trae drawtext): `destape_guion.py` (WhatsApp→guion hablado),
  `destape_montaje.py` (video 1080x1920 con escudo, escaleta de cintillos y
  tarjetas, himno en intro y outro), `roast_imagen_guerra.py` (imagen
  1080x1080 del Marcador de la Guerra con Miroslava; corona y 💩 respetan
  empates). Personaje congelado en `data/intel/brand/` (cara, avatar, voz
  "Dani - Podcast Host" en Eleven v3, himno mp3).
- **Comunicados oficiales** (`scripts/comunicado_pdf.py`, 2026-09-23): PDF
  carta membretado (escudo, franja #013369, filete rojo, pie con fecha) desde
  un .txt con marcas simples. Para avisos de comisionado, no para el Destape.
  Salidas en `reports/<season>/comunicados/`.
- **expert_watch con RESPALDO** (2026-09-17): el edge del RSS de YouTube
  404/500 para ambos canales en ventanas completas de la corrida de 9pm
  (9/7, 9/13, 9/16). `fetch_feed` reintenta RSS 10x y cae a la API InnerTube
  browse (pestaña Videos con corte de 10 días + 8 Shorts). `feed_health.via`
  registra qué camino sirvió.

## Pending / next actions

### 2027-01-01 (boletín del viernes, semana 17 = finales; manda sobre el del jueves; sin videos nuevos)

- [ ] 🔴 **MEXICA, FINAL vs CDuenes (156-141):** sigue sin hacerse Aaron Jones por Virgil (Golden a WR, Jones al FLEX), antes del domingo 1pm ET. Opcional: Jordan James (RB, SF) soltando ARI DEF; CDuenes depende de Stevenson (Q) y no tiene RB en la banca.
- [ ] 🔴 **TRC (3er lugar vs damarante, 135-135):** alineación ya correcta. McCaffrey (Out) a IR y Smyth (K) $0. Si Stevenson queda inactivo el domingo en la noche, solo queda Jonnu Smith.
- [ ] 🟠 **LoR (133-124):** sigue pendiente Coker por Omar Cooper. **Gallamijos Lg (167-145):** Sanders por Mayfield y LAR DEF por NYJ.
- **Dynasty Mexica (139-116):** alineación lista. Revisar inactivos de St. Brown el domingo 2:55pm ET.
- **Herramientas:** los comandos "lentos" del boletín eran la Mac durmiéndose con batería; correr los scripts con `caffeinate -i` o dejarla conectada.

### 2026-12-31 (boletín del jueves, semana 17 = finales; manda sobre el del miércoles; escrito con BAL-CIN en el 3er cuarto)

- [ ] 🔴 **TRC (3er lugar vs damarante, 138-135):** McCaffrey (riñón) no jugaría el domingo y sigue puesto. Stevenson a RB y Nico Collins al FLEX. Revisar el reporte del viernes: si Stevenson queda Q, Tracy a RB, Stevenson al FLEX y Collins en la banca como relevo del lunes; si Moore no va, Tracy a RB y Collins a WR. Cuando declaren Out a McCaffrey, pasarlo a IR (hay un lugar) y Smyth (K) $0.
- [ ] 🔴 **MEXICA, FINAL vs CDuenes (149-141):** sigue sin hacerse Aaron Jones por Virgil (Golden a WR, Jones al FLEX). Opcional: Jordan James (RB, SF) soltando LAC DEF.
- [ ] 🟠 **LoR:** sigue pendiente Coker por Omar Cooper. **Gallamijos Lg:** Sanders por Mayfield y LAR DEF por NYJ.
- **Dynasty Mexica:** alineación lista; London practicó completo. LaPorta solo si St. Brown queda inactivo.

### 2026-12-30 (boletín del miércoles, semana 17 = finales; manda sobre el del martes)

- [ ] 🔴 **MEXICA, FINAL vs CDuenes (148-142):** sigue sin hacerse Aaron Jones por Virgil (Golden a WR, Jones al FLEX). Smyth (K, NO) sigue libre: alta soltando LAC DEF. Savion Williams (ya es tuyo) cubre a Golden el lunes.
- [ ] 🔴 **TRC (3er lugar vs damarante):** Chase Brown (sin designación) por Brian Robinson antes del jueves 8:15pm ET. McCaffrey a RB y Stevenson al FLEX. Tracy si Moore o Stevenson quedan fuera el viernes. Darius Cooper está Q en IR y bloquea altas: no hacer claims.
- [ ] 🔴 **Dynasty Mexica (3er lugar vs Juliosg):** Love por DeVonta Smith (no practicó, pantorrilla). Boston solo si London no sale del protocolo. CIN DEF por LAR antes del jueves.
- [ ] 🟠 **LoR:** Coker por Omar Cooper. **Gallamijos Lg:** Spann-Ford ya se fue (se queda Tremble); Sanders por Mayfield, LAR DEF por NYJ.

### 2026-12-29 (boletín del martes, semana 17 = finales; rivales confirmados, manda sobre el del lunes)

- [ ] 🔴 **MEXICA, FINAL vs CDuenes (151-142):** Aaron Jones por Virgil (Golden pasa a WR, Jones al FLEX). KC DEF ya está puesta. Claim de Charlie Smyth (K, NO) soltando LAC DEF. Golden juega el lunes y GB queda eliminado si SEA gana o empata en CAR: solo sentarlo si GB anuncia que descansa titulares (Virgil cierra domingo 4:05pm ET).
- [ ] 🔴 **TRC (3er lugar vs damarante):** Chase Brown por Brian Robinson antes del jueves 8:15pm ET (la etiqueta Out de Sleeper es vieja; practicó completo). Si no va, Tracy.
- [ ] 🔴 **Dynasty Mexica (3er lugar vs Juliosg):** London está puesto y sigue en protocolo; noticia el miércoles. Si no va, Boston (Love de respaldo). CIN DEF por LAR antes del jueves.
- [ ] 🟠 **LoR (3er lugar vs Da-Beers):** Coker por Raymond. **Gallamijos Lg (7º vs maudlgarza):** claim de Spann-Ford por NYJ DEF (reemplaza a Goedert), Sanders por Mayfield, LAR DEF por NYJ.

### 2026-12-28 (boletín del lunes, semana 17 = finales; escrito con NYG-DET en el 3er cuarto)

- [ ] 🔴 **MEXICA, FINAL vs CDuenes (151-143 proyectado):** KC DEF por LAC (cierra sábado 8pm ET) y Aaron Jones por Dotson en el FLEX. Se retira el claim de Mason Taylor (proyección de 9.2 a 5.0).
- [ ] 🔴 **TRC (3er lugar vs damarante):** Chase Brown por Brian Robinson antes del jueves 8:15pm ET. Flournoy (taxi) solo si Lamb no juega; en ese caso sale ATL DEF.
- [ ] 🔴 **Dynasty Mexica (probable 3er lugar):** Boston por Restrepo; London si sale del protocolo (noticia el miércoles). Hill se queda de RB2.
- [ ] 🟠 **LoR (3er lugar):** Coker por Raymond (cambia lo de ayer, que era Omar Cooper). **Gallamijos Lg (probable 7º):** Goedert por NYJ DEF, Sanders por Mayfield, LAR DEF por NYJ.
- Brady dice que los titulares de Buffalo juegan pase lo que pase con Jacksonville. SF no puede amarrar el 1 de la NFC antes de su kickoff.

### 2026-12-27 (boletín del domingo por la tarde, semana 16 en juego; no salieron los del jueves 24 ni el viernes 25)

- [ ] 🔴 **Dynasty Mexica (76-87 vs Samycas al corte de las 5:43pm ET):** lunes, St. Brown (costilla rota, decisión de último momento) si está activo; si no, LaPorta al FLEX. Inactivos ~6:45pm ET.
- [ ] 🔴 **MEXICA (88.6-61.4 vs LaloCura, final probable vs CDuenes):** claim de Mason Taylor soltando a DeVito. Los dos claims del martes fallaron por no llevar baja.
- [ ] 🟠 **Gallamijos Lg (5º-8º):** Sadiq por NYJ DEF. **TRC:** Cairo Santos $0 por McManus, opcional.
- [ ] 🟠 **Semana 17:** BAL-CIN es jueves 8:15pm ET (Burrow, Higgins, Chase Brown, Hill, Chase, CIN DEF). BUF amarra el 1 de la AFC si pierde JAX esta noche: riesgo de descanso para Cook (DMX), Moore, Shakir y BUF DEF (TRC). No encontré confirmado si SF ya amarró el 1 de la NFC (McCaffrey, TRC).

### 2026-12-23 PM (boletín del miércoles por la noche, semana 16; manda sobre el de la mañana)

- [ ] 🔴 **LoR:** Mahomes por Stroud antes del jueves 8:15pm ET (sigue Stroud puesto). Tremble por Harvey solo si declaran fuera a Waller antes del viernes 4:30pm ET; hay que mover a Javonte o Tuten a RB.
- [ ] 🔴 **TRC:** Cooper quedó Out, ya se puede: McLaughlin $0 por McManus. Se cancela soltar GB DEF.
- [ ] 🔴 **Dynasty Mexica:** activar a Loveland (sin etiqueta) soltando a Jonnu Smith; CIN DEF por LAR antes del viernes 8:15pm ET; London titular si sale del protocolo (Restrepo de respaldo). Love: ARI espera activarlo el jueves → soltar a Ekeler.
- [ ] 🟠 **MEXICA:** Lawrence practicó completo. Jawhar Jordan descartado (HOU tiene que firmarlo).
- [ ] 🟠 **Podcast:** el guion de la semana 16 dice arrancar a Woody Marks; Sal y FF lo bajan. Decidir antes de grabar.

### 2026-12-23 (boletín atrasado del martes, semana 16 = semifinales; rivales confirmados)

- [ ] 🔴 **LoR (vs Magicalbacon13, parejo 129.6-130.8):** Mahomes por Stroud antes del jueves 8:15pm ET (volado 52/48) y Tremble por Harvey si Waller sigue fuera (decidir el viernes antes de las 4:30pm ET).
- [ ] 🔴 **Dynasty Mexica (vs Samycas):** Hill por J. Wright; Restrepo por London (se cancela Boston). Loveland pasó a Q estando en IR y bloquea altas: activarlo soltando a Jonnu Smith.
- [ ] 🔴 **TRC (vs jetsdelalaguna, 18 abajo):** Cooper está Q en IR y bloquea altas. Si no lo declaran Out hoy, activarlo soltando GB DEF; luego McLaughlin $0 por McManus. Chase Brown juega el sábado; si no va, Tucker.
- [ ] 🟠 **MEXICA (vs LaloCura, 30 arriba):** alineación lista. Lawrence si sale del protocolo antes del domingo 1pm ET; Virgil si no va Aaron Jones.
- **Semana 17:** SF puede amarrar el 1 de la NFC y descansar a McCaffrey (TRC). Kaelon Black es de DiegoTostado.
- **Proceso:** la Mac se durmió con batería, retrasó la corrida del martes hasta el miércoles y mató al subagente. `caffeinate` no evita ese reposo con batería: dejarla conectada a las 9pm.

### 2026-12-21 (boletín del lunes, semana 16 = semifinales en 4 ligas)

- [ ] 🔴 **TRC (4º, probable vs jetsdelalaguna #1), en este orden:** 26 activos con tope de 25 → Darius Cooper (Out) al hueco de IR; luego McLaughlin $0 por McManus; luego NO DEF $0 por WAS. Stevenson entra por Sampson (regresa Judkins). Chase Brown Q (tobillo).
- [ ] 🔴 **LoR (probable vs Magicalbacon13), decidir antes del jueves:** Mahomes por Stroud si termina sano el MNF; Harvey por Croskey-Merritt.
- [ ] 🔴 **Dynasty Mexica (probable vs Samycas):** Boston por London (conmoción), Hill por J. Wright, CIN DEF por LAR. St. Brown (costillas) juega el LUNES: decidir el domingo con el reporte final del sábado; si no va, Restrepo. Love: ARI lo activa a más tardar el miércoles o se acaba su temporada (si lo activan, soltar a Rudolph).
- [ ] 🟠 **MEXICA (vs ganador LaloCura/gonzalezaldo):** LAC DEF por KC; QB Lawrence si sale del protocolo antes del domingo 1pm ET, si no DeVito (Ewers no). Joe Milton es la baja gratis.
- [ ] Gallamijos Lg eliminado del título (138.6-191.7). Confirmar los cuatro rivales el martes, cuando Sleeper cierre la semana 15.

### 2026-12-18 (boletín del viernes, semana 15)

- [ ] 🔴 **Gallamijos Lg (antes del sábado, Swift juega en BUF):** Swift por Marks, Downs $0 por LAR DEF (DB vacía), Tremble por Okonkwo (Waller Doubtful/GTD), NYJ por PIT. Si Mike Green (DL, Q pie) queda inactivo el domingo: Cameron Jordan soltando PIT DEF.
- [ ] 🟠 **MEXICA:** claim de Quinn Ewers $0 soltando a Ray Davis (reemplaza a DeVito, que está Q de costillas). TRC sin cambios (Sampson en FLEX; Burrow sin designación). LoR: Javonte por Harvey, Stroud se queda.

### 2026-12-17 (boletín del jueves, semana 15)

- [ ] 🔴 **TRC:** se CANCELA Mason por Sampson: Sampson se queda en el FLEX (Judkins DNP mié+jue, conmoción). Mason entra solo si el viernes dan de alta a Judkins. Burrow Q (costillas, limitado): juega salvo DNP/Doubtful el viernes.
- [ ] 🔴 **Gallamijos Lg:** NUEVO Tremble por Okonkwo (Waller Doubtful). Siguen sin hacerse: Downs $0 por LAR DEF (DB vacía), Swift por Marks (juega el SÁBADO en BUF), NYJ por PIT.

### 2026-12-16 PM (boletín de la noche, semana 15)

- [ ] 🔴 **Gallamijos Lg, ronda 1 (eliminación):** la casilla DB sigue VACÍA: Caleb Downs (DAL, 6.1) $0 soltando LAR DEF. Swift por Marks (práctica completa real el miércoles) y NYJ por PIT. Nada de esto se ha hecho.
- [ ] 🔴 **LoR:** Javonte Williams (fuera del reporte) por Harvey. Stroud se queda (se cancela Mahomes: Q de isquio, 19.2 vs 19.7). Tuten Q (limitado): si el viernes empeora, entra Omar Cooper.
- [ ] 🟠 **TRC:** Mason por Sampson en el FLEX. Stevenson en la banca (no practicó y Henderson regresa de IR). Claim de McLaughlin $0 soltando McManus. **MEXICA:** DeVito $0 soltando Ray Davis (Lawrence DNP el miércoles).

### 2026-12-14 (boletín del lunes, fin de temporada regular)

- [ ] 🔴 **TRC, semana 15 = gana y entras** (9-5, 4º de 4; JavierMilan gana el desempate por puntos si pierdes): Burrow por Goff, Mason por Sampson, BUF por PHI; claims McLaughlin $0 (soltar McManus) y WAS DEF $1 (soltar PHI).
- [ ] 🟠 **LoR, ronda 1 (sembrado 3):** Mahomes se queda (se cancela Stroud). El miércoles: Tuten/Javonte Williams vs Harvey/O.Cooper según snaps de MNF y prácticas. Donaldson a IR.
- [ ] 🟠 **Gallamijos Lg, ronda 1:** Swift por Marks solo si practica para el viernes; NYJ DEF. **MEXICA (#1, bye, posible premio de 1er lugar) y DMX (#2, bye):** confirmar sembrados el martes tras MNF. Gallamijos Dyn eliminado.

### 2026-12-11 (boletín del viernes, semana 14)

- [ ] 🔴 **Gallamijos Lg, tercer boletín con un cero:** Will Lee III soltando LAR DEF, Demercado soltando a Ray Davis, Marks al FLEX por Egbuka, NYJ por PIT. Nada hecho.
- [ ] 🔴 **Dynasty Mexica:** el user metió a Jaylen Wright (2.9) en el RB2. Regresar a Justice Hill.
- [ ] 🔴 **LoR:** Harvey se queda y Tuten no entra (Q, juega el lunes, sin respaldo). Stroud por Mahomes sigue pendiente. Donaldson a IR.
- [ ] 🟠 **Gallamijos Dyn:** Donaldson y Vidal a IR, luego LV DEF $0 (ya no hace falta soltar MIA). **MEXICA:** Lawrence por Milton y J. Love soltando ARI DEF. **TRC:** Santos por McManus; la alineación ya está bien (Sampson adentro).

### 2026-12-10 (boletín del jueves, semana 14)

- [ ] 🔴 **Gallamijos Lg sigue con un cero:** casilla DB vacía. Will Lee III soltando LAR DEF, Demercado soltando a Ray Davis, Marks al FLEX por Egbuka, NYJ por PIT. Nada de esto se ha hecho.
- [ ] 🔴 **Cambian dos decisiones por uso:** en Dynasty Mexica se queda Justice Hill (se cancela E. Johnson) y en Gallamijos Dyn se queda Downs (se cancela Bryant). Siguen sin hacerse Lawrence por Milton (MEXICA), Stroud por Mahomes (LoR), y los claims de J. Love (MEXICA), LV DEF (Gallamijos Dyn) y Santos (TRC).
- [ ] 🟠 **Viernes:** si Judkins queda OUT, en TRC entra Sampson por Chase Brown. En LoR, Tuten entra por Omar Cooper solo si no es DNP ni Doubtful. La decisión de Mason quedó muerta: el TNF arrancó con él en la banca.

### 2026-12-09 (boletín del miércoles, semana 14; recupera 12/3-12/8)

- [ ] 🔴 **PM 12/9 — Montgomery a IR de temporada → Marks es el RB1 de HOU.** Gallamijos Lg: Marks al FLEX por Egbuka, claim Demercado soltando a Ray Davis, y la casilla DB está VACÍA (se soltó a Antonio Johnson por NYJ): Will Lee III soltando LAR DEF; NYJ por PIT. TRC: Mason por Estime antes del TNF. Ya hechos: los dos IR y NYJ.
- [ ] 🔴 **IR ilegales que bloquean altas:** DMX (Boutte Q en IR → meter a Malik Washington) y Gallamijos Dyn (Dowdle Q, protocolo de conmoción → activarlo). Después: LV DEF $0 por MIA DEF (Gallamijos Dyn).
- [ ] 🔴 **Alineaciones semana 14:** MEXICA Lawrence por Milton (+4.9) y claim de J. Love soltando ARI DEF. TRC: Mason al FLEX, NO Kraft (proyección vieja, ≤3.7 PPR cuatro semanas seguidas). Gallamijos Dyn: Pat Bryant por Marks. LoR: Stroud por Mahomes. Gallamijos Lg: NYJ DEF soltando a Ray Davis.
- **Proceso:** entre el 12/3 y el 12/8 no salió ningún boletín (las corridas murieron sin marcar videos). Esta corrida se protegió con `caffeinate -dimsu -t 5400` y dividió la destilación en 3 subagentes. Envolver la tarea programada en caffeinate sigue pendiente.

### 2026-11-03 (corrida del martes, semana 9)

- 🔴 **Guillotine TRC: ELIMINADO en la semana 8** (82.9 pts, 3.7 debajo del corte; Lamar se lesionó el pulgar en la primera jugada, 0 pts). El roster ya está vacío. Quitar las dos Guillotine de config.json (`setup_user.py`).
- [ ] 🔴 **Gallamijos Lg:** claim de Adonai Mitchell soltando a Ekeler. **LoR:** Tuten (DNP lunes) juega el jueves; decidir el miércoles.
- [ ] 🔴 **Alineaciones semana 9:** DYNASTY TRC +28.3 (Collins, CMC, Kelce), Gallamijos Dyn +17.8 (Mahomes, Marks por Dowdle en bye, BUF DEF), DMX +7.5 (J. Hill por Love, LaPorta por Loveland).
- **Proceso:** la Mac se durmió dos veces y mató al subagente de destilación (otra vez). Se destiló en el contexto principal. Envolver la tarea programada en `caffeinate -dimsu` sigue pendiente.

### 2026-10-20 (corrida del martes, semana 7)

- [ ] 🔴 **Guillotine, ESTA NOCHE:** Gibbs está en la banca y Shakir (bye de BUF) en el FLEX: cambiarlos (+25.2). Henry **$137** soltando a Mayer. Llegar a ~$251 probablemente lo gana, y es decisión del user.
- [ ] 🔴 **DYNASTY TRC, alineación (+17.5):** Maye por Bryce Young, Chase Brown por Pierce, Kelce por Lloyd.
- [ ] 🔴 **Gallamijos Lg:** la casilla de TE está VACÍA y Okonkwo tiene bye. Barner va al lugar libre (16/17). **MEXICA:** Omar Cooper por Grupe (ACL). **DMX:** Spears y J. Hill por Love (OUT) y McLaughlin.
- Lloyd→Odunze quedó MUERTA (nunca se mandó y Lloyd hizo 10 yardas). Sigue viva la de Stevenson→Jameson Williams.

### 2026-10-17 (corrida del viernes, terminó el sábado 10:30am)

- [ ] 🔴 **Antes del candado del domingo, siguen sin hacerse:** Smack (Gallamijos Lg, ahora soltando a **Royals**, no a Mayfield, que tiene optimismo para la semana 7), Conner por Mayer, Smack por Brissett (DMX), Folk por Treadwell (Gallamijos Dyn), Booker por Bates (MEXICA), Kyler por Bell (Guillotine).
- [ ] 🔴 **Lloyd:** Jacobs vuelve como RB1 de GB en la semana 7. Lloyd→Odunze (DYNASTY TRC) hay que mandarla ya; en DMX, venderlo antes del lunes.
- **Proceso:** la Mac se durmió tres veces y mató al subagente de destilación (y la corrida tardó 12 horas). Esta vez se destiló en el contexto principal. Conviene envolver la tarea programada en `caffeinate -dimsu` o desactivar el reposo a esa hora.

### 2026-10-14 noche (boletín del miércoles, semana 6)

- [ ] 🔴 **Gallamijos Lg:** Smack (K) ahora soltando a **Mayfield** (no practica, TB vuelve a abrir con Daniels), NO a Concepcion (pasó a Questionable, limitado; titular si libra el protocolo). Conner (DB) por Mayer sigue.
- [ ] 🔴 **DMX:** el IR de DeVonta Smith murió (pasó a Questionable, no elegible). Doubs al FLEX; Smack $0 soltando a Brissett. Love no practicó: si no practica el viernes, entra Spears.
- [ ] 🟠 **DYNASTY TRC:** Henderson (NE) fuera varias semanas → Stevenson es el caballo de carga. Re-oferta a jetsdelalaguna: Stevenson SOLO por Jameson Williams (Tucker se queda). Maye sigue sin ponerse por Bryce Young; Kelce al FLEX.
- [ ] 🟠 **Guillotine:** Kyler Murray quedó libre (GaelDmz lo cortó por el bye de MIN). $37 soltando a Chris Bell. Lamar no practicó; Rodgers titular.
- Dos shorts de FF sin subtítulos (xzx_siG5Jss, BEY_LsxngxI) quedan sin marcar porque `--mark` los rechaza; reaparecen en `--check`. Inofensivo.

### 2026-10-14 (corrida nocturna del 13, terminó el miércoles 8:30am: la Mac se durmió a media corrida)

- [ ] 🔴 **Gallamijos Lg, tres ceros:** DB vacía (sexta semana), Reichard (K) y Rodriguez (LB) en bye. Chamarri Conner por Mayer, Smack por Concepcion, y opcional Davis-Gaither por la DEF LAR. Los drops de la mañana (Roman Wilson, Pineiro) ya no aplican.
- [ ] 🔴 **MEXICA, DL vacía otra vez:** el alta de Grupe soltó a Byron Young. Booker por Bates.
- [ ] 🔴 **DYNASTY TRC, alineación:** Maye por Bryce Young y Tucker por DJ Moore (Out). Lloyd→Odunze: mandarla ya, porque Jacobs podría volver en la semana 7.
- [ ] 🟠 **DMX:** Smith a IR (cuarta vez que se pide) y Smack como K. **Gallamijos Dyn:** Folk $1 por Treadwell. Si McConkey no entrena completo el viernes, entra Otton.
- **Guillotine:** el user no metió pujas. Daniels se fue en $36 y Bijan en $623; le quedan $469. Preguntar si fue a propósito.
- **Proceso:** `expert_watch --fetch-new` tarda más de 30 min cuando el RSS está caído (re-sondea los feeds). Se rodeó llamando a `fetch_one` directo. Además, `--mark` interpreta los ids que empiezan con guion como banderas, así que hay que ponerlos al final.

### 2026-10-13 (corrida del boletín, martes de la semana 6)

- [ ] 🔴 **Guillotine (corte de Netogl):** Daniels $61 (fallback D. Jones $11, los dos soltando a Mayer). Bijan va con tope de valor de $231 soltando a Bell, no all-in: el user tiene $469 y los rivales $743-993. Pasarse de eso es decisión del user.
- [ ] 🔴 **Gallamijos Lg:** la casilla DB lleva 5 semanas vacía. Byard por Roman Wilson, y Reichard→Pineiro por el bye.
- [ ] 🔴 **IR de DeVonta Smith (DMX):** tercera vez que se pide. Kickers por los byes: MEXICA Mevis por Bates, Gallamijos Dyn Bass $1 por Treadwell, DMX Pineiro al hueco libre.
- [ ] 🟠 **DYNASTY TRC, mandar hoy:** Lloyd→Odunze (RGV95) y Stevenson+Tucker→Jameson Williams. Montgomery→MHJ quedó MUERTO, y el paquete de ElGeneral4 hay que rehacerlo en sesión en vivo.
- **Coaching:** DEN cambió de play-caller (Payton retomó las jugadas de Webb). Ya está registrado en team_env.json.

### 2026-10-06 (corrida del boletín, martes de la semana 5)

- [ ] 🔴 **Guillotine, esta noche:** Kyler Murray $121 (salió del corte de ricardosc24) y Rodgers $37 de respaldo, los dos soltando a **Ty Johnson**. Ya NO se suelta a McGowan: ganó el RB2 de IND detrás de Taylor (handcuff protegido). Lamar "unlikely", podría perderse varios juegos.
- [ ] 🔴 **IR siguen pendientes:** Caleb Williams (Gallamijos Dyn) y DeVonta Smith (DMX). Dowdle también salió Out; McConkey mejoró a day-to-day.
- Swift: Sal dice que no hay pánico (58% de acarreos antes del fumble). Se resuelve el pendiente de ayer: se queda y es titular.

### 2026-10-05 (corrida del boletín, lunes de la semana 4)

- [ ] 🔴 **Guillotine:** Rodgers $23 por McGowan. Lamar trae bota y probable esguince alto, y es el único QB del roster. Willis queda de respaldo.
- [ ] 🔴 **IR, siguen sin hacerse:** Caleb Williams (Gallamijos Dyn, abre lugar para Meyers $7) y DeVonta Smith (DMX, abre lugar para Shipley $9 por Darnell Washington).
- [ ] 🟠 **Gallamijos Lg:** Coleman por Roman Wilson, luego Gesicki por Higbee (Chase en protocolo de conmoción). **MEXICA:** Byron Young por Jonah Coleman (Phillips fuera hasta la semana 6).
- [ ] 🟡 **Vigilar a Swift:** Monangai (de Jebusf) le quitó la titularidad (30-146-2). Si el miércoles Monangai sigue de líder, se discute vender a Swift.
- Lección: buscar jugadores por nombre + equipo. "Kevin Monangai" sin equipo produjo un falso agente libre; se detectó antes de publicar.

### 2026-10-02 (corrida del boletín, madrugada del viernes)

- [ ] 🔴 **Casillas IDP vacías, ambas son altas de agente libre (sin fila):**
  Gallamijos Lg DB → Dillon Thieneman por Chris Bell; MEXICA DL → Byron Young
  por Jonah Coleman (el claim de Reese se perdió).
- [ ] 🔴 **DMX:** Loveland por DeVonta Smith (no se espera que juegue).
  Viernes: Swift (Gallamijos Lg, DNP rodilla → Marks) y McConkey (Gallamijos
  Dyn, cojeando → Otton).
- [ ] 🟠 **Trade NUEVO en LoR:** Watson por Pickens a Gernant88 (+29.6 de
  temporada; los dos canales venden a Watson). Está en trade_offers.json.
- [ ] 🟡 **Bug de herramienta:** `expert_watch.fetch_transcript` eligió
  subtítulos traducidos (Sal 10/1 en holandés, FF Ep. 1983 en francés). Hay
  que preferir `en*` o la pista original. Y la corrida del 9/30 volvió a morir
  después del fetch, igual que la del 9/25.
- Guillotine: el user ganó a Jonathan Taylor con $531 (le quedan $469).
- Caleb Williams pasó a Doubtful, así que el IR gratis en Gallamijos Dyn se
  cerró hasta que vuelva a decir Out.

*(Actualizados 2026-09-29 por la corrida nocturna del boletín — el detalle y el
POR QUÉ de cada claim vive en `data/intel/waiver_claims.json`.)*

- [ ] 🔴 **GUILLOTINE, ESTA NOCHE (waivers corren a medianoche):** JimmySC fue
  decapitado y su roster entero está en el wire: **Jonathan Taylor $151** (baja
  Singleton), **Ollie Gordon $51** (baja Ertz), **TreVeyon Henderson $31** (baja
  Geno). Puja de robo, no de ganar: Sal (9/28) dice que en guillotina el FAAB se
  guarda para las rondas finales (≤10% en Taylor) salvo riesgo de corte, y el
  user va 3º en puntos / 5º de 15 en la semana. El precio para GANAR según el
  mercado observado ($388/$407) es ~$501 — es la decisión del user.
- [ ] 🔴 **GALLAMIJOS LG — TRES CASILLAS MUERTAS:** DB vacía por cuarta semana,
  TE en cero (Ferguson "likely out", McVay) y Mayfield Out ~3 semanas sin IR.
  Claims (prioridad 12 de 18, miércoles): **Sadiq** (fallback Gesicki) por Roman
  Wilson; **Malaki Starks** (Watts/Moehrig) por Malachi Fields; opcional Nakobe
  Dean por Rodriguez. Mayfield se QUEDA.
- [ ] 🔴 **MEXICA — DL SIGUE VACÍA (la orden del 9/25 no se ejecutó):** Arvell
  Reese (fallback Byron Young) por Caleb Douglas; Gordon por Jonah Coleman
  (última prioridad, casi seguro se pierde).
- [ ] 🟠 **IR gratis:** Caleb Williams (Gallamijos Dyn, ya Out) → Mumpfield $7 al
  hueco; Jalen McMillan (DMX, IR de TB) → Justice Hill $9 al hueco.
- [ ] 🟠 **Trades:** Gernant88 (Stroud por Breece) EMPUJAR ahora que Breece está
  Out 2-3 juegos con MRI limpia; jetsdelalaguna (Stevenson+Tucker por Jamo) y
  RGV95 (Lloyd por Odunze) mandar; **SpunkyNuggets (Coker por Golden) MUERTA**
  tras el 5-100-TD de Golden.
- [ ] 🟡 **Vigilar el miércoles:** Christian Watson (LoR, posible isquio en video),
  Nico Collins (DYNASTY TRC, "hopeful" → titular si practica), Jaylen Wright
  (DMX, day-to-day → IR si sigue Out el viernes).
- [ ] 🟡 **Investigar por qué murió la corrida del 9/25** del expert-layer
  (destiló 4 videos, actualizó waiver_claims/trade_offers a 9/25 y se quedó sin
  edición, sin --mark y sin commit; el 9/28 volvió a bajar transcripts y tampoco
  cerró).

### Pendientes anteriores (2026-09-24), siguen vigentes donde no se resolvieron

*(Reescritos 2026-09-24 contra el estado en vivo. Los del 23 ya no aplican tal
cual: NINGUNO se ejecutó, y el mercado se movió mientras las casillas seguían
en cero — Edgerrin Cooper y Emanuel Wilson ya tienen dueño.)*

- [ ] 🔴 **GALLAMIJOS LG — LB y DB LLEVAN DOS SEMANAS EN 0.0.** Cooper se lo
  llevó My Son Dave hoy a las 15:05 como AGENTE LIBRE. El mejor LB del wire
  ahora es **Jack Campbell** (DET, 7.7/132) pero lo tiraron hoy a las 08:56 y
  esta liga tiene `waiver_clear_days=1`, así que probablemente esté bloqueado
  hasta el viernes y el user va 10 de 18 en la prioridad por tabla. La jugada
  segura: **Terrel Bernard** (BUF, 6.8/96, ya libre) por **Tyler Badie**, y
  **Dillon Thieneman** (CHI, 6.0/100) por **Roman Wilson**. +12.8/semana.
  Si la app muestra a Campbell con botón **Add**, es Campbell. Woody Marks
  está PROTEGIDO (handcuff limpio detrás de Montgomery, 206).
- [ ] 🔴 **MEXICA — LA CASILLA DL SIGUE VACÍA.** **Byron Young** (LAR, 4.2/79,
  elegible DL y LB) por **Tyler Badie**. 19/19 y `reserve_slots=0`.
- [ ] 🟠 **MEXICA, disparador del viernes:** Devin Lloyd (LB titular) no
  entrenó ni miércoles ni jueves. Si sale OUT, entra **Demetrius Knight**
  (CIN, 6.8/96) y se va **Jonah Coleman**. Waller NO se toca (es el seguro de
  Bowers); Carnell Tate tampoco (21 años, liga de keepers).
- [ ] 🔴 **DYNASTY TRC — 7.8 puntos en la banca, y no dependen de los
  lesionados.** Goff por Bryce Young, Kelce al TE con Kraft al FLEX,
  Rhamondre Stevenson por MarShawn Lloyd, PHI DEF sobre CAR. **Lloyd juega
  el jueves: ese cambio vence en el kickoff.**
- [ ] 🔴 **TRADES CON RELOJ:** (a) Lloyd por Rome Odunze a RGV95 ("PRISON
  MIKE") **antes del kickoff** — Kaleb Johnson tiene más carga anunciada para
  hoy y Lloyd jugó 16 de 59 snaps, detrás de Chris Brooks; (b) **NUEVA**:
  Jalen Coker por Matthew Golden a SpunkyNuggets en LoR (+5.1 de temporada
  para el user, ±0.0 para él), mandarla antes del reporte del viernes.
- [ ] 🟡 **LoR:** Croskey-Merritt por Kamara (+2.9). Coker no entrenó el
  jueves; si sale, entra Jauan Jennings (-6.1). Iosivas sigue sin poder ir a
  IR (`allow_out=0`) — NO cortarlo.
- [ ] 🟡 **GUILLOTINE — lección de precio, no de jugada.** Emanuel Wilson se
  fue en **$10** (el plan decía $231 y no se metió ninguna puja). Los claims
  ganadores de la liga cerraron en $0/$0/$0/$10/$16: dimensionar las pujas
  contra ese mercado (~$25-35), no contra la escalera cruda. **Zach Ertz se
  QUEDA** — firmó con Philadelphia el 22 y Sleeper ya lo pone TE dc1 con
  Goedert en Doubtful; la orden de tirarlo del 23 quedó revertida.
- [ ] 🟡 **Vigilancias de IR:** Gallamijos Dyn tiene UN lugar libre (22/23);
  Caleb Williams (no entrenó, no se espera el lunes) y Rico Dowdle (sin
  uniforme) pasan a ser elegibles de IR en cuanto el tag diga Out
  (`allow_out=1` ahí).
- [ ] 🟡 **SURVIVOR — sigue sin confirmar el pick de la semana 2** (Tampa
  Bay sobre SF). Anotarlo en `data/intel/survivor.json` y recorrer.
- [ ] **Ofertas con estado desconocido en Sleeper: ElGeneral4 y Jro91** —
  tercera edición preguntando.
- [ ] **Bitácoras del canon**: mover a "libre" los términos que ya
  descansaron una edición (`criaturas`, `humanos promedio`, `señores del
  fantasy` salen del descanso tras la edición del 09-29).
- [ ] **Pendiente de método**: el cupo real de cada manager en el escenario
  de waivers no es "las bajas que hizo" sino "cuántas habría estado dispuesto
  a hacer" — Sleeper NO guarda el drop de un claim perdido, así que eso solo
  se resuelve preguntando.

- [x] **Play-callers de BAL y NYG ya NO son "presumidos"** — Declan Doyle
  (confirmado 2026-09-02, sitio de los Ravens) y Matt Nagy (confirmado
  2026-09-07, encuesta de ESPN + The Ringer). Se elimina el caveat.
- [x] **Computable features from expert methods** — built (Aug 22):
  (a) '25 usage shares (target/carry/snap) on every board + sortable
  Rankings column (`sleeper/usage.py`); (b) vacated-opportunity accounting
  (`scripts/vacated_report.py` → report + team_env fields; validated vs
  Sal's on-air numbers — GB 37.4% vs his "37%"); (c) draft-slot value
  tables (`analysis.slot_values`) in every pre-draft board report.

## Known quirks / gotchas

- Sleeper 404s on empty draft-picks lists — handled in `api._fetch` (returns
  None). All callers use `or []`.
- Dashboard port 8787; kill stale processes if `preview_start` reports the
  port busy. LAN IP for phone access changes between sessions.
- DYNASTY TRC: user is co-owner (roster owner charlyae17) — `slot` is None
  in draft data; roster resolution handles co_owners. **Ojo al escribir
  scripts nuevos**: buscar el roster del user SOLO por `owner_id` pierde
  DYNASTY TRC y Guillotine TRC; hay que mirar también `co_owners` (me pasó
  el 2026-09-23 y reporté dos ligas como "no participas").
- **Waivers, hallazgos del 2026-09-23** (de volcar el objeto completo):
  · `waiver_type`: **0** = rodante, **1** = prioridad por tabla, **2** =
    FAAB (confirmado empíricamente: las 6 ligas de tipo 2 tienen bids, las
    de tipo 1 tienen cero).
  · Un claim FALLIDO trae `drops: null` **siempre** — Sleeper no guarda a
    quién ibas a tirar si perdiste. No es recuperable, solo preguntable.
  · Pero sí trae `metadata.notes` con la razón exacta del fallo ("This
    player was claimed by another owner" vs "your roster will have too many
    players"). Vale más que cualquier inferencia: distingue perder en la
    fila de quedarse sin cupo.
  · Los ganados traen a veces `settings.priority`, pero solo en 7 de 19 —
    no sirve para reconstruir la fila. Para eso, el orden de proceso (`seq`)
    sí funciona: reprodujo 19/19.
  · La ronda (`leg`) de una transacción es la semana ANTERIOR a la que se
    juega: las waivers del miércoles 23 están en la semana 2.
- **ffmpeg de Homebrew NO trae drawtext** (sin libfreetype): todo texto en
  video/imagen se rasteriza de SVG con `sips`, que sí usa las fuentes del
  sistema y renderiza emoji a color. Las barras del letterbox de HeyGen son
  BLANCAS: `cropdetect` necesita `negate` antes.
- `data/cache/` is gitignored API cache (delete to force refresh);
  `data/intel/` is curated and committed.
- **Git push**: the machine's active gh account is `antonioLBR`, but this
  repo belongs to `AntonioCF5` (both are logged into gh). To push:
  `gh auth switch --user AntonioCF5 && git push && gh auth switch --user antonioLBR`.
