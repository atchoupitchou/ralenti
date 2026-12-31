"""The private admin page's layout: UX's mock-up (ux/maquettes/admin, validated by the user on 20 Dec 2026: « 1. plus
anciens d'abord 2. oui, la frise », and a light theme with a switch). Phone first, read only, in French (its one
reader's language). render(data) takes what collect.py gathered and returns the whole page.

Order (layout A, the user, 30 Dec 2026: « Q3) A »): « Mis à jour il y a … » (red past 2 h), then five tabs. « À toi »:
one list of what waits for a gesture of the user, a card each with the agent who asks, the verb and the button, filtered
by agent (decisions, texts to settle, answers to read, captures to look at, what is late, the alerts). « Feuille de
route »: the frieze of the next dates, the subjects that ended. « Lire »: the studies, the captures and the texts (the
last two are their own documents, shown in a frame). « Chiffres »: audience, consumption, networks. « Coulisses »: the
crawler's limits, the index of games, the door (attempts on the admin's address, with no address and no identity), the
schema (its own page).
"""
import datetime as dt
import zoneinfo
import json
import re
import unicodedata
import urllib.parse
from html import escape as e

import bar  # the one bar of the admin's pages

PARIS = zoneinfo.ZoneInfo("Europe/Paris")
MONTHS = ["janv.", "févr.", "mars", "avr.", "mai", "juin", "juil.", "août", "sept.", "oct.", "nov.", "déc."]
MONTHS_LONG = ["Janvier", "Février", "Mars", "Avril", "Mai", "Juin", "Juillet", "Août", "Septembre", "Octobre", "Novembre", "Décembre"]
DAYS = ["lun.", "mar.", "mer.", "jeu.", "ven.", "sam.", "dim."]
MONTH_OF = {"janv": 1, "jan": 1, "févr": 2, "fév": 2, "fev": 2, "mars": 3, "avr": 4, "mai": 5, "juin": 6, "juil": 7, "août": 8, "aout": 8,
            "sept": 9, "oct": 10, "nov": 11, "déc": 12, "dec": 12}
REFERRERS = {"(direct)": "Adresse tapée", "www.google.com": "Google", "google.com": "Google", "l.threads.com": "Threads", "www.threads.com": "Threads",
             "github.com": "GitHub", "m.facebook.com": "Facebook", "www.facebook.com": "Facebook", "l.facebook.com": "Facebook", "m.baidu.com": "Baidu",
             "www.bing.com": "Bing", "duckduckgo.com": "DuckDuckGo", "t.co": "X"}
PAGES = {"home": "Accueil", "/web": "/web", "/tv": "/tv", "match and team pages": "Pages de match (Explorer)", "VPN pages": "Ralenti & VPN", "other": "Autres pages"}


def n(v) -> str:
    """1 234 (a thin no-break space), 1,54 for a decimal."""
    if isinstance(v, float):
        return ("%.2f" % v).replace(".", ",")
    return f"{int(v):,}".replace(",", " ")


def day_s(d: dt.date, weekday: bool = True) -> str:
    return (DAYS[d.weekday()] + " " if weekday else "") + ("1er" if d.day == 1 else str(d.day)) + " " + MONTHS[d.month - 1]


def plain(md: str) -> str:
    """A roadmap cell without its Markdown marks."""
    s = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", md)
    return re.sub(r"[`*]", "", s).replace("\\|", "|").strip()


def short(text: str, limit: int = 62) -> str:
    """A subject's short title: its first clause, cut at a word (the roadmap's own « Titre » column when it has one)."""
    full = plain(text)
    s = re.split(r" : | \(|, | ; |\. ", full, 1)[0].strip()
    if len(s) < 14:  # « échéance » alone says nothing
        s = full
    if len(s) > limit:
        s = s[:limit].rsplit(" ", 1)[0].rstrip(",;:") + "…"
    return s[:1].upper() + s[1:]


def subject_title(row: dict) -> str:
    """A roadmap subject's title on this page; the thread of the user's answers hangs on it (route.py)."""
    return row.get("Titre") or short(row.get("Sujet", ""))


def topic(title: str) -> str:
    """The key of a subject's thread: its title in plain lower-case letters (as carnet.py's slug)."""
    s = unicodedata.normalize("NFKD", plain(title)).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")[:80] or "x"


AGENTS = ["contenu", "périmètre", "android", "web", "ux", "orchestre"]  # the order of the filters of « À toi »
AGENT_AS = {"perimetre": "périmètre", "scope": "périmètre", "orchestrateur": "orchestre", "main": "android"}
AGENT_RE = re.compile(r"(?<![/\w.-])(contenu|périmètre|perimetre|android|web|ux|orchestre|orchestrateur)(?![\w-])", re.I)


def agent_of(*texts) -> str:
    """The first agent named in these texts, in the order given; the orchestrator when none is."""
    for text in texts:
        m = AGENT_RE.search(plain(text or ""))
        if m:
            return AGENT_AS.get(m.group(1).lower(), m.group(1).lower())
    return "orchestre"


def answer(title: str, state: str, *context, to: str = "", word: str = "") -> str:
    """The « Répondre » button of a subject (UX's mock-up, ux/maquettes/route-commentaires): it opens the panel, which
    shows the subject in full: its state and each (label, text) of the context. `to`: the agent the card names, so the
    button says « Répondre à android » (the user, 30 Dec 2026, layout A); `word`: its own word instead (« Voir la ligne »)."""
    ctx = "\n".join("%s\t%s" % (k, plain(v)) for k, v in context if plain(v or ""))
    word = word or "Répondre" + (" à " + to if to else "")
    return ('<button class="rp" type="button" data-topic="%s" data-title="%s" data-state="%s" data-ctx="%s" data-word="%s">%s</button>'
            % (topic(title), e(plain(title)), e(state), e(ctx), e(word), e(word)))


def todo(agent: str, verb: str, title: str, act: str, more: str = "", order: int = 9, cls: str = "", q: str = "") -> str:  # q: « Q3@2026-12-29 », a question and its day
    """One card of « À toi »: the agent who asks, the verb (Décider, Arrêter un texte, Répondre, Regarder), what it is
    about, and the one gesture. The page's script writes the cards it finds in the browser's data the same way."""
    key = agent if agent in AGENTS else "autre"
    return (f'<article class="card tc{" " + cls if cls else ""}" data-a="{e(agent)}" data-o="{order}"{' data-q="%s" data-since="%s"' % (e(q.split("@")[0]), e(q.partition("@")[2])) if q else ""}><span class="tc-a a-{AGENTS.index(key) if key in AGENTS else 9}">{e(agent)}</span>'
            f'<div class="tc-b"><span class="tc-v">{e(verb)}</span><p class="tc-t">{title}</p>{more}</div><div class="tc-x">{act}</div></article>')


def since(text: str, today: dt.date):
    """« 10 déc. » in a cell: the date, in the last twelve months."""
    m = re.search(r"(\d{1,2})(?:er)?\s+([a-zéûô]+)\.?", text.lower())
    if not m or m.group(2).rstrip(".") not in MONTH_OF:
        return None
    month, day = MONTH_OF[m.group(2).rstrip(".")], int(m.group(1))
    try:
        d = dt.date(today.year, month, day)
    except ValueError:
        return None
    return d if d <= today else dt.date(today.year - 1, month, day)


def days_s(k: int) -> str:
    return "aujourd’hui" if k <= 0 else "1 jour" if k == 1 else "%d jours" % k


def bars(rows: list, limit: int = 5, other: str = "Autres") -> str:
    """Horizontal bars: [(label, value)], the largest first, the tail gathered."""
    rows = sorted(((k, v) for k, v in rows if v), key=lambda x: -x[1])
    if not rows:
        return '<div class="note">Rien sur la période.</div>'
    head, tail = rows[:limit - 1] if len(rows) > limit else rows, rows[limit - 1:] if len(rows) > limit else []
    if tail:
        head.append(("%s (%d)" % (other, len(tail)), sum(v for _, v in tail)))
    top = max(v for _, v in head)
    return '<div class="bars">' + "".join(
        f'<div class="hb"><span title="{e(k)}">{e(k)}</span><i style="width:{max(2, round(100 * v / top))}%"></i><b>{n(v)}</b></div>' for k, v in head) + "</div>"


def meter(value: float, limit: float) -> tuple:
    """(html, state): green under three quarters of the limit, amber above, red past it."""
    share = value / limit if limit else 0
    state = "bad" if share > 1 else "warn" if share >= .75 else "ok"
    cls = "" if state == "ok" else " " + state
    return f'<div class="meter{cls}"><i style="width:{min(100, max(1, round(100 * share)))}%"></i></div>', state


STATE = {"ok": '<span class="st ok">✓ sous la limite</span>', "warn": '<span class="st warn">▲ moins d’un quart de marge</span>',
         "bad": '<span class="st bad">✕ au-dessus de la limite</span>'}


def summed(days: dict, keys: list, field: str) -> dict:
    out = {}
    for k in keys:
        for name, v in (days.get(k, {}).get(field) or {}).items():
            out[name] = out.get(name, 0) + v
    return out


MARKS = {"✓": "ok", "!": "wa", "✗": "no"}
ASK_MAX = 400  # « Ce qu'il faut » past that is a journal, not a question: the card folds it (UX, 25 Dec 2026)
SENTENCE = re.compile(r"(.+?[.?!…](?:\s*»)?)(?=\s|$)", re.S)
ADVICE = re.compile(r"(?:^|(?<=[\s»*]))(Conseil|Recommandation)\s*:\s*")


def ask_parts(cell: str) -> dict:
    """What a waiting row asks, from its « Ce qu'il faut » cell as the orchestrator writes it (UX's mock-up
    ux/maquettes/admin-decider): the question of today in one sentence; then up to three lines of where things stand,
    each starting with ✓ (settled), ! (to watch) or ✗ (blocked); then « Conseil : … ». The lines are parted by <br> (a
    Markdown table cell is one line); a ✓, a ✗ or « Conseil : » in the run of the text starts a line too. A cell longer than 400 signs,
    or one that does not follow the form, gives its first sentence as the question, its « Conseil » or
    « Recommandation » sentence as the advice, and everything else goes to the fold: the card never becomes a wall
    again. {ask, facts: [(class, sign, text)], advice: (word, text) or None, rest: what the card does not show}."""
    text = re.sub(r"\s*<br\s*/?>\s*", "\n", cell.replace("\\|", "|")).strip()
    lines = [x.strip() for x in re.split(r"\n|\s+(?=[✓✗]\s)|\s+(?=\**(?:Conseil|Recommandation)\s*:)", text) if x.strip()]
    if len(plain(" ".join(lines))) <= ASK_MAX and lines and lines[0].lstrip("* ")[:1] not in MARKS:  # the signs a reader sees
        ask, facts, advice, rest = lines[0], [], None, []
        for x in lines[1:]:
            bare = x.lstrip("* ")
            m = ADVICE.match(bare)
            if m and advice is None:
                advice = (m.group(1), bare[m.end():].strip().rstrip("*").strip() if x.startswith("*") else bare[m.end():].strip())
            elif bare[:1] in MARKS and bare[1:2] in (" ", " ") and len(facts) < 3:
                facts.append((MARKS[bare[0]], bare[0], x[x.index(bare[0]) + 1:].strip()))
            else:
                rest.append(x)
        return {"ask": ask, "facts": facts, "advice": advice, "rest": "\n".join(rest)}
    flat = " ".join(lines)
    m = SENTENCE.match(flat)
    ask = m.group(1) if m and len(m.group(1)) <= 260 else short(plain(flat), 200)
    advice, m = None, ADVICE.search(flat)
    if m:
        end = SENTENCE.match(flat[m.end():])
        advice = (m.group(1), (end.group(1) if end else flat[m.end():])[:400].strip().rstrip("*").strip())
    ask = ask.strip("* ")
    if ask.startswith("«") and ask.endswith("»") and ask.count("«") == 1:  # the whole question in quotes: without them (UX)
        ask = ask[1:-1].strip()
    return {"ask": ask, "facts": [], "advice": advice, "rest": text}


def decide(road: dict, today: dt.date) -> tuple:
    """(cards, count): what waits for the user's decision, the oldest first. One card per subject, read as a question
    and not as a journal: the agent who asks, the number the user answers by (Q3), the question, the advice, the
    button; where things stand and the history are folded under it."""
    sec = next((s for s in road.get("sections", []) if s["title"].lower().startswith("en attente")), None)
    if not sec or not sec["rows"]:
        return "", 0
    cols = sec["columns"]
    items = []
    for r in sec["rows"]:
        row = dict(zip(cols, r))
        d = since(row.get("Depuis", ""), today)
        age = (today - d).days if d else None
        num = re.search(r"\(\*{0,2}([QS]\d{1,3})\*{0,2}\)", row.get("Sujet", ""))
        who = agent_of(row.get("Qui", ""), row.get("Détail", ""))  # the orchestrator's « Qui » column, else the first agent its detail names
        items.append((age if age is not None else -1, subject_title(row), row.get("Ce qu'il faut", ""), row.get("Détail", ""),
                      (num.group(1) + ("@" + d.isoformat() if d else "")) if num else "", who,
                      answer(subject_title(row), "En attente de toi" + (" · depuis le " + day_s(d, False) if d else ""),
                             ("Le sujet", row.get("Sujet", "")), ("Ce qu’il faut", row.get("Ce qu'il faut", "")), ("Détail", row.get("Détail", "")), to=who)))
    items.sort(key=lambda x: -x[0])

    def card(it) -> str:
        age, title, what, detail, num, who, button = it
        badge = f'<span class="age{" old" if age > 7 else ""}">{days_s(age)}</span>' if age >= 0 else '<span class="age">sans date</span>'
        k = ask_parts(what)
        facts = "".join(f'<li><span class="{cls}">{sign}</span><span>{md_inline(text)}</span></li>' for cls, sign, text in k["facts"])
        advice = f'<p class="dc-adv"><b>{k["advice"][0]} :</b> {md_inline(k["advice"][1])}</p>' if k["advice"] and k["advice"][1] else ""
        hist = [x for x in (k["rest"], detail.replace("\\|", "|").strip()) if x]
        fold = (f'<details class="dc-h"><summary>Où en est-on</summary>{"<ul class=dc-f>%s</ul>" % facts if facts else ""}'
                + "".join("<p>" + "<br>".join(md_inline(line) for line in x.split("\n")) + "</p>" for x in hist) + "</details>") if hist or facts else ""
        head = f'{"<span class=dc-q>%s</span> " % num.split("@")[0] if num else ""}{e(plain(title))} {badge}'
        return todo(who, "Décider", head, button, f'<p class="dc-ask">{md_inline(k["ask"])}</p>{advice}{fold}', 1, "dc", num)
    return "".join(card(i) for i in items), len(items)


def roadmap(road: dict, today: dt.date) -> tuple:
    """(the cards of what is late, the frieze of the next dates, late count); what has no date is counted and folded.
    The late cards are shown in « À toi », the frieze in « Feuille de route »."""
    context = lambda row: [(k, row.get(k, "")) for k in ("Sujet", "Qui", "Quand", "État", "Détail")]
    late = road.get("late", [])
    lh = ""
    for x in late:
        row, due = x["row"], dt.date.fromisoformat(x["due"])
        title, who = subject_title(row), agent_of(row.get("Qui", ""))
        button = answer(title, f"En retard de {days_s((today - due).days)} · prévu {day_s(due)}", *context(row), word="Voir la ligne")
        lh += todo(who, "En retard", e(plain(title)), button,
                   f'<small class="tc-s"><b class="bad">{days_s((today - due).days)} de retard</b> · prévu {day_s(due)} · {e(plain(row.get("Qui", "")))} · Feuille de route</small>', 5)
    late_html = lh
    dated, undated, running = [], [], 0
    for s in road.get("sections", []):
        if s["title"].startswith("Fait") or s["title"].lower().startswith("en attente") or "Sujet" not in s["columns"]:
            continue
        for r in s["rows"]:
            row = dict(zip(s["columns"], r))
            running += s["title"].startswith("En cours")
            m = re.search(r"\d{4}-\d{2}-\d{2}", row.get("Échéance", ""))
            title = subject_title(row)
            kind = "En cours" if s["title"].startswith("En cours") else "Prévu"
            if m and m.group(0) >= today.isoformat():
                d = dt.date.fromisoformat(m.group(0))
                dated.append((d, title, plain(row.get("Qui", "")), answer(title, f"{kind} · {day_s(d)}", *context(row))))
            elif not m:
                undated.append((title, plain(row.get("Qui", "")), plain(row.get("Quand", "") or row.get("État", "")),
                                answer(title, kind + " · sans date", *context(row))))
    dated.sort()
    def frieze(rows) -> list:
        """One list a month."""
        out, month = [], None
        for d, title, who, button in rows:
            if (d.year, d.month) != month:
                month = (d.year, d.month)
                out.append(f'<li class="m">{MONTHS_LONG[d.month - 1]}{"" if d.year == today.year else " %d" % d.year}</li>')
            out[-1] += f'<li><time>{DAYS[d.weekday()]} {d.day}</time><div><b>{e(title)}</b><small>{e(who)}</small>{button}</div></li>'
        return out
    # The next eight dates, three months at most: a month a column on a wide screen (UX, 22 Dec 2026).
    months = sorted({(x[0].year, x[0].month) for x in dated[:8]})[:3]
    shown = [x for x in dated[:8] if (x[0].year, x[0].month) in months]
    cols, later = frieze(shown), dated[len(shown):]
    if not dated:
        cols = ['<li class="m">Aucune date à venir dans la feuille de route</li>']
    tl = '<div class="months" style="--k:%d">%s</div>' % (len(cols), "".join('<ul class="tl">%s</ul>' % c for c in cols))
    fold = ""
    if undated or later:
        label = (f"{len(later)} dates plus tard · " if later else "") + f"{running} sujets en cours · {len(undated)} sans date"
        more = f'<ul class="tl">{"".join(frieze(later))}</ul>' if later else ""
        fold = (f'<details class="fold"><summary class="more">{label}</summary>{more}<div class="und">'
                + "".join(f'<div class="l"><b>{e(t)}</b><small>{e(w)}{" · " + e(q[:90]) if q else ""}</small>{b}</div>' for t, w, q, b in undated) + "</div></details>")
    return (late_html if late else "", f'<div class="card next"><h3>Prochains objectifs</h3>{tl}{fold}</div>', len(late))


def spark(values: list, limit: int) -> str:
    """Devices a day as a line, the threshold dotted at the top."""
    if len(values) < 2:
        return ""
    top = max(limit, max(values))
    y = lambda v: round(78 - 72 * v / top, 1)
    step = 300 / (len(values) - 1)
    pts = " ".join(f"{round(i * step, 1)},{y(v)}" for i, v in enumerate(values))
    return (f'<svg class="sp" viewBox="0 0 300 84" preserveAspectRatio="none" role="img" aria-label="Appareils par jour sur {len(values)} jours">'
            f'<line x1="0" x2="300" y1="{y(limit)}" y2="{y(limit)}" stroke="#5c6b62" stroke-dasharray="3 4"/>'
            f'<polyline fill="none" stroke="#b9f100" stroke-width="2" stroke-linejoin="round" points="{pts}"/>'
            f'<circle cx="300" cy="{y(values[-1])}" r="4" fill="#b9f100" stroke="#131f1a" stroke-width="2"/></svg>')


