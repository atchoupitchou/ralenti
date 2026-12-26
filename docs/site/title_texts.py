"""The league pages' <title> and description name the last round played (the user, 20 Dec 2026: « ok pour le 1. »).

Search Console, 6–20 Dec 2026: /th/match/epl/ ranks 6 to 8 on « ไฮไลท์พรีเมียร์ลีก » with 2 clicks for 170
impressions, under a title that says neither that the page is fresh nor that it is free, while people type « ล่าสุด »,
« 最新 », « latest ». So: « ไฮไลท์พรีเมียร์ลีก ล่าสุด · นัดที่ 17 (20 ธ.ค.) · Ralenti », and « ดูฟรี » first in its description.

One form everywhere (UX, 20 Dec 2026: a word in one title and not in its neighbour reads as an accident): « free » is
never in a title and opens every description; the round is written in full words with its date in brackets. A title
wider than Google shows loses « · Ralenti » first (Google writes the site's name above it), then the round takes
its short name, then the date goes; the league's name never does.

Only the head changes (title, description, and og:title, og:description and the WebPage's name, which follow them):
the page's h1 and body stay as they are. Nothing here depends on the hour of the build: a title changes when a round
is played, not every fifteen minutes.

  head   the league and the language's word for « latest », first: what Google keeps when it cuts
  event  an MMA night that carries its league's name, « UFC 335 »: the name once (« UFC 335 highlights (12 Dec) »),
         and no « latest », which a single night cannot be
  free   the description's first word: the site is free, the videos are the broadcasters' own on YouTube
  lead   then the last round, before the sentence the page already had; bare: the same without « latest »
  paren  a round and its date
  date   the date in a title where the page's own short date is too wide for one (Japanese: « 12/20 »)
  frac   a knockout round as a fraction, in a title only (the page's cards keep their names), when its name and
         its date do not fit even without « · Ralenti »: « 1/32 de final (18 dic.) », before the bare « 1/32 (18 dic.) »
         and long before the date or the round goes (UX, 20 Dec 2026). {n}: 32 for the round of 64; {teams}: 64
  night  the NBA's round: the night, named by its two dates (« Night of 18 – 19 Dec »: true in Paris and in New York)
"""
import re
import unicodedata

