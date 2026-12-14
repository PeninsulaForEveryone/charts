"""Render this post's charts into output/ from data/.
usage (from the post folder): python charts/charts.py [--social]"""
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
POST = HERE.parent
sys.path.insert(0, str(POST.parent))  # repo root, for style.py

import matplotlib.pyplot as plt
import pandas as pd
from style import (BG, INK, GREY, GRID, BLUE, ORANGE, NEUTRAL, DPI, URL, MARGIN, Page, font, text_width,
                   setup_font, brand_stripe,
                   logo_mark)

BLUE_TINT = "#a9cbe8"   # lighter step of BLUE for the uncertain part of a range
EXTRA = "#8a96a3"       # darker step of NEUTRAL: added cost over the no-station design (3.1:1 on white)
DATA, OUT = POST / "data", POST / "output"
SOURCES = ("Source: Caltrain estimates for a 2026 construction start, Burlingame City Council minutes, March 3, "
           "2025. The council chose no station without a formal vote; Caltrain’s 2026 estimate for it is $662.5M.")
LABELS = {1: "Center platform (original plan)", 2: "Side platforms", 3: "Side platforms, station deferred",
          4: "No station: the council’s choice"}


def bare(ax):
    ax.set_facecolor(BG); ax.set_xticks([]); ax.set_yticks([])
    for sp in ax.spines.values():
        sp.set_visible(False)


def inch_axes(p, height_in, xmax, left=0.4, right=0.4):
    """Axes of height_in inches, centered in the space between the header and the footer, with y in inches
    (0 at the bottom) so text and bars stack the same way at every format; x runs 0..xmax in data units."""
    free = p.H - p.top - p.bottom
    height_in = min(height_in, free)
    bottom = p.bottom + (free - height_in) / 2
    ax = p.fig.add_axes([left / p.W, bottom / p.H, (p.W - left - right) / p.W, height_in / p.H])
    bare(ax)
    ax.set_xlim(0, xmax); ax.set_ylim(0, height_in)
    return ax


def free_height(p):
    """Inches between the header and the footer, less a little air above and below the chart."""
    return p.H - p.top - p.bottom - 0.5


def grow(p, natural_height, widest_label_in, cap=1.5):
    """How much to scale a chart's text and bars toward filling free_height, without its widest label overrunning
    the content width. Whatever height is still left over, the chart spreads into its bars and gaps."""
    return max(1.0, min(cap, free_height(p) / natural_height, 0.96 * (p.W - 2 * MARGIN) / widest_label_in))


def fit_xmax(p, vmax, end_label_in, pad_frac=0.015):
    """xmax so the longest bar plus its end label just fits the content width."""
    return vmax / (1 - end_label_in / (p.W - 2 * MARGIN) - 2 * pad_frac)


def pt(points):
    return points / 72