def audience(data: dict, today: dt.date) -> str:
    days, lim = data.get("days", {}), data["limits"]["devices"]
    full = [k for k in sorted(days) if k < today.isoformat()]  # today is not over
    week, before = full[-7:], full[-14:-7]
    val = lambda keys, f: [days[k][f] for k in keys if days[k].get(f) is not None]
    avg = lambda xs: round(sum(xs) / len(xs)) if xs else 0
    dev = val(week, "devices")
    last = days.get(full[-1], {}) if full else {}
    m, _ = meter(avg(dev), lim)
    series = [(k, days[k]["devices"]) for k in full[-30:] if days[k].get("devices") is not None]
    first = dt.date.fromisoformat(series[0][0]) if series else today
    lastd = dt.date.fromisoformat(series[-1][0]) if series else today
    kinds = summed(days, week[-1:], "device_kinds")
    kind_s = " · ".join(f"{v} {name}" for name, v in (("appli Android", kinds.get("app", 0)), ("navigateur", kinds.get("browser", 0)), ("télé", kinds.get("tv", 0))) if v)
    devices = (f'<div class="card"><div class="kpi"><h3>Appareils qui utilisent Ralenti, par jour</h3></div>'
               f'<div class="bigv"><strong>{avg(dev)}</strong><span>en moyenne sur {len(dev)} jours · {last.get("devices", "?")} hier</span></div>'
               f'{m}<div class="scale"><span>0</span><span>seuil : {lim} par jour</span></div>{spark([v for _, v in series], lim)}'
               f'<div class="scale"><span>{day_s(first, False)}</span><span>pointillé : {lim}</span><span>{day_s(lastd, False)}</span></div>'
               f'<div class="note">Appli Android, /tv et /web réunis, sans les appareils de la maison ni les robots.{" Hier : " + kind_s + "." if kind_s else ""}</div></div>')
    exact = lambda keys: [k for k in keys if not days[k].get("visits_rounded")]
    vis, vis_b = val(exact(week), "visits"), val(exact(before), "visits")
    apk = lambda keys: sum((days[k].get("apk_browser") or 0) for k in keys)
    visits = (f'<div class="card kpi"><h3>Visites du site, par jour</h3><div class="v">{avg(vis)}<small>sur {len(vis)} jours</small></div>'
              f'<div class="note">{last.get("visits", "?")} hier' + (f' · {avg(vis_b)} la semaine d’avant' if vis_b else "") + '</div></div>')
    apks = (f'<div class="card kpi"><h3>Appli téléchargée</h3><div class="v">{apk(week)}<small>en 7 jours</small></div>'
            f'<div class="note">{apk(before)} les 7 jours d’avant · depuis un navigateur</div></div>')
    sc = data.get("search") or {}
    sdays = (sc.get("days") or [])[-7:]
    if sdays:
        until = dt.date.fromisoformat(sdays[-1]["key"])
        google = (f'<div class="card kpi"><h3>Google, 7 derniers jours connus <span style="font-weight:400">(jusqu’au {day_s(until, False)})</span></h3>'
                  f'<div class="v">{n(sum(r["impressions"] for r in sdays))}<small>affichages</small> &nbsp;{n(sum(r["clicks"] for r in sdays))}<small>clics</small></div>'
                  + bars([(r["key"], r["impressions"]) for r in sc.get("queries", [])], 4, "Autres recherches") + '<div class="note">Recherches : affichages.</div></div>')
    else:
        google = '<div class="card kpi"><h3>Google</h3><div class="note">Search Console n’a pas répondu.</div></div>'
    wk = exact(week)
    refs = {}
    for k, v in summed(days, wk, "referrers").items():
        name = REFERRERS.get(k, k)
        refs[name] = refs.get(name, 0) + v
    three = (f'<div class="grid three" style="margin-top:10px">'
             f'<div class="card kpi" id="cc"><h3>D’où viennent les visites ({len(wk)} jours)</h3>{bars(list(summed(days, wk, "countries").items()), 5, "Autres pays")}</div>'
             f'<div class="card kpi"><h3>Par où elles arrivent</h3>{bars(list(refs.items()), 5)}</div>'
             f'<div class="card kpi"><h3>Pages les plus vues</h3>{bars([(PAGES.get(k, k), v) for k, v in summed(days, wk, "pages").items()], 6)}</div></div>')
    return (f'<div class="grid two">{devices}<div class="grid"><div class="grid two" style="grid-template-columns:1fr 1fr">{visits}{apks}</div>{google}</div></div>{three}')


def paris(iso: str) -> dt.datetime:
    """A run's UTC time, in Paris."""
    t = dt.datetime.fromisoformat(iso.replace("Z", "+00:00"))
    return (t if t.tzinfo else t.replace(tzinfo=dt.timezone.utc)).astimezone(PARIS)


def mins(s: int) -> str:
    """6 min 36, held together by no-break spaces; 7 min for a round number."""
    m, sec = divmod(int(s), 60)
    return ("%d\u00a0min\u00a0%02d" % (m, sec) if sec else "%d\u00a0min" % m) if s >= 60 else "%d\u00a0s" % s


LONG_GUESS = 600  # a run of ten minutes or more is taken as one that rebuilt every match page, until the crawler says so itself


