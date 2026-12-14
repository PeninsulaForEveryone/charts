"""Shared visual style for Peninsula for Everyone charts.

White page with the logo's 3-color stripe across the top, Oswald titles (a condensed sans close to the logo's
lettering), Inter for everything else, and the logo plus peninsulaforeveryone.org as the watermark.

Data colors, in fixed order (validated light-mode categorical palette: lightness band, chroma, color-blind
separation, normal-vision separation and >=3:1 contrast on white all pass):
  BLUE   #0072BB  logo blue: the main series
  ORANGE #F46137  logo orange: the bar or line the title is about
  TEAL   #00908A  a darker step of the logo cyan: a third series
The logo's bright cyan (#02F4EB) is 1.4:1 against white, too light for data; it appears only in the stripe.

Page wraps its text to the full content width itself, so callers pass plain strings; a non-breaking space
(\\u00a0) keeps 2 words on one line.
"""
import urllib.request
from pathlib import Path
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
from matplotlib.patches import Rectangle

ROOT = Path(__file__).resolve().parent
BG, INK, BODY, GREY = "#ffffff", "#111111", "#333333", "#6b7280"
BLUE, ORANGE, TEAL = "#0072bb", "#f46137", "#00908a"   # data colors, in this order
CYAN = "#02f4eb"                                      # brand accent only, never data
NEUTRAL = "#d5dce3"                                   # bars that aren't the point of the chart
GRID = "#e5e7eb"
DPI = 150
FORMATS = {                 # width in, height in (at 150 dpi), font scale
    "blog": (8, 12, 1.0),   # 1200 x 1800, 2:3
    "social": (7.2, 9, 0.9),  # 1080 x 1350, 4:5, the tallest Instagram allows
}
LH = 1 / 72 * 1.3           # inches of line height per point of font size
MARGIN = 0.4                # inches of left and right page margin
STRIPE = 0.09               # inches: height of the brand stripe at the top
URL = "peninsulaforeveryone.org"
LOGO = ROOT / "assets" / "logo.png"

_GF = "https://raw.githubusercontent.com/google/fonts/main/ofl/"
FONTS = {                   # role: (file in fonts/, Google Fonts source)
    "title": ("Oswald.ttf", _GF + "oswald/Oswald%5Bwght%5D.ttf"),
    "sans": ("Inter.ttf", _GF + "inter/Inter%5Bopsz,wght%5D.ttf"),
    "italic": ("Inter-Italic.ttf", _GF + "inter/Inter-Italic%5Bopsz,wght%5D.ttf"),
}
SANS = "Inter"
SEMIBOLD = "Inter-SemiBold.ttf"   # static instance cut from Inter.ttf by setup_font


def font_path(role):
    return ROOT / "fonts" / FONTS[role][0]


def setup_font():
    """Download the fonts if needed and make Inter the default."""
    for role, (name, url) in FONTS.items():
        path = font_path(role)
        if not path.exists():
            path.parent.mkdir(exist_ok=True)
            try:
                urllib.request.urlretrieve(url, path)
            except Exception:
                print(f"Could not download {name}; falling back to a default font.")
                continue
        fm.fontManager.addfont(str(path))
    semi = ROOT / "fonts" / SEMIBOLD
    if font_path("sans").exists() and not semi.exists():
        try:   # matplotlib can't pick a weight from a variable font, so cut a static 600 instance
            from fontTools.ttLib import TTFont
            from fontTools.varLib.instancer import instantiateVariableFont
            instantiateVariableFont(TTFont(font_path("sans")), {"wght": 600, "opsz": None}).save(semi)
        except Exception:
            print(f"Could not make {SEMIBOLD}; semibold text will be regular weight.")
    plt.rcParams["font.family"] = SANS if font_path("sans").exists() else "sans-serif"


def font(role, size):
    """FontProperties for a role (title, sans, italic, semibold) at a size, falling back to the default font."""
    path = ROOT / "fonts" / SEMIBOLD if role == "semibold" else font_path(role)
    return fm.FontProperties(fname=str(path), size=size) if path.exists() else fm.FontProperties(size=size)


_MEASURE = {}


def text_width(s, fp):
    """Rendered width of s in inches."""
    if "r" not in _MEASURE:
        fig = plt.figure(dpi=DPI)
        _MEASURE.update(fig=fig, r=fig.canvas.get_renderer())
    t = _MEASURE["fig"].text(0, 0, s, fontproperties=fp)
    w = t.get_window_extent(renderer=_MEASURE["r"]).width / DPI
    t.remove()
    return w


def _greedy(words, fp, width):
    lines, line = [], ""
    for word in words:
        trial = f"{line} {word}".strip()
        if line and text_width(trial, fp) > width:
            lines.append(line)
            line = word
        else:
            line = trial
    return lines + [line]


