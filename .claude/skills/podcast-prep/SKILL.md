---
name: podcast-prep
description: Weekly NFL podcast prep. Use when the user asks to prep the podcast, "the show", the episode, a game-by-game rundown of the upcoming NFL week, betting lines / "do the lines make sense", best bets, or week-ahead fantasy talking points for recording. Also use for the RECAP segment — "el recap", how last week's games went vs the line, the injuries, and waiver priorities by position for the podcast audience (scripts/podcast_recap.py, §8). Also use when they ask to open the podcast app, add a stat to it, or what a number on the sheet/app means (SRS, FPI, ATS, yds/pase, yds/target, player rankings, the rest-of-season schedule, how to read the Fantasy or Uso table), or ask for news per game, the weather, or a refresh on recording day. Runs scripts/podcast_prep.py (lines, line movement, ATS/O-U records, SRS + FPI line check, ranked team stats, coach/QB/series history, rest/spot, injuries, fantasy usage and matchups), adds the research layer, writes an on-air rundown in Spanish with picks logged to data/intel/podcast_picks.json, and serves it all in the local app (scripts/podcast_app.py).
---

# Podcast prep

The user records a weekly podcast about the upcoming NFL week. For every game
he needs three things: **who wins and whether the casino line makes sense**,
the **stats and stories worth saying on air**, and **fantasy advice**. This
skill has two layers, the same way the weekly report does: a script builds
the data, and Claude adds the research and the calls. This is a living
document: when the user corrects the format or the process, update it here in
the same commit.

## 0. The whole run, in order

When the user says "prep the podcast" (or "the show", "semana N"), run all of
this without asking. Each step is detailed in the section named.

