"""Right to left (Arabic): the mirror of app.css, appended behind html[dir=rtl].

Older TV browsers (Chromium before 87, Tizen 5.5 / 6.0, webOS 5) lack the logical properties (margin-inline-start…),
so app.css keeps left and right, and this writes, for each rule that sets a side, the same rule with the sides
swapped: margins, paddings, left/right/inset, text-align, border-radius corners, gradients that run sideways.
A side the rule leaves alone gets its default back (0, auto).

Left as they are: the player's overlay (.tvp…, its ◀ ▶ are the video's time), anything centred with 50 %
(left: 50% + translateX), and the animations (@keyframes).
"""
import re

SKIP_SELECTOR = re.compile(r"\.tvp|#toast")
DEFAULT = {"margin": "0", "padding": "0", "pos": "auto", "radius": "0"}


def split_top(s: str, sep: str) -> list:
    """s split on sep, outside parentheses and quotes."""
    out, depth, quote, cur = [], 0, None, ""
    for ch in s:
        if quote:
            cur += ch
            if ch == quote:
                quote = None
            continue
        if ch in "\"'":
            quote = ch
        elif ch == "(":
            depth += 1
        elif ch == ")":
            depth -= 1
        if depth == 0 and (ch == sep if sep != " " else ch.isspace()):
            out.append(cur)
            cur = ""
            continue
        cur += ch
    out.append(cur)
    return [x.strip() for x in out if x.strip()] if sep == " " else out


def four(values: list) -> list:
    """CSS 1-4 values → [top, right, bottom, left]."""
    v = values + [None] * 4
    if len(values) == 1:
        return [v[0]] * 4
    if len(values) == 2:
        return [v[0], v[1], v[0], v[1]]
    if len(values) == 3:
        return [v[0], v[1], v[2], v[1]]
    return v[:4]


def flip_decls(body: str, known: dict = None) -> str:
    """The declarations that mirror this rule, or ''. known: the sides earlier rules for the same selector set
    (updated), so a rule that sets one side gives the other side its real value, not the default."""
    known = known if known is not None else {}
    sides = {b: list(known.get(b, [None, None])) for b in ("margin", "padding", "pos")}  # [left, right]
    touched = set()
    radius = [None, None, None, None]  # tl tr br bl
    extra = []
    centred = False
    for decl in split_top(body, ";"):
        if ":" not in decl:
            continue
        prop, val = decl.split(":", 1)
        prop, val = prop.strip().lower(), val.strip()
        imp = ""
        if val.endswith("!important"):
            val, imp = val[: -len("!important")].strip(), " !important"
        for box in ("margin", "padding"):
            if prop == box:
                t, r, b, l = four(split_top(val, " "))
                sides[box] = [l + imp, r + imp]; touched.add(box)
            elif prop == box + "-left":
                sides[box][0] = val + imp; touched.add(box)
            elif prop == box + "-right":
                sides[box][1] = val + imp; touched.add(box)
        if prop == "inset":
            t, r, b, l = four(split_top(val, " "))
            sides["pos"] = [l + imp, r + imp]; touched.add("pos")
        elif prop == "left":
            sides["pos"][0] = val + imp; touched.add("pos")
        elif prop == "right":
            sides["pos"][1] = val + imp; touched.add("pos")
        if prop in ("left", "right") and "50%" in val:
            centred = True
        if prop == "text-align" and val in ("left", "right"):
            extra.append(f"text-align: {'right' if val == 'left' else 'left'}{imp}")
        if prop == "float" and val in ("left", "right"):
            extra.append(f"float: {'right' if val == 'left' else 'left'}{imp}")
        if prop == "border-radius" and "/" not in val:
            radius = four(split_top(val, " "))
            # four() gives top right bottom left; for corners the order is tl tr br bl, the same expansion.
        m = re.fullmatch(r"border-(top|bottom)-(left|right)-radius", prop)
        if m:
            radius[{"top-left": 0, "top-right": 1, "bottom-right": 2, "bottom-left": 3}[m.group(1) + "-" + m.group(2)]] = val
        if prop in ("background", "background-image", "mask-image", "-webkit-mask-image") and re.search(r"\b(90|270)deg\b|to (left|right)", val):
            swapped = re.sub(r"\b(90|270)deg\b|to (left|right)",
                             lambda x: ("270deg" if x.group(1) == "90" else "90deg") if x.group(1) else
                             ("to right" if x.group(2) == "left" else "to left"), val)
            extra.append(f"{prop}: {swapped}{imp}")
    out = []
    for box in sides:
        known[box] = sides[box]
    for box, (l, r) in sides.items():
        if box not in touched or l == r:
            continue
        if box == "pos" and centred:
            continue
        name = (lambda side: side) if box == "pos" else (lambda side, b=box: f"{b}-{side}")
        d = DEFAULT[box]
        out.append(f"{name('left')}: {r if r is not None else d}")
        out.append(f"{name('right')}: {l if l is not None else d}")
    tl, tr, br, bl = radius
    if (tl, bl) != (tr, br) and any(x is not None for x in radius):
        z = lambda x: x if x is not None else DEFAULT["radius"]
        out.append(f"border-radius: {z(tr)} {z(tl)} {z(bl)} {z(br)}")
    return "; ".join(out + extra)


def rtl_selector(sel: str) -> str:
    sel = sel.strip()
    m = re.match(r"html(?![\w-])", sel)
    if m:
        return "html[dir=rtl]" + sel[4:]
    if sel.startswith(":root"):
        return "html[dir=rtl]" + sel[5:]
    return "html[dir=rtl] " + sel


def mirror(css: str, state: dict = None) -> str:
    """The right-to-left rules for css (without comments), in the same @media blocks."""
    state = {} if state is None else state  # selector → the sides its rules set so far
    css = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
    out, i = [], 0
    while i < len(css):
        j = css.find("{", i)
        if j < 0:
            break
        head = css[i:j].strip()
        # the block's end, nested braces counted
        depth, k = 1, j + 1
        while depth and k < len(css):
            depth += {"{": 1, "}": -1}.get(css[k], 0)
            k += 1
        body = css[j + 1:k - 1]
        i = k
        if head.startswith("@media") or head.startswith("@supports"):
            inner = mirror(body, dict((k, {b: list(v) for b, v in x.items()}) for k, x in state.items()))
            if inner:
                out.append(head + " {\n" + inner + "}\n")
        elif head.startswith("@"):
            continue  # @font-face, @keyframes
        else:
            sels = [s for s in split_top(head, ",") if s.strip()]
            if any(SKIP_SELECTOR.search(s) for s in sels):
                sels = [s for s in sels if not SKIP_SELECTOR.search(s)]
            if not sels:
                continue
            key = ", ".join(s.strip() for s in sels)
            decls = flip_decls(body, state.setdefault(key, {}))
            if decls:
                out.append(", ".join(rtl_selector(s) for s in sels) + " { " + decls + "; }\n")
    return "".join(out)


if __name__ == "__main__":
    import sys
    sys.stdout.write(mirror(open(sys.argv[1], encoding="utf-8").read()))