def designs(fmt, name):
    d = pd.read_csv(DATA / "station_designs.csv").set_index("package")
    none = d.loc[4, "cost_2026_start_millions"]
    assert d.loc[3, "cost_2026_start_millions"] - none == 23
    p = Page(fmt, "Cost of each Broadway crossing design", "", "", SOURCES)
    def layout(k, bar_extra=0.0, pitch_extra=0.0):
        fs, fs_sub, fs_val = 15 * k, 12.5 * k, 17 * k
        bar = 0.3 * k + bar_extra
        label = pt(fs) * 1.3 + 0.1 * k
        caption = 0.08 * k + pt(fs_sub) * 1.3
        row = label + bar + caption
        pitch = row + 0.5 * k + pitch_extra
        return fs, fs_sub, fs_val, bar, label, row, pitch, pitch * len(d) - (pitch - row)
    widest = max(text_width(t, font("semibold", 15 * p.k)) for t in LABELS.values())
    k = p.k * grow(p, layout(p.k)[-1], widest)
    extra = max(0.0, free_height(p) - layout(k)[-1])            # leftover height: thicker bars, then wider rows
    bar_extra = min(0.12 * k, extra / len(d))
    fs, fs_sub, fs_val, bar, label, row, pitch, height = layout(
        k, bar_extra, (extra - bar_extra * len(d)) / (len(d) - 1))
    vmax = d.cost_2026_start_millions.max()
    xmax = fit_xmax(p, vmax, text_width(f"${vmax:,.0f}M", font("sans", fs_val)) + 0.2)
    ax = inch_axes(p, height, xmax)
    pad = xmax * 0.015
    for i, (pkg, r) in enumerate(d.iterrows()):
        top = height - i * pitch
        v = r.cost_2026_start_millions
        chosen = pkg == 4
        ax.text(0, top, LABELS[pkg], fontproperties=font("semibold" if chosen else "sans", fs), color=INK, va="top")
        yb = top - label - bar                                  # bar bottom
        if chosen:
            ax.barh(yb, v, height=bar, align="edge", color=ORANGE, lw=0)
        else:
            ax.barh(yb, none, height=bar, align="edge", color=NEUTRAL, lw=0)
            ax.barh(yb, v - none, left=none, height=bar, align="edge", color=EXTRA, lw=0)
            ax.plot([none, none], [yb, yb + bar], color=BG, lw=2, solid_capstyle="butt")   # 2px surface gap
            ax.text(none, yb - 0.08 * k, f"+${v - none:,.0f}M" + (" over no station" if pkg == 1 else ""),
                    fontproperties=font("semibold" if pkg == 3 else "sans", fs_sub),
                    color=INK if pkg == 3 else GREY, va="top")
        ax.text(v + pad, yb + bar / 2, f"${v:,.0f}M", fontsize=fs_val, color=INK, va="center")
    p.save(OUT / name)


def land_value(fmt, name):
    d = pd.read_csv(DATA / "station_designs.csv").set_index("package")
    lv = pd.read_csv(DATA / "broadway_land_value.csv")
    keep = d.loc[3, "cost_2026_start_millions"] - d.loc[4, "cost_2026_start_millions"]
    assert keep == 23 and len(lv) == 2
    some = lv[lv.scenario.str.startswith("Excluding")].iloc[0]
    every = lv[lv.scenario.str.startswith("All")].iloc[0]
    rows = [("Room for a future platform", None, keep),
            ("Land value, without single-family and duplex lots", some.value_low_m, some.value_high_m),
            ("Land value, all eligible lots", every.value_low_m, every.value_high_m)]
    p = Page(fmt, "Cost of saving room for a station, vs. the land value weekday trains could add", "", "",
             "Sources: Caltrain estimates (Burlingame council minutes, March 3, 2025); Burlingame parcels and "
             "zoning; Menlo Park land appraisals (2020). Land value: homes SB 79 would allow within ¼ mile of the "
             "platforms beyond today’s zoning, at $53k (low) to $72k (high) per added home, in 2020 dollars.")
    def layout(k, bar_extra=0.0, pitch_extra=0.0):
        fs, fs_sub, fs_val, fs_tick = 15 * k, 12.5 * k, 17 * k, 12 * k
        bar = 0.36 * k + bar_extra
        label = pt(fs) * 1.3 + 0.08 * k
        note = 0.08 * k + pt(fs_sub) * 1.3                    # "low / high estimate" under a range bar
        row = label + bar + note
        pitch = row + 0.35 * k + pitch_extra
        ticks_h = pt(fs_tick) * 1.3 + 0.15 * k
        return fs, fs_sub, fs_val, fs_tick, bar, label, row, pitch, ticks_h, pitch * 2 + row + ticks_h
    widest = max(text_width(r[0], font("sans", 15 * p.k)) for r in rows)
    k = p.k * grow(p, layout(p.k)[-1], widest)
    extra = max(0.0, free_height(p) - layout(k)[-1])            # leftover height: thicker bars, then wider rows
    bar_extra = min(0.14 * k, extra / 3)
    fs, fs_sub, fs_val, fs_tick, bar, label, row, pitch, ticks_h, height = layout(
        k, bar_extra, min(0.35 * k, (extra - 3 * bar_extra) / 2))   # past that, leave the air above and below
    hi = every.value_high_m
    rng = lambda lo_, hi_: f"${lo_:.0f}M–{hi_:.0f}M"
    xmax = max(fit_xmax(p, hi, text_width(rng(every.value_low_m, hi), font("sans", fs_val)) + 0.15), 650)
    ax = inch_axes(p, height, xmax)
    pad = xmax * 0.015
    first_bar_top = height - label
    for x in range(0, 601, 200):                                 # gridlines from the first bar down, ticks below
        ax.plot([x, x], [ticks_h, first_bar_top], color=GRID if x else INK, lw=1, zorder=0)
        ax.text(x, ticks_h - 0.1 * k, "$0" if x == 0 else f"${x}M", fontsize=fs_tick, color=GREY,
                ha="left" if x == 0 else "center", va="top")
    box = dict(facecolor=BG, edgecolor="none", pad=1)
    for i, (text, lo, v) in enumerate(rows):
        top = height - i * pitch
        yb = top - label - bar
        ax.text(0, top, text, fontsize=fs, color=INK, va="top", bbox=box if i else None)
        if lo is None:
            ax.barh(yb, v, height=bar, align="edge", color=ORANGE, lw=0)
            ax.text(v + pad, yb + bar / 2, f"${v:.0f}M", fontsize=fs_val, color=INK, va="center", bbox=box)
            continue
        ax.barh(yb, lo, height=bar, align="edge", color=BLUE, lw=0)
        ax.barh(yb, v - lo, left=lo, height=bar, align="edge", color=BLUE_TINT, lw=0)
        ax.plot([lo, lo], [yb, yb + bar], color=BG, lw=2, solid_capstyle="butt")       # 2px surface gap
        ax.text(v + pad, yb + bar / 2, rng(lo, v), fontsize=fs_val, color=INK, va="center", bbox=box)
        if i == 1:                                               # name the two shades once
            for x, s_ in ((lo, "low"), (v, "high")):
                ax.text(x - pad * 0.6, yb - 0.08 * k, s_, fontsize=fs_sub, color=GREY, ha="right", va="top",
                        bbox=box)
    p.save(OUT / name)