TEXTS = {
    "fr": {"head": "Derniers résumés {of}", "event": "Résumés {of}", "free": "Gratuit.",
           "lead": "Dernier en date : {round}.", "night": "Nuit du {span}"},
    "en": {"head": "Latest {name} highlights", "event": "{name} highlights", "free": "Free.", "lead": "Latest: {round}.",
           "night": "Night of {span}"},
    "es": {"head": "Últimos resúmenes de {the}", "event": "Resúmenes de {name}", "free": "Gratis.",
           "lead": "Lo último: {round}.", "night": "Noche del {span}"},
    "pt": {"head": "Últimos resumos de {the}", "event": "Resumos de {the}", "free": "Grátis.",
           "lead": "Mais recente: {round}.", "night": "Noite de {span}"},
    "pt-br": {"head": "Últimos melhores momentos de {the}", "event": "Melhores momentos de {the}", "free": "Grátis.",
              "lead": "Mais recente: {round}.", "night": "Noite de {span}"},
    "de": {"head": "Aktuelle Highlights {the}", "event": "Highlights von {name}", "free": "Kostenlos.",
           "lead": "Aktuell: {round}.", "night": "Nacht vom {span}"},
    "it": {"head": "Ultimi highlights di {the}", "event": "Highlights di {the}", "free": "Gratis.",
           "lead": "Più recenti: {round}.", "night": "Notte del {span}"},
    "nl": {"head": "Laatste samenvattingen van {the}", "event": "Samenvattingen van {name}", "free": "Gratis.",
           "lead": "Nieuwste: {round}.", "night": "Nacht van {span}"},
    "tr": {"head": "Son {the} özetleri", "event": "{name} özetleri", "free": "Ücretsiz.", "lead": "En son: {round}.",
           "night": "{span} gecesi"},
    "ja": {"head": "{the} 最新ハイライト", "event": "{name} ハイライト", "free": "無料。", "lead": "最新：{round}。",
           "bare": "{round}。", "paren": "{round}（{date}）", "date": "{m}/{d}", "night": "{span}の夜", "glue": ""},
    # Traditional Chinese, as Japanese: full-width brackets, « 12/20 », nothing between the words.
    "zh-hant": {"head": "{the} 最新精華", "event": "{name} 精華", "free": "免費。", "lead": "最新：{round}。",
                "bare": "{round}。", "paren": "{round}（{date}）", "date": "{m}/{d}", "night": "{span}之夜", "glue": ""},
    "th": {"head": "ไฮไลท์{the} ล่าสุด", "event": "ไฮไลท์ {name}", "free": "ดูฟรี", "lead": "ล่าสุด: {round}", "bare": "{round}",
           "night": "คืน {span}"},
    "vi": {"head": "Highlights {the} mới nhất", "event": "Highlights {name}", "free": "Miễn phí.",
           "lead": "Mới nhất: {round}.", "night": "Đêm {span}"},
    "id": {"head": "Cuplikan {the} terbaru", "event": "Cuplikan {name}", "free": "Gratis.",
           "lead": "Terbaru: {round}.", "night": "Malam {span}"},
    "el": {"head": "Τελευταία στιγμιότυπα {the}", "event": "Στιγμιότυπα {name}", "free": "Δωρεάν.",
           "lead": "Πιο πρόσφατα: {round}.", "night": "Νύχτα {span}"},
    # Right to left: a mark before the bracket and in each separator, else « UFC · UFC 335 (12 » makes one
    # left-to-right run and the league lands after its night.
    "ar": {"head": "أحدث ملخصات {the}", "event": "ملخصات {name}", "free": "مجاناً.", "lead": "الأحدث: {round}.",
           "paren": "{round} \u200f({date})", "night": "ليلة {span}", "sep": " \u200f· "},
}

FRACTIONS = {"LAST_64": 32, "LAST_32": 16, "LAST_16": 8, "QUARTER_FINALS": 4}  # the semi-finals and the final fit
FRAC = {
    "fr": {"LAST_64": "32es", "LAST_32": "16es", "LAST_16": "8es", "QUARTER_FINALS": "Quarts"},
    "en": "Last {teams}", "es": "1/{n} de final", "pt": "1/{n} de final", "pt-br": "1/{n} de final",
    "de": "1/{n}-Finale", "nl": "1/{n} finale", "tr": "1/{n} final",
    "it": {"LAST_64": "32esimi di finale", "LAST_32": "16esimi di finale", "LAST_16": "Ottavi", "QUARTER_FINALS": "Quarti"},
    "ja": "ベスト{teams}", "zh-hant": "{teams}強", "th": "รอบ {teams}", "vi": "Vòng 1/{n}", "el": "1/{n}", "ar": "دور {teams}",
    "id": "{teams} besar",
}


def fractions(lang: str, stage: str) -> list[str]:
    """« 1/32 de final », then the bare « 1/32 »; nothing for a round that is not one of FRACTIONS."""
    n = FRACTIONS.get(stage)
    if not n:
        return []
    f = FRAC[lang]
    return [f[stage] if isinstance(f, dict) else f.format(n=n, teams=2 * n), f"1/{n}"]


TITLE_MAX = 65  # Google cuts a title around 60 Latin letters, about 30 full-width ones
DESC_MAX = 155


def width(text: str) -> int:
    """A text's length as a search result shows it, in Latin letters: a kanji or a kana counts two, a Thai vowel
    or tone mark above or below its consonant counts none, nor does a direction mark."""
    n = 0
    for c in text:
        if unicodedata.category(c) in ("Mn", "Me", "Cf"):
            continue
        n += 2 if unicodedata.east_asian_width(c) in ("W", "F") else 1
    return n