1. **Data**: `python3 scripts/podcast_prep.py [week]` (§1). Read the header
   (last week's record), the slate table, the 🚩 list, "Roles más grandes"
   and "History notes" before anything else.
2. **App**: `preview_start {name: "podcast-app"}`. The user preps from it, so
   it should be open and current (§6).
3. **Research** (§2): 3 parallel subagents, 5 games each. They bring line
   moves, practice reports, and news per team (trades, signings, IR, QB and
   coach changes, suspensions). Also pull the expert takes and the survivor
   plan. When a starting QB changed, set `qb_start` in `team_env.json` and
   re-run step 1 so Jugadores clave shows the right QB.
4. **Rundown** (§3): write `rundown.md` in Spanish, every game, in kickoff
   order.
   - Every game gets a `Noticias` bullet.
   - Weather comes from the sheet's forecast, never from memory.
   - Back each fantasy call with a usage number, and check every superlative
     against the whole slate.
5. **Picks**: log every side, total and ML in `podcast_picks.json` (§4).
6. **Verify in the app**: reload and open each game's Resumen, Fantasy,
   Jugadores clave and Guion tabs (§6). Confirm that:
   - the banner shows the forecast chip;
   - the pick, Noticias, Historia and Fantasy blocks came through;
   - no tab on any game shows `undefined`, `NaN` or an empty card.
7. **Close out**: commit, update STATUS.md's podcast entry, and post the chat
   summary (§5).

**Recording day = run it again, not just read it.** Lines, practice reports and
forecasts move between the write-up and the recording. Wk 9, Wednesday
afternoon:
- Darnold was ruled out, so SEA went from -12.5 to -8.5.
- The GB/NE total fell to 45.5, past its "sirve hasta 46".
- The DAL/IND 🚩 vanished at +5.5.
- PHI switched to Milton.

The checklist:
1. Re-run the sheet and diff every line and total against the rundown's
   numbers. Diff the flags too.
2. Send the news agents after only what's new.
3. Re-check every pick against its "sirve hasta". Past it, the pick comes off
   the card and out of `podcast_picks.json` (it hasn't aired), and the card
   lists it under "Se cayeron" with the condition that brings it back.
4. A 🚩 that disappears comes out of the text, the card and the cold-open
   references.
5. Re-run `survivor_plan.py` whenever news hits the survivor pick or its
   alternatives. Say loudly when the new pick plays **Thursday** (wk 9: JAX),
   because it has to be submitted before TNF.
6. Fix every sentence the news contradicts (wk 9: "Sirianni no cambió de
   mariscal", "el brazo de Stafford es pregunta abierta", "Montgomery sin
   practicar").
7. Update the header's "Actualizado …" line.

The episode opens with the **recap of the week just played plus waivers**
(§8). That runs Monday/Tuesday, after the games and before waivers clear,
and it's a separate run: "haz el recap", "los waivers de la semana".

**One episode = recap of week N + preview of week N+1** (user 2026-11-02: the
show records on recap day, and a guion whose "tres historias" were week 8's
previews was wrong for a week-9 recording). So whenever the recap of week N
exists and week N+1 has no `rundown.md` yet, the recording needs the whole
run above for N+1 too: `podcast_prep.py N+1`, research, rundown, picks. The
app opens on the newest week with data and shows week N's recap in that
week's Recap tab, so prepping N+1 is also what makes the app current. A
Monday rundown says in its header that no practice reports exist yet and
that the MNF teams' injuries are still pending.

Asked something smaller, do only that piece:
- "recap" / "waivers" → §8 in full.
- "refresh the lines" → step 1 plus the app's Actualizar button.
- "add X to the app/sheet" → §6, "Adding a metric".
- "what does X mean" / "how do I read this table" → §7, answered in Spanish
  with the user's own screenshot rows as the examples.

### Producer briefs (predictapp run-of-show / dossier / Late-Round addendum)

Some weeks the user hands over the producer's files from Downloads: a
`run-of-show.md`, a `research-dossier.md`, sometimes a
`late-round-source-addendum.md`. Wk 10 had two episodes recorded the same
day: **News & TNF** and **La Previa**.

**Treat the brief as input to audit, not text to repeat.** Its model numbers
are predictapp's (Neon, PRE_INACTIVES, timestamped). Its newsletter numbers
come from Late-Round and are unaudited.

The run, in order:
1. Read every file, then do the normal run: `podcast_prep.py`, 3 news agents,
   survivor.
   - Brief the agents with the dossier's paths and its "verify" items, and
     ask for corrections explicitly.
   - Wk 10 they caught: Buckner and Nelson traded Oct 27, not at the
     deadline; and confirmed Beck, McCord, Mendoza, Watson and Brissett as
     starters.
2. Verify every testable usage claim with `python3 scripts/usage_lookup.py
   "<name>" ... --weeks a-b [--team X]` before it goes on air.
   - Wk 10: 13 of 15 held. Two didn't: "Taylor <70% snaps three straight"
     was really two of three, and "Tuten 50% snaps" was really 36%.
3. **Audit the model before echoing a model edge.**
   - Near-zero QB projections (wk 10: Stafford 0.9, Beck 0.1, McCord 0.1) are
     a lineup bug. Any total built on them is "audit first", not "altas".
   - Our naive PF/PA total is just as blind to QB changes. When both models
     say over in a QB-change game, the market's lower number has more
     information.
   - Compare every predictapp win-% gap with our FPI/SRS, and say whether
     ours side with the market (wk 10: GB 68% and DAL 41% weren't backed).
4. Write ONE `rundown.md` for both episodes:
   - Episode 1 segments as `## Episodio 1 — …` sections, following the
     run-of-show's segments.
   - La Previa's cold open, record and corrections as `## Episodio 2 — …`.
   - Every game, TNF included, as the usual `### AWAY @ HOME` blocks, tagged
     PROFUNDO / rápido per the run-of-show.
   - The card, the fantasy radar, the model-vs-market audit, survivor, and
     final verdicts.
   - Include a "Correcciones al dossier y a Late-Round (para el productor)"
     section.
5. Respect the brief's boundaries:
   - Don't reveal member-only picks.
   - Label predictapp and Late-Round numbers as theirs, with their
     timestamp.
   - Hosts speak unscripted: give them questions and data, not invented
     quotes.

## 1. Data layer (always first)

```
python3 scripts/podcast_prep.py [week]      # default: ESPN's current week
```
→ `reports/<season>/podcast/weekNN/podcast-prep.md` (one sheet per game) +
`data.json` (the same numbers, machine-readable). Besides `games`, it carries:
- `rankings`: season ranks by position for every player with a snap;
- `ros`: the rest-of-season schedule per team, with opponent ranks and
  schedule ranks;
- `sheet.wx` per game: the kickoff forecast. Runs in about 10s. Upcoming-slate data
caches for 3h and finished games for a week. **Re-run it on recording day**,
because lines and injury tags move all week. Games that are already final (TNF) drop off.

What the sheet holds, and how to read it:
- **Slate table**: spread and total, open → now, implied team totals, market
  win % (de-vigged ML) vs ESPN FPI win %, our SRS line, 🚩 flags.
- **Line check**: two independent fair lines against the market. SRS is our
  opponent-adjusted margin rating (blowouts capped at ±21, shrunk n/(n+3)).
  FPI is ESPN's win % converted to points. 🚩 = BOTH lean the same way by ≥2
  pts. "mild lean" = same direction but under the bar. "split" = no signal.
  **Neither model knows about this week's injuries.** When a line moved a long way
  (PHI @ WSH wk 8: opened WSH +2.5, now -6), the market is usually reacting to
  a QB or other news the models can't see. Find the reason before calling it a gap.
- **Openers can be stale lookahead numbers.** ESPN's "opened" line is sometimes a
  number posted before the prior week's games (wk 8: CAR @ GB "opened -7" and
  KC @ DEN's flip both turned out to be lookahead lines, not real moves). A big
  move with no news behind it gets checked against a second book before it goes on air.
- **A rundown written Monday gets refreshed on recording day** (wk 9: written
  Mon, recorded Wed). Re-run the sheet, send the research agents only after
  what's new (practice reports, QB news, the MNF game's injuries), and re-check
  every call against the new line and its "sirve hasta". Picks that haven't
  aired are re-logged at the recording-day line, with the change in `why`;
  aired picks are never edited. Wk 9 example: the MNF result took the TB 🚩
  away, so ★★ TB +5.5 became ★ TB +6.
- **The recap's closing line must be the close.** `espn.odds(final=True)` keeps
  its own cache, apart from the preview's. Before wk 15 they shared one, and the
  recap printed Wednesday's lines as closes (SF -10.5 instead of -9.5 flipped who
  covered). Before writing a cover decided by ≤1 point, check it against
  nflverse's `spread_line` / `total_line`.
- **Last week's data must include MNF.** `espn.scoreboard` refetches a past
  week until every game is final, and `load_sleeper` refreshes last week's stat
  rows every 3h. Before that fix, a Monday cache left CHI @ SEA unplayed all
  week: CHI +3 ungraded, records and SRS missing a game, SEA usage stale.
- **nflverse coach names lag for the current season** (2026: Gannon at ARI,
  McDermott at BUF, Morris at ATL, "Kubliak" at LV). `fix_coaches()` overwrites
  this season's rows with `team_env.json`'s `hc`, so keep that field current
  when a coach is fired in-season.
- **ESPN's injury list lags.** It can carry an IR tag on a player already back at
  practice (wk 8: Shavers). Practice participation from the research layer wins.
- **"missed N of last 3"** next to a player means the L3 shares cover only the
  games he played inside his team's last three. Usage from a player returning
  from injury is a projection question, not a trend.
- **Total check**: a naive points-for/points-against total. It is blind to QB
  changes and weather, so it only counts as a talking point when it is ≥3 off
  and the research backs it.
- **Team table**: SU (home/road), ATS (as fav/as dog), O/U, average margin and
  average cover margin, SRS, points for/against, plus ESPN stats ranked 1-32
  (net yds/pass att, yds/rush, 3rd down %, red-zone TD %, turnover diff, sacks
  both ways, plays/game). Also the spot: rest days, off bye, short week,
  west-coast team at 1pm ET, divisional game, next opponent (lookahead).
- **Last 5** with the line and result (✓ covered, ✗ didn't, O/U).
- **Injuries**: ESPN Out/Doubtful/Questionable list.
- **Fantasy table**: projections re-scored in PPR (half), then each number
  as last 3 games (season):
  - target share; on the QB row, pass attempts per game instead
  - yards per pass attempt for QBs; yards per target for everyone else
  - carry share, and snap % over the last 3
  - opponent fantasy points allowed to the position, ranked (🟢 top-8
    softest, 🔴 bottom-8)

  ⬆️/⬇️ = target share moved ≥5 pts or carry share ≥10 pts vs the season
  (needs ≥2 games in the window). 📈 = Sleeper trending add.

  Yds/pase is GROSS (pass yards ÷ attempts, sacks left out). It is not the team
  table's "Yds netas/intento", which takes out sack yards. Yds/target
  counts incompletions (receiving yards ÷ targets). Both print "—" under 5
  attempts or targets in the window.

  DST line: sacks, takeaways and points allowed vs the opponent's sacks taken
  and giveaways.

  **Last 4 games, "el último mes"** (user 2026-11-18):
  - **Team table:** a second table, "Últimos 4 partidos", carries the same
    rows over each team's last 4 games, each with its rank of 32 in that
    window.
    - It covers record, margin, points for/against and every
      `TEAM_METRICS` row.
    - It is built by `team_last4()` from ESPN box scores, because ESPN's
      team-stats endpoint is season-only:
      - net yds/att = net passing yds ÷ (attempts + sacks);
      - red zone comes from `redZoneAttempts` (TDs-trips);
      - sacks and turnover differential are totals over the 4 games, like
        the season numbers.
    - The data is in `sheet.team_rows_l4` (label → [away, home]).
    - The Equipos tab shows it as an "últ. 4" line under each cell.
  - **Rival column:** shows the season rank plus the defense's last 4 games
    (`fpa_l4` / `fpa_rank_l4`, `matchup_rank_l4` on each player). When the two
    disagree, the defense changed. The recent rank wins, unless those 4
    opponents were unusually easy or hard.
  - **Fantasy shares** also carry `l4` and `missed_l4` beside `l3`.
  - Usage rows carry an `l4` block (snap, tgt, air, rz, touch, tgt_g, touch_g,
    missed) plus `backfield_l4` / `top2_l4`. Key players carry `l4` /
    `missed4`, and their `log` now holds the team's last 4 games.
  - **One toggle, three tabs:** Fantasy, Jugadores clave and Uso all have a
    **Últimos 3 / Últimos 4** toggle, `winBar()` in the app.
    - All three read the same `S.win`, remembered in localStorage under
      `fantasyWin`.
    - It switches the bold numbers, the Uso bars and the game log length.
    - Gray is always the season.
    - The sheet markdown stays on 3. The rundown quotes the last 3 unless it
      says otherwise.

  **"Con peso": opponent-adjusted and weighted by stability** (user 2026-11-18,
  "darle un peso a esos valores dependiendo de los equipos contra los que
  jugaron"):
  - **Opponent adjustment.** Each game is judged against what that opponent
    usually does: adjusted = actual − (opponent norm − league average).
    - The opponent norm is its average in its OTHER games.
    - One game's gap is capped at ±`CAP_SD` (2) league standard deviations,
      the same idea as SRS capping blowouts.
  - **Team stats** use `team_weighted()`, which reads every final's ESPN box
    score (cached a week via `espn.summary(final=True)`).
    - The adjusted last 4 is blended with the adjusted season by how stable
      the stat is (`ADJ_METRICS`):
      - 35% recent: yds/att, ypc, 3rd down, sacks, points;
      - 20% recent: red zone, turnovers;
      - 50% recent: plays.
    - The data is `sheet.team_rows_w` (counts per game) and `w_weights`.
    - The Equipos tab shows a **con peso** line under "últ. 4", and its
      tooltip states the weight.
    - The sheet prints a "Con peso y ajustado por rival" table.
  - **Rival.** It is the same rule on Sleeper PPR by position: `fpa_adj4`,
    `fpa_w` and their ranks, blended 50/50 (`FPA_W_RECENT`).
    - The Rival cell shows temp. / últ. 4 / **peso**. Peso is the number to
      decide with.
    - «ajust. Nº» appears when the adjustment moves the last-4 rank by 6 or
      more.
  - **Players.** "Con peso" is the toggle's third option, `share.w` from
    `weighted_share()` with `PLAYER_W`:
    - 70% last 4 for usage and volume;
    - 50% for yards and PPR per game;
    - 35% for efficiency;
    - TDs stay the season's.
    - Player usage is NOT opponent-adjusted, because it is the coach's
      decision; the defense is adjusted, in the Rival column.
  - **Rundown rule.** Before saying "the Nth defense that allows the most to
    X", check its peso rank too. When season and peso disagree by 6+ places,
    say both, or use peso. Wk 11: Loveland's "7th vs TE" was 22nd with peso,
    and Houston's 16th vs RB was 5th.
- **Usage by team** (user 2026-10-28: usage numbers back up the arguments):
  per team, the top 3 RBs by backfield share and the top 6 WR/TE by target
  share, each shown as last 3 games (season). Columns: snap %, target %,
  targets per game, % of completed air yards, red-zone share (targets for
  WR/TE, carries for RB), and % of backfield touches (carries + catches over
  all of the team's RB touches). Under each table there's a one-line read:
  - backfield: "un solo hombre" (≥70%, no second back ≥30%), "reparto claro"
    (≥55%) or "comité"
  - top-2 target share: "árbol concentrado" at ≥50%, "reparto abierto" under 38%
  Slate-wide, **Roles más grandes** lists target magnets (≥27%) and workhorses
  (≥70% of backfield touches).
  - Air yards are COMPLETED air yards (Sleeper's `rec_air_yd` = rec_yd −
    rec_yar), not air yards on every target, so a bad QB drags them down. Say
    "yardas aéreas completadas" on air.
  - **Routes run are not in any free 2026 feed.** nflverse participation data
    stops at 2025, Sleeper and ESPN don't carry routes, and PFF, FantasyPoints
    and Rotowire put them behind a paywall. Use route participation only when
    the user pastes it from a subscription; otherwise targets per snap and
    snap % are the stand-ins.
- **Jugadores clave** (user 2026-11-02: per game, the key players with snap %,
  targets, carries, touches and stats), per team: the QB1, the top 2 backs by
  backfield share and the top 4 pass-catchers by target share. QB1 is
  `team_env.json` → `qb_start` when the research layer set one. Otherwise it
  is the healthy QB who threw the most in the team's last game, falling back
  to the most recent passer when every QB is tagged Out (BAL wk 9). Sleeper's
  tags and depth chart lag QB changes, so the override exists for that. IR/PUP players
  are left out; Out players stay in with their tag. Everything is per game,
  last 3 of the team (season):
  - snaps
  - targets, receptions and receiving yards
  - carries, rushing yards and ypc ("—" under 5 carries)
  - touches; for a QB: comp/att, pass yards and comp %
  - season TDs split by type, and PPR per game
  - a log of each of the team's last 3 games (newest first, "no jugó" when
    he missed it)
  - his season rank in PPR, PPR/game and ½ PPR/game, and his team's
    rest-of-season schedule rank for his position (§6 and §7)

  Built by `key_players()` / `key_table()` from the weekly box score that
  `load_sleeper` stores per player. It goes in `sheet.key_players` and the app's
  **Jugadores clave** tab.
- **Coaches & history** (nflverse games file since 1999, closing lines,
  includes playoffs; module `sleeper/history.py`), per team:
  - head coach career SU/ATS
  - the coach in THIS spot: favorite/underdog (7+ if the line is), home/road,
    after a win/loss, off a bye or on short rest, primetime, division games
  - coach vs this franchise and vs the opposing head coach
  - the starting QB's career, his record vs this opponent and in this role
  - this season's home and road splits (SU, ATS, points for and against)
  - the 3-season home/road margin gap
  - Pythagorean wins vs actual, and one-score record
  - series history (last 10: SU, ATS, O/U, average total, streak, last meeting)
  - a ranked **Notable** list, plus a slate-wide "History notes" section
  Signal vs color on these (say which on air):
  - Rest/bye spots and QB-specific matchups carry a mechanism.
  - Pythagorean and one-score gaps are the best regression signal on the sheet.
  - Team home-field gaps carry ±2 pts of noise and are mostly noise, except
    altitude (Denver).
  - Coach ATS splits and series ATS are color: the sheet tags them
    *(trend — color)*. They go on air as talking points, never as the reason
    for a pick. When one cuts against a pick, say so (the pushback segment);
    don't bury it.
- Slate-wide: top and bottom implied totals, softest matchups per position,
  usage risers, trending adds.

**Browsing it:** the local app (§6) shows the same data one game at a time.

## 2. Research layer (what the script can't see)

Delegate the web research to **2-3 parallel subagents** (4-6 games each,
general-purpose). Hand each one its games plus that part of the sheet, so it
returns findings instead of re-deriving the stats. Each returns, per game:
1. **Why the line moved**: any move of ≥1.5 pts, or any move across 3, 7 or 10,
   needs a named cause (injury, QB change, sharp money report, weather).
2. **QB / key-player status**: practice participation Wed-Fri, beat-reporter
   language. The ESPN tag alone is not enough.
3. **Weather**: the sheet already carries the kickoff-hour forecast, so the
   agents don't search for it. `sleeper/weather.py` uses Open-Meteo by stadium
   lat/lon and roof type, and the forecast refreshes every 3h.
   - It reports temperature, sky, wind, gusts and rain % for the 3-hour game
     window.
   - ⚠️ flags: wind ≥24 km/h (15 mph) sustained or ≥40 km/h gusts, rain ≥50%,
     snow, or ≤0°C.
   - ESPN's own `weather` field is the stadium's CURRENT reading with no wind,
     and is only the fallback past the 16-day horizon.
   - A new neutral or international venue gets an entry in `VENUES`; a new
     stadium updates `STADIUMS`.
   - The rundown quotes the forecast from the sheet, never one remembered from
     a past run. Wk 9 lesson: Wednesday's gusts of 22-26 mph for GB@NE had
     dropped to 17 mph by the afternoon.
4. **Coaching / scheme / role changes**: new play-caller, depth-chart moves,
   snap-count notes. Cross-check `data/intel/team_env.json` (hc/oc/coach_note).
5. **News per team, every game, every week (user 2026-11-04).** Agents search
   the ~5 days before recording for:
   - trades, signings and releases (check the trade-deadline calendar);
   - IR moves, both in and out;
   - practice reports (DNP/limited/full);
   - season-ending injuries;
   - coaching, play-caller or QB changes;
   - suspensions and off-field items.

   Every item is dated and sourced, and rumors are labeled as rumors. This
   feeds the `Noticias` bullet.

   **Brief that worked (wk 9, 3 agents × 5 games):**
   - Give the date and the games. The window is ~5 days before recording, and
     the trade-deadline date goes in the brief.
   - The categories are the ones above.
   - Facts only. Every item carries its date and source (outlet + URL), and
     rumors are marked as rumors.
   - No weather and no betting lines; the sheet has both.
   - Output is 2-5 one-line bullets per game, `[TEAM] fact — date, source`,
     most important first, then a "couldn't verify" list. Keep it under ~700
     words.

   **Before using the results:**
   - A fact backed only by a single fan site stays out of the rundown, or goes
     in hedged.
   - Cross-check every agent item against the rundown's existing text. The
     news is what makes old sentences wrong.
6. One or two **storylines** a listener would care about (revenge game, streak,
   milestone, coach on the hot seat). Label these as color, not reasons.

Also pull, without delegating: `data/intel/expert_takes.json` for players on
this slate (Fantasy Footballers / Sal Vetri, from the expert layer), and
`python3 scripts/survivor_plan.py` for the survivor segment.

## 3. The rundown (Claude writes it)

→ `reports/<season>/podcast/weekNN/rundown.md`. It is written to be **spoken**:
short lines, numbers rounded the way people say them, no tables inside game
segments. The host is a sharp veteran: lead with the edge, not the lesson.

**Language: the podcast is in SPANISH (user 2026-10-28).** The rundown is
always written in Mexican Spanish, to be read on air. **The data sheet is in
Spanish too** (`podcast_prep.py` prints Spanish labels, CDMX times, Spanish
injury tags and body parts via `STATUS_ES`/`BODY_ES`; G/P/E and A/B in the
last-5 logs). Only the research layer's notes stay in English, since they're
internal. When the script prints a new string, write it in Spanish. Conventions,
applied the same way every week:
- Team nicknames as Mexican broadcasts say them: Empacadores, Panteras,
  Cuervos, Bills, Bengalíes, Titanes, Cardenales, Vaqueros, Vikingos, Leones,
  Raiders, Jets, Cafés, Acereros, Halcones, Bucaneros, Potros, Jaguares,
  Cargadores, Carneros, Jefes, Broncos, Patriotas, Delfines, Águilas,
  Comandantes, Osos, Halcones Marinos, Texanos, Santos, Gigantes, 49ers.
  City names are fine too. Game headers keep the codes (`CAR @ GB`).
- Betting terms:
  - spread → spread / la línea; ATS → contra la línea
  - over/under → altas/bajas
  - favorite/underdog → favorito / no favorito
  - lean → inclinación; pass → paso; "good to X" → sirve hasta X
  - sharp money → dinero fuerte / dinero inteligente
  - lookahead line → línea anticipada
- Football terms:
  - QB → mariscal (QB also OK); TE → ala cerrada
  - sack → captura; turnovers → balones
  - third down → tercera oportunidad; red zone → zona roja
  - bye → semana de descanso; short week → semana corta
  - IR → reserva de lesionados; one-score game → partido de una posesión
- Fantasy terms: start → arranca; sit → banca; fade → fuera; smash →
  partidazo; sleeper → sorpresa. Leave targets, snaps, backfield, flex,
  streaming, FAAB and waivers in English, the way Spanish-language fantasy
  audiences say them.
- Kickoff times in Mexico City time with ET in parentheses. Mexico has no DST
  since 2022, so CDMX = ET-2 while the US is on daylight time and ET-1 from
  the first Sunday of November.
- Same structure, rules and discipline as below. Only the language changes.

```
# Week N rundown
## Cold open: the 3 storylines of the week (one line each)
## Last week's record (from the prep sheet header) + one-line post-mortem
## Game by game (kickoff order)
### AWAY @ HOME — line, total, kickoff
- The number: what the line says, where it opened, why it moved
- Noticias: 1-4 short news items for this game or its two teams (trade, signing/cut, injury or practice
  status, IR in/out, QB/coach change, suspension, weather when a ⚠️ flag is up), each with what it changes
- Case for AWAY: 2-3 stats that actually explain football (efficiency, trenches, turnovers, spot)
- Case for HOME: same
- The call: winner + side/total/PASS · confidence ★–★★★ · "good to X, pass past Y"
- History: the 1-2 coach/series/QB/regression notes worth saying, tagged signal or color
- Fantasy: 1 start · 1 sit/fade · 1 sleeper/deep play, each with its stat
## Best bets card (3-5 max, from the calls above)
## Fantasy segment: smash spots, traps, the usage riser to grab now
## Regression watch: records vs point differential (Pythagorean + one-score games)
## Survivor pick (survivor_plan.py output + the week's line; flag a Thursday pick: submit before TNF)
```

Rules for the calls:
- **Most games are a PASS on the spread.** The market is efficient. Give a bet
  only with (a) a 🚩 or mild lean that the research supports, or (b) news the
  line hasn't absorbed yet. Every game still gets a straight-up winner.
- **Key numbers**: 3 and 7 (then 10, 6, 4) on spreads, 41/44/47 on totals.
  Say whether the current number sits on or off one, and the worst number you
  would still bet.
- **A team that lost a star plays like its recent numbers** (wk 12 lesson).
  The Bajas CHI/DET 55.5 leaned on Detroit's season sack total, which
  included Hutchinson. Detroit, now without him, sacked Caleb Williams once,
  and the game scored 74. When a defense or offense lost a key player in the
  last few weeks, argue from the last-4 and "con peso" numbers, never from
  the season.
- **ATS/O-U trends are color, never the reason.** Seven games of cover margins
  are noise. On air: "they're 5-1 to the over, and here's why that's real or
  not". Reasons come from efficiency, matchups, injuries and the spot.
- **Audit mechanisms** (CLAUDE.md expert-layer rule): "thin backfield → more
  passing" is false for favorites. Test any causal claim against the sheet
  before saying it.
- **Fantasy advice is league-agnostic.** The audience isn't in his leagues, so
  use PPR/half from the sheet. Never reveal his rosters or league business on air.
- Confidence: ★ lean, ★★ bet, ★★★ best bet. Be decisive, like the weekly report.
- **Back every fantasy call and every player-driven game argument with a usage
  number** from the usage table: target share, backfield share, red-zone
  share, snap trend. "Gibbs is questionable" lands harder as "91% of Detroit's
  backfield touches and a 9% backup". When usage cuts against a call, change
  the call or say so on air (wk 8: Stevenson went from start to flex at 51% of
  the backfield; Chase's L3 dip to 61% snaps). Every superlative ("the most on
  the slate") gets checked against the whole slate first.

## 4. Log the picks (accountability)

Every side/total/ML said on air goes into `data/intel/podcast_picks.json`
under `weeks.<N>`, with the line **at pick time** from the side's
perspective (schema in the file's `_schema` key). The script grades them on
the next run once games are final and prints "Last week X-Y · Season X-Y" at
the top of the sheet, which feeds the "last week's record" segment. Once a
pick has **aired**, never backfill or edit it. Before it airs, it follows
the recording-day number:
- re-logged at the new line, with the change in `why`;
- removed when the line moved past its "sirve hasta" (wk 9: GB/NE Bajas at
  45.5 with a tope of 46).

## 5. Close out

Commit `reports/<season>/podcast/weekNN/` and `podcast_picks.json` together.
In chat, give: the 🚩 games and why they did or didn't become bets, the best-bets card,
and the top 3 fantasy calls. Then the path to the rundown, and say the app
is open on the slate.

## 6. The local app

`python3 scripts/podcast_app.py [port]` serves the app at
http://localhost:8790. Start it with `preview_start {name: "podcast-app"}`
(config in `.claude/launch.json`), never with Bash. It is stdlib only, with no
build step: `podcast_app.py` is the server and `podcast_app.html` is the whole
UI (HTML, CSS and JS in one file).
- It reads `data.json`, `rundown.md` and `podcast_picks.json` on every
  request, so an edit to the rundown shows up on reload.
- **Actualizar** re-runs `podcast_prep.py` for the open week (POST
  `/api/refresh?week=N`, behind a lock, 5-minute timeout).
- Routing is in the hash, `#/season/week/GAME/tab`, so a link opens a
  specific game and tab.

**What each tab shows, and where it comes from:**
- Overview:
  - Cartelera: KPIs, pick cards and the slate table.
  - Recap y waivers: `recap.json` + Claude's `recap.md` (§8). It shows this
    week's recap once one exists, otherwise last week's, which is the one
    that opens this week's episode. Once a game is final, its hero also
    shows the final score.
  - Guion general: the rundown's `##` sections.
  - Notas de la hoja: `slate_md`.
- **Navigation (user 2026-11-16: "arrange everything so I can navigate it simply, with good UI/UX practices")**:
  - **The sidebar's "Programa" section is always visible:** Inicio, Recap semana N
    (with a badge for pending games), Guion semana N (with the picks count),
    Cartelera, Notas de la hoja, and Rankings. Below it, the games by day.
  - **Inicio is the hub and the landing page:**
    - Two episode cards. Recap shows the record, season and games, with jump
      links to every spoken section plus Partido por partido and the tables.
      Previa shows picks with their results, the survivor line, and jump
      links to every guion section grouped by episode.
    - A grid of games with the score and the cover/O-U chip once a game is
      final.
    - A shortcut hint.
  - **Long pages get a sticky "Ir a" bar** under the tabs (`toc()`):
    - Recap is ordered for recording: spoken cards → Partido por partido →
      waivers (spoken cards + tables) → data tables.
    - The guion groups the `## Episodio N — …` sections under episode headers,
      and ends with links to every game's Guion tab.
  - **Recap → Partido por partido has a game picker** (user 2026-11-16):
    - "Todos" or one game, each chip showing its score.
    - ‹ › step through the games in kickoff order.
    - The choice persists in `S.recapGame` across re-renders.
    - It toggles the cards' `hidden` attribute in the DOM and never
      re-renders the page.
  - **Breadcrumbs everywhere** (`crumbs()`), and every crumb is clickable.
  - **Game tabs in recording order, grouped:**
    - Al aire: Resumen, Guion.
    - El partido: Equipos, Historia, Lesiones.
    - Fantasy: Fantasy, Jugadores clave, Alineaciones, Uso.
    - Fuente: Hoja completa.
  - Once the recap of the same week exists, a final game's Resumen opens
    with a **Resultado** card: score, casino line, picks, and the recap's
    "El dato".
  - When you add a new page or section, give it an id, put it in the
    relevant `toc()`, and link it from Inicio when it's something read on
    air.
- Per game:
  - **Banner** (top of every game): venue, the kickoff-hour forecast chip
    (°C, sky, wind/gusts in km/h, rain %, "techo retráctil"; tooltip in °F/mph),
    a ⚠️ chip when the forecast flags wind/rain/snow/cold, surface, divisional/neutral, 🚩, picks.
  - **Resumen**: the line, open → now, SRS/FPI/market on one axis, win %
    bars, the verdict, and "El pick al aire" from the rundown.
  - **Equipos**: `team_rows` with a 1-32 rank chip on every "(Nº)".
  - **Historia**: `series`, `notables` and the rundown's Historia bullet.
  - **Fantasy**: the player table, the DST line and the rundown's Fantasy bullet.
  - **Jugadores clave**: `key_players`, per-game box score plus the last-3
    game log, and two columns added 2026-11-04:
    - **Ranking**: position rank in total season PPR, in PPR/game and in
      ½ PPR/game, from `rankings()` in podcast_prep. Per-game ranks need half the
      team's games (min 2), else "—". Every player with a snap is ranked, so a
      backup shows QB51, not a blank. Clicking a rank opens the rankings drawer
      centered on him.
    - **Calendario resto**: one cell per remaining week through 17, from
      `load_ros()`. The number is the opponent's rank in PPR allowed to his
      position (`fpa_rank`, 1 = softest).
      - Green 1-14, grey 15-18, red 19-32, dashed = bye, underline = fantasy
        playoffs (15-17).
      - Below it is the schedule's **place among the 32 at that position**
        (`summary.rank`, 1 = easiest left), plus `po_rank` for weeks 15-17.
        Labels come from `ros_label`, mirrored by `schedLabel` in the app:
        1-6 muy fácil, 7-12 fácil, 13-20 neutral, 21-26 difícil,
        27-32 muy difícil.
      - Never show the raw average of opponent ranks as the headline. It is an
        average of 8-9 ranks, so it always lands mid-table (wk 9: every team
        between 9.4º and 23.2º), and the user read it as broken (2026-11-04).
        The average lives in the tooltip ("rivales en promedio Nº").
      - The sheet prints one "Calendario del resto" line per team.
  - **Rankings drawer** (📊 Rankings button in the header, key R, Esc closes):
    QB/RB/WR/TE × sort by PPR total / PPR per game / ½ PPR per game, search,
    "solo esta semana" filter. Columns: GP/team games, the three numbers with
    their ranks, and the schedule rank among the 32 (playoffs in parentheses),
    sortable as "Calendario" (easiest first).
    **Point sources** (user 2026-11-04): Yds/j, Rec/j, TD/j and Otros/j split
    PPR per game by where the points come from, and the four add up to PPR/j.
    Yardage is 0.04 per pass yard and 0.1 per rush/rec yard; catches are 1
    each; TDs are 4 passing and 6 rush/rec. Otros is the remainder (INT −1,
    fumble −2, 2-pt +2).
    - % TD is the share of PPR from touchdowns: high means TD-dependent and a
      regression candidate, low means he lives on volume.
    - The Mezcla bar shows yardas/rec/TD in blue/green/orange.
    - All of them sort high → low from the header or the sort buttons. Only
      fantasy-relevant players compete: top 32 QB, 60 RB, 80 WR, 36 TE in
      PPR/game (`RK_RELEVANT`). Without that, a WR141 with one TD led "% TD"
      at 85%. The rest go last, without a number.
    - A **Por partido / Temporada** toggle (user 2026-11-04: "totals, not
      only averages") switches the four columns between per-game (`*_g`)
      and season totals (`*_t`). Under each number is the raw count in the
      same mode: yards (pass + rush + rec), receptions and TDs. Sort keys
      `yds`/`rec`/`td`/`oth` resolve to the current mode via `rkKey`.
    - **QBs split arm vs legs** (user 2026-11-04). Columns: Yds pase
      (0.04/yd), TD pase (4), Yds carrera (0.1/yd, plus any catch yards),
      TD carrera/rec (6), and Otros (INTs, fumbles, 2-pt and any catch
      points), with raw pass yds/TDs, rush yds/TDs and INTs under them. The
      sort buttons follow the position.
      - Columns are defined once in the app's `SPLITS` (`skill` / `QB`):
        label, tooltip, color for the Mezcla bar, and the raw count getter.
      - A sort that doesn't exist at the new position falls back to PPR
        total.
      - The data comes from the `pyds`/`ptd`/`ryds`/`rtd` `_g`/`_t` fields and
        `pass_yds`/`rush_yds`/`pass_tds`/`rush_tds`/`ints`.
    - Computed in `rankings()` from the weekly stat lines with the `PPR`
      weights. A blue bar marks
    players on this week's slate. Opened from a rank, it highlights that player
    and scrolls him to the middle so his neighbors are visible.
  - **QB1 override**: `team_env.json` → `qb_start` (name prefix) beats
    Sleeper's tags and depth chart, which lag QB changes (wk 9: Sleeper still
    had Darnold and McKee at depth 1). The research layer sets it whenever a
    starter changes, and clears it when the regular starter returns.
  - **Alineaciones** (user 2026-11-04: "lineups of each team the way the
    Sleeper app shows them"). `podcast_prep.lineup()` builds it from **ESPN's
    depth chart** (`espn.depth_chart` + `espn.roster` for names and
    headshots), because ESPN is fresher than Sleeper's `depth_chart_order`.
    Wk 9: Sleeper still had Darnold and McKee first.
    - Players are matched to Sleeper ids with `PlayerIndex`: Sleeper's
      `espn_id` first, then normalized name + team, then a unique name. Wk 9:
      8 of ~1,900 names unmatched.
    - Offense: QB, RB, WR1-3 and TE as Sleeper-style rows, each with:
      - a position pill and the Sleeper headshot
        (`sleepercdn.com/content/nfl/players/thumb/<pid>.jpg`, ESPN headshot
        as fallback);
      - a linked name, injury chip, jersey, season PPR rank and Sleeper PPR
        projection;
      - the depth behind him.
    - The offensive line, the defense in its base formation, K and P show as
      a compact grid.
    - The starter is the first player not Out/IR/PUP/suspended. "En lugar de"
      marks a backup moving up. `qb_start` reorders the QB spot.
    - Injury tags come from Sleeper, with ESPN's roster as fallback. Sleeper's
      "NA" is not an injury tag and is dropped.
    - **Banca** (user 2026-11-04): everyone else on ESPN's roster, which
      includes IR, PUP and practice squad, as a plain table with no photos.
      Columns: Pos, linked name with jersey, status, depth-chart role, and
      projection with season rank.
      - Role reads "2º WR1" for the direct backup, "(fuera)" for the listed
        starter who isn't playing, and is blank when he isn't on the chart.
      - Sorted by position (`BENCH_ORDER`), then role, then name. Cells don't
        wrap, so a narrow card scrolls with the name column frozen.
  - **After any edit to `podcast_app.html`, syntax-check the script** before
    reloading:
    `node -e "const s=require('fs').readFileSync('scripts/podcast_app.html','utf8');new Function(s.split('<script>')[1].split('</script>')[0])"`.
    A single bad character blanks the whole app. Wk 9: double quotes inside a
    `TH(...)` tooltip string left it stuck on "Cargando…". Tooltip text uses
    no straight double quotes; use « » or nothing.
  - **Every player name is a link to his Sleeper page** (user 2026-11-04,
    after the Lesiones tab had plain names).
    - Tables build links with `sleeperLink(pid, name)`. The data must carry
      the `pid`: injuries get it from `PlayerIndex`, and the backfield chip and
      recap mates carry theirs.
    - Prose (rundown, sheet notes, verdicts, recap text) gets links from
      `autoLink()` after every render. It uses an index of every full name
      with a pid in the week's data (plus the name without Jr./II/III),
      matched longest first, never inside an existing link, button, header or
      code.
    - Surnames alone ("Fagnano") stay plain, since a surname alone could
      match the wrong player.
    - Links inside clickable rows (`data-go`) don't trigger the row.
    - A new list of names ships with pids. Check: open Lesiones, Guion and
      Recap and confirm the names are links with no `a a` nesting.
  - **Uso**: usage bars, where the bar is the last 3 games and the tick mark
    is the season.
  - **Lesiones**: `injuries`.
  - **Guion**: the game's rundown segment.
  - **Hoja completa**: the game's full sheet markdown.
- **Player tables** (Fantasy, Uso, Jugadores clave and the Recap player tables;
  user 2026-11-04): class `pl` freezes the player column on horizontal scroll
  (`pl rank` also freezes the `#` column before it). Every header is built with
  `TH(label, tip)`, and its `data-tip` text explains the column (a floating
  tooltip on hover, or on tap on mobile). A new column in any of these tables
  ships with its tooltip.
  Practices for every player table, current and future (user 2026-11-04):
  - **Keep the player column narrow.** Tags go on their own line under the
    name, never beside it: injury, ▲/▼ usage trend, 📈 adds. Build the cell
    with `playerName(pos, nameHtml, [chips])`, or with `playerCell(c, extra)`
    on recap rows; `injChip(text, bad)` builds the injury tag. Notes ("se
    perdió N de los últimos 3", the why) go in a line below that wraps. The
    column is capped at 220px.
  - **Frozen and tooltipped by default.** A new player table gets class `pl`
    (`pl rank` if a `#` column comes first) and `TH(label, tip)` headers whose
    tip says what the number is, the period (last 3 in bold vs season in
    grey), and what the ▲/▼ or rank means.
  - **Model and betting terms carry tooltips too** (user 2026-11-04). SRS, FPI,
    ATS, market %, SRS line and 🚩 are each defined once in the app's `TIP`
    object and reused everywhere they show:
    - the Cartelera headers;
    - the Resumen model legend and win-% labels (class `tipu`);
    - every Comparación row label, matched by prefix in `ROW_TIPS`;
    - the last-5 ATS and O/U chips;
    - the Recap results headers.

    A new team-stat row in `podcast_prep.TEAM_METRICS` gets its `ROW_TIPS`
    entry in the same commit.
  - **Layering:** the frozen column is z-index 1, the sticky tabs bar is 3 so
    rows scroll under it, and the mobile sidebar is 5. Keep new sticky or fixed
    elements consistent with that.
  - **Check before committing:**
    - Scroll a wide table sideways: nothing peeks out to the left of the
      frozen column.
    - Scroll down: rows pass under the tabs.
    - Hover a header: its tooltip appears.
    - On the mobile preset there is no page-level horizontal overflow.

**Contract with the rundown:** the app splits it on `### AWAY @ HOME`
headers (ESPN codes, e.g. `WSH`), and skips the `## Partido por partido` heading.
It pulls these bullets by their exact labels:
- `- **El pick:**`
- `- **Noticias:**` (also shown as the "Noticias del partido" card on Resumen)
- `- **Historia:**`
- `- **Fantasy:**`

Rename any of these and that block goes empty in the app.

Shortcuts:
- J/K or ↑/↓: next or previous game
- ←/→ or 1-9, 0 (tenth tab): switch tab
- G: back to the slate
- /: search
- T: theme
- ?: help

**Adding a metric** (the order the QB attempts and yds/pase work followed):
1. In `podcast_prep.py`, read the stat in `load_sleeper`. Aggregate it in
   `agg()` for both windows (last 3 and season). Put a minimum-sample guard
   on any rate (`None` under 5).
2. Expose it in the structure the app reads: `usage_data` rows, or the
   game's fantasy players in `sheet`.
3. Print it in the sheet markdown (header plus row), in Spanish.
4. In `podcast_app.html`, render a cell for it. Use the same last 3 = bold,
   season = grey convention, ▲/▼ only past a stated threshold, and add one
   line to that tab's legend card explaining it.
5. Re-run, then verify in the browser:
   - every game and every tab, checked with JS text checks for
     `undefined`/`NaN` (screenshots can lag a frame behind)
   - 375px mobile width with no horizontal scroll
   - no console errors
6. Document it in §1 and §7, and commit the code, the regenerated week and
   this file together.

### Sharing the app (artifact)

When the user wants to share the app ("hazlo un artifact", "para compartir"),
build a self-contained copy and publish it:

```
python3 scripts/podcast_static.py [week] [season]   # → reports/<season>/podcast/weekNN/podcast-app-share.html (gitignored)
```

An artifact has no server, blocks remote images and fetch, and keeps only a
plain `#name` hash. So the build takes `podcast_app.html` as is and:
- embeds the week's `/api/week` payload;
- embeds the team logos and the offensive starters' Sleeper headshots as
  data: URIs, shrunk to 88px with `sips` (full thumbs made the page 10.9 MB;
  now ~3 MB). Every other avatar shows initials and logos fall back to the
  colored chip;
- swaps the router for plain hashes (`#cartelera`, `#recap`,
  `#general-guion`, `#cin-atl-fantasy`);
- hides Actualizar and the week picker.

To publish:
1. Preview it first with `preview_start {name: "podcast-share-preview"}`
   (http.server on :8791 over `reports/`). Check every game and tab for
   `undefined`/`NaN` and that no `<img>` has a remote src.
2. Publish with the artifacts `publish_files` tool (`as: index.html`,
   title "Podcast NFL · Semana N", icon mic).
3. To refresh the same link (same week), rebuild and republish with that
   artifact's slug and `base_version`.

Each week gets its own artifact; its link is in STATUS.md. The copy is a
frozen snapshot, so say on handoff when its data was generated.

## 7. Explaining the numbers (answer in Spanish, with his rows)

When he asks what something means, answer in Spanish: define it, give the
formula, then read it off his own screenshot or game, and end with the
on-air takeaway.
- **SRS** (Simple Rating System): each team's point margin, adjusted for
  opponents and home field. Blowouts are capped at ±21 a game, home field
  is worth 1.5 points, and the rating shrinks toward 0 by n/(n+3) early in
  the season.
  - SRS line = home rating − away rating + 1.5.
  - The 🚩 flag needs SRS AND FPI to disagree with the market by ≥2 pts in
    the same direction.
  - Neither model sees this week's injuries.
- **Yds/pase vs Yds/target**: the QB's gross yards per attempt (sacks
  excluded), and a receiver's yards per time he's targeted (incompletions
  count against him).
  - Volume times efficiency is the read: many attempts at a low yds/pase is
    empty volume.
  - A high yds/target on a small sample is usually one long catch.
  - An RB near 10 yds/target isn't sustainable.
- **How to read the Fantasy table** (row by row):
  - Bold = the team's last 3 games; grey = season.
  - PPR on top, half below. A small gap between them means few catches.
  - Targets: share of the team's targets. On the QB row it's attempts per
    game, with ▲/▼ at a gap of ≥3.
  - Yds/pase · yds/target: ▲/▼ only at a gap of ≥1 yard. A 0.9 gap gets no
    arrow, so say "flat", not "falling".
  - Grey only, with no bold number: under 5 targets in the window, so there
    is no recent rate.
  - "se perdió N de los últimos 3": the bold numbers come from fewer games,
    so treat them as a sample, not a trend.
  - 📈: Sleeper adds over the last 48h. Explain WHY he's trending (role
    change, injury, trade rumor) before calling him a play.
  - Columns off the right edge: Acarreos (carry share), Snaps (last 3) and
    Rival (opponent's rank out of 32 in points allowed to the position;
    green = 8 softest, red = 8 toughest).
- **Ranking (Jugadores clave / 📊 panel)**: the position rank for the season
  in total PPR, PPR per game and ½ PPR per game, from Sleeper's weekly stat
  lines re-scored.
  - Per-game ranks only count players with at least half their team's games
    (min 2), so one spike week can't top the list; below that the rank is
    "—".
  - Every player with a snap is ranked, so a backup shows as QB51.
  - On air: "es WR18 por partido pero WR24 en total" means he missed games.
- **Calendario del resto**: built in three steps.
  1. Each defense is ranked 1-32 by PPR points per game allowed to each
     position this season (1 = softest).
  2. Each remaining week through 17 shows the opponent's rank for the
     player's position. Those are the colored cells, and they span the full
     1-32.
  3. The headline number is the schedule's **place among the 32 teams' schedules**
     at that position (1 = easiest), ranked by the average of those cells,
     plus a separate place for weeks 15-17 (fantasy playoffs).
  - The raw average always sits between ~9 and ~23, because 8-9 opponents
    average out. That's why it is only in the tooltip, never the headline
    (user asked 2026-11-04 why nothing was 1º or 32º).
  - Points allowed are raw, not opponent-adjusted, so early in the season a
    defense that faced two elite WR rooms looks softer than it is.
- **How to read the Uso table**:
  - The bar is the last 3 games and the tick is the season.
  - % backfield = (carries + catches) ÷ all of the team's RB touches.
  - Air yards are COMPLETED air yards only.
  - The read line under each table labels the backfield ("un solo hombre",
    "reparto claro", "comité") and the target tree ("árbol concentrado",
    "reparto abierto").

## 8. Recap + waivers (Monday/Tuesday, the episode's opening segment)

The recap and waiver segment opens each episode. It goes over the week just
played: results against the line, the games themselves, the injuries, and
waiver priorities **by position** for a general audience. Run it after the
Sunday games. Run it again after MNF if a Monday game matters, because
injuries and stat lines are still settling. Waivers clear Tuesday night, so
the waiver half goes stale after that.

### 8.1 Data

```
python3 scripts/podcast_recap.py [week]     # default: the week just played
```
→ `reports/<season>/podcast/weekNN/recap-prep.md` + `recap.json`, written into
the folder of the week that was played. It runs in about 10s and grades
`podcast_picks.json` for that week. Unfinished games (MNF) show as pending;
re-run once they're final.

What it holds:
- **Our picks**: each graded W/L/pending, plus the week and season record.
- **Results vs the closing line**: who covered and by how much, the
  over/under, and records for favorites, home teams and overs.
  - "Donde más falló el mercado" lists the three biggest cover margins.
    Before calling one a story, find the cause: a turnover avalanche, a QB
    injury, or a blowout script.
- **Injuries that move fantasy**: ESPN's per-game injury list, keeping only
  entries dated at or after kickoff, so pregame inactives drop out. Each
  injured player gets:
  - his role before this week (backfield touches, targets or snaps)
  - his snap % in this game
  - whoever absorbed the role, with that player's rostered %
  - the latest Sleeper news headline

  A teammate only counts as having absorbed the role if the injured player
  actually lost it: he was ruled out, didn't play, or played under 60% of
  his usual snaps.
- **Game by game**:
  - the box score: yards, yards per play, per pass and per carry,
    turnovers, 3rd down, sacks taken, red zone, time of possession
  - the top 5 PPR lines
  - **usage that changed** vs the season before this week: backfield share
    +20 pts, target share +10, snaps +25, or a starter cut to half his snaps
  - the injuries
- **Waivers for next week, by position** (a pool of QB 8, RB 12, WR 12, TE 8, DST 8):
  - Who qualifies: rostered in ≤50% of Sleeper **redraft** leagues
    (`api.get_ownership`, the research endpoint), or 50-80% when the role
    changed this week (an inherited role or a usage jump); never Out/IR.
  - Projection: the average of Sleeper's projection re-scored in PPR and a
    **usage-implied projection**. Sleeper lags role changes by days (wk 8:
    Mike Washington Jr. at 81% of the LV backfield was projected 5.2; his
    usage implied 18.6).
    - RB: this week's share × the team's RB PPR per game.
    - WR/TE: target share × team targets per game × league PPR per target.
  - Tier, from the CLAUDE.md FAAB ladder:
    - **A** (30-60%): inherited ≥55% of a backfield.
    - **B** (15-25%): any other inherited role, or a projection at or above
      the position's starter line (QB12/RB24/WR24/TE12).
    - **C** (1-5%): everyone else.
  - DST streamers: next week's projection in standard scoring, against the
    opponent's implied total from the market.
- **Para comprar, vender y vigilar** (added from the user's week 8 notes):
  - **Rachas**: 3+ straight games with RB 100+ scrimmage yards or 17+
    carries, WR 8+ targets, TE 7+ targets, or QB 20+ points. Each comes with
    the next 4 opponents' rank vs the position.
  - **Perdieron el rol sin lesión**: an RB whose backfield share fell 25+
    pts from ≥45% (wk 8: Jeanty, 71% → 16%), or a WR/TE at ≥15% of targets
    who drew ≤5% while playing half the snaps or more (Omar Cooper: 0
    targets on 78% of the snaps). Tagged when the game was a blowout.
  - **Titulares que fallaron**: a starter-level player (season average at
    the QB12/RB24/WR24/TE12 line) who scored under half his average.
    - "Uso intacto" means his share held at ≥85% of normal, which makes him
      a buy-low candidate. Otherwise "el uso también bajó".
    - Each one comes with his schedule.
  - **Mariscales en duda**: any QB besides the season's starter who took
    ≥10% of the snaps or 2+ passes, tagged as injury relief, blowout mop-up,
    or with the game still in play.
  - **"Sin <QB>"**: when a QB lost his game to injury, his top 3 targets'
    lines with the backup in (wk 8: Flowers 0/5 without Lamar).
- **Most-added on Sleeper (24h)**: the platform's list, with each player's
  week. Every name on it needs a WHY before it becomes a call (CLAUDE.md:
  investigate huge add counts). A player can trend because of somebody
  else's injury (wk 8: Singletary at 503k adds on a bye week).

### 8.2 Research layer (2 parallel subagents)

1. **Injuries**: diagnosis, MRI, timeline and Monday's coach quotes for every
   row in "Lesiones que mueven el fantasy", and for every starter who left a
   game. Ask the decisive question for each one: who starts at that position
   in week N+1? (wk 8: BAL lost Lamar, Huntley AND Fagnano in one game.)
2. **Roles**: why each 📈 player is trending, and whether each usage jump
   will last. Was it a teammate's injury, a depth-chart move, or blowout
   garbage time? Cross-check `data/intel/expert_takes.json`.

**Starters tagged in Sleeper are an injury list too** (user 2026-11-23:
"Kyren Williams y Saquon Barkley tienen lesiones, esas son importantes").
ESPN's per-game injury list missed Barkley leaving PIT@PHI with a neck injury
(possible stinger). So before writing either the recap or the preview:
1. Scan the sheet's Fantasy tables for every RB1, WR1-2, TE1 and QB with an
   injury chip (Cuestionable, Dudoso or Fuera).
2. Give the injury agent those names explicitly, and ask for "left the game
   and did not return" for each team's starters.
3. Each tagged starter gets:
   - a line in Lesiones (recap) and in that game's Noticias (preview);
   - a fantasy call that names the risk: "arranca si juega, como RB2", plus
     who replaces him.

The mechanical tier is a starting point. Research moves it:
- An A tier holds only if the injury is multi-week.
- A one-week fill-in drops to C.
- A role confirmed by the coach moves up a tier.
- **A usage jump in a blowout loss is a script, not a role.** Check the
  score before you trust a share.

### 8.3 The spoken recap (Claude writes it)

→ `reports/<season>/podcast/weekNN/recap.md`, in Spanish, written to be
spoken, with the same conventions as §3. The app shows each `##` section as
a card at the top of the Recap tab, so keep these headings:

```
# Recap semana N
## Lo que pasó: the 3 stories of the week (one line each, with the number that proves it)
## Nuestros picks: record + one honest post-mortem line per loss (what we missed, not "bad luck")
## Contra la línea: favorites/home/overs, the biggest market miss and WHY
## Lesiones: each one → timeline → who replaces him → fantasy verdict
## Comprar, vender y vigilar: buy low / sell / earned status / status the box score oversells / watch list (see below)
## Partido por partido: one "### AWAY @ HOME" per game with "- **El dato:**" — the single most important fact of that game (user 2026-11-09), shown on the game's card in the Recap tab
## Waivers por posición: RB / WR / TE / QB / DST, each a RANKED list of 5+ as "1. Name (team, % in leagues): why — FAAB %"
## Los que NO: the trap adds (a trending name whose role isn't real), with the stat that says so
```

**Partido por partido = 3 numbered takeaways per game** (user 2026-12-14, repeated
2026-12-21: "recuerda los 3 takeaways por partido... estadísticas interesantes que
no se puedan detectar o ver simple"). Each host says one, so all three stand alone.
- Block: `- **El dato:**`, then nested `**Contra el casino:**`, `**1.**` (the
  headline), `**2.**`, `**3.**`.
- Takeaways carry stats the box score doesn't show, from nflverse play-by-play
  (`play_by_play_<season>.csv.gz`, nflverse-data releases, updated the morning
  after): success rate, EPA on third down / after turnovers, win probability lows,
  YAC over expected, CPOE, aDOT, pass rate over expected, minutes in the lead, one
  play that flipped the spread or total, usage-expected fantasy points vs actual.
- Rank each one against every team-game of the season and say the sample
  ("el más bajo entre 455 partidos"). Open with `## Cómo leer los números`, one
  plain line per metric. No English acronyms on air.
- A turnover credited to a defender needs the recovery checked (wk 15: Garrett
  had two strip-sacks, but Dallas lost only one).

Waiver rules (the same discipline as the weekly report):
- **Rank several per position (user 2026-11-02).** Give at least 5 for each of
  RB, WR, TE, QB and DST, numbered 1-N. The script's pool is larger than
  that (QB 8, RB 12, WR 12, TE 8, DST 8), so research can drop the traps and
  still leave 5. A position with fewer than 5 real adds says so, and the
  rest of its list is labeled as streamers or deep-league names.
- **"Libre en X%"**: players rostered in 50-80% of leagues make the pool only
  when their role changed this week (wk 8: Allgeier at 58%, Coleman at 75%).
  Rank them with everyone else, and say how many leagues they're still free
  in.
- **Priority goes by position, and inside each position by rest-of-season
  role.** A one-week boom is not a role. Lead with the add that changes
  rosters: an inherited workhorse role, then a starting job, then streamers.
- Back every call with its usage numbers (user 2026-11-09: snaps and touch
  shares on every recommended waiver).
  - Every name in the spoken list carries the week's numbers, with the
    season before in parentheses:
    - RB: snaps, backfield, carries and targets.
    - WR/TE: snaps and targets.
    - QB: snaps and the share of team carries.
  - The app's waiver tables show the same split as columns (`USE_COLS`), and
    the sheet stacks them in one cell. The data comes from `recap.json`
    `now`/`pre`: `snap`, `touch`, `rush`, `tgt`.
  - **Snaps can overturn a backfield share.** Wk 9: Kiner had 44% of the
    backfield on 17% of the snaps, all garbage time, and moved from #3 to #4
    with a lower bid. Mumpfield (44% snaps, 5% targets) is a bet on Puka's
    vacated 34%, not a proven role. Say which one it is.
  - A name outside the script's pool (wk 9: Mumpfield, Brissett) gets its
    numbers from the week's Sleeper stat rows before it goes on the list.
- Give the FAAB % from the tier, after research has adjusted it. Bids are
  always odd numbers.
- Keep it league-agnostic. Never mention his rosters or his leagues on air.
  His own waivers are the weekly report's and the newsletter's job.

**Comprar, vender y vigilar** (what the user's own recap notes cover, wk 8). Every
call carries its usage number and, when it's about the future, the schedule:
- **Buy low**: a player who flopped while his usage held, with a soft
  schedule ahead (wk 8: London 26% of targets and Bijan 79% of the
  backfield after Penix's 4 INTs).
- **Sell**:
  - a streak about to end: a starter coming back, or the schedule turning
    (Braelon Allen: 4 straight 100-yard games, and Breece returns)
  - a role lost to a coach's decision (Jeanty)
  - a team you can't trust (the Chargers: Hampton played 18 of 61 snaps)
- **Status earned vs. status the box score oversells**:
  - Earned (wk 8: Coleman is Denver's RB1, Gordon has a workload): call it
    with its numbers.
  - Oversold: say so with the number (Bucky "RB1" on 30 of 60 snaps in a
    0-completion game; Tuten "league winner" on 27 of 54 snaps against a
    tough schedule).
- **Downstream of injuries**: a hurt QB drags his receivers. Say who loses
  value, not just who gains it.
- **QB watch**: a benching, or a backup's snaps. Blowout mop-up (wk 8:
  Richardson's 13 snaps in a 35-point loss) is not a QB change unless
  something else says so.
- **Trade rumors and "visibly frustrated" reads are color.** Label them as
  color.
- **Check every schedule claim against the ranks.** "Good schedule coming
  up" was wrong for Tuten in week 8.

**When the user pastes his own notes** (WhatsApp/Twitter style, often in
English):
1. Treat them as input to the recap, not as text to copy.
2. Check every stat against the week's Sleeper rows and our scoring. (Wk 8:
   nearly all held up. Jones's "under 7" was 4.6 and 8.5 in our PPR.)
3. Fold the ones that hold up into the recap in Spanish and in his framing.
   Move picks if a note changes a call. (Wk 8: Emmett Johnson moved from
   "Los que NO" to a stash, because he's the clean handcuff to Walker's 21
   carries.)
4. **Push back with the number wherever the data disagrees.** (Wk 8: Tuten's
   schedule, Bucky as an RB1, selling Jefferson after 9 targets on 51 of 53
   snaps, "Richardson SZN" off blowout snaps.) He wants that friction.
5. If his notes cover a kind of analysis the script doesn't produce yet,
   add it to the script and to this section. That's how this section
   started.

### 8.4 Close out

Commit `recap-prep.md`, `recap.json`, `recap.md` and `podcast_picks.json`
together.

**Un dato por partido** (user 2026-11-09). Every game gets one `El dato`
line, verified against the recap sheet. Pick the fact a listener remembers
and that changes a fantasy or betting read: a target share, a backfield
takeover, a turnover avalanche, a QB change, or the biggest miss against the
total. A box-score curiosity doesn't qualify. The MNF game gets a "se juega
esta noche" line until it's final.
- `podcast_app.load_recap` returns the `### AWAY @ HOME` blocks as
  `spoken_games`.
- The Recap tab shows each `El dato` as a callout at the top of that game's
  card.
- The `##` sections stay as the cards above.

**Two points per game** (user 2026-11-16: "1-2 important points of what
happened and how it affects that team's future or fantasy"). Under `El dato`
(the headline), indent two sub-bullets:
- `**Contra el casino:**` (user 2026-11-16) the closing spread, who covered
  and by how much, and the closing total against the actual points (altas or
  bajas, by how much). Generate it from `recap.json` `results`: `line_txt`,
  `ats`, `cover_by`, `total`, `ou`. Never type it by hand;
- `**Qué pasó:**` the box-score fact with its usage number;
- `**Qué significa:**` the forward read: standings or division race, who
  starts at QB next week, a role that changed, and the fantasy action.

`block()` keeps indented lines, so the app's game card shows all three.
Every number is checked against `recap-prep.md`. Standings come from records
after the game.

**The waiver ruling lives in recap.md.** The mechanical tiers in the
waiver tables below it are only the starting point. Wk 9 example: the
script put Singletary at A, and research dropped him to "Los que NO",
because Skattebo returns Thursday and Singletary ran 1.5 yds/carry. When
they disagree, say so to the user. In chat, give the record, the 3 injuries that matter most, and the
top waiver per position with its FAAB.