def og_image(name, title):
    """1200x630 link preview: brand stripe, title, logo, and the station-design bars."""
    d = pd.read_csv(DATA / "station_designs.csv").set_index("package")
    fig = plt.figure(figsize=(8, 4.2), dpi=DPI, facecolor=BG)
    brand_stripe(fig, 0.07)
    fig.text(0.05, 0.85, title, fontproperties=font("title", 28), color=INK, va="top", linespacing=1.0)
    logo_h = 0.55
    logo_mark(fig, 0.4 + logo_h * 221 / 97, 0.55, logo_h)
    fig.text(0.05, 0.28 / 4.2, URL, fontproperties=font("sans", 10), color=GREY, va="bottom")
    ax = fig.add_axes([0.58, 0.2, 0.38, 0.6]); bare(ax)
    short = {1: "Center platform", 2: "Side platforms", 3: "Station deferred", 4: "No station"}
    for i, (pkg, r) in enumerate(d.iterrows()):
        y = len(d) - 1 - i
        v = r.cost_2026_start_millions
        ax.barh(y, v, height=0.42, color=ORANGE if pkg == 4 else NEUTRAL)
        ax.text(0, y + 0.27, short[pkg], fontsize=11, color=INK, va="bottom")
        ax.text(v + 15, y, f"${v:,.0f}M", fontsize=12, color=INK, va="center")
    ax.text(0, -0.75, "Cost estimates, Broadway grade separation", fontsize=10, color=GREY, va="center")
    ax.set_xlim(0, 1150); ax.set_ylim(-0.95, 3.75)
    fig.savefig(OUT / name, facecolor=BG); plt.close(fig)


CHARTS = [("station-designs", designs), ("land-value", land_value)]

if __name__ == "__main__":
    setup_font()
    plt.rcParams["text.parse_math"] = False
    social = "--social" in sys.argv
    OUT.mkdir(exist_ok=True)
    for slug, f in CHARTS:
        f("blog", f"{slug}.png")
        if social:
            f("social", f"social-{slug}-4x5.png")
    og_image("og-image.png", "How Burlingame is\ndodging California’s\ntransit housing law")
    print(f"Wrote {len(CHARTS) * (2 if social else 1) + 1} charts to {OUT}")