def head(lang: str, name: str, the: str, of: str = "", joins=(), key: str = "head") -> str:
    """« Latest Premier League highlights », « Derniers résumés de la Ligue 1 » ([of]: French's « de la Ligue 1 »);
    with key="event", an MMA night's: « UFC 335 highlights », « Résumés de l’UFC 335 ».
    [joins]: the language's contractions (« de o » -> « do »). Thai sets a Latin name off with spaces."""
    if lang == "th" and the.strip()[:1].isascii():
        the = f" {the.strip()}"
    out = TEXTS[lang][key].format(name=name, the=the, of=of)
    for a, b in joins:
        out = out.replace(a, b)
    if lang == "zh-hant":  # no space between two Chinese words (« 英超最新精華 »), one beside Latin (« NBA 最新精華 »): UX, 21 Dec 2026
        out = re.sub(r"(?<=[\u3400-\u9fff]) (?=[\u3400-\u9fff])", "", out)
    return re.sub(r"\s+", " ", out).strip()


def paren(lang: str, label: str, date: str) -> str:
    """« Matchday 17 (20 Dec) », « 第17節（12/20） »."""
    return TEXTS[lang].get("paren", "{round} ({date})").format(round=label, date=date)


def title(lang: str, head_: str, rounds: list[str], limit: int | None = None) -> str:
    """« head · round · Ralenti », no wider than [limit]. [rounds]: the round's names in the order they are tried
    (« Matchday 17 (20 Dec) », « MD17 (20 Dec) », « Matchday 17 », « MD17 », « 20 Dec »). Too wide, « · Ralenti »
    goes first; then the round takes its short name (a knockout round its fraction, then the bare one), then loses
    its date; the league's name never goes."""
    sep = TEXTS[lang].get("sep", " · ")
    return fit(lang, [sep.join([head_, r]) for r in rounds] + [head_], limit)


def fit(lang: str, bodies: list[str], limit: int | None = None) -> str:
    """The first of [bodies] that fits in [limit], with « · Ralenti » if that fits too; the last one if none does."""
    limit = limit or TITLE_MAX
    sep = TEXTS[lang].get("sep", " · ")
    for body in bodies:
        for out in (body + sep + "Ralenti", body):
            if width(out) <= limit:
                return out
    return bodies[-1]


def trimmed(plain: str) -> str:
    """The page's sentence without its second clause, « matchday by matchday », « tour par tour », « nuit par nuit »:
    what a round's name before it already says. A sentence with fewer than three clauses stays whole."""
    for comma in (", ", "، "):
        parts = plain.split(comma)
        if len(parts) >= 3:
            return comma.join([parts[0], *parts[2:]])
    return plain


def description(lang: str, rounds: list[str], plain: str, limit: int = DESC_MAX) -> str:
    """« Free. Latest: Matchday 17 (20 Dec). » before the page's own sentence, never wider than [limit] and never
    cut inside a phrase. Too wide, the sentence loses its second clause (see trimmed); then the round takes its
    second name (« MD17 (20 Dec) »: the first two of [rounds] carry the date); then « Latest: » goes; then the date,
    then the round.
    « Free » opens every description, a league's with nothing played too."""
    t = TEXTS[lang]
    glue = t.get("glue", " ")
    bare = t.get("bare", "{round}.")
    said = [f.format(round=r).replace("..", ".") for f, rs in ((t["lead"], rounds[:2]), (bare, rounds))  # « 16 déc.. »
            for r in dict.fromkeys(rs)]
    outs = [glue.join([t["free"], *lead, sentence]) for lead in [*([x] for x in said), []]
            for sentence in dict.fromkeys([plain, trimmed(plain)])]
    if not rounds:
        outs = outs[:1]  # nothing played: the page's sentence, whole
    return next((o for o in outs if width(o) <= limit), outs[-1])