def duration(runs: list, limit: int) -> str:
    """A run's length: the median of the last 24 (one run alone never raises the alarm), their bars, the oldest on the
    left, the limit dotted; the runs that rebuilt every match page hatched, being long by nature (the user, 20 Dec 2026:
    « oui, historique des passages »; UX's mock-up)."""
    last = sorted(runs, key=lambda r: r["at"])[-24:]
    secs = sorted(r["seconds"] for r in last)
    median = secs[len(secs) // 2] if len(secs) % 2 else (secs[len(secs) // 2 - 1] + secs[len(secs) // 2]) // 2
    top, height = max(max(secs), limit), 64
    full = lambda r: r["pages_full"] if r.get("pages_full") is not None else r["seconds"] >= LONG_GUESS
    bars = ""
    for r in last:
        t = paris(r["at"])
        tip = "%d\u00a0h\u00a0%02d · %s" % (t.hour, t.minute, mins(r["seconds"])) + (" · pages de match refaites" if full(r) else "") + ("" if r["ok"] else " · échec")
        bars += f'<i class="{"lg" if full(r) else ""}" style="height:{max(2, round(height * r["seconds"] / top))}px" title="{tip}"></i>'
    first = paris(last[0]["at"])
    state = ('<span class="st warn">▲ médiane au-dessus de %s</span>' % mins(limit) if median > limit else '<span class="st ok">✓ médiane sous la limite</span>')
    longs = sum(1 for r in last if full(r))
    note = (f'<i class="sw"></i> {longs} long{"s" if longs > 1 else ""} (pages refaites) · ' if longs else "") + f"max {mins(secs[-1])}"
    return (f'<div class="card kpi dur"><h3>Durée d’un passage</h3><div class="v">{mins(median)}<small>médiane, {len(last)} passages</small></div>'
            f'<div class="runs" style="height:{height}px"><span class="lim" style="bottom:{round(height * limit / top)}px"></span>{bars}</div>'
            f'<div class="ax"><span>{first.hour} h {first.minute:02d}</span><span>pointillé : {mins(limit)}</span><span>maintenant</span></div>{state}'
            f'<div class="note one" title="Hachuré : un passage long, qui a refait les pages de match ; c’est normal.">{note}</div></div>')


def robot(data: dict, today: dt.date) -> str:
    c, lim = data.get("crawler") or {}, data["limits"]
    out = []
    q = c.get("quota_today") or {}
    if q.get("units") is not None:
        m, st = meter(q["units"], lim["quota"])
        out.append(f'<div class="card kpi"><h3>Quota YouTube du jour</h3><div class="v">{n(q["units"])}<small>sur {n(lim["quota"])}</small></div>{m}{STATE[st]}'
                   '<div class="note">remis à zéro à 9 h, heure de Paris</div></div>')
    else:
        out.append('<div class="card kpi"><h3>Quota YouTube du jour</h3><div class="note">Le compteur du robot n’a pas répondu.</div></div>')
    runs = c.get("runs") or []
    week_ago = (dt.datetime.combine(today, dt.time()) - dt.timedelta(days=6)).isoformat()
    recent = [r for r in runs if r["at"] >= week_ago]
    if runs:
        out.append(duration(runs, lim["run_seconds"]))
    if c.get("feed_bytes"):
        m, st = meter(c["feed_bytes"], lim["feed_bytes"])
        out.append(f'<div class="card kpi"><h3>Taille du flux</h3><div class="v">{n(c["feed_bytes"] / 1e6)} Mo<small>sur {n(lim["feed_bytes"] / 1e6).rstrip("0").rstrip(",")} Mo</small></div>{m}{STATE[st]}'
                   f'<div class="note">{n(c.get("matches", 0))} matchs · {c.get("leagues", "?")} compétitions</div></div>')
    if runs:
        fails = [r for r in recent if not r["ok"]]
        by = {}
        for r in fails:
            k = paris(r["at"]).date().isoformat()
            by[k] = by.get(k, 0) + 1
        cells = ""
        for i in range(6, -1, -1):
            d = today - dt.timedelta(days=i)
            k = by.get(d.isoformat(), 0)
            cells += f'<i class="f">{"LMMJVSD"[d.weekday()]} {k}</i>' if k else f'<i>{"LMMJVSD"[d.weekday()]}</i>'
        if fails:
            at = [paris(r["at"]) for r in fails[:3]]
            when = ", ".join(day_s(t.date()) + " %d h %02d" % (t.hour, t.minute) for t in at)
            st = f'<span class="st bad">✕ {e(when)}{"…" if len(fails) > 3 else ""}</span>'
        else:
            st = '<span class="st ok">✓ aucun échec</span>'
        out.append(f'<div class="card kpi"><h3>Passages en échec, 7 jours</h3><div class="v">{len(fails)}<small>sur {len(recent)} connus</small></div><div class="days">{cells}</div>{st}'
                   '<div class="note">GitHub ne donne que les 100 derniers passages.</div></div>')
    return f'<div class="grid four">{"".join(out)}</div>'


def gauge(value: float, limit: float) -> tuple:
    """(html, word) for a free allowance: a mark at half, amber past it, red from four fifths (scope, 23 Dec 2026)."""
    share = value / limit if limit else 0
    state = "bad" if share >= .8 else "warn" if share >= .5 else "ok"
    word = ("✕ limite gratuite dépassée" if share > 1 else "▲ alerte : plus de 80 %" if share >= .8
            else "▲ plus de la moitié" if share >= .5 else "✓ sous la moitié")
    cls = "" if state == "ok" else " " + state
    return (f'<div class="meter half{cls}"><i style="width:{min(100, max(1, round(100 * share)))}%"></i></div>'
            f'<span class="st {state}">{word} · {round(100 * share)} %</span>')


def big(v: float) -> str:
    """1,53 million, 381 913."""
    return (n(v / 1e6) + " million" + ("s" if v >= 2e6 else "")) if v >= 1e6 else n(int(v))


def consumption(data: dict, today: dt.date) -> str:
    """What Cloudflare counts against its free allowances, and what a visit costs in requests and writes
    (the user, 23 Dec 2026: « ce sont des états de consommation qu'on doit suivre de près »)."""
    u, lim, days = data.get("usage"), data["limits"], data.get("days", {})
    if not u:
        return '<div class="card kpi"><h3>Consommation Cloudflare</h3><div class="note">Cloudflare n’a pas répondu à cette mise à jour.</div></div>'
    t, y = today.isoformat(), (today - dt.timedelta(days=1)).isoformat()
    out = []
    # Workers: a day's allowance, so today's count, with yesterday and the week's highest beside it
    w = {d: sum(v.values()) for d, v in u["workers"].items()}
    top = max(w, key=w.get) if w else t
    out.append(f'<div class="card kpi"><h3>Requêtes des Workers, aujourd’hui</h3><div class="v">{n(w.get(t, 0))}<small>sur {n(lim["workers_day"])} par jour</small></div>{gauge(w.get(t, 0), lim["workers_day"])}'
               f'<div class="note">hier : {n(w.get(y, 0))} · plus haut des 9 jours : {n(w.get(top, 0))} le {day_s(dt.date.fromisoformat(top), False)} ({round(100 * w.get(top, 0) / lim["workers_day"])} %) · jour en heure UTC</div>'
               + '<div class="cw">' + bars([(k.replace("ralenti-", ""), v) for k, v in (u["workers"].get(t) or {}).items()], 5)
               + '</div><div class="note">par Worker, aujourd’hui · au-delà de la limite, les requêtes en trop sont refusées</div></div>')
    # R2 class A: a month's allowance, with where the month is heading
    a_days = u["r2_a_days"]
    a = sum(a_days.values())
    last = [a_days.get((today - dt.timedelta(days=i)).isoformat(), 0) for i in range(1, 8)]
    pace = sum(last) / max(1, len([x for x in last if x]))
    start, end = (dt.date.fromisoformat(x) for x in u["period"])
    proj = a + pace * (end - today).days
    # The week holds whole rewrites of every page, which android now forbids itself. Beside it, the ordinary pace: what
    # the robot says it sent on the last three whole days outside those rewrites (one page sent is one write); without
    # the robot's count, yesterday's pace.
    sent = (data.get("crawler") or {}).get("pages_days") or {}
    three = [sent[k]["sent"] - sent[k]["full"] for k in ((today - dt.timedelta(days=i)).isoformat() for i in (1, 2, 3)) if k in sent]
    calm = sum(three) / len(three) if three else a_days.get(y, 0)
    proj_y = a + calm * (end - today).days
    calm_s = (f'Hors réécritures complètes ({n(int(calm))} par jour, moyenne des {len(three)} derniers jours d’après le robot)' if three else 'Au rythme d’hier seulement')
    span = f'du {day_s(start, False)} au {day_s(end, False)}'
    extra = lambda v: max(0, -(-(v - lim["r2_a_month"]) // 1_000_000)) * 4.5  # billed by the million begun (Cloudflare's documentation, read by android on 23 Dec 2026)
    out.append(f'<div class="card kpi"><h3>R2, opérations de classe A, cette période</h3><div class="v">{big(a)}<small>sur 1 million gratuit</small></div>{gauge(a, lim["r2_a_month"])}'
               f'<div class="note">écritures et listes · hier : {n(a_days.get(y, 0))} · rythme des 7 derniers jours : {n(int(pace))} par jour</div>'
               f'<div class="note"><b>Fin de la période ({day_s(end, False)}), à ce rythme : {big(proj)}</b> ({round(100 * proj / lim["r2_a_month"])} %)'
               + (f' · coût estimé : {n(float(extra(a)))} $ à ce jour, {n(float(extra(proj)))} $ à la fin de la période (4,50 $ par million entamé au-delà du premier, d’après la documentation de Cloudflare lue par android)' if proj > lim["r2_a_month"] else '')
               + f'</div><div class="note">{calm_s} : {big(proj_y)} ({round(100 * proj_y / lim["r2_a_month"])} %), soit {n(float(extra(proj_y)))} $. La moyenne des 7 jours contient des réécritures complètes des pages, qu’android ne fait plus.</div>'
               + '<div class="cw">' + bars([(k.replace("ralenti-", ""), v) for k, v in u["r2_a_buckets"].items()], 4)
               + '</div><div class="note">par espace de stockage · pour rester gratuit : moins de 32 000 par jour</div></div>')
    b = sum(u["r2_b_days"].values())
    out.append(f'<div class="card kpi"><h3>R2, opérations de classe B, cette période</h3><div class="v">{big(b)}<small>sur 10 millions gratuits</small></div>{gauge(b, lim["r2_b_month"])}'
               f'<div class="note">lectures · hier : {n(u["r2_b_days"].get(y, 0))}</div></div>')
    st = u["storage"]
    total = sum(x["bytes"] for x in st.values())
    out.append(f'<div class="card kpi"><h3>R2, stockage</h3><div class="v">{n(total / 1e9)} Go<small>sur {n(lim["r2_bytes"] / 1e9).split(",")[0]} Go gratuits</small></div>{gauge(total, lim["r2_bytes"])}'
               + '<div class="cw">' + bars([(k.replace("ralenti-", ""), round(v["bytes"] / 1e6)) for k, v in st.items()], 4)
               + f'</div><div class="note">en Mo, par espace · {n(sum(x["objects"] for x in st.values()))} fichiers</div></div>')
    q = ((data.get("crawler") or {}).get("quota_today") or {}).get("units")
    if q is not None:
        out.append(f'<div class="card kpi"><h3>Quota YouTube du jour</h3><div class="v">{n(q)}<small>sur {n(lim["quota"])} (notre plafond)</small></div>{gauge(q, lim["quota"])}'
                   '<div class="note">Google en donne 10 000 par jour ; le détail est dans « Robot »</div></div>')
    # What one human visit costs: yesterday, a whole day
    v = (days.get(y) or {}).get("visits")
    if v:
        out.append(f'<div class="card kpi"><h3>Charge par visite humaine, hier (robots compris)</h3><div class="v">{n(round(w.get(y, 0) / v))}<small>requêtes de Worker pour une visite humaine</small></div>'
                   f'<div class="note">{n(v)} visites humaines hier pour {n(w.get(y, 0))} requêtes : c’est toute la charge de la journée, robots et nos propres passages compris, divisée par les visites humaines. '
                   'Une page vue par une personne ne demande elle-même que 1 à 5 requêtes (d’après android). Ce nombre doit baisser quand l’audience monte ; sinon la montée en charge coûtera. '
                   'Les écritures R2, elles, viennent du robot et ne dépendent pas des visites.</div></div>')
    # The likeliest figure first: a hurried eye keeps the first amount (UX, 23 Dec 2026). One whole rewrite of the pages
    # is as many writes as there are pages in the store.
    rewrite = (u["storage"].get("ralenti-pages") or {}).get("objects") or 38_000
    ends = ([f'{n(float(extra(proj_y)))} $ sans réécriture complète'] + ([f'{n(float(extra(proj_y + rewrite)))} $ dès une seule'] if extra(proj_y + rewrite) != extra(proj_y) else [])
            if three else [f'{n(float(extra(proj_y)))} $ au rythme d’hier']) + [f'{n(float(extra(proj)))} $ au rythme des 7 derniers jours']
    paid = (f'<p class="paid"><b>Facturé à ce jour, estimé : {n(float(extra(a)))} $</b> · fin de période ({day_s(end, False)}) : {", ".join(ends)} · cause : écritures des pages (R2 classe A)</p>'
            if extra(proj) else '<p class="paid"><b>Rien à payer</b> : tout est sous les limites gratuites, et le reste à ce rythme.</p>')
    return (paid + f'<div class="grid three">{"".join(out)}</div>'
            '<p class="note">Limites de l’offre gratuite de Cloudflare. Repère à 50 %, alerte à 80 % (un message à l’orchestrateur, une fois par limite). '
            '' + f'Période de facturation {span}, en heure UTC : début lu sur la facture du 23 déc., retour au {day_s(end + dt.timedelta(days=1), False)} supposé (à confirmer dans Facturation) ; la facture elle-même n’est pas lisible par l’admin.</p>')


def road_at(road: dict) -> str:
    try:
        d = dt.datetime.fromisoformat(road["updated"])
    except (KeyError, ValueError, TypeError):
        return ""
    d = d.astimezone(PARIS)
    return "modifiée " + day_s(d.date()) + ", %d h %02d" % (d.hour, d.minute)


MODES = [("index", "Mode index", "le match existe d’abord au calendrier, la vidéo s’y rattache ou est écartée"),
         ("calendrier", "Calendrier sans mode index", "le calendrier connaît le match ; sinon le robot en fait un à partir du titre"),
         ("titres", "Sans calendrier", "le match vient du titre de la vidéo ; un fantôme à paire d’équipes unique ne se voit pas"),
         ("cartes", "Cartes des soirées", "combats rattachés par la carte de chaque soirée")]


ROUNDS = {"LAST_128": "64es de finale", "LAST_64": "32es de finale", "LAST_32": "16es de finale", "LAST_16": "8es de finale",
          "QUARTER_FINALS": "quarts de finale", "SEMI_FINALS": "demi-finales", "FINAL": "finale"}
KINDS = {"absent": "absent d’une source", "heure": "heure", "score": "score", "club": "club"}


def doubles_alert(ix: dict) -> str:
    """Two clubs the robot files under one, seen as one club written in two games of a cup round (the Paris FC under
    PSG bug, 21 Dec 2026). Nothing while there is none."""
    rows = ix.get("cup_doubles") or []
    if not rows:
        return ""
    li = ""
    for x in rows:
        names = " et ".join("«\u00a0%s\u00a0»" % e(w) for w in x["written"]) or e(x["club"])
        rnd = ROUNDS.get(x.get("round"), (x.get("round") or "").replace("_", " ").lower())
        li += f'<li><b>{e(x["cup"] or "?")}</b>{" · " + e(rnd) if rnd else ""} · {names} rangés sous le même club ({e(x["club"])})</li>'
    return (f'<div class="card late dbl"><h3>{"Clubs confondus" if len(rows) > 1 else "Club confondu"} dans une coupe · {n(len(rows))}</h3><ul>{li}</ul>'
            '<p class="note">Le même club est écrit dans deux matchs d’un même tour : deux clubs différents sont rangés sous un seul, et l’un des deux matchs porte un mauvais nom.</p></div>')


def cross_block(ix: dict) -> str:
    """What the sources of a league's calendar disagree on, a week each side: a table of the leagues read in several
    sources, then the differences, three shown and the rest folded."""
    cross = ix.get("cross")
    if cross is None:
        return ""
    if not cross:
        return '<div class="card rej"><h3>Croisement des sources</h3><p class="none">Aucune compétition n’est encore lue dans plusieurs sources.</p></div>'
    alone = [x for x in cross if not x.get("read", True)]  # the second source is not read yet: nothing to compare
    cross = sorted((x for x in cross if x.get("read", True)), key=lambda x: (-x["n"], x["name"].lower()))

    def when(v, ref=None) -> str:
        """A kick-off in seconds, in Paris time; with its day when it is not the day of the line."""
        t = dt.datetime.fromtimestamp(v, dt.timezone.utc).astimezone(PARIS)
        hour = "%d\u00a0h\u00a0%02d" % (t.hour, t.minute)
        return hour if ref is None or t.date() == ref else "%02d/%02d à %s" % (t.day, t.month, hour)

    def said(kind, v, ref) -> str:
        if v is None:
            return "absent"
        if kind in ("absent", "heure") and isinstance(v, (int, float)):
            return when(v, ref)
        if kind == "club":
            return "club inconnu de nos tables" if v == "club not in our tables" else e(str(v))
        return e(str(v))
    total = sum(x["n"] for x in cross)
    tr = lambda x: (f'<tr><th title="{e(", ".join(x["sources"]))}">{e(x["name"])}</th><td>{n(x["games"])}</td><td>{n(x["confirmed"])}</td><td>{n(x["single"])}</td>'
                    f'<td>{"<span class=fa>%d</span>" % x["n"] if x["n"] else "<span>0</span>"}</td></tr>')
    head = '<thead><tr><th></th><td>Matchs</td><td>Confirmés</td><td>1 source</td><td>Écarts</td></tr></thead>'
    hot, quiet = [x for x in cross if x["n"]], [x for x in cross if not x["n"]]
    body = f'<table>{head}<tbody>{"".join(tr(x) for x in hot)}</tbody></table>' if hot else ""
    if quiet:
        k = len(quiet)
        label = (f'et {n(k)} autre{"s" if k > 1 else ""} sans écart' if hot else f'{n(k)} compétition{"s" if k > 1 else ""}, sans écart')
        body += f'<details class="fold{"" if hot else " solo"}"><summary class="more">{label}</summary><table>{head}<tbody>{"".join(tr(x) for x in quiet)}</tbody></table></details>'
    items = []
    for x in hot:
        for d in x["differences"]:
            day, ref = "", None
            if isinstance(d.get("kickoff"), (int, float)):
                ref = dt.datetime.fromtimestamp(d["kickoff"], dt.timezone.utc).astimezone(PARIS).date()
                day = " · %02d/%02d" % (ref.day, ref.month)
            says = " · ".join(f'{e(s)}\u00a0: {said(d["kind"], v, ref)}' for s, v in d["says"].items())
            items.append(f'<li><b>{e(x["name"])}</b>{day} · {e(d["game"])} · <em>{e(KINDS.get(d["kind"], d["kind"] or "?"))}</em>{" · " + says if says else ""}</li>')
    if items:
        label = f"Voir les {n(len(items))}" + (f" premiers ({n(total)} en tout)" if total > len(items) else "")
        if len(items) > 5:  # a fold only past five; opened, its button sits under what it showed (UX)
            lst = f'<ul>{"".join(items[:3])}</ul><details class="fold under"><summary class="more">{label}</summary><ul>{"".join(items[3:])}</ul></details>'
        else:
            lst = f'<ul>{"".join(items)}</ul>'
    else:
        lst = ""
    if not cross:
        title = "Croisement des sources"
        body = '<p class="none">Aucune compétition n’est encore lue dans deux sources.</p>'
    else:
        title = f'Croisement des sources · {n(total)} écart{"s" if total > 1 else ""}' if total else "Croisement des sources · aucun écart"
    if alone:
        k = len(alone)
        lst += (f'<p class="note">{n(k)} compétition{"s" if k > 1 else ""} lue{"s" if k > 1 else ""} dans une seule source pour l’instant\u00a0: '
                f'{e(", ".join(sorted(x["name"] for x in alone)))}.</p>')
    srcs = sorted({s for x in cross for s in x["sources"]})
    games, conf = sum(x["games"] for x in cross), sum(x["confirmed"] for x in cross)
    if cross:  # the whole in one line, readable with every fold closed
        body = f'<p class="none">{n(conf)} match{"s" if conf > 1 else ""} confirmé{"s" if conf > 1 else ""} par deux sources sur {n(games)}.</p>' + body
    note = ("le calendrier de chaque compétition lu dans plusieurs sources, une semaine de part et d’autre"
            + (" · sources : " + e(", ".join(srcs)) if srcs else "") + " · heures de Paris")
    return f'<div class="card rej idx cross"><h3>{title}</h3><p class="note">{note}</p>{body}{lst}</div>'


def index_block(data: dict) -> tuple:
    """(html, ghosts): a table per way a video finds its match, its count and ghosts in the title (no tiles: UX, 22 Dec
    2026), the first on the left, the others and the sources' crossing stacked on the right; in each, only the leagues with
    a video still set aside or a ghost stay open, then the last videos set aside (UX's mock-up, ux 0738d0b0)."""
    ix = data.get("index")
    if not ix or not ix.get("leagues"):
        return '<div class="card"><div class="note">L’index du robot n’a pas pu être lu.</div></div>', None
    by = {m: [] for m, _, _ in MODES}
    for x in ix["leagues"].values():
        by.setdefault(x.get("mode"), []).append(x)
    plural = lambda k, word: "%s %s%s" % (n(k), word, "s" if k > 1 else "")
    total, tables = 0, []
    for mode, title, note in MODES:
        rows = by.get(mode) or []
        if not rows:  # a way no league uses any more says nothing (calendar without index, emptied on 20 Dec 2026)
            continue
        surveyed = [x for x in rows if x["ghosts"] is not None]
        g = sum(x["ghosts"] for x in surveyed)
        total += g
        em = ('<em>fantômes non relevés</em>' if not surveyed else f'<em class="bad">{plural(g, "fantôme")}</em>' if g else '<em class="ok">0 fantôme</em>')
        count = plural(len(rows), "compétition") if not tables else n(len(rows))  # the word once, in the first title
        hot = lambda x: x["rejected"] or x["ghosts"] or x["maybe"]
        rows.sort(key=lambda x: (-(x["ghosts"] or 0), -(x["maybe"] or 0), -x["rejected"], x["name"].lower()))
        shown, quiet = [x for x in rows if hot(x)], [x for x in rows if not hot(x)]

        def tr(x) -> str:
            if x["ghosts"] is None:
                cell = "—"
            else:
                cell = (f'<span class="fa">{x["ghosts"]}</span>' if x["ghosts"] else "<span>0</span>") + (f'<small>+{x["maybe"]} ?</small>' if x["maybe"] else "")
            return f'<tr><th title="{e(x["name"])}">{e(x["name"])}</th><td>{n(x["matches"])}</td><td>{n(x["videos"])}</td><td>{n(x["rejected"])}</td><td>{cell}</td></tr>'
        head = '<thead><tr><th></th><td>Matchs</td><td>Vidéos</td><td>Écartées</td><td>Fantômes</td></tr></thead>'
        if not rows:
            body = '<p class="none">Aucune compétition.</p>'
        elif not shown and not surveyed:  # the fights: one line while all is quiet
            body = f'<p class="none">{e(" · ".join(x["name"] for x in rows))} : 0 écartée, fantômes non relevés</p>'
        else:
            body = f'<table>{head}<tbody>{"".join(tr(x) for x in shown)}</tbody></table>' if shown else ""
            if quiet:
                label = f'et {plural(len(quiet), "autre")} sans écartée ni fantôme' if shown else f'{plural(len(quiet), "compétition")}, sans écartée ni fantôme'
                body += f'<details class="fold"><summary class="more">{label}</summary><table>{head}<tbody>{"".join(tr(x) for x in quiet)}</tbody></table></details>'
        tables.append(f'<div class="card"><h3>{title} · {count} · {em}</h3><p class="note">{note}</p>{body}</div>')
    rej = ix.get("rejects") or []

    def li(r) -> str:
        day = ""
        if r.get("seen"):
            t = paris(r["seen"])
            day = " · %02d/%02d" % (t.day, t.month)
        title = r["title"] if len(r["title"]) <= 72 else r["title"][:72].rstrip() + "…"
        return f'<li><b>{e(r["league"] or "?")}</b>{day} · {e(title)}</li>'
    current = ix.get("current")
    if current is not None:  # one list, of the videos still set aside; the others are history, counted in a quiet line
        still = [r for r in rej if r.get("still")]
        found = max(0, (ix.get("rejects_total") or len(rej)) - current)
        quiet = (f'<p class="note">{n(found)} autre{"s" if found > 1 else ""} {"ont" if found > 1 else "a"} trouvé {"leur" if found > 1 else "son"} match depuis.</p>'
                 if found else "")
        if current and still:
            label = f"Voir les {n(len(still))}" + (f" plus récentes ({n(current)} en tout)" if current > len(still) else ", de la plus récente à la plus ancienne")
            more = (f'<details class="fold"><summary class="more">{label}</summary><ul>{"".join(li(r) for r in still[3:])}</ul></details>' if len(still) > 3 else "")
            rejected = f'<div class="card rej"><h3>Vidéos encore écartées · {n(current)}</h3><ul>{"".join(li(r) for r in still[:3])}</ul>{more}{quiet}</div>'
        elif current:
            rejected = f'<div class="card rej"><h3>Vidéos encore écartées · {n(current)}</h3><p class="none">Aucune parmi les {n(len(rej))} dernières notées.</p>{quiet}</div>'
        else:
            rejected = f'<div class="card rej"><h3>Aucune vidéo écartée</h3>{quiet}</div>'
    elif rej:
        total_rej = ix.get("rejects_total") or len(rej)
        label = (f"Voir les {n(len(rej))} plus récentes ({n(total_rej)} en tout)" if total_rej > len(rej) else f"Voir les {n(len(rej))}, de la plus récente à la plus ancienne")
        more = (f'<details class="fold"><summary class="more">{label}</summary><ul>{"".join(li(r) for r in rej[3:])}</ul></details>'
                if len(rej) > 3 else "")
        rejected = f'<div class="card rej"><h3>Dernières vidéos écartées</h3><ul>{"".join(li(r) for r in rej[:3])}</ul>{more}</div>'
    else:
        rejected = '<div class="card rej"><h3>Dernières vidéos écartées</h3><p class="none">Aucune.</p></div>'
    right = "".join(tables[1:]) + cross_block(ix)
    cols = (tables[0] if tables else "") + (f'<div class="col">{right}</div>' if right else "")
    return f'{doubles_alert(ix)}<div class="grid two idx">{cols}</div>{rejected}', total


def door(data: dict, today: dt.date) -> str:
    """Attempts on the admin's address, a day at a time: counts only."""
    days = data.get("days", {})
    week = [(today - dt.timedelta(days=i)).isoformat() for i in range(6, -1, -1)]
    if not any("door_login" in days.get(k, {}) for k in week):
        return '<div class="card kpi"><h3>Tentatives sur l’admin</h3><div class="note">Pas encore de compte.</div></div>'
    get = lambda k, f: days.get(k, {}).get(f) or 0
    login, refused = sum(get(k, "door_login") for k in week), sum(get(k, "door_refused") for k in week)
    cells = ""
    for k in week:
        d, r = dt.date.fromisoformat(k), get(k, "door_refused")
        # No red threshold yet (the user, 20 Dec 2026: « on attend quelques jours »): N is set around 27 Dec from ordinary days.
        cells += f'<i class="z">{"LMMJVSD"[d.weekday()]}{" %d" % r if r else ""}</i>'
    t = today.isoformat()
    return (f'<div class="grid two"><div class="card kpi"><h3>Renvoyées à la connexion, 7 jours</h3><div class="v">{n(login)}<small>arrivées sans session</small></div>'
            f'<div class="note">aujourd’hui : {n(get(t, "door_login"))} · la porte Cloudflare Access les arrête avant la page ; tes propres arrivées sans session comptent aussi</div></div>'
            f'<div class="card kpi"><h3>Refusées (403), 7 jours</h3><div class="v">{n(refused)}<small>après la porte</small></div><div class="days">{cells}</div>'
            f'<div class="note">ouvertures réussies aujourd’hui : {n(get(t, "door_opened"))} · refus aujourd’hui : {n(get(t, "door_refused"))} · connexion faite mais identité refusée, ou jeton rejeté par la page</div></div></div>'
            '<p class="note">Un compte seulement : ni adresse IP ni identité demandées ou gardées. Jours en heure UTC.</p>')


def brought(days: dict, net: str, keys: list, match: str = "") -> int:
    """The visits a network brought over these days; `match`: to the pages whose address holds it."""
    return sum(v for k in keys for path, v in ((days.get(k, {}).get("social") or {}).get(net) or {}).items() if match in path)


FIGURES = {"permission": "Statistiques de Threads indisponibles : le jeton n’en a pas la permission."}
LEAGUES = {"epl": "Premier League", "laliga": "La Liga", "seriea": "Serie A", "bundesliga": "Bundesliga", "ligue1": "Ligue 1",
           "ucl": "Ligue des champions", "uel": "Ligue Europa", "uecl": "Ligue Conférence", "nba": "NBA"}


def social(data: dict, today: dt.date) -> tuple:
    """(the « Réseaux » view, Threads' stop as a line for « À toi » or "", the X drafts to see): UX's mock-up
    ux/maquettes/reseaux (the user, 25 Dec 2026: « oui, ça me va »). Threads: its state, its figures when Meta gives
    them, the visits its messages bring. X: the drafts UX wrote, opened in X by a link; no figure of X's own."""
    so, days = data.get("social") or {}, data.get("days") or {}
    th, x = so.get("threads"), so.get("x") or {"drafts": [], "published": 0}
    week, ever = [(today - dt.timedelta(days=i)).isoformat() for i in range(7)], sorted(days)
    stop_line = stop_html = ""
    if th is None:
        block = '<div class="card"><div class="rs-h"><h3>Threads · @ralenti.app</h3></div><div class="note bad">L’état de Threads n’a pas pu être lu à cette mise à jour.</div></div>'
    else:
        stop = th.get("stopped")
        if stop:
            when = "depuis le %s, %s" % (day_s(dt.date.fromisoformat(stop["day"]), False), stop["hour"]) if stop.get("day") else ""
            what = ("Meta a refusé le message sur %s (%s)." % (stop.get("name") or name_of(stop["key"]), stop["why"]) if stop.get("key") else stop.get("why") or stop["raw"])
            stop_line = "Threads est arrêté " + when if when else "Threads est arrêté"
            stop_html = (f'<div class="rs-stop"><p><b>{e(stop_line)}.</b> {e(what)} Rien n’est parti depuis.</p>'
                         f'<button type="button" class="rs-b f" id="rs-go" data-stop="{e(stop["raw"])}">Relancer Threads</button></div>')
        figures, posted = th.get("figures", ""), th.get("posted") or []
        kpi = lambda v, label, small="": f'<div class="rs-k"><b>{v}</b>{label}{" <i>" + small + "</i>" if small else ""}</div>'
        visits = brought(days, "threads", week)
        views = [m["views"] for m in posted if m.get("views") is not None]  # only if the robot writes them (shown to all or not: to be checked)
        kpis = ""
        if not figures:
            if views:
                kpis += kpi(n(sum(views)), "vues, 7 j")
            kpis += kpi(n(sum(m.get("actions") or 0 for m in posted)), "interactions, 7 j", "j’aime, réponses, reposts, citations")
        kpis += kpi(n(visits), "visites amenées, 7 j", "1 pour %d vues" % round(sum(views) / visits) if views and visits else "")
        rows = ""
        for m in posted:
            at = dt.datetime.fromisoformat(m["at"]).astimezone(PARIS).date()
            num = lambda v: "–" if v is None else n(v)
            rows += (f'<tr><td>{day_s(at, False)} · {e(m["name"])}</td>' + ("" if figures else (f'<td class="n">{num(m.get("views"))}</td>' if views else "") + f'<td class="n">{num(m.get("actions"))}</td>')
                     + f'<td class="n">{n(brought(days, "threads", ever, "/match/" + m["key"])) if not m["key"].startswith("nba/") else "–"}</td></tr>')
        table = ('<div class="tw"><table class="rs-t"><thead><tr><th>Message</th>' + ("" if figures else ('<th class="n">vues</th>' if views else "") + '<th class="n">inter.</th>')
                 + f'<th class="n">visites</th></tr></thead><tbody>{rows}</tbody></table></div>') if rows else '<p class="note">Aucun message publié ces 7 derniers jours.</p>'
        grey = "" if not figures else '<p class="note">' + FIGURES["permission"] + "</p>"
        fails = th.get("failed") or []
        if fails:
            grey += ('<p class="note">%d match%s écarté%s après un refus de Meta, sans arrêter le compte : ' % (len(fails), "s" if len(fails) > 1 else "", "s" if len(fails) > 1 else "")
                     + e(" ; ".join(f["name"] for f in fails[:6])) + ".</p>")
        read_at = ""
        if th.get("figures_at"):
            t = dt.datetime.fromisoformat(th["figures_at"]).astimezone(PARIS)
            read_at = " Dernière lecture : %s, %d h %02d." % (day_s(t.date(), False), t.hour, t.minute)
        state = "arrêté" if stop else "actif"
        block = (f'<div class="card"><div class="rs-h"><h3>Threads · @ralenti.app</h3><span class="rs-st {"bad" if stop else "ok"}">{state}</span>'
                 + answer("Réseaux : Threads", "Threads · " + state, ("Arrêt", stop["raw"] if stop else "")) + "</div>"
                 + f'<div class="rs-ks">{kpis}</div>{table}{grey}'
                 + '<p class="note">' + ("" if figures else "Interactions : les compteurs que Threads montre à tous sous chaque message, relevés par le robot toutes les 6 h au plus." + read_at + " ")
                 + "Visites : comptées chez nous, d’après la page d’où vient le visiteur ; un message de NBA ouvre l’appli web, sa visite ne se rattache pas à lui.</p></div>")
    drafts = ""
    for d in x["drafts"]:
        intent = "https://x.com/intent/post?" + urllib.parse.urlencode({"text": d["text"], **({"url": d["url"]} if d["url"] else {})}, quote_via=urllib.parse.quote)
        shown = d["text"] + ("\n" + d["url"].replace("https://", "") if d["url"] else "")
        drafts += (f'<div class="rs-d" data-id="{e(d["id"])}" data-st="{e(d["state"])}"><pre>{e(shown)}</pre><div class="rs-m">'
                   f'<span class="{"bad" if d["length"] > 280 else ""}">{d["length"]} / 280</span>'
                   '<span class="rs-q" hidden>Publié ? <button type="button" class="rs-b f" data-x="publie">Oui</button><button type="button" class="rs-b" data-x="non">Non</button></span>'
                   f'<span class="rs-a"><a class="rs-b f" href="{e(intent)}" target="_blank" rel="noopener noreferrer">Ouvrir dans X</a>'
                   '<button type="button" class="rs-b" data-x="ecarte">Écarter</button></span></div><span class="st bad rs-e" hidden></span></div>')
    k = len(x["drafts"])
    xblock = ('<div class="card"><div class="rs-h"><h3>X</h3><span class="rs-st">à la main</span></div><div class="rs-ks">'
              f'<div class="rs-k"><b id="rs-xn">{k}</b>brouillon{"s" if k > 1 else ""} à voir</div><div class="rs-k"><b>{n(x.get("published") or 0)}</b>publiés, 7 j</div>'
              f'<div class="rs-k"><b>{n(brought(days, "x", week))}</b>visites amenées, 7 j</div></div>'
              + (drafts or '<p class="note" id="rs-none">Aucun brouillon à voir.</p>')
              + '<p class="note">« Ouvrir dans X » ouvre X avec le message déjà écrit : c’est toi qui postes, et tu peux le retoucher là-bas. '
                'Un brouillon jamais ouvert s’efface au bout de 3 jours. Les chiffres propres à X (vues, j’aime) n’y sont pas : il faudrait son API, payante.</p></div>')
    return f'<div class="rs" id="rs">{stop_html}<div class="rs-cols">{block}{xblock}</div></div>', stop_line, k


def name_of(key: str) -> str:
    """A message's game as the view names it: the state file keeps the key alone (reseaux.name_of, without importing
    the module that asks the network)."""
    league, _, slug = key.partition("/")
    slug = re.sub(r"^(\d{4}-\d{2}-\d{2}-|nba-)|-\d{8}$", "", slug)
    return LEAGUES.get(league, league.upper()) + " · " + " ".join(w.upper() if league == "nba" and len(w) <= 3 else w.capitalize() for w in slug.split("-") if w)


def md_inline(s: str) -> str:
    """One line of a study: escaped first, then **bold**, `code` and [text](https://…) links only."""
    s = e(s)
    s = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", s)
    s = re.sub(r"`([^`]+)`", r"<code>\1</code>", s)
    return re.sub(r"\[([^\]]+)\]\((https://[^)\s]+)\)", r'<a href="\2" rel="noopener noreferrer" target="_blank">\1</a>', s)


def md_html(md: str) -> str:
    """A study's simple Markdown (titles, paragraphs, « - » lists, « | » tables), with no HTML of its own let through."""
    out, para, items, rows = [], [], [], []

    def flush():
        if para:
            out.append("<p>" + md_inline(" ".join(para)) + "</p>")
        if items:
            out.append("<ul>" + "".join("<li>" + md_inline(i) + "</li>" for i in items) + "</ul>")
        if rows:
            body = [r for r in rows if not all(re.fullmatch(r":?-{2,}:?", c) for c in r)]
            head = body.pop(0) if len(body) < len(rows) and body else None
            out.append('<div class="tw"><table>' + ("<thead><tr>" + "".join("<th>" + md_inline(c) + "</th>" for c in head) + "</tr></thead>" if head else "")
                       + "<tbody>" + "".join("<tr>" + "".join("<td>" + md_inline(c) + "</td>" for c in r) + "</tr>" for r in body) + "</tbody></table></div>")
        para.clear(), items.clear(), rows.clear()

    for line in md.split("\n"):
        t = line.strip()
        h = re.match(r"(#{1,4})\s+(.*)", t)
        if not t:
            flush()
        elif h:
            flush()
            out.append("<h%d>%s</h%d>" % (4 if len(h.group(1)) <= 2 else 5, md_inline(h.group(2)), 4 if len(h.group(1)) <= 2 else 5))
        elif t.startswith("|"):
            if para or items:
                flush()
            rows.append([c.strip() for c in t.strip("|").split("|")])
        elif re.match(r"[-*]\s+", t):
            if para or rows:
                flush()
            items.append(re.sub(r"^[-*]\s+", "", t))
        elif items and line.startswith(" "):  # a list line that goes on
            items[-1] += " " + t
        else:
            if items or rows:
                flush()
            para.append(t)
    flush()
    return "".join(out)


def studies(data: dict, today: dt.date) -> tuple:
    """Scope's three studies (the user, 23 Dec 2026), kept true every two days: one card each, its date, what it says
    today and what changed, the whole text behind « Lire l’étude ». Returns the cards and how many are late or missing."""
    got = data.get("studies")
    if got is None:
        return '<div class="card"><div class="note">Les études n’ont pas pu être lues.</div></div>', 0
    cards, late = "", 0
    for s in got:
        if s.get("missing"):
            late += 1
            cards += f'<div class="card etu"><h3 class="calm">{e(s["title"])}</h3><div class="note">Pas encore déposée par le périmètre.</div></div>'
            continue
        try:
            d = dt.date.fromisoformat(s.get("maj") or s["file_day"])
        except ValueError:
            d = dt.date.fromisoformat(s["file_day"])
        age = (today - d).days
        old = age > 2
        late += old
        when = "mise à jour " + ("aujourd’hui" if age <= 0 else "hier" if age == 1 else "le " + day_s(d))
        cards += (f'<div class="card etu"><h3 class="calm">{e(s["title"])}</h3>'
                  f'<div class="st {"bad" if old else "ok"}">{when}{" · en retard (tous les 2 jours)" if old else ""}</div>'
                  + (f'<p class="sum">{md_inline(s["summary"])}</p>' if s.get("summary") else "")
                  + (f'<div class="note">Depuis la fois d’avant : {md_inline(s["change"])}</div>' if s.get("change") else "")
                  + (f'<button class="more" type="button">Lire l’étude</button><div class="md">{md_html(s["body"])}</div>' if s.get("body") else "")
                  + "</div>")
    # A wide screen: the three cards keep their row, the open study shows under it, across the page (UX, 23 Dec 2026:
    # a card that grew pushed the two others down and left a third of the row empty). A phone: it unfolds in its card.
    return '<div class="grid three etus">' + cards + '<div class="card etu-panel" id="etu-panel"></div></div>', late


def glossary(data: dict) -> str:
    """The words the agents use in front of the user (the orchestrator's GLOSSAIRE.md, read at each pass), in the
    alphabet's order: the word, who says it, what it designates. A list, not a table: three columns do not fit a phone."""
    got = data.get("glossary") or {}
    rows = got.get("rows")
    if not rows:
        return '<div class="card"><div class="note">Le glossaire n’a pas pu être lu.</div></div>'
    key = lambda r: unicodedata.normalize("NFKD", r[0]).encode("ascii", "ignore").decode().lower()
    items = "".join(f'<div class="gl-i"><dt>{md_inline(w)}{("<span>" + e(by) + "</span>") if by else ""}</dt><dd>{md_inline(d)}</dd></div>'
                    for w, d, by in sorted(rows, key=key))
    at = dt.datetime.fromisoformat(got["updated"]).astimezone(PARIS) if got.get("updated") else None
    when = f" · modifié le {day_s(at.date(), False)}" if at else ""
    return (f'<div class="card"><dl class="gl">{items}</dl>'
            f'<p class="note">{len(rows)} mot{"s" if len(rows) > 1 else ""}{when}. Un mot manque ou une définition est fausse : dis-le à l’orchestrateur, qui tient la liste.</p></div>')


def alerts(data: dict, today: dt.date, ghosts, doubles: int, studies_late: int, stopped: str = "") -> list:
    """What « À toi » borrows from the other tabs, one card each with the view it lives in: (text, red?, view,
    its name). A free allowance or a robot's limit shows from half of it (the rule of the consumption watch), red past
    the whole; then the confused clubs and the late studies. The index's ghosts are a lasting state, not an alert:
    they stay in their view (UX, 25 Dec 2026). No new figure: only what the views already show."""
    u, lim, c, out = data.get("usage") or {}, data.get("limits") or {}, data.get("crawler") or {}, []
    if stopped:  # a network that stopped went five days unseen (20 to 25 Dec 2026): first of the alerts, in red
        out.append((stopped, True, "chiffres-reseaux", "Chiffres › Réseaux"))

    def share(name: str, value, limit, view: str, where: str, word: str = "de la limite gratuite"):
        if value is None or not limit or value / limit < .5:
            return
        k = value / limit
        out.append(("%s : %d %% %s" % (name, round(100 * k), word) + (", dépassée" if k > 1 else ""), k > 1, view, where))
    try:
        if u:
            share("Requêtes des Workers, aujourd’hui", sum((u["workers"].get(today.isoformat()) or {}).values()), lim.get("workers_day"), "chiffres-conso", "Chiffres › Consommation")
            share("Opérations R2 de classe A, cette période", sum(u["r2_a_days"].values()), lim.get("r2_a_month"), "chiffres-conso", "Chiffres › Consommation")
            share("Opérations R2 de classe B, cette période", sum(u["r2_b_days"].values()), lim.get("r2_b_month"), "chiffres-conso", "Chiffres › Consommation")
            share("Stockage R2", sum(x["bytes"] for x in u["storage"].values()), lim.get("r2_bytes"), "chiffres-conso", "Chiffres › Consommation")
    except (KeyError, TypeError, AttributeError):
        pass  # the view itself says what could not be read
    share("Quota YouTube du jour", (c.get("quota_today") or {}).get("units"), lim.get("quota"), "coulisses-robot", "Coulisses › Robot", "de la limite")
    share("Taille du flux", c.get("feed_bytes"), lim.get("feed_bytes"), "coulisses-robot", "Coulisses › Robot", "de la limite")
    runs = sorted(c.get("runs") or [], key=lambda r: r["at"])
    if runs:
        secs = sorted(r["seconds"] for r in runs[-24:])
        share("Durée d’un passage (médiane)", secs[len(secs) // 2] if len(secs) % 2 else (secs[len(secs) // 2 - 1] + secs[len(secs) // 2]) // 2,
              lim.get("run_seconds"), "coulisses-robot", "Coulisses › Robot", "de la limite")
        week_ago = (dt.datetime.combine(today, dt.time()) - dt.timedelta(days=6)).isoformat()
        fails = sum(1 for r in runs if r["at"] >= week_ago and not r["ok"])
        if fails:
            out.append(("%d passage%s du robot en échec, 7 jours" % (fails, "s" if fails > 1 else ""), False, "coulisses-robot", "Coulisses › Robot"))
    if doubles:
        out.append(("%d club%s confondu%s dans une coupe" % (doubles, "s" if doubles > 1 else "", "s" if doubles > 1 else ""), True, "coulisses-index", "Coulisses › Index des matchs"))
    if studies_late:
        out.append(("%d étude%s en retard" % (studies_late, "s" if studies_late > 1 else ""), False, "lire-etudes", "Lire › Études"))
    return sorted(out, key=lambda x: not x[1])


def render(data: dict) -> str:
    made = dt.datetime.fromisoformat(data["made"])
    today = made.astimezone(PARIS).date()
    road = data.get("roadmap") or {}
    dec_html, dec_n = decide(road, today)
    late_html, road_html, late_n = roadmap(road, today) if road.get("sections") else ("", '<div class="card"><div class="note">La feuille de route n’a pas pu être lue.</div></div>', 0)
    index_html, ghosts = index_block(data)
    gdate = (data.get("index") or {}).get("ghosts_date")
    index_sub = "comment chaque vidéo trouve son match" + (" · fantômes relevés par périmètre le " + day_s(dt.date.fromisoformat(gdate), False) if gdate else " · fantômes non relevés")
    index_nav = "" if ghosts is None else ("%d fantôme%s" % (ghosts, "s" if ghosts > 1 else ""))
    dbl = len((data.get("index") or {}).get("cup_doubles") or [])
    if dbl:  # the alert comes first: it is a wrong name on a public page
        index_nav = "%d club%s confondu%s" % (dbl, "s" if dbl > 1 else "", "s" if dbl > 1 else "") + (" · " + index_nav if ghosts else "")
    stu_html, stu_late = studies(data, today)
    errors = data.get("errors") or {}
    err = ('<p class="note bad">Sources en panne à cette mise à jour : ' + e(" ; ".join(errors)) + ".</p>") if errors else ""
    local = made.astimezone(PARIS)  # the script below writes the reader's own hour
    soc_html, soc_stop, soc_drafts = social(data, today)
    al = alerts(data, today, ghosts, dbl, stu_late, soc_stop)
    # « À toi »: one list of everything that waits for a gesture of the user (layout A, 30 Dec 2026). The decisions, what
    # is late and the alerts are written here; the page's script adds what the browser reads (texts to settle, answers
    # not opened, captures not looked at), then the filters by agent and the count.
    keeper = {"coulisses-robot": "android", "coulisses-index": "android", "chiffres-reseaux": "android", "lire-etudes": "périmètre"}
    cards = dec_html + late_html
    if soc_drafts:
        cards += todo("ux", "Regarder", "%d brouillon%s X à voir" % (soc_drafts, "s" if soc_drafts > 1 else ""), '<a class="tc-go" href="#chiffres-reseaux">Voir les brouillons</a>',
                      '<small class="tc-s">Chiffres › Réseaux</small>', 4)
    for text, red, view, where in al:
        cards += todo(keeper.get(view, "orchestre"), "Regarder", e(text), f'<a class="tc-go" href="#{view}">Voir {e(where.split(" › ")[-1])}</a>',
                      f'<small class="tc-s">Alerte · {e(where)}</small>', 6, "bad" if red else "")
    count = dec_n + late_n + len(al) + bool(soc_drafts)
    today_html = (f'<div class="tf" id="tf" role="group" aria-label="Filtrer par agent" hidden></div><div class="tcs" id="tcs">{cards}</div>'
                  f'<p class="tnone" id="tnone"{" hidden" if count else ""}>Rien ne t’attend.</p>')
    return PAGE.replace("$ICONS", ICONS).replace("$MADE_ISO", data["made"]).replace("$MADE", f"{day_s(local.date())}, {local.hour} h {local.minute:02d}") \
                .replace("$FIRST", json.dumps(bar.FIRST)).replace("$OLD", json.dumps(bar.OLD)).replace("$TODAY", today_html).replace("$AGENTS", json.dumps(AGENTS, ensure_ascii=False)).replace("$BAR_CSS", bar.CSS).replace("$BAR", bar.html("home", "atoi")).replace("$ROADMAP", road_html).replace("$AUDIENCE", audience(data, today)).replace("$ROBOT", robot(data, today)).replace("$CONSO", consumption(data, today)).replace("$DOOR", door(data, today)).replace("$SOCIAL", soc_html).replace("$INDEX_SUB", index_sub).replace("$INDEX_NAV", index_nav).replace("$INDEX", index_html) \
        .replace("$GLOSSARY", glossary(data)).replace("$STUDIES", stu_html).replace("$STU_NAV", ("%d en retard" % stu_late) if stu_late else "") \
        .replace("$ERRORS", err).replace("$ROAD_AT", road_at(road))


# The site's icon (docs/install/assets/icon.svg and icon-32.png, logo of 12 Dec 2026), written into the page itself: the
# Worker serves only the private bucket and the page asks nothing outside, so without these the tab had no icon of ours
# (the user, 21 Dec 2026: « pourquoi j'ai l'ancien favicon sur l'admin ? »). To refresh: paste the two files again.
ICON_SVG = "PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHZpZXdCb3g9Ii0zNy4wMiAtODUuODQgNzMuNTQgNzMuNTQiIHJvbGU9ImltZyIgYXJpYS1sYWJlbD0iUmFsZW50aSI+PGRlZnM+PG1hc2sgaWQ9Ims0MiIgbWFza1VuaXRzPSJ1c2VyU3BhY2VPblVzZSIgeD0iLTk5OSIgeT0iLTk5OSIgd2lkdGg9IjIwMDAiIGhlaWdodD0iMjAwMCI+PHJlY3QgeD0iLTk5OSIgeT0iLTk5OSIgd2lkdGg9IjIwMDAiIGhlaWdodD0iMjAwMCIgZmlsbD0iI2ZmZiIvPjxwYXRoIGNsYXNzPSJtdCIgZD0iTS0yOC4wMiAtNzMuOTNMMTkuOTggLTUzLjkzTDE5Ljk4IC01My45M0wxNy45OCAtNTMuMDlMMTUuOTggLTUyLjI2TDEzLjk4IC01MS40M0wxMS45OCAtNTAuNTlMOS45OCAtNDkuNzZMNy45OCAtNDguOTNMNS45OCAtNDguMDlMMy45OCAtNDcuMjZMMS45OCAtNDYuNDNMLTAuMDIgLTQ1LjU5TC0yLjAyIC00NC43NkwtNC4wMiAtNDMuOTNMLTYuMDIgLTQzLjA5TC04LjAyIC00Mi4yNkwtMTAuMDIgLTQxLjQzTC0xMi4wMiAtNDAuNTlMLTE0LjAyIC0zOS43NkwtMTYuMDIgLTM4LjkzTC0xOC4wMiAtMzguMDlMLTIwLjAyIC0zNy4yNkwtMjIuMDIgLTM2LjQzTC0yNC4wMiAtMzUuNTlMLTI2LjAyIC0zNC43NkwtMjguMDIgLTMzLjkzWiIgZmlsbD0iIzAwMCIgc3Ryb2tlPSIjMDAwIiBzdHJva2Utd2lkdGg9IjEyIiBzdHJva2UtbGluZWpvaW49InJvdW5kIi8+PHBhdGggZD0iTS0yOC43OSAtMzUuNzdMLTI2Ljc5IC0zNi42MUwtMjQuNzkgLTM3LjQ0TC0yMi43OSAtMzguMjdMLTIwLjc5IC0zOS4xMUwtMTguNzkgLTM5Ljk0TC0xNi43OSAtNDAuNzdMLTE0Ljc5IC00MS42MUwtMTIuNzkgLTQyLjQ0TC0xMC43OSAtNDMuMjdMLTguNzkgLTQ0LjExTC02Ljc5IC00NC45NEwtNC43OSAtNDUuNzdMLTIuNzkgLTQ2LjYxTC0wLjc5IC00Ny40NEwxLjIxIC00OC4yN0wzLjIxIC00OS4xMUw1LjIxIC00OS45NEw3LjIxIC01MC43N0w5LjIxIC01MS42MUwxMS4yMSAtNTIuNDRMMTMuMjEgLTUzLjI3TDE1LjIxIC01NC4xMUwxNy4yMSAtNTQuOTRMMTkuMjEgLTU1Ljc3TDIzLjQ0IC00NS42MkwyMS40NCAtNDQuNzlMMTkuNDQgLTQzLjk1TDE3LjQ0IC00My4xMkwxNS40NCAtNDIuMjlMMTMuNDQgLTQxLjQ1TDExLjQ0IC00MC42Mkw5LjQ0IC0zOS43OUw3LjQ0IC0zOC45NUw1LjQ0IC0zOC4xMkwzLjQ0IC0zNy4yOUwxLjQ0IC0zNi40NUwtMC41NiAtMzUuNjJMLTIuNTYgLTM0Ljc5TC00LjU2IC0zMy45NUwtNi41NiAtMzMuMTJMLTguNTYgLTMyLjI5TC0xMC41NiAtMzEuNDVMLTEyLjU2IC0zMC42MkwtMTQuNTYgLTI5Ljc5TC0xNi41NiAtMjguOTVMLTE4LjU2IC0yOC4xMkwtMjAuNTYgLTI3LjI5TC0yMi41NiAtMjYuNDVMLTI0LjU2IC0yNS42MloiIGZpbGw9IiMwMDAiLz48Y2lyY2xlIGN4PSItMjguMDIiIGN5PSItMzMuOTMiIHI9IjkuMDAiIGZpbGw9IiMwMDAiLz48Y2lyY2xlIGN4PSIxOS45OCIgY3k9Ii01My45MyIgcj0iOS4wMCIgZmlsbD0iIzAwMCIvPjwvbWFzaz48L2RlZnM+PGRlZnM+PC9kZWZzPjxnIG1hc2s9InVybCgjazQyKSI+PHBhdGggY2xhc3M9ImJhbmQiIGQ9Ik0tMzAuOTkgLTIwLjIxQTM3LjAwIDM3LjAwIDAgMCAxIDMwLjk5IC0yMC4yMUwyMC43OSAtMjAuMjFBMjkuMDAgMjkuMDAgMCAwIDAgLTIwLjc5IC0yMC4yMVoiIGZpbGw9IiNCNkYwMDAiIGZpbGwtcnVsZT0iZXZlbm9kZCIgc3Ryb2tlPSIjQjZGMDAwIiBzdHJva2Utd2lkdGg9IjQiIHN0cm9rZS1saW5lam9pbj0icm91bmQiLz48L2c+PGcgY2xhc3M9InRyaSIgZGF0YS1ieD0iLTI4LjAyIiBkYXRhLWJ5PSItMzMuOTMiPjxwYXRoIGQ9Ik0tMjguMDIgLTczLjkzTDE5Ljk4IC01My45M0wxOS45OCAtNTMuOTNMMTcuOTggLTUzLjA5TDE1Ljk4IC01Mi4yNkwxMy45OCAtNTEuNDNMMTEuOTggLTUwLjU5TDkuOTggLTQ5Ljc2TDcuOTggLTQ4LjkzTDUuOTggLTQ4LjA5TDMuOTggLTQ3LjI2TDEuOTggLTQ2LjQzTC0wLjAyIC00NS41OUwtMi4wMiAtNDQuNzZMLTQuMDIgLTQzLjkzTC02LjAyIC00My4wOUwtOC4wMiAtNDIuMjZMLTEwLjAyIC00MS40M0wtMTIuMDIgLTQwLjU5TC0xNC4wMiAtMzkuNzZMLTE2LjAyIC0zOC45M0wtMTguMDIgLTM4LjA5TC0yMC4wMiAtMzcuMjZMLTIyLjAyIC0zNi40M0wtMjQuMDIgLTM1LjU5TC0yNi4wMiAtMzQuNzZMLTI4LjAyIC0zMy45M1oiIGZpbGw9Im5vbmUiIHN0cm9rZT0iI0I2RjAwMCIgc3Ryb2tlLXdpZHRoPSIxMiIgc3Ryb2tlLWxpbmVqb2luPSJyb3VuZCIvPjwvZz48L3N2Zz4="
ICON_PNG = "iVBORw0KGgoAAAANSUhEUgAAACAAAAAgCAIAAAD8GO2jAAADeElEQVR4nOyWaUhUURSA79vfjFq22aJQKtXQVKbRZiURFrZQFO3QAkFCSIL/KvrRn8BIIqIwQaIJTbIswlQMpX64hCVkmUqpuaWZhkuOvu3ezqjM6PM5M1oSQYf3467nu+fcc859rDnAH02l0GiK5d8HMJyP6OzMCcSb98g+08i3JgBT6E8I62z5+ePbhT3UoNq2RjovjS/IFPp//i7GZUHkDmXdNmWo7TudrNqs7j4pzQ7E7c10T+fkPekChG1Swjaqo+ZYFGrVYo7J1rXqgB211NOITNggl4sIGXeRdZ0KX2cblZ8hvMjge35MwCCXBZbVqs4CnZh90Yr16s7j0vxgrb2J6erwCjMCEOEBMLyBRYssePtROTxKURSquZYmmPIKsDRcDds0DJD60RGr/8ObYmEWr2koMBQLon7nrHkEgmLbYdnsR5o/MwN2yhMgwgVQFZSV7Bi391IVRVyOTfjeTEOW+M/WX5RoRsvWaLtOSSZfUlHEjs0eD4AhwRpV/5HNfyC8L2UFEwkMwfRo/0PXEqGpClX1htUB9H33UlXGzlmAg0K1hUvx2Fnw1dhBbwGz5uPog1LkTgWOb7hAkVBRNjcJALGs1jbEyFsPyCYf4xVdHVTBI6grPMTuBAAMR8Kj1P2xA0tWaeOt+fSOKcnjQHVfz7g5YQzgRXSvrBsixFAgcCuK2acpQuVrDnkSYwBEhaF2qEh5acKTO4KbI3sFGCvFuRzc4dtX3OKV2oWUPki9r3V0WQFX+JjvdltrPRS73m6qJMeh5Us1sz9WOnG+d27QcBQFW7WQ5drRhIHyl2z6dVNjDWMIcCUauAVCxTnR2kBn3xWuxpklO7Vln3L2Sj/cOTx2zkxlGEQzjsxdsAhvPyxDbtaUM+4yuaOVhvNawtXaSubaOZ/0JHFGAIlPsu85LcOrwPIIHjvnbowdqqghfdCg0cpIFUil+bwOQOn+i3iRBC/TAoLwmct2CHysOY5p70N1H9i6SqahGooaChl0DnzTZxBYQDEODDiYYARG2xJN4wLCNioXU/ucdQbCEfZk3hKzkgXDmhy1Vz59qd/kR+gRk7ZE8VmqaABgWHK/vJsfUZah1t9IMNdXuYs0KCFxiXZ4iEYOxsf4tdQxegBI9CFp5tzhYAJXPLcJmuLNI0yiD8nOjXCRuTbeedvU/3/Tvw74BQAA//9FtuX7AAAABklEQVQDAFifXdm+jvqHAAAAAElFTkSuQmCC"
ICONS = ('<link rel="icon" href="data:image/svg+xml;base64,' + ICON_SVG + '" type="image/svg+xml">'
         '<link rel="icon" href="data:image/png;base64,' + ICON_PNG + '" type="image/png" sizes="32x32">')

PAGE = """<!DOCTYPE html>
<html lang="fr">
<head>
<meta charset="utf-8">
<script>(function(){var t=null;try{t=localStorage.getItem("ralenti-theme")}catch(e){}if(t!=="light"&&t!=="dark")t=window.matchMedia&&matchMedia("(prefers-color-scheme: light)").matches?"light":"dark";document.documentElement.className=t})()</script>
<meta name="viewport" content="width=device-width, initial-scale=1">
$ICONS
<meta name="robots" content="noindex, nofollow">
<meta name="referrer" content="no-referrer">
<title>Ralenti · admin</title>
<style>
html{background:#0a1711}html.light{background:#FCFEFA}
body{margin:0;font-family:Barlow,system-ui,-apple-system,"Segoe UI",sans-serif}
.ad{max-width:1180px;margin:0 auto;padding:16px 18px 60px;color:#e8efe9;font-size:15px;line-height:1.4}
.ad *{box-sizing:border-box}
.ad h1{font-size:26px;margin:0;display:flex;align-items:baseline;gap:10px}
.ad h1 small{font:500 12px/1 Barlow,system-ui,sans-serif;letter-spacing:.08em;color:#b9f100;border:1px solid #b9f100;border-radius:20px;padding:3px 8px;text-transform:uppercase}
.top{display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:6px;padding-bottom:12px;border-bottom:1px solid #22302a;margin-bottom:6px}
.maj{color:#9fb0a6;font-size:13px}.maj b{color:#e8efe9;font-weight:600}.maj.stale b{color:#ff8f7a}
$BAR_CSS
.rs{color-scheme:dark;--rl:light-dark(#E4E8E0,#22302a);--ri:light-dark(#0E1A14,#e8efe9);--rm:light-dark(#55635B,#9fb0a6);--ra:light-dark(#4A6B00,#b9f100);--rr:light-dark(#B3261E,#ff9d8a);--rrb:light-dark(#FFF3F1,#2a1714);--rg:light-dark(#FCFEFA,#0a1711);color:var(--ri)}
.light .rs{color-scheme:light}
.rs-stop{display:flex;gap:10px;align-items:center;flex-wrap:wrap;background:var(--rrb);border-radius:9px;padding:10px 13px;margin:0 0 10px;font-size:14.5px}
.rs-stop p{margin:0;flex:1 1 260px}.rs-stop b{color:var(--rr)}
.rs-cols{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,340px),1fr));gap:10px;align-items:start}
.rs-h{display:flex;align-items:center;gap:8px;flex-wrap:wrap;margin:0 0 8px}.rs-h h3{margin:0;font-size:15px}.rs-h .rp{margin-left:auto}
.rs-st{font-size:11px;font-weight:700;padding:1px 8px;border-radius:9px;background:var(--rl);color:var(--rm)}
.rs-st.bad{background:var(--rrb);color:var(--rr)}.rs-st.ok{color:var(--ra)}
.rs-ks{display:grid;grid-template-columns:repeat(auto-fit,minmax(110px,1fr));gap:8px;margin:0 0 10px}
.rs-k{font-size:12px;color:var(--rm)}.rs-k b{display:block;font:700 24px/1.15 "Big Shoulders Display",Barlow,system-ui,sans-serif;color:var(--ri);font-variant-numeric:tabular-nums}
.rs-k i{font-style:normal;font-size:11px;display:block}
.rs-t{width:100%;border-collapse:collapse;font-size:13px;font-variant-numeric:tabular-nums}
.rs-t th,.rs-t td{text-align:left;padding:6px 6px 6px 0;border-top:1px solid var(--rl);vertical-align:top}
.rs-t th{font-size:12px;color:var(--rm);font-weight:600;border-top:0}.rs-t .n{text-align:right;padding-right:0;padding-left:8px;white-space:nowrap}
.rs-d{border-top:1px solid var(--rl);padding:10px 0}
.rs-d pre{white-space:pre-wrap;overflow-wrap:anywhere;font:14px/1.45 Barlow,system-ui,sans-serif;margin:0 0 8px;background:var(--rg);border:1px solid var(--rl);border-radius:8px;padding:8px 10px}
.rs-m{display:flex;gap:8px;flex-wrap:wrap;align-items:center;font-size:12px;color:var(--rm)}
.rs-m .bad{color:var(--rr);font-weight:700}
.rs-a,.rs-q{display:flex;gap:6px;flex-wrap:wrap;align-items:center}.rs-a{margin-left:auto}.rs-q{color:var(--ri);font-weight:600}
.rs-b{font:700 13px/1.2 Barlow,system-ui,sans-serif;padding:7px 13px;border-radius:16px;border:1px solid var(--rl);color:var(--rm);background:none;cursor:pointer;text-decoration:none;white-space:nowrap}
.rs-b.f{background:var(--ra);border-color:var(--ra);color:var(--rg)}
.rs-b:disabled{opacity:.6;cursor:default}
.rs-b:focus-visible{outline:2px solid var(--ra);outline-offset:2px}
.rs [hidden]{display:none}
.top{margin-bottom:0}
.vw[hidden],.sv[hidden]{display:none}
.vw>h2:first-child,.sv>h2:first-child{margin-top:18px}
.vline{font-size:14.5px;margin:16px 0 4px;padding:9px 13px;border-radius:9px;background:#1d2b10;color:#e8efe9}
.vline.r{background:#2a1714}.vline span{color:#9fb0a6;font-size:13px;margin-left:6px}
.light .vline{background:#EEF5DC;color:#0E1A14}.light .vline.r{background:#FFF3F1}.light .vline span{color:#55635B}
.als{padding:4px 14px}
.al{display:flex;gap:10px;align-items:baseline;justify-content:space-between;padding:10px 0;border-top:1px solid #22302a;color:#e8efe9;text-decoration:none;font-size:14px}
.al:first-child{border-top:0}.al b{color:#b9f100;font-size:12.5px;white-space:nowrap}.al.bad span{color:#ff9d8a;font-weight:600}
.light .al{color:#0E1A14;border-top-color:#E4E8E0}.light .al b{color:#4A6B00}.light .al.bad span{color:#B3261E}
#rt-done:not([hidden])+.none{display:none}
.rtdone .rp{white-space:normal;text-align:left;max-width:100%}
.tmore{margin-top:8px;font:600 13px/1.2 Barlow,system-ui,sans-serif;color:#b9f100;background:none;border:1px dashed #2c3b33;border-radius:8px;padding:9px 12px;width:100%;cursor:pointer}
.light .tmore{color:#4A6B00;border-color:#C9D2C6}
@media(max-width:700px){.al{flex-direction:column;gap:2px}aside.rt{z-index:9}}
.ad h2{font-size:22px;margin:30px 0 4px;display:flex;align-items:baseline;gap:10px;flex-wrap:wrap;scroll-margin-top:56px}
.ad h2 span{font:500 13px/1.3 Barlow,system-ui,sans-serif;color:#9fb0a6;text-transform:none;letter-spacing:0}
.card{background:#131f1a;border:1px solid #22302a;border-radius:14px;padding:14px;min-width:0}
.dec{display:grid;gap:10px}.dec.in{margin-top:10px}
.dc{color-scheme:dark;--dl:light-dark(#E4E8E0,#22302a);--di:light-dark(#0E1A14,#e8efe9);--dm:light-dark(#55635B,#9fb0a6);--da:light-dark(#5B8A00,#b9f100);--dk:light-dark(#fff,#0a1711);--dg:light-dark(#EEF5DC,#1d2b10);--dr:light-dark(#B3261E,#ff9d8a);--dw:light-dark(#8A5A00,#f2b84b);padding:16px 18px;color:var(--di)}
.light .dc{color-scheme:light}
.dc-t{display:flex;align-items:center;gap:8px;flex-wrap:wrap;font-size:13px;color:var(--dm)}
.dc-q{font-weight:800;font-size:13px;color:var(--dk);background:var(--da);border-radius:6px;padding:1px 7px}
.dc-n{font-weight:600;color:var(--di)}.dc .age{margin-left:auto}
.dc-ask{font-size:19px;line-height:1.35;font-weight:650;margin:10px 0 12px;max-width:60ch;overflow-wrap:anywhere}
.dc-f{list-style:none;margin:0 0 12px;padding:0;max-width:70ch;font-size:14.5px}
.dc-f li{display:grid;grid-template-columns:22px 1fr;gap:4px;padding:5px 0;border-top:1px solid var(--dl)}.dc-f li:first-child{border-top:0}
.dc-f .ok{color:var(--da);font-weight:800}.dc-f .wa{color:var(--dw);font-weight:800}.dc-f .no{color:var(--dr);font-weight:800}
.dc-adv{font-size:15px;background:var(--dg);border-radius:8px;padding:8px 12px;margin:0 0 12px;max-width:70ch}
.dc-act{display:flex;align-items:center;gap:10px 14px;flex-wrap:wrap}
.dc .rp{margin:0;font-size:14px;font-weight:700;padding:8px 16px}
.dc .rp:not(.wt):not(.nr):not(.new){background:var(--da);color:var(--dk);border-color:var(--da)}
.dc-h summary{cursor:pointer;font-size:13px;color:var(--dm);padding:6px 0}
.dc-h[open]{flex-basis:100%}
.dc-h p{font-size:13px;color:var(--dm);max-width:80ch;margin:6px 0;overflow-wrap:anywhere}
.dc-h summary:focus-visible{outline:2px solid var(--da);outline-offset:2px}
.d{display:grid;grid-template-columns:1fr auto;gap:2px 10px;align-items:start}
.d b{font-weight:600;font-size:16px}.d p{margin:0;color:#b9c4be;grid-column:1/-1;font-size:14px}
.age{font-size:12px;font-weight:700;border-radius:20px;padding:3px 9px;white-space:nowrap;background:#1d2b25;color:#cfd9d3;grid-row:1;grid-column:2}
.age.old{background:#3a1814;color:#ffb3a5}
.who{font-size:12px;color:#8a9b91;grid-column:1/-1;overflow-wrap:anywhere}
.more{display:block;text-align:center;color:#b9f100;font-weight:600;padding:10px;border:1px dashed #2c3b33;border-radius:12px;font-size:14px;cursor:pointer;list-style:none}
.more::-webkit-details-marker{display:none}
details.fold{grid-column:1/-1}details.fold[open]>.more{border-style:solid}
.late{border-color:#6b2a22;background:#1c1513}
.late h3,.next h3,h3.calm{margin:0 0 8px;font:700 12px/1 Barlow,system-ui,sans-serif;letter-spacing:.08em;text-transform:uppercase;color:#ffb3a5;display:flex;gap:6px;align-items:center}
.next h3,h3.calm{color:#b9f100}
.l{display:grid;grid-template-columns:1fr auto;gap:0 10px;padding:8px 0;border-top:1px solid #2b201d}
.l:first-of-type{border-top:0}.l b{font-weight:600}.l small{grid-column:1/-1;color:#b9a8a3;font-size:13px}
.und .l{border-top-color:#22302a}.und .l small{color:#9fb0a6}
.l em{font-style:normal;font-weight:700;color:#ffb3a5;font-size:13px;white-space:nowrap}
.tl{position:relative;margin:0;padding:0 0 0 22px;list-style:none}
.tl:before{content:"";position:absolute;left:6px;top:6px;bottom:6px;width:2px;background:#26342d}
.tl li{position:relative;padding:7px 0;display:grid;grid-template-columns:74px 1fr;gap:0 4px;align-items:baseline}.tl li.m{display:block}
.tl li:before{content:"";position:absolute;left:-21px;top:13px;width:10px;height:10px;border-radius:50%;background:#0a1711;border:2px solid #b9f100}
.tl li.m{padding:12px 0 2px;font:700 12px/1 Barlow,system-ui,sans-serif;letter-spacing:.08em;text-transform:uppercase;color:#8a9b91}
.tl li.m:before{display:none}
.tl time{color:#b9f100;font-weight:700;font-size:13px}
.tl b{font-weight:600}.tl small{display:block;color:#9fb0a6;font-size:13px}
.next details{margin-top:8px}
.grid{display:grid;gap:10px;align-items:stretch}
.col{display:grid;gap:10px;align-content:start}.col .rej{margin-top:0}
.lates,.months{display:grid;gap:0 28px}
@media(min-width:900px){.lates{grid-template-columns:1fr 1fr}.lates .l:nth-child(2){border-top:0}.months{grid-template-columns:repeat(var(--k,3),minmax(0,1fr))}}
.months .tl li.m:first-child{padding-top:2px}
.note.one{white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.bigv{display:flex;align-items:baseline;gap:10px;flex-wrap:wrap}
.bigv strong{font:700 54px/1 "Big Shoulders Display",Barlow,system-ui,sans-serif;color:#fff}
.bigv span{color:#b9c4be}
.meter{height:10px;border-radius:5px;background:#1d2b25;margin:10px 0 4px;position:relative}
.meter i{position:absolute;left:0;top:0;bottom:0;border-radius:5px;background:#b9f100}
.meter.warn i{background:#f2b84b}.meter.bad i{background:#ff7a63}
.meter.half::after{content:"";position:absolute;left:50%;top:-3px;bottom:-3px;width:1.5px;background:#9aa79f}
.scale{display:flex;justify-content:space-between;font-size:12px;color:#8a9b91}
.kpi h3{margin:0 0 6px;font:600 13px/1.2 Barlow,system-ui,sans-serif;color:#9fb0a6}
.kpi .v{font:700 30px/1 "Big Shoulders Display",Barlow,system-ui,sans-serif;color:#fff}
.kpi .v small{font:500 13px/1 Barlow,system-ui,sans-serif;color:#9fb0a6;margin-left:6px}
.st{display:inline-flex;align-items:center;gap:5px;font-size:12px;font-weight:700;margin-top:6px}
.st.ok{color:#b9f100}.st.warn{color:#f2b84b}.st.bad{color:#ff9d8a}
.bars{display:grid;gap:7px;margin-top:8px}
.hb{display:grid;grid-template-columns:minmax(0,130px) 1fr 44px;gap:8px;align-items:center;font-size:13px}
.hb span{color:#cfd9d3;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.hb i{height:8px;border-radius:0 4px 4px 0;background:#7fa61c;display:block}
.hb b{text-align:right;font-weight:600;white-space:nowrap}
.cw .hb{grid-template-columns:minmax(0,84px) 1fr 80px}
.paid{margin:0 0 10px;font-size:15px}.paid b{font-weight:700}
.days{display:flex;gap:4px;margin-top:8px}.days i{flex:1;height:22px;border-radius:4px;background:#24402a;display:flex;align-items:center;justify-content:center;font-style:normal;font-size:11px;color:#b9c4be}
.days i.f{background:#5a231c;color:#ffd0c6;font-weight:700}.days i.z{background:#1d2b25}
svg.sp{width:100%;height:84px;display:block;margin-top:8px}
.runs{position:relative;display:flex;align-items:flex-end;gap:2px;margin:12px 0 4px}
.runs i{flex:1;min-width:3px;background:#b9f100;border-radius:2px 2px 0 0}
.runs i.lg,.note .sw{background:repeating-linear-gradient(135deg,#6f7d75 0 2px,transparent 2px 4px);box-shadow:inset 0 0 0 1px #6f7d75}
.note .sw{display:inline-block;width:10px;height:10px;border-radius:2px;vertical-align:-1px;margin-right:3px}
.runs .lim{position:absolute;left:0;right:0;border-top:1.5px dashed #9aa79f;z-index:1}
.ax{display:flex;justify-content:space-between;font-size:11px;opacity:.7}
.idx h3 em{font-style:normal}.idx h3 em.ok{color:#b9f100}.idx h3 em.bad{color:#ff9d8a}
.idx table{width:100%;border-collapse:collapse;font-size:14px;margin-top:6px;font-variant-numeric:tabular-nums;table-layout:fixed}
.idx thead th{width:auto}.idx thead td{width:42px;font-size:11px;opacity:.65;text-align:right;padding:0 0 4px 6px}.idx thead td:nth-child(3){width:46px}.idx thead td:nth-child(4){width:68px}.idx thead td:nth-child(5){width:60px}
@media(max-width:600px){.idx thead td:nth-child(2){width:42px}.idx thead td:nth-child(3){width:44px}.idx thead td:nth-child(4){width:56px}.idx thead td:nth-child(5){width:60px}}
@media(max-width:380px){.idx tbody th{font-size:13px}.idx thead td:nth-child(2){width:38px}.idx thead td:nth-child(3){width:40px}.idx thead td:nth-child(4){width:52px}.idx thead td:nth-child(5){width:56px}}
.idx tbody th{text-align:left;font-weight:600;padding:6px 0;border-top:1px solid #22322a;overflow-wrap:normal;word-break:normal;hyphens:none}
.idx tbody td{text-align:right;padding:6px 0 6px 6px;border-top:1px solid #22322a;white-space:nowrap}
.idx td small{display:block;font-size:11px;opacity:.7}
.idx .fa{display:inline-block;min-width:1.6em;text-align:center;border-radius:99px;background:#4a1d17;color:#ff9d8a;font-weight:700;padding:0 6px}
.idx h3,.rej h3{font-size:13px;font-weight:700;margin:0;opacity:.85}.idx p.note{font-size:12px;margin:2px 0 4px;opacity:.7}
.idx details{margin-top:8px}.idx details table{margin-top:8px}.idx details thead{visibility:collapse}
.idx .none,.rej .none{font-size:14px;margin:8px 0 0;opacity:.85}
.rej{margin-top:10px}.rej p.note{margin:8px 0 0}.rej ul{margin:8px 0 10px;padding:0;list-style:none;font-size:13px}.rej li{padding:6px 0;border-top:1px solid #22322a;overflow-wrap:anywhere}
.dbl{margin-bottom:10px}.dbl ul{margin:0;padding:0;list-style:none;font-size:14px}.dbl li{padding:4px 0;overflow-wrap:anywhere}.dbl p.note{margin:6px 0 0}
.cross.idx details{margin-top:8px}.cross.idx details.solo thead{visibility:visible}.cross.idx thead td:nth-child(n){width:46px}.cross.idx thead td:nth-child(3){width:66px}.cross.idx thead td:nth-child(4){width:60px}.cross.idx thead td:nth-child(5){width:52px}.cross ul{margin-top:12px}.cross details.under[open]{display:flex;flex-direction:column-reverse}.cross details.under[open] ul{margin:0 0 10px}.cross details.under[open]{margin-top:0}.cross li em{font-style:normal;font-weight:700;color:#ff9d8a}.light .cross li em{color:#B3261E}
.light .idx p.note,.light .idx thead td{color:#55635B;opacity:1}
.light .idx tbody th,.light .idx tbody td,.light .rej li{border-top-color:#E4E8E0}
.light .idx .fa{background:#FDE3DD;color:#9A2A1C}
.light .idx h3 em.ok{color:#4A6B00}.light .idx h3 em.bad{color:#B3261E}
.dur .v small{display:block;margin:5px 0 0}
.note{font-size:12px;color:#8a9b91;margin-top:6px}.note.bad{color:#ff9d8a}
.etu{display:flex;flex-direction:column}.etu h3.calm{line-height:1.25;margin-bottom:2px}.etu .sum{margin:8px 0 10px;font-size:15px}.etu .note{margin-bottom:10px}
button.more{width:100%;background:none;font:600 14px/1.3 inherit;font-family:inherit}.etu>button.more{margin-top:auto}
.etu.on{border-color:#b9f100}.etu.on>button.more{border-style:solid}
.etu>.md{display:none}.etu.on>.md{display:block}.etu-panel{display:none}
@media(min-width:900px){.etu.on>.md{display:none}.etu-panel.on{display:block;grid-column:1/-1;border-color:#b9f100}.etu-panel button.more{width:auto;padding:10px 28px;margin-top:14px}}
.light .etu.on,.light .etu-panel.on{border-color:#8DB600}.light button.more{color:#4A6B00;border-color:#C9D2C6}
.md{font-size:15px;line-height:1.5;overflow-wrap:anywhere}.md p,.md ul,.md h4,.md h5{max-width:78ch}.md h4{font-size:17px;margin:18px 0 4px}.md h5{font-size:14px;margin:14px 0 2px;text-transform:uppercase;letter-spacing:.06em;color:#9fb0a6}
.md p{margin:8px 0}.md ul{margin:8px 0;padding-left:20px}.md li{margin:3px 0}.md a{color:#b9f100}.md code{font-size:13px;background:#1d2b25;border-radius:4px;padding:1px 4px}
.md .tw{overflow-x:auto;margin:10px 0}.md table{border-collapse:collapse;font-size:14px;min-width:min(100%,420px)}
.md th,.md td{text-align:left;vertical-align:top;padding:6px 14px 6px 0;border-top:1px solid #22322a}.md thead th{border-top:0;font-size:12px;color:#9fb0a6;font-weight:700}
.light .md h5,.light .md thead th{color:#55635B}.light .md a{color:#4A6B00}.light .md code{background:#ECF0E9}.light .md th,.light .md td{border-top-color:#E4E8E0}
@media(min-width:900px){.two{grid-template-columns:1fr 1fr}.three{grid-template-columns:repeat(3,1fr)}.four{grid-template-columns:repeat(4,1fr)}}
.tg{width:40px;height:40px;border-radius:50%;border:1px solid #26342d;background:#131f1a;color:#e8efe9;display:inline-flex;align-items:center;justify-content:center;cursor:pointer;padding:0}
.tg svg{width:18px;height:18px}.tg .sun{display:none}
.right{display:flex;align-items:center;gap:12px}
.light .ad{color:#0E1A14}
.light .tg{background:#fff;border-color:#E4E8E0;color:#0E1A14}.light .tg .sun{display:block}.light .tg .moon{display:none}
.light h1 small{color:#4A6B00;border-color:#8DB600}
.light .top{border-bottom-color:#E4E8E0}
.light .maj{color:#55635B}.light .maj b{color:#0E1A14}.light .maj.stale b{color:#B3261E}
.light h2 span{color:#55635B}
.light .card{background:#F7F9F5;border-color:#E4E8E0}
.light .d p{color:#3D4A43}
.light .age{background:#ECF0E9;color:#3D4A43}
.light .age.old{background:#FDE3DD;color:#9A2A1C}
.light .who,.light .scale,.light .note,.light .tl li.m{color:#6B776F}.light .note.bad{color:#B3261E}
.light .more{color:#4A6B00;border-color:#CDD5C8}
.light .late{background:#FFF5F2;border-color:#F0C4B9}
.light .late h3,.light .l em{color:#B3261E}
.light .next h3,.light h3.calm,.light .tl time{color:#4A6B00}
.light .l{border-top-color:#F3DDD7}.light .l small{color:#7A5F58}
.light .und .l{border-top-color:#E4E8E0}.light .und .l small{color:#55635B}
.light .tl:before{background:#E4E8E0}
.light .tl li:before{background:#FCFEFA;border-color:#8DB600}
.light .tl small{color:#55635B}
.light .bigv strong,.light .kpi .v{color:#0E1A14}
.light .bigv span{color:#3D4A43}
.light .kpi h3,.light .kpi .v small{color:#55635B}
.light .meter{background:#E4E8E0}.light .meter i{background:#8DB600}
.light .meter.half::after{background:#55635B}
.light .meter.warn i{background:#D99A1E}.light .meter.bad i{background:#D9472F}
.light .st.ok{color:#4A6B00}.light .st.warn{color:#9A5B00}.light .st.bad{color:#B3261E}
.light .hb span{color:#3D4A43}.light .hb i{background:#8DB600}
.light .days i{background:#DCEBC8;color:#33452A}
.light .days i.f{background:#F6CFC5;color:#8A1F12}.light .days i.z{background:#ECF0E9;color:#3D4A43}
.light .runs i{background:#8DB600}
.light .runs i.lg,.light .note .sw{background:repeating-linear-gradient(135deg,#8A958E 0 2px,transparent 2px 4px);box-shadow:inset 0 0 0 1px #8A958E}
.light .runs .lim{border-top-color:#55635B}
.light svg.sp line{stroke:#AEB8B1}.light svg.sp polyline{stroke:#6E9A00}.light svg.sp circle{fill:#6E9A00;stroke:#F7F9F5}
.rp{grid-column:1/-1;justify-self:start;margin-top:6px;font:600 12.5px/1.2 Barlow,system-ui,sans-serif;color:#b9f100;background:#0f1a15;border:1px solid #2c3b33;border-radius:20px;padding:5px 11px;white-space:nowrap;cursor:pointer}
.tl .rp{display:inline-block}
.rp.wt{color:#f2b84b;border-color:#5a4520}.rp.nr{color:#9fb0a6}.rp.nr.wt{color:#f2b84b}.rp.new{background:#b9f100;color:#0a1711;border-color:#b9f100}.rp.sel{outline:2px solid #b9f100;outline-offset:1px}
.rt{box-sizing:border-box;position:fixed;top:0;right:0;bottom:0;width:400px;max-width:100%;z-index:5;background:#131f1a;border-left:1px solid #2c3b33;box-shadow:-8px 0 30px #0008;padding:16px;display:flex;flex-direction:column;gap:10px;overflow-y:auto;font-size:14px;color:#e8efe9}
.rt[hidden]{display:none}
.rt *{box-sizing:border-box}
.rt header{display:grid;grid-template-columns:1fr auto;gap:2px 10px;align-items:start}
.rt h3{margin:0;font:600 17px/1.3 Barlow,system-ui,sans-serif}.rt .x{font-size:22px;line-height:1;background:none;border:0;color:#9fb0a6;cursor:pointer;padding:0 4px}
.rt .st{font-size:12px;color:#9fb0a6}.rt .st.ok{color:#b9f100}.rt .st.wt{color:#f2b84b}.rt .st.err{color:#ff8f7a}
.rt .ctx{background:#0f1a15;border-radius:10px;padding:8px 10px;font-size:13px;color:#b9c4be;display:grid;gap:4px;overflow-wrap:anywhere}.rt .ctx b{color:#e8efe9;font-weight:600}
.rt .th{display:flex;flex-direction:column;gap:6px}
.rt .msg{border-radius:10px;padding:8px 11px;max-width:92%;white-space:pre-wrap;overflow-wrap:anywhere}
.rt .me{background:#22331a;align-self:flex-end}.rt .or{background:#0f1a15;border:1px solid #26342d;align-self:flex-start}
.rt .me+.st{align-self:flex-end}
.rt .msg .h{font-size:11.5px;color:#9fb0a6;margin-bottom:2px;display:flex;gap:6px;align-items:center;flex-wrap:wrap}
.rt .tag{font-size:10.5px;font-weight:700;border-radius:4px;padding:1px 5px;text-transform:uppercase;letter-spacing:.04em}.rt .tag.d{background:#b9f100;color:#0a1711}.rt .tag.r{background:#2c3b33;color:#cfd9d3}
.rt textarea{width:100%;min-height:84px;border:1px solid #2c3b33;border-radius:10px;padding:8px 10px;font:inherit;background:#0a1711;color:#e8efe9;resize:vertical}
.rt .btns{display:flex;gap:8px;flex-wrap:wrap}
.rt .btn{border-radius:10px;padding:9px 13px;font:600 14px/1 Barlow,system-ui,sans-serif;border:1px solid #b9f100;background:none;color:#b9f100;cursor:pointer}.rt .btn.p{background:#b9f100;color:#0a1711}.rt .btn:disabled{opacity:.5;cursor:default}
.rt .hint{font-size:12px;color:#9fb0a6}
.rtdone{margin-top:10px}.rtdone .rp{margin:6px 6px 0 0}.rtdone h3{margin:0;font:700 12px/1 Barlow,system-ui,sans-serif;letter-spacing:.08em;text-transform:uppercase;color:#8a9b91}
@media(max-width:700px){.rt{width:100%;border-left:0}}
.light .rp{color:#4A6B00;background:#fff;border-color:#C9D2C6}.light .rp.nr{color:#5c6b62}.light .rp.wt{color:#8A5A00;border-color:#E8CF9C;background:#FFF8EC}.light .rp.new{background:#6F9A0C;color:#fff;border-color:#6F9A0C}.light .rp.sel{outline-color:#6F9A0C}
.light .rt{background:#fff;border-left-color:#E4E8E0;box-shadow:-8px 0 30px #0002;color:#0E1A14}.light .rt .x,.light .rt .st,.light .rt .hint,.light .rt .msg .h{color:#55635B}
.light .rt .st.ok{color:#4A6B00}.light .rt .st.wt{color:#8A5A00}.light .rt .st.err{color:#B3261E}
.light .rt .ctx{background:#F7F9F5;color:#55635B}.light .rt .ctx b{color:#0E1A14}
.light .rt .me{background:#EEF5DC}.light .rt .or{background:#F7F9F5;border-color:#E4E8E0}
.light .rt .tag.d{background:#6F9A0C;color:#fff}.light .rt .tag.r{background:#E4E7E0;color:#55635B}
.light .rt textarea{background:#fff;color:#0E1A14;border-color:#C9D2C6}
.light .rt .btn{border-color:#6F9A0C;color:#4A6B00}.light .rt .btn.p{background:#6F9A0C;color:#fff}
.light .rtdone h3{color:#55635B}
/* « À toi » (layout A, 30 Dec 2026): one list, a card a gesture; the agent who asks, the verb, the subject, the button. */
.tf{display:flex;gap:6px;flex-wrap:wrap;margin:16px 0 4px}
.tf button{font:inherit;font-size:13px;font-weight:600;line-height:1.2;padding:7px 12px;border-radius:16px;border:1px solid #22302a;color:#e8efe9;background:#131f1a;cursor:pointer;min-height:34px}
.tf button[aria-pressed=true]{background:#e8efe9;color:#0a1711;border-color:#e8efe9}
.tf button:focus-visible,.tc-go:focus-visible{outline:2px solid #b9f100;outline-offset:2px}
.tcs{display:grid;gap:10px;margin-top:12px}
.tc{display:grid;grid-template-columns:auto minmax(0,1fr) auto;gap:6px 14px;align-items:center;padding:13px 16px;margin:0}
.tc[hidden]{display:none}.tc.bad{border-color:#7a2b22}
.tc-a{font-size:12.5px;font-weight:700;line-height:1;padding:5px 9px;border-radius:6px;white-space:nowrap;align-self:start;margin-top:2px;background:#26322b;color:#e8efe9}
.tc-a.a-0{background:#3a2f55;color:#e2d6ff}.tc-a.a-1{background:#1f3d4d;color:#c9ecff}.tc-a.a-2{background:#24452a;color:#c9f5cf}
.tc-a.a-3{background:#17403f;color:#bff3ef}.tc-a.a-4{background:#4a3a12;color:#ffe3a1}.tc-a.a-5{background:#2c3531;color:#dfe8e2}
.tc-v{display:block;font-size:12.5px;font-weight:700;color:#b9f100}
.tc-t{margin:2px 0 0;font-size:15.5px;font-weight:600;overflow-wrap:anywhere}
.tc-s{display:block;margin-top:3px;font-size:13px;color:#9fb0a6;overflow-wrap:anywhere}.tc-s .bad{color:#ff9d8a}
.tc-q{margin:4px 0 0;font-size:13.5px;color:#9fb0a6;overflow-wrap:anywhere;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden}
.tc-x{display:flex;gap:8px;flex-wrap:wrap;justify-content:flex-end}
.tc-go,.tc .rp{display:inline-block;margin:0;font:inherit;font-size:14px;font-weight:700;line-height:1.2;padding:9px 15px;border-radius:9px;text-decoration:none;cursor:pointer;white-space:nowrap}
.tc-go{border:1px solid #33443b;color:#e8efe9;background:none}
.tc-go.p,.tc.dc .rp:not(.wt):not(.nr):not(.new){background:#b9f100;color:#0a1711;border-color:#b9f100}
.tc.dc{padding:14px 16px}.tc.dc .dc-ask{font-size:16.5px;margin:6px 0 8px}.tc.dc .dc-adv{margin:0 0 6px;font-size:14px}
.tc.dc .age{margin-left:6px;font-weight:500}
.tnone{margin:28px 0;font-size:17px;font-weight:600;color:#9fb0a6;text-align:center}
.light .tf button{border-color:#E4E8E0;color:#0E1A14;background:#fff}.light .tf button[aria-pressed=true]{background:#0E1A14;color:#FCFEFA;border-color:#0E1A14}
.light .tc.bad{border-color:#E8B4AE}
.light .tc-a{background:#E4E8E0;color:#0E1A14}
.light .tc-a.a-0{background:#E9E1FA;color:#3B2A6B}.light .tc-a.a-1{background:#DCEEF8;color:#134A66}.light .tc-a.a-2{background:#DDF2DF;color:#1B5124}
.light .tc-a.a-3{background:#D8F1EF;color:#0F4F4B}.light .tc-a.a-4{background:#FBEFC9;color:#6B4E00}.light .tc-a.a-5{background:#E4E8E0;color:#2A352F}
.light .tc-v{color:#4A6B00}.light .tc-s,.light .tc-q,.light .tnone{color:#55635B}.light .tc-s .bad{color:#B3261E}
.light .tc-go{border-color:#C9D2C6;color:#0E1A14}
.light .tc-go.p,.light .tc.dc .rp:not(.wt):not(.nr):not(.new){background:#6F9A0C;color:#fff;border-color:#6F9A0C}
.light .tf button:focus-visible,.light .tc-go:focus-visible{outline-color:#6F9A0C}
@media(max-width:700px){.tc{grid-template-columns:minmax(0,1fr)}.tc-a{justify-self:start;margin:0}.tc-x{justify-content:stretch}.tc-x>*{flex:1;text-align:center;min-height:44px;padding-block:12px}}
/* The notebook and the texts, shown in the page (« Lire »): their own documents in a frame that fills the screen under the bar. */
.gl{margin:0}.gl-i{padding:10px 0;border-top:1px solid #22302a}.gl-i:first-child{border-top:0;padding-top:0}
.gl dt{font-weight:700;font-size:15px;display:flex;flex-wrap:wrap;align-items:baseline;gap:4px 10px}.gl dt span{font-weight:400;font-size:12px;color:#8a9b91}
.gl dd{margin:3px 0 0;font-size:14px;line-height:1.45;color:#c9d6cd;max-width:72ch;overflow-wrap:anywhere}
.light .gl-i{border-top-color:#E4E8E0}.light .gl dt span{color:#55635B}.light .gl dd{color:#2A3830}
.sv.fr iframe{display:block;border:0;width:calc(100% + 36px);margin:4px -18px 0;height:70vh;background:transparent}
.framed .ad{max-width:none;padding-bottom:0}.framed .foot,.framed .note.bad{display:none}
@media(max-width:700px){.framed body{padding-bottom:0}}
</style>
</head>
<body>
<div class="ad">
<div class="top"><h1>Ralenti <small>admin</small></h1><div class="right"><div class="maj" id="maj" data-made="$MADE_ISO">Mis à jour <b id="ago">…</b> · <span id="at">$MADE</span></div>
<button class="tg" id="tg" type="button" aria-label="Passer au thème clair"><svg class="moon" viewBox="0 0 24 24" fill="currentColor"><path d="M21 12.8A9 9 0 1 1 11.2 3a7 7 0 0 0 9.8 9.8z"/></svg><svg class="sun" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M2 12h2M20 12h2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/></svg></button></div></div>
$BAR

<section class="vw" data-v="atoi">
$TODAY
</section>

<section class="vw" data-v="route" hidden>
<p class="vline">Les retards sont dans « À toi ». Ici, la suite, mois par mois. <span>Tenue par l’orchestrateur · $ROAD_AT</span></p>
<div class="sv" data-s="route-objectifs">
$ROADMAP
</div>
<div class="sv" data-s="route-termines" hidden>
<div class="card rtdone" id="rt-done" hidden><h3>Sujets terminés · gardés 30 jours</h3></div>
<p class="note none">Aucun sujet terminé en ce moment : ses messages restent lisibles 30 jours après sa fin.</p>
</div>
</section>

<section class="vw" data-v="lire" hidden>
<div class="sv" data-s="lire-etudes">
<h2 id="etudes">Études <span>tenues par le périmètre, tous les 2 jours</span></h2>
$STUDIES
</div>
<div class="sv fr" data-s="lire-captures" data-src="carnet.html" data-title="Captures" hidden></div>
<div class="sv fr" data-s="lire-textes" data-src="textes.html" data-title="Textes" hidden></div>
<div class="sv" data-s="lire-glossaire" hidden>
<h2 id="glossaire">Glossaire <span>les mots des agents, tenus par l’orchestrateur</span></h2>
$GLOSSARY
</div>
</section>

<section class="vw" data-v="chiffres" hidden>
<div class="sv" data-s="chiffres-audience">
<h2 id="audience">Audience <span>les semaines avant les jours</span></h2>
$AUDIENCE
</div>
<div class="sv" data-s="chiffres-conso" hidden>
<h2 id="conso">Consommation <span>ce qui peut coûter, face aux limites gratuites</span></h2>
$CONSO
</div>
<div class="sv" data-s="chiffres-reseaux" hidden>
<h2 id="reseaux">Réseaux <span>ce que nos messages font venir, et ce qui attend d’être publié</span></h2>
$SOCIAL
</div>
</section>

<section class="vw" data-v="coulisses" hidden>
<div class="sv" data-s="coulisses-robot">
<h2 id="robot">Robot <span>les quatre limites des ajouts</span></h2>
$ROBOT
</div>
<div class="sv" data-s="coulisses-index" hidden>
<h2 id="index">Index des matchs <span>$INDEX_SUB</span></h2>
$INDEX
</div>
<div class="sv" data-s="coulisses-porte" hidden>
<h2 id="porte">Porte <span>les tentatives sur admin.ralenti.app</span></h2>
$DOOR
</div>
</section>
$ERRORS
<p class="note foot" style="margin-top:18px">Page privée, en lecture seule, refaite toutes les heures sur notre machine.</p>
</div>
<aside class="rt" id="rt" hidden aria-label="Répondre sur un sujet de la feuille de route"></aside>
<script>
(function () {
  var maj = document.getElementById("maj"), made = new Date(maj.getAttribute("data-made"));
  function ago() {
    var min = Math.max(0, Math.round((Date.now() - made) / 60000));
    document.getElementById("ago").textContent = min < 1 ? "à l’instant" : min < 60 ? "il y a " + min + " min"
      : min < 2880 ? "il y a " + Math.floor(min / 60) + " h" + (min % 60 && min < 600 ? " " + ("0" + min % 60).slice(-2) : "") : "il y a " + Math.floor(min / 1440) + " jours";
    maj.className = "maj" + (min > 120 ? " stale" : "");  // red past two hours: our machine may be off
  }
  ago(); setInterval(ago, 30000);
  try { document.getElementById("at").textContent = made.toLocaleDateString("fr-FR", { weekday: "short", day: "numeric", month: "short" }) + ", "
    + made.getHours() + " h " + ("0" + made.getMinutes()).slice(-2); } catch (e) { /* the server's own text stays */ }
  try { var names = new Intl.DisplayNames(["fr"], { type: "region" });
    [].forEach.call(document.querySelectorAll("#cc .hb span"), function (el) { if (/^[A-Z]{2}$/.test(el.textContent)) el.textContent = names.of(el.textContent); });
  } catch (e) { /* the two letters stay */ }
  // The studies: one open at a time. Its text shows in the panel under the row (wide screen) or in its card (phone):
  // both are filled, the style sheet picks.
  var panel = document.getElementById("etu-panel"), cards = [].slice.call(document.querySelectorAll(".etus .etu"));
  function study(card) {
    cards.forEach(function (c) {
      var on = c === card, b = c.querySelector("button.more");
      c.className = "card etu" + (on ? " on" : "");
      if (b) b.textContent = on ? "Fermer" : "Lire l’étude";
    });
    if (!panel) return;
    panel.textContent = ""; panel.className = "card etu-panel" + (card ? " on" : "");
    if (!card) return;
    var h = document.createElement("h3"), body = card.querySelector(".md").cloneNode(true), close = document.createElement("button");
    h.className = "calm"; h.textContent = card.querySelector("h3").textContent;
    close.className = "more"; close.type = "button"; close.textContent = "Fermer";
    close.onclick = function () { study(null); card.scrollIntoView({ block: "nearest" }); };
    panel.appendChild(h); panel.appendChild(body); panel.appendChild(close);
  }
  cards.forEach(function (c) {
    var b = c.querySelector("button.more");
    if (b) b.onclick = function () { study(c.className.indexOf(" on") < 0 ? c : null); };
  });
  var tg = document.getElementById("tg"), root = document.documentElement;
  function name() { tg.setAttribute("aria-label", root.className === "light" ? "Passer au thème sombre" : "Passer au thème clair"); }
  tg.onclick = function () {
    root.className = root.className === "light" ? "dark" : "light";
    try { localStorage.setItem("ralenti-theme", root.className); } catch (e) { /* the choice lasts the page */ }
    name();
  };
  name();
})();
// One view at a time, by the address (#atoi, #chiffres-conso, #coulisses-index, #lire-captures/<a capture>…); the
// addresses of before lead to their new place; with no address the page opens on « À toi » (layout A, 30 Dec 2026).
(function () {
  var FIRST = $FIRST, OLD = $OLD, KEY = "ralenti-admin-vue", kept = {}, root = document.documentElement;
  try { kept = JSON.parse(localStorage.getItem(KEY) || "{}"); } catch (e) { /* private mode */ }
  var subs = kept.subs || {};
  function all(q) { return [].slice.call(document.querySelectorAll(q)); }
  // A view with a frame: the notebook or the texts, their own document, loaded the first time it is shown. `rest` is
  // the capture or the text asked for; without one the address takes back the one the frame is on.
  function size() {
    var f = document.querySelector(".vw:not([hidden]) .sv:not([hidden]) iframe"); if (!f) return;
    var low = matchMedia("(max-width:700px)").matches ? document.querySelector(".nb-t").offsetHeight : 0;
    f.style.height = Math.max(320, innerHeight - (f.getBoundingClientRect().top + scrollY) - low) + "px";
  }
  function frame(sv, rest) {
    var f = sv.querySelector("iframe"), src = sv.getAttribute("data-src") + "?dans=1";
    if (!f) {
      f = document.createElement("iframe"); f.title = sv.getAttribute("data-title");
      f.src = src + (rest ? "#" + encodeURI(rest) : ""); sv.appendChild(f);
    } else try {
      var at = decodeURIComponent(f.contentWindow.location.hash.slice(1));
      if (rest && rest !== at) f.contentWindow.location.replace(src + "#" + encodeURI(rest));
      else if (!rest && at) history.replaceState(null, "", "#" + sv.getAttribute("data-s") + "/" + at);
    } catch (e) { /* the frame keeps its place */ }
    size();
  }
  window.adminFrame = function (name, rest) {  // the frame says which capture or text it shows: the address follows
    var sv = document.querySelector('.sv[data-s="lire-' + name + '"]');
    if (sv && !sv.hidden && !sv.parentNode.hidden) try { history.replaceState(null, "", "#lire-" + name + (rest ? "/" + rest : "")); } catch (e) { /* the address stays */ }
  };
  addEventListener("resize", size);
  function show(tab, view, keep, rest) {
    if (!document.querySelector('.vw[data-v="' + tab + '"]')) tab = "atoi";
    if (FIRST[tab]) { view = view && document.querySelector('.sv[data-s="' + tab + "-" + view + '"]') ? view : subs[tab] || FIRST[tab]; subs[tab] = view; } else view = "";
    all(".vw").forEach(function (v) { v.hidden = v.getAttribute("data-v") !== tab; });
    all('.vw[data-v="' + tab + '"] .sv').forEach(function (v) { v.hidden = v.getAttribute("data-s") !== tab + "-" + view; });
    all(".nb-t a").forEach(function (a) { if (a.getAttribute("data-t") === tab) a.setAttribute("aria-current", "page"); else a.removeAttribute("aria-current"); });
    all(".nb-s").forEach(function (n) { n.hidden = n.getAttribute("data-for") !== tab; });
    all(".nb-s a").forEach(function (a) { if (a.getAttribute("data-s") === tab + "-" + view) a.setAttribute("aria-current", "true"); else a.removeAttribute("aria-current"); });
    var sv = document.querySelector('.sv[data-s="' + tab + "-" + view + '"]'), framed = !!(sv && sv.getAttribute("data-src"));
    if (framed) root.classList.add("framed"); else root.classList.remove("framed");
    if (framed) frame(sv, rest || "");
    if (keep) try { localStorage.setItem(KEY, JSON.stringify({ subs: subs })); } catch (e) { /* lasts the page */ }
  }
  function go(first) {
    var h = decodeURIComponent(location.hash.slice(1)), j = h.indexOf("/"), rest = j < 0 ? "" : h.slice(j + 1);
    if (j >= 0) h = h.slice(0, j);
    h = OLD[h] || h;
    if (!h) { show("atoi", "", false); return; }
    var i = h.indexOf("-"), tab = i < 0 ? h : h.slice(0, i);
    if (document.querySelector('.vw[data-v="' + tab + '"]')) { show(tab, i < 0 ? "" : h.slice(i + 1), true, rest); if (!first) scrollTo(0, 0); return; }
    var el = document.getElementById(h), vw = el && el.closest(".vw"), sv = el && el.closest(".sv");  // an anchor inside a view: its view, then the anchor
    if (vw) { show(vw.getAttribute("data-v"), sv ? sv.getAttribute("data-s").split("-")[1] : "", true); el.scrollIntoView(); }
    else if (first) show("atoi", "", false);
  }
  addEventListener("hashchange", function () { go(false); });
  go(true);
  // A long table on a phone: ten rows and a button for the rest.
  if (matchMedia("(max-width:700px)").matches) all(".vw table").forEach(function (t) {
    var rows = [].slice.call(t.tBodies[0] ? t.tBodies[0].rows : []);
    if (rows.length <= 12) return;
    rows.slice(10).forEach(function (r) { r.hidden = true; });
    var b = document.createElement("button"); b.type = "button"; b.className = "tmore"; b.textContent = "Voir les " + rows.length;
    b.onclick = function () { rows.forEach(function (r) { r.hidden = false; }); b.remove(); };
    (t.parentNode.className === "tw" ? t.parentNode : t).insertAdjacentElement("afterend", b);
  });
})();
// « À toi » (layout A, 30 Dec 2026): the one list of what waits for a gesture of the user. The decisions, what is late
// and the alerts are in the page as our machine wrote it; here are added what the browser reads behind the same door:
// the texts to settle, the answers not opened yet, the notes left without one, the captures not looked at. Then the
// filters by agent and the count on the tab. Every text is written as text, never as HTML.
(function () {
  var box = document.getElementById("tcs"), tf = document.getElementById("tf"), none = document.getElementById("tnone");
  if (!box) return;
  var AG = $AGENTS, AS = { perimetre: "périmètre", scope: "périmètre", orchestrateur: "orchestre", main: "android" };
  var only = "", src = { route: [], carnet: [], textes: [] }, WAIT = 72e5;
  function store(k, v) {
    try { if (v === undefined) return JSON.parse(localStorage.getItem(k) || "null"); localStorage.setItem(k, JSON.stringify(v)); } catch (e) { /* private mode */ }
    return null;
  }
  var looked = store("atoi.vu") || {}, read = store("atoi.lu") || {};  // the captures opened from here, by mark; the answers read, by note
  var NAMED = /(^|[^/\\w.-])(contenu|périmètre|perimetre|android|web|ux|orchestre|orchestrateur)(?![\\w-])/i;
  function named(text) { var m = NAMED.exec(String(text || "")); return m ? who(m[2]) : "orchestre"; }  // who a note waits for
  function asks(text) { return /\\?[\\s»"”)]*$/.test(String(text || "").split(String.fromCharCode(10)).join(" ")); }  // an answer that ends with a question
  function el(tag, cls, text) { var x = document.createElement(tag); if (cls) x.className = cls; if (text != null) x.textContent = text; return x; }
  function who(a) { a = String(a || "orchestre").toLowerCase(); return AS[a] || a; }
  function day(iso) { try { return new Date(iso).toLocaleDateString("fr-FR", { day: "numeric", month: "short" }); } catch (e) { return ""; } }
  function span(iso) {
    var min = Math.max(1, Math.round((Date.now() - Date.parse(iso)) / 60000));
    return min < 120 ? min + " min" : min < 2880 ? Math.floor(min / 60) + " h" : Math.floor(min / 1440) + " jours";
  }
  function cut(text, k) { text = String(text || "").split(String.fromCharCode(10)).join(" ").replace(/ +/g, " ").trim(); return text.length > k ? text.slice(0, k - 1).trim() + "…" : text; }
  function card(c) {
    var x = el("article", "card tc" + (c.bad ? " bad" : "")), i = AG.indexOf(c.a), b = el("div", "tc-b"), act = el("div", "tc-x");
    x.setAttribute("data-a", c.a); x.setAttribute("data-o", c.o); x.setAttribute("data-dyn", "1"); if (c.text) x.setAttribute("data-text", c.text);
    x.appendChild(el("span", "tc-a a-" + (i < 0 ? 9 : i), c.a));
    b.appendChild(el("span", "tc-v", c.v)); b.appendChild(el("p", "tc-t", c.t));
    if (c.q) b.appendChild(el("p", "tc-q", c.q));
    if (c.s) b.appendChild(el("small", "tc-s", c.s));
    var g = el(c.href ? "a" : "button", "tc-go" + (c.p ? " p" : ""), c.go);
    if (c.href) g.href = c.href; else g.type = "button";
    if (c.fn) g.addEventListener("click", c.fn);
    act.appendChild(g); x.appendChild(b); x.appendChild(act);
    return x;
  }
  function draw() {
    [].slice.call(box.querySelectorAll("[data-dyn]")).forEach(function (x) { x.remove(); });
    src.textes.concat(src.route, src.carnet).forEach(function (c) { box.appendChild(card(c)); });
    // A decision that names a text of the « Textes » page is the same gesture as settling that text: one card, the text's,
    // with the question's number first (UX).
    var decs = [].slice.call(box.querySelectorAll("article.dc"));
    decs.forEach(function (d) { d.removeAttribute("data-merged"); });
    [].slice.call(box.querySelectorAll("article[data-text]")).forEach(function (x) {
      var id = x.getAttribute("data-text"), d = decs.filter(function (d) { var b = d.querySelector("button.rp"); return !d.hasAttribute("data-merged") && b && b.getAttribute("data-ctx").indexOf(id) >= 0; })[0];
      if (!d) return;
      d.setAttribute("data-merged", "1"); x.setAttribute("data-o", 1);
      var t = x.querySelector(".tc-t"), ask = d.querySelector(".dc-ask");
      if (d.getAttribute("data-q")) t.textContent = d.getAttribute("data-q") + " · " + t.textContent;
      if (ask) x.querySelector(".tc-b").insertBefore(el("p", "tc-q", ask.textContent), t.nextSibling);
    });
    decs.forEach(function (d) { d.hidden = d.hasAttribute("data-merged"); });
    var cards = [].slice.call(box.children).filter(function (c) { return !c.hasAttribute("data-merged"); }), count = {}, names = [];
    cards.map(function (c, i) { return [c, i]; }).sort(function (a, b) { return (a[0].getAttribute("data-o") - b[0].getAttribute("data-o")) || a[1] - b[1]; })
      .forEach(function (x) { box.appendChild(x[0]); });
    cards.forEach(function (c) { var a = c.getAttribute("data-a"); if (!count[a]) names.push(a); count[a] = (count[a] || 0) + 1; });
    names.sort(function (a, b) { return (AG.indexOf(a) < 0 ? 99 : AG.indexOf(a)) - (AG.indexOf(b) < 0 ? 99 : AG.indexOf(b)); });
    if (only && !count[only]) only = "";
    cards.forEach(function (c) { c.hidden = !!only && c.getAttribute("data-a") !== only; });
    tf.textContent = ""; tf.hidden = !cards.length;
    [""].concat(names).forEach(function (a) {
      var b = el("button", "", (a || "Tout") + " " + (a ? count[a] : cards.length));
      b.type = "button"; b.setAttribute("aria-pressed", String(only === a));
      b.onclick = function () { only = a; draw(); };
      tf.appendChild(b);
    });
    none.hidden = cards.length > 0;
    var nb = document.querySelector('.nb-b[data-b="atoi"]');
    if (nb) { nb.textContent = cards.length; nb.hidden = !cards.length; nb.title = cards.length + (cards.length > 1 ? " choses t’attendent" : " chose t’attend"); }
    store("ralenti-admin-badges", { atoi: cards.length });
  }
  // The roadmap's messages, handed over by the panel below each time it reads them.
  window.adminTodo = function (name, threads, seen) {
    var out = [];
    Object.keys(threads).forEach(function (topic) {
      var t = threads[topic]; if (t.closed || box.querySelector('article:not([data-dyn]) button.rp[data-topic="' + topic + '"]')) return;  // its own card says it already
      var last = seen[topic] || "", fresh = null, asleep = null;
      t.notes.forEach(function (n) {
        (n.replies || []).forEach(function (r) { if (r.at > last) fresh = r; });
        if (n.read && !(n.replies || []).length && Date.now() - Date.parse(n.read) > WAIT && !asleep) asleep = n;
      });
      var open = function () { if (window.adminThread) window.adminThread(topic); };
      if (fresh) out.push({ a: "orchestre", v: asks(fresh.text) ? "Répondre" : "Lire la réponse", t: t.title || topic, q: cut(fresh.text, 220), go: asks(fresh.text) ? "Répondre à orchestre" : "Lire", fn: open, o: 3 });
      else if (asleep) out.push({ a: named(asleep.text), v: "Regarder", t: "Ta note du " + day(asleep.at) + " sur « " + (t.title || topic) + " » attend une réponse depuis " + span(asleep.read),
        go: "Voir la note", fn: open, o: 4 });
    });
    src.route = out; draw();
  };
  function notes(list, title, href, out) {  // the notes of the notebook or of the texts: an agent's answer to read (gone once opened), or none after two hours
    list.forEach(function (n) {
      if (n.state === "fait" || (n.who && n.who !== "toi")) return;
      var rep = n.replies || [], last = rep[rep.length - 1], name = title(n); if (name == null) return;
      if (last && read[n.id] !== last.at) out.push({ a: who(last.by), v: asks(last.text) ? "Répondre" : "Lire la réponse", t: "Ta note du " + day(n.at) + " sur « " + name + " »", q: cut(last.text, 220),
        go: asks(last.text) ? "Répondre à " + who(last.by) : "Lire", href: href(n), o: 3, fn: function () { read[n.id] = last.at; store("atoi.lu", read); } });
      else if (!last && Date.now() - Date.parse(n.at) > WAIT) out.push({ a: named(n.text), v: "Regarder", t: "Ta note du " + day(n.at) + " sur « " + name + " » attend une réponse depuis " + span(n.at),
        go: "Voir la note", href: href(n), o: 4 });
    });
  }
  function load() {
    fetch("textes/index.json", { cache: "no-store" }).then(function (r) { if (!r.ok) throw new Error(r.status); return r.json(); }).then(function (d) {
      var out = [], by = {};
      (d.texts || []).forEach(function (t) {
        by[t.id] = t;
        if (t.state !== "proposé" && t.state !== "réécrit") return;
        var v = t.versions[t.versions.length - 1];
        out.push({ a: who(v && v.by !== "toi" ? v.by : "contenu"), v: "Arrêter un texte", t: t.title,
          s: (t.state === "réécrit" ? "Réécrit, version " + v.n : "Proposé") + (v ? " le " + day(v.at) : "") + (t["for"] ? " · pour : " + cut(t["for"], 90) : ""),
          go: "Ouvrir le texte", p: true, href: "#lire-textes/" + encodeURIComponent(t.id), o: 2, text: t.id });
      });
      notes(d.notes || [], function (n) { return by[n.ref] ? by[n.ref].title : null; }, function (n) { return "#lire-textes/" + encodeURIComponent(n.ref); }, out);
      src.textes = out; draw();
    }).catch(function () { /* the list keeps what it had */ });
    fetch("carnet/index.json", { cache: "no-store" }).then(function (r) { if (!r.ok) throw new Error(r.status); return r.json(); }).then(function (d) {
      // A capture is a gesture only when it comes with an open question (its mark names « Q3 ») or when a card of the
      // list cites its mark; the others stay in « Lire › Captures », with no card (UX). Gone once opened from here.
      var out = [], by = {}, open = {}, lines = [].slice.call(box.querySelectorAll("article:not([data-dyn]) button.rp")).map(function (b) { return b.getAttribute("data-ctx") || ""; }).join(" ");
      [].slice.call(box.querySelectorAll("article[data-q]")).forEach(function (x) { open[x.getAttribute("data-q")] = x.getAttribute("data-since") || "0"; });  // a number is used again: the question's day counts
      (d.marks || []).forEach(function (m) {
        by[m.id] = m;
        var q = /(^|[^A-Za-z0-9])([QS][0-9]{1,3})(?![A-Za-z0-9])/.exec(m.name), s = m.shots[m.shots.length - 1];
        if (!s || who(s.by) === "toi" || !((q && open[q[2]] && s.at.slice(0, 10) >= open[q[2]]) || lines.indexOf(m.id) >= 0) || looked[m.id] === s.id) return;
        out.push({ a: who(s.by), v: "Regarder", t: (m.shots.length === 1 ? "1 capture : " : m.shots.length + " captures : ") + m.name, s: "Déposée le " + day(s.at),
          go: m.shots.length === 1 ? "Voir la capture" : "Voir les captures", href: "#lire-captures/" + m.id + "/" + s.id, o: 4,
          fn: function () { looked[m.id] = s.id; store("atoi.vu", looked); } });
      });
      notes(d.notes || [], function (n) { return by[n.mark] ? by[n.mark].name : null; }, function (n) { return "#lire-captures/" + n.mark + (n.shot ? "/" + n.shot : ""); }, out);
      src.carnet = out; draw();
    }).catch(function () { /* the list keeps what it had */ });
  }
  draw(); load();
  setInterval(function () { if (!document.hidden) load(); }, 120000);
  document.addEventListener("visibilitychange", function () { if (!document.hidden) load(); });
  addEventListener("hashchange", function () { if (/^#?(atoi)?$/.test(location.hash)) load(); });  // back from a text or a capture: the list is read again
})();
// The « Réseaux » view. What the user does with an X draft (opened, published, not published, set aside) and the ask to
// start Threads again go through the same door as an answer on the roadmap (route/note); the browser keeps each tap so
// the view answers at once, until the page made by our machine says the same.
(function () {
  var box = document.getElementById("rs"); if (!box) return;
  function store(k, v) {
    try { if (v === undefined) return JSON.parse(localStorage.getItem(k) || "null"); localStorage.setItem(k, JSON.stringify(v)); } catch (e) { /* private mode */ }
    return null;
  }
  function post(topic, title, kind, text) {
    return fetch("route/note", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ topic: topic, title: title, kind: kind, text: text }) })
      .then(function (r) { if (r.status !== 201) throw new Error("réponse " + r.status); return r.json(); });
  }
  var local = store("reseaux.x") || {}, drafts = [].slice.call(box.querySelectorAll(".rs-d")), here = {};
  function count() {
    var k = drafts.filter(function (d) { return !d.hidden; }).length, b = document.getElementById("rs-xn");
    if (b) { b.textContent = k; b.nextSibling.textContent = (k > 1 ? "brouillons" : "brouillon") + " à voir"; }
  }
  function apply(d, st) {
    d.hidden = st === "publie" || st === "ecarte";
    d.querySelector(".rs-q").hidden = st !== "ouvert";
  }
  function act(d, st) {
    var id = d.getAttribute("data-id"), err = d.querySelector(".rs-e");
    local[id] = st; store("reseaux.x", local); apply(d, st); count(); err.hidden = true;
    post("reseaux-x-" + id, "Brouillon X", "remarque", st).catch(function (e) {
      err.textContent = "Pas enregistré (" + e.message + ") : recharge la page si la porte a expiré."; err.hidden = false; d.hidden = false;
    });
  }
  drafts.forEach(function (d) {
    var id = d.getAttribute("data-id"), server = d.getAttribute("data-st");
    here[id] = 1;
    if (local[id] !== undefined && server === (local[id] === "non" ? "" : local[id])) delete local[id];  // the page caught up
    apply(d, local[id] !== undefined ? local[id] : server);
    d.querySelector("a.rs-b").addEventListener("click", function () { act(d, "ouvert"); });  // the link itself opens X in a new tab
    [].forEach.call(d.querySelectorAll("button[data-x]"), function (b) { b.onclick = function () { act(d, b.getAttribute("data-x")); }; });
  });
  Object.keys(local).forEach(function (id) { if (!here[id]) delete local[id]; });  // a draft that left the page
  store("reseaux.x", local); count();
  var go = document.getElementById("rs-go");
  if (go) {
    var asked = function () { go.disabled = true; go.textContent = "Relance demandée"; };
    if (store("reseaux.relance") === go.getAttribute("data-stop")) asked();
    go.onclick = function () {
      go.disabled = true;
      post("reseaux-threads", "Réseaux : Threads", "decision", "Relance Threads")
        .then(function () { store("reseaux.relance", go.getAttribute("data-stop")); asked(); })
        .catch(function (e) { go.disabled = false; go.textContent = "Relancer Threads · pas envoyé (" + e.message + ")"; });
    };
  }
})();
// The user's answers on the roadmap (the user, 22 Dec 2026; UX's mock-up ux/maquettes/route-commentaires). One thread
// per subject. A note is POSTed to the Worker (route/note), collected by our machine within five minutes and handed to
// the orchestrator, whose answers come back in route/index.json. Every text is written as text, never as HTML.
(function () {
  var pane = document.getElementById("rt"), done = document.getElementById("rt-done"), nav = null;
  if (!pane) return;
  var threads = {}, open = null, draft = {}, error = "", WAIT = 72e5;
  function store(k, v) {
    try { if (v === undefined) return JSON.parse(localStorage.getItem(k) || "null"); localStorage.setItem(k, JSON.stringify(v)); } catch (e) { /* private mode */ }
    return null;
  }
  var pending = store("route.pending") || [], seen = store("route.seen") || {};
  function el(tag, cls, text) { var x = document.createElement(tag); if (cls) x.className = cls; if (text != null) x.textContent = text; return x; }
  function when(iso, short) {
    var d = new Date(iso); if (isNaN(d)) return "";
    var h = d.getHours() + " h " + ("0" + d.getMinutes()).slice(-2);
    try { return short ? h : d.toLocaleDateString("fr-FR", { day: "numeric", month: "short" }) + ", " + h; } catch (e) { return h; }
  }
  function day(iso) {  // the hour alone for today, the date with it before
    return new Date(iso).toDateString() === new Date().toDateString() ? "à " + when(iso, true) : "le " + when(iso);
  }
  function notes(topic) {
    var t = threads[topic], list = t ? t.notes.slice() : [], ids = {};
    list.forEach(function (n) { ids[n.id] = 1; });
    pending.forEach(function (n) { if (n.topic === topic && !ids[n.id]) list.push(n); });
    return list;
  }
  function fresh(topic) {  // the orchestrator's answers not yet opened
    var k = 0, last = seen[topic] || "";
    notes(topic).forEach(function (n) { (n.replies || []).forEach(function (r) { if (r.at > last) k++; }); });
    return k;
  }
  function label(b) {
    var topic = b.getAttribute("data-topic"), list = notes(topic), k = fresh(topic), total = list.length;
    list.forEach(function (n) { total += (n.replies || []).length; });
    var last = list[list.length - 1], cls = "rp";
    if (!list.length) b.textContent = b.getAttribute("data-word") || "Répondre";
    else if (k) { b.textContent = k + (k > 1 ? " réponses" : " réponse"); cls += " new"; }
    else {
      // a note the orchestrator has and did not answer: the card says so, so that the eye finds it (UX, 24 Dec 2026)
      var wait = list.filter(function (n) { return n.read && !(n.replies || []).length; });
      if (wait.length) { b.textContent = "sans réponse"; cls += " nr" + (Date.now() - Date.parse(wait[0].read) > WAIT ? " wt" : ""); }
      else if (!last.read) { b.textContent = "● envoyé"; cls += " wt"; }
      else b.textContent = total + (total > 1 ? " messages" : " message");
    }
    b.className = cls + (open === b ? " sel" : "");
  }
  function buttons() { return [].slice.call(document.querySelectorAll("button.rp")); }
  function labels() {
    var here = {}, k = 0;
    buttons().forEach(function (b) { if (!b.hasAttribute("data-done")) here[b.getAttribute("data-topic")] = 1; });
    // A thread whose subject is no longer on the page (it went to « Fait »): listed under the roadmap.
    [].slice.call(done.querySelectorAll("button")).forEach(function (b) { if (b !== open) done.removeChild(b); });
    Object.keys(threads).forEach(function (topic) {
      if (here[topic] || (open && open.getAttribute("data-topic") === topic && open.hasAttribute("data-done"))) return;
      var b = el("button", "rp");
      b.type = "button"; b.setAttribute("data-topic", topic); b.setAttribute("data-title", threads[topic].title || topic);
      b.setAttribute("data-done", "1"); b.setAttribute("data-state", threads[topic].closed ? "Terminé · fil en lecture seule" : "Sujet déplacé dans la feuille de route");
      b.setAttribute("data-ctx", ""); b.onclick = function () { show(b); };
      done.appendChild(b);
    });
    done.hidden = !done.querySelector("button");
    buttons().forEach(function (b) {
      label(b);
      if (b.hasAttribute("data-done")) b.textContent = b.getAttribute("data-title") + " · " + b.textContent;
      k += fresh(b.getAttribute("data-topic")) && !b.hasAttribute("data-dup") ? fresh(b.getAttribute("data-topic")) : 0;
    });
    var nb = document.querySelector('.nb-b[data-b="route"]');  // the orchestrator's answers not opened yet
    if (nb) { nb.textContent = k; nb.hidden = !k; nb.title = k + (k > 1 ? " réponses de l’orchestre" : " réponse de l’orchestre"); }
    if (window.adminTodo) window.adminTodo("route", threads, seen);  // « À toi » lists the answers not opened and the notes left without one
  }
  window.adminThread = function (topic) {  // a card of « À toi » opens a subject's messages
    var b = document.querySelector('button.rp[data-topic="' + topic + '"]'); if (b) show(b);
  };
  function render() {
    var b = open, topic = b.getAttribute("data-topic"), t = threads[topic], closed = !!(t && t.closed), list = notes(topic);
    var keep = pane.querySelector("textarea"), had = keep && document.activeElement === keep;
    if (keep) draft[topic] = keep.value;
    pane.textContent = "";
    var head = el("header"), x = el("button", "x", window.innerWidth <= 700 ? "←" : "×");
    x.type = "button"; x.setAttribute("aria-label", "Fermer"); x.onclick = close;
    head.appendChild(el("h3", "", b.getAttribute("data-title"))); head.appendChild(x);
    head.appendChild(el("span", "st", b.getAttribute("data-state")));
    pane.appendChild(head);
    var ctx = el("div", "ctx");
    b.getAttribute("data-ctx").split(String.fromCharCode(10)).forEach(function (line) {
      var i = line.indexOf(String.fromCharCode(9)); if (i < 0) return;
      var row = el("div"); row.appendChild(el("b", "", line.slice(0, i) + " : ")); row.appendChild(document.createTextNode(line.slice(i + 1)));
      ctx.appendChild(row);
    });
    if (ctx.firstChild) pane.appendChild(ctx);
    var th = el("div", "th");
    list.forEach(function (n) {
      var m = el("div", "msg me"), h = el("div", "h", "toi · " + when(n.at) + " ");
      h.appendChild(el("span", "tag " + (n.kind === "decision" ? "d" : "r"), n.kind === "decision" ? "décision" : "remarque"));
      m.appendChild(h); m.appendChild(document.createTextNode(n.text)); th.appendChild(m);
      // Three states (the user, 24 Dec 2026): sent, handed over and still without an answer (amber past two hours), answered.
      var rep = n.replies || [];
      th.appendChild(!n.read ? el("span", "st wt", "● envoyé · l’orchestre le reçoit d’ici 5 min")
        : rep.length ? el("span", "st ok", "✓ répondu · " + day(rep[rep.length - 1].at))
        : el("span", "st" + (Date.now() - Date.parse(n.read) > WAIT ? " wt" : ""), "✓ reçu par l’orchestre · " + day(n.read) + " · sans réponse"));
      (n.replies || []).forEach(function (r) {
        var a = el("div", "msg or"); a.appendChild(el("div", "h", "orchestre · " + when(r.at))); a.appendChild(document.createTextNode(r.text)); th.appendChild(a);
      });
    });
    if (th.firstChild) pane.appendChild(th);
    if (closed) { pane.appendChild(el("span", "hint", "Ce sujet est terminé : son fil reste lisible 30 jours.")); }
    else {
      var ta = el("textarea"); ta.placeholder = list.length ? "Ta réponse…" : "Ta réponse sur ce sujet…"; ta.maxLength = 2000; ta.value = draft[topic] || "";
      var row = el("div", "btns"), d = el("button", "btn p", "C’est ma décision"), r = el("button", "btn", "Remarque");
      d.type = r.type = "button";
      d.onclick = function () { send(topic, "decision", ta, [d, r]); }; r.onclick = function () { send(topic, "remarque", ta, [d, r]); };
      row.appendChild(d); row.appendChild(r);
      pane.appendChild(ta); pane.appendChild(row);
      if (error) pane.appendChild(el("span", "st err", error));
      pane.appendChild(el("span", "hint", "Une décision est relayée aux agents mot pour mot. Une remarque est lue par l’orchestre, sans rien lancer."));
      if (had) ta.focus();
    }
    var last = seen[topic] || "", newest = last;
    list.forEach(function (n) { (n.replies || []).forEach(function (r) { if (r.at > newest) newest = r.at; }); });
    if (newest !== last) { seen[topic] = newest; store("route.seen", seen); }
  }
  function show(b) { open = b; error = ""; pane.hidden = false; render(); labels(); var ta = pane.querySelector("textarea"); if (ta && window.innerWidth > 700) ta.focus(); }
  function close() {
    var ta = pane.querySelector("textarea"), b = open;
    if (ta && b) draft[b.getAttribute("data-topic")] = ta.value;
    open = null; pane.hidden = true; labels(); if (b && document.contains(b)) b.focus();
  }
  function send(topic, kind, ta, btns) {
    var text = ta.value.trim(); if (!text) { ta.focus(); return; }
    btns.forEach(function (x) { x.disabled = true; });
    var title = open.getAttribute("data-title");
    fetch("route/note", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ topic: topic, title: title, kind: kind, text: text }) })
      .then(function (r) { if (r.status !== 201) throw new Error("réponse " + r.status); return r.json(); })
      .then(function (j) {
        pending.push({ id: j.id, at: j.at, topic: topic, title: title, kind: kind, text: text, replies: [] }); store("route.pending", pending);
        ta.value = ""; draft[topic] = ""; error = ""; if (open) render(); labels();
      })
      .catch(function (e) { error = "Pas envoyé (" + e.message + ") : ton texte est resté dans le champ. Recharge la page si la porte a expiré."; if (open) render(); });
  }
  function load() {
    fetch("route/index.json", { cache: "no-store" }).then(function (r) { if (r.status === 404) return { threads: {} }; if (!r.ok) throw new Error(r.status); return r.json(); })
      .then(function (d) {
        threads = d.threads || {};
        var ids = {};
        Object.keys(threads).forEach(function (k) { threads[k].notes.forEach(function (n) { ids[n.id] = 1; }); });
        var left = pending.filter(function (n) { return !ids[n.id]; });
        if (left.length !== pending.length) { pending = left; store("route.pending", pending); }
        if (open) render(); labels();
      }).catch(function () { /* the buttons keep their last state */ });
  }
  var first = {};
  buttons().forEach(function (b) {  // a subject shown twice (late and in a list) counts once
    var t = b.getAttribute("data-topic"); if (first[t]) b.setAttribute("data-dup", "1"); first[t] = 1;
    b.onclick = function () { show(b); };
  });
  document.addEventListener("keydown", function (e) { if (e.key === "Escape" && open) close(); });
  labels(); load();
  setInterval(function () { if (!document.hidden) load(); }, 60000);
  document.addEventListener("visibilitychange", function () { if (!document.hidden) load(); });
})();
</script>
</body>
</html>
"""
