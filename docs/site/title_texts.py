"""The league pages' <title> and description name the last round played (the user, 20 Dec 2026: « ok pour le 1. »).

Search Console, 6–20 Dec 2026: /th/match/epl/ ranks 6 to 8 on « ไฮไลท์พรีเมียร์ลีก » with 2 clicks for 170
impressions, under a title that says neither that the page is fresh nor that it is free, while people type « ล่าสุด »,
« 最新 », « latest ». So: « ไฮไลท์พรีเมียร์ลีก ล่าสุด · นัดที่ 17 (20 ธ.ค.) · ดูฟรี · Ralenti ».

Only the head changes (title, description, and og:title, og:description and the WebPage's name, which follow them):
the page's h1 and body stay as they are. Nothing here depends on the hour of the build: a title changes when a round
is played, not every fifteen minutes.

  head   the league and the language's word for « latest », first: what Google keeps when it cuts
  free   the short word one types or clicks: the site is free, the videos are the broadcasters' own on YouTube
  lead   the description's first words, before the sentence the page already had
  paren  a round and its date
  date   the date in a title where the page's own short date is too wide for one (Japanese: « 12/20 »)
  night  the NBA's round: the night, named by its two dates (« Night of 18 – 19 Dec »: true in Paris and in New York)
"""
import re
import unicodedata

TEXTS = {
    "fr": {"head": "Derniers résumés {of}", "free": "gratuit", "lead": "Dernier en date : {round}.",
           "night": "Nuit du {span}"},
    "en": {"head": "Latest {name} highlights", "free": "free", "lead": "Latest: {round}.", "night": "Night of {span}"},
    "es": {"head": "Últimos resúmenes de {the}", "free": "gratis", "lead": "Lo último: {round}.",
           "night": "Noche del {span}"},
    "pt": {"head": "Últimos resumos de {the}", "free": "grátis", "lead": "Mais recente: {round}.",
           "night": "Noite de {span}"},
    "pt-br": {"head": "Últimos melhores momentos de {the}", "free": "grátis", "lead": "Mais recente: {round}.",
              "night": "Noite de {span}"},
    "de": {"head": "Aktuelle Highlights {the}", "free": "kostenlos", "lead": "Aktuell: {round}.",
           "night": "Nacht vom {span}"},
    "it": {"head": "Ultimi highlights di {the}", "free": "gratis", "lead": "Più recenti: {round}.",
           "night": "Notte del {span}"},
    "nl": {"head": "Laatste samenvattingen van {the}", "free": "gratis", "lead": "Nieuwste: {round}.",
           "night": "Nacht van {span}"},
    "tr": {"head": "Son {the} özetleri", "free": "ücretsiz", "lead": "En son: {round}.", "night": "{span} gecesi"},
    "ja": {"head": "{the} 最新ハイライト", "free": "無料", "lead": "最新：{round}。", "paren": "{round}（{date}）", "date": "{m}/{d}",
           "night": "{span}の夜", "glue": ""},
    "th": {"head": "ไฮไลท์{the} ล่าสุด", "free": "ดูฟรี", "lead": "ล่าสุด: {round}", "night": "คืน {span}"},
    "vi": {"head": "Highlights {the} mới nhất", "free": "miễn phí", "lead": "Mới nhất: {round}.", "night": "Đêm {span}"},
    "el": {"head": "Τελευταία στιγμιότυπα {the}", "free": "δωρεάν", "lead": "Πιο πρόσφατα: {round}.",
           "night": "Νύχτα {span}"},
    # Right to left: a mark before the bracket and in each separator, else « UFC · UFC 335 (12 » makes one
    # left-to-right run and the league lands after its night.
    "ar": {"head": "أحدث ملخصات {the}", "free": "مجاناً", "lead": "الأحدث: {round}.", "paren": "{round} ‏({date})",
           "night": "ليلة {span}", "sep": " ‏· "},
}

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


def head(lang: str, name: str, the: str, of: str = "", joins=()) -> str:
    """« Latest Premier League highlights », « Derniers résumés de la Ligue 1 » ([of]: French's « de la Ligue 1 »).
    [joins]: the language's contractions (« de o » -> « do »). Thai sets a Latin name off with spaces."""
    if lang == "th" and the.strip()[:1].isascii():
        the = f" {the.strip()}"
    out = TEXTS[lang]["head"].format(name=name, the=the, of=of)
    for a, b in joins:
        out = out.replace(a, b)
    return re.sub(r"\s+", " ", out).strip()


def paren(lang: str, label: str, date: str) -> str:
    """« Matchday 17 (20 Dec) », « 第17節（12/20） »."""
    return TEXTS[lang].get("paren", "{round} ({date})").format(round=label, date=date)


def title(lang: str, head_: str, rounds: list[str], limit: int | None = None) -> str:
    """« head · round · free · Ralenti », no wider than [limit]. [rounds]: the round's names from the fullest to the
    shortest (« Matchday 17 (20 Dec) », « MD17 (20 Dec) », « Matchday 17 », « MD17 », « 20 Dec »). Too wide, « free »
    goes first, then the round takes its shorter names (« free » back if it fits beside one), then goes too; the
    league's name never does."""
    limit = limit or TITLE_MAX
    sep = TEXTS[lang].get("sep", " · ")
    free = TEXTS[lang]["free"]
    tries = [[head_, r, f, "Ralenti"] for r in [*rounds, ""] for f in (free, "")]
    for parts in tries:
        out = sep.join(p for p in parts if p)
        if width(out) <= limit:
            return out
    return sep.join([head_, "Ralenti"])


def description(lang: str, rounds: list[str], plain: str, limit: int = DESC_MAX) -> str:
    """« Latest: Matchday 17 (20 Dec). » before the page's own sentence; the round's second name (« MD17 (20 Dec) »:
    the first two of [rounds] carry the date) if the whole is wider than [limit], and the fullest again if that does not fit either: the date stays, and the
    page's sentence is never cut here (Google cuts the end, which says the least)."""
    glue = TEXTS[lang].get("glue", " ")
    outs = [TEXTS[lang]["lead"].format(round=r).replace("..", ".") + glue + plain for r in rounds]  # « 16 déc.. »
    return next((o for o in outs[:2] if width(o) <= limit), outs[0] if outs else plain)