def wrap(s, fp, width, last_width=None, balance=False):
    """Word-wrap s to width inches, ignoring line breaks already in s.

    balance: lines of near-equal length on as few lines as fit (for titles).
    last_width: keep the last line this narrow (room for the watermark).
    A last line is never a single word when the line before it can spare one."""
    words = [w for w in s.replace("\n", " ").split(" ") if w]
    if not words:
        return ""
    lines = _greedy(words, fp, width)
    if balance and len(lines) > 1:
        lo, hi = 0.0, width
        for _ in range(12):
            mid = (lo + hi) / 2
            if len(_greedy(words, fp, mid)) > len(lines):
                lo = mid
            else:
                hi = mid
        lines = _greedy(words, fp, hi)
    if last_width is not None and text_width(lines[-1], fp) > last_width and " " in lines[-1]:
        head, tail = lines[-1].rsplit(" ", 1)
        while " " in head and text_width(head, fp) > last_width:
            head, moved = head.rsplit(" ", 1)
            tail = f"{moved} {tail}"
        lines[-1:] = [head, tail]
    if len(lines) > 1 and " " not in lines[-1] and " " in lines[-2]:
        head, moved = lines[-2].rsplit(" ", 1)
        lines[-2:] = [head, f"{moved} {lines[-1]}"]
    return "\n".join(lines)


def _font_extent(fp):
    """Font-wide ascent and descent in inches, from the font's own tables."""
    from matplotlib.ft2font import FT2Font
    f = FT2Font(fm.findfont(fp))
    scale = fp.get_size_in_points() / 72 / f.get_sfnt_table("head")["unitsPerEm"]
    t = f.get_sfnt_table("OS/2")
    if t:
        return t["sTypoAscender"] * scale, -t["sTypoDescender"] * scale
    t = f.get_sfnt_table("hhea")
    return t["ascent"] * scale, -t["descent"] * scale


def text_block(fig, x, y, s, fp, color, linespacing=1.2, va="top", ha="left"):
    """Multi-line text with every baseline the same distance apart; returns its height in inches."""
    lines = s.split("\n")
    asc, desc = _font_extent(fp)
    step = linespacing * (asc + desc)
    H = fig.get_figheight()
    height = step * len(lines)
    top = y * H if va == "top" else y * H + height
    first = top - (step - asc - desc) / 2 - asc
    for i, line in enumerate(lines):
        fig.text(x, (first - i * step) / H, line, fontproperties=fp, color=color, va="baseline", ha=ha)
    return height


def brand_stripe(fig, height_in=STRIPE):
    """The logo's 3 colors as a full-width band along the top edge."""
    W, H = fig.get_figwidth(), fig.get_figheight()
    h = height_in / H
    for i, c in enumerate((ORANGE, CYAN, BLUE)):
        fig.patches.append(Rectangle((i / 3, 1 - h), 1 / 3, h, transform=fig.transFigure, color=c, zorder=10))


def logo_mark(fig, right_in, bottom_in, height_in):
    """Place the logo with its bottom-right corner at (right_in, bottom_in); returns its width in inches."""
    if not LOGO.exists():
        return 0.0
    img = plt.imread(str(LOGO))
    w_in = height_in * img.shape[1] / img.shape[0]
    W, H = fig.get_figwidth(), fig.get_figheight()
    ax = fig.add_axes([(right_in - w_in) / W, bottom_in / H, w_in / W, height_in / H])
    ax.imshow(img, interpolation="lanczos")
    ax.axis("off")
    return w_in


class Page:
    """Portrait page. After construction, self.top and self.bottom are the inches reserved above and below the
    chart area. Pass note="" for no italic note. Text spans the full content width."""
    def __init__(self, fmt, title, subtitle, note, sources, wrap_text=True):
        self.W, self.H, self.k = FORMATS[fmt]
        k = self.k
        self.fig = plt.figure(figsize=(self.W, self.H), dpi=DPI, facecolor=BG)
        brand_stripe(self.fig)
        x0 = MARGIN / self.W
        full = self.W - 2 * MARGIN
        f_src = font("sans", 9.5 * k)
        f_url = font("sans", 11 * k)
        rows = [(title, font("title", 32 * k), INK, 0.2, 0.92, dict(balance=True)),   # Oswald's metrics are tall
                (subtitle, font("sans", 15 * k), BODY, 0.14, 1.15, {}),
                (note, font("italic", 14 * k), GREY, 0.25, 1.15, {})]
        y = 0.35 + STRIPE
        for txt, fp, color, gap, ls, opts in rows:
            if not txt:
                continue
            if wrap_text:
                txt = wrap(txt, fp, full, **opts)
            y += text_block(self.fig, x0, 1 - y / self.H, txt, fp, color, linespacing=ls) + gap
        self.top = y
        # footer: sources on the left, logo and URL on the right
        logo_h = 0.42 * k
        logo_w = logo_mark(self.fig, self.W - MARGIN, 0.22, logo_h)
        self.fig.text(1 - x0, (0.22 + logo_h + 0.06) / self.H, URL, fontproperties=f_url, color=GREY,
                      va="bottom", ha="right")
        mark_w = max(logo_w, text_width(URL, f_url))
        if wrap_text:
            sources = wrap(sources, f_src, full - mark_w - 0.25)
        src_h = text_block(self.fig, x0, 0.25 / self.H, sources, f_src, GREY, linespacing=1.4, va="bottom")
        self.bottom = 0.25 + max(src_h, logo_h + 0.3) + 0.2

    def yf(self, inches_from_top):
        return 1 - inches_from_top / self.H

    def save(self, path):
        self.fig.savefig(path, facecolor=BG)
        plt.close(self.fig)


def style_axes(ax, k):
    """Line-chart axes: no spines, light horizontal grid, grey ticks."""
    ax.set_facecolor(BG)
    ax.tick_params(colors=GREY, labelsize=13 * k, length=0, pad=8)
    for sp in ax.spines.values():
        sp.set_visible(False)
    ax.grid(axis="y", color=GRID, lw=1)
    ax.set_axisbelow(True)
