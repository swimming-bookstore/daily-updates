"""Gemini 4 price card.

Frosted glass on a slow cool aurora, not a paper ledger. Four matching
panes, cheapest standard input first. The glass is one color, square
corners, no side stripe, no running rim. A sheen crosses the glass. One bar
per pane, the output rate, on one scale: the dearest output on the card,
including the 1 Dec step-up. A pale tail is that step-up.

Prices are the Gemini API Standard paid tier, USD per 1M tokens, from
https://ai.google.dev/gemini-api/docs/pricing on 29 Nov 2026. Carbon and
Argon are promotional through 30 Nov 2026, so those panes wear the cut
versus the 1 Dec rate in the upper right. That sticker is a square blue
wash, not a rainbow pill, and it flashes with the same traveling shine as
the update badges. The masthead is the same shine, in blue Orbitron, with
the date large under it. Neon and Hydrogen have no sticker. Model ids stay
off the panes, and so does the small 1 Dec price line. Role chips stay off
too. Batch, Flex, and Priority stay off the card.
"""

import math

import cairo
import gi

gi.require_version("PangoCairo", "1.0")
from gi.repository import PangoCairo

from .core import (
    H,
    INK,
    W,
    WHITE,
    draw_copyright,
    ease,
    layout,
    measure_orbitron,
    pretty_date,
    rgb,
    round_rect,
    show,
)

INK_SOFT = (0.28, 0.32, 0.42)
# One accent for every pane and bar. Models are not color-coded.
PANE = (0.16, 0.42, 0.72)
# Sale sticker only. A blue wash that travels, not the full palette.
BLUE_WASH = (
    (0.06, 0.20, 0.58),
    (0.10, 0.38, 0.92),
    (0.22, 0.62, 1.00),
    (0.48, 0.82, 1.00),
    (0.16, 0.48, 0.88),
    (0.08, 0.28, 0.72),
)

# Standard paid tier. later is the rate that starts on later_on.
PRICES = (
    {
        "name": "Hydrogen",
        "id": "gemini-4-hydrogen",
        "role": "EVERYDAY",
        "released": "2026-11-12",
        "input": 1.50,
        "output": 7.50,
        "cache": 0.075,
        "free": True,
    },
    {
        "name": "Carbon",
        "id": "gemini-4-carbon",
        "role": "FLAGSHIP",
        "released": "2026-11-10",
        "input": 2.00,
        "output": 10.00,
        "cache": 0.10,
        "later": (4.00, 20.00, 0.20),
        "later_on": "2026-12-01",
    },
    {
        "name": "Argon",
        "id": "gemini-4-argon",
        "role": "EFFICIENT",
        "released": "2026-10-13",
        "input": 2.00,
        "output": 10.00,
        "cache": 0.10,
        "later": (4.00, 20.00, 0.20),
        "later_on": "2026-12-01",
    },
    {
        "name": "Neon",
        "id": "gemini-4-neon",
        "role": "FRONTIER",
        "released": "2026-11-18",
        "input": 3.00,
        "output": 15.00,
        "cache": 0.15,
    },
)

LEFT = 44
CARD_W = W - LEFT * 2


def load_gemini(today, _yesterday=None):
    """Four Gemini 4 rows, cheapest standard input first."""
    items = []
    for spec in PRICES:
        item = dict(spec)
        item["icon"] = "gemini"
        item["version"] = item["id"]
        item["published"] = item["released"]
        item["day"] = item["released"]
        item["fresh"] = item["day"] == today
        item["yesterday"] = False
        items.append(item)
    items.sort(key=lambda row: (row["input"], row["output"], row["released"]))
    return items


def quote(item, today):
    later = item.get("later")
    later_on = item.get("later_on")
    now = (item["input"], item["output"], item["cache"])
    if later and later_on and today >= later_on:
        return later, None
    if later and later_on:
        return now, later
    return now, None


def money(value):
    return f"${value:.2f}"


def bg(ctx, t):
    """Pale cool field. Color lives in the margins so the panes stay readable."""
    sky = cairo.LinearGradient(0, 0, W * 0.15, H)
    sky.add_color_stop_rgb(0.00, 0.74, 0.88, 0.98)
    sky.add_color_stop_rgb(0.42, 0.90, 0.93, 0.99)
    sky.add_color_stop_rgb(1.00, 0.78, 0.82, 0.96)
    ctx.set_source(sky)
    ctx.paint()

    orbs = (
        (160, 220, 260, (0.45, 0.78, 1.00), 0.42),
        (940, 160, 220, (0.72, 0.58, 1.00), 0.34),
        (120, 980, 300, (0.40, 0.86, 0.96), 0.22),
        (980, 1280, 280, (0.62, 0.52, 0.98), 0.24),
        (240, 1720, 320, (0.48, 0.74, 1.00), 0.30),
        (860, 1760, 200, (1.00, 0.78, 0.92), 0.16),
    )
    for i, (ox, oy, rad, col, alpha) in enumerate(orbs):
        drift = math.sin(t * 0.42 + i * 1.3) * 16
        glow = cairo.RadialGradient(ox, oy + drift, 8, ox, oy + drift, rad)
        glow.add_color_stop_rgba(0.00, *col, alpha)
        glow.add_color_stop_rgba(1.00, *col, 0.00)
        ctx.set_source(glow)
        ctx.paint()

    ctx.save()
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    bands = (
        ((0.55, 0.84, 1.00), 0.28, 0.15, 0.55, 180, 78),
        ((0.74, 0.64, 1.00), 0.18, 1.20, 0.42, 460, 96),
        ((0.46, 0.90, 0.96), 0.14, 2.10, 0.62, 980, 84),
        ((0.86, 0.74, 1.00), 0.16, 0.70, 0.48, 1540, 90),
    )
    for color, alpha, phase, speed, base, width in bands:
        rgb(ctx, color, alpha)
        ctx.set_line_width(width)
        ctx.new_path()
        started = False
        for x in range(-60, W + 80, 18):
            yy = (
                base
                + math.sin(x * 0.0055 + t * speed + phase) * 34
                + math.sin(x * 0.013 - t * speed * 0.55 + phase) * 14
            )
            if not started:
                ctx.move_to(x, yy)
                started = True
            else:
                ctx.line_to(x, yy)
        ctx.stroke()
    ctx.restore()

    veil = cairo.LinearGradient(0, 0, 0, H)
    veil.add_color_stop_rgba(0.00, 1, 1, 1, 0.08)
    veil.add_color_stop_rgba(0.16, 1, 1, 1, 0.20)
    veil.add_color_stop_rgba(0.78, 1, 1, 1, 0.16)
    veil.add_color_stop_rgba(1.00, 0.86, 0.90, 1.00, 0.06)
    ctx.set_source(veil)
    ctx.paint()


def frost(ctx, x, y, w, h, t, phase):
    """One milky pane. Square corners. A still white edge and a sheen across the glass."""
    ctx.save()
    ctx.set_source_rgba(0.28, 0.40, 0.62, 0.16)
    ctx.rectangle(x + 3, y + 10, w, h)
    ctx.fill()
    ctx.restore()

    ctx.save()
    ctx.rectangle(x, y, w, h)
    ctx.clip()

    pane = cairo.LinearGradient(x, y, x + w * 0.2, y + h)
    pane.add_color_stop_rgba(0.00, 1.00, 1.00, 1.00, 0.74)
    pane.add_color_stop_rgba(0.42, 0.96, 0.98, 1.00, 0.48)
    pane.add_color_stop_rgba(1.00, 0.90, 0.94, 1.00, 0.58)
    ctx.set_source(pane)
    ctx.paint()

    breath = 0.5 + 0.5 * math.sin((t * 0.85 + phase) * math.tau)
    sheen = cairo.LinearGradient(x, y, x, y + h * 0.34)
    sheen.add_color_stop_rgba(0.00, 1, 1, 1, 0.34 + 0.28 * breath)
    sheen.add_color_stop_rgba(1.00, 1, 1, 1, 0.00)
    ctx.set_source(sheen)
    ctx.rectangle(x, y, w, h * 0.34)
    ctx.fill()

    sweep = (t * 0.42 + phase) % 1.0
    sx = x + (sweep * 1.85 - 0.42) * w
    glint = cairo.LinearGradient(sx, y, sx + w * 0.18, y + h)
    glint.add_color_stop_rgba(0.00, 1, 1, 1, 0.00)
    glint.add_color_stop_rgba(0.50, 1, 1, 1, 0.50)
    glint.add_color_stop_rgba(1.00, 1, 1, 1, 0.00)
    ctx.set_source(glint)
    ctx.paint()

    ctx.set_source_rgba(1, 1, 1, 0.55)
    ctx.rectangle(x, y + 1.2, w, 1.6)
    ctx.fill()

    ctx.restore()

    ctx.rectangle(x + 0.8, y + 0.8, w - 1.6, h - 1.6)
    ctx.set_source_rgba(1, 1, 1, 0.78)
    ctx.set_line_width(1.6)
    ctx.stroke()


def lifted(ctx, text, x, y, size, weight="bold", color=INK, font="Lato", width=None, align="left"):
    """Ink with a short light edge so it sits on the pane, not in it."""
    lay = layout(ctx, text, size, weight, width, align, font)
    ctx.save()
    rgb(ctx, WHITE, 0.82)
    ctx.move_to(x + 1.2, y + 1.6)
    PangoCairo.show_layout(ctx, lay)
    rgb(ctx, color)
    ctx.move_to(x, y)
    PangoCairo.show_layout(ctx, lay)
    ctx.restore()
    return lay.get_pixel_size()


def promo_off(item, today):
    """Percent off the 1 Dec rate, when input and output share one cut."""
    later = item.get("later")
    later_on = item.get("later_on")
    if not later or not later_on or today >= later_on:
        return None
    if later[0] <= 0 or later[1] <= 0:
        return None
    cut_in = 1 - item["input"] / later[0]
    cut_out = 1 - item["output"] / later[1]
    if abs(cut_in - cut_out) > 0.005 or cut_in <= 0.005:
        return None
    return f"{round(cut_in * 100)}% OFF"


def blue_wash(x0, y0, x1, y1, shift=0.0):
    """Traveling blue gradient. Same motion as the rainbow badges, one hue."""
    g = cairo.LinearGradient(x0, y0, x1, y1)
    n = len(BLUE_WASH)
    start = int(shift * n) % n
    for i in range(n + 1):
        g.add_color_stop_rgb(i / n, *BLUE_WASH[(start + i) % n])
    return g


def discount_tag(ctx, text, right, mid_y, t, phase=0.0):
    """Square blue sale sticker. Same traveling shine as the update badges."""
    size = 32
    lay = layout(ctx, text, size, "bold")
    tw, th = lay.get_pixel_size()
    pad_x, pad_y = 16, 8
    bw, bh = tw + pad_x * 2, th + pad_y * 2
    x = right - bw
    y = mid_y - bh / 2
    shift = (t * 0.85 + phase * 0.2) % 1.0
    sweep = (t * 1.05 + phase * 0.18) % 1.0

    ctx.save()
    ctx.rectangle(x, y, bw, bh)
    ctx.clip()
    ctx.set_source(blue_wash(x, y, x + bw, y + bh, shift))
    ctx.paint()
    sx = x + (sweep * 1.8 - 0.4) * bw
    shine = cairo.LinearGradient(sx, y, sx + bw * 0.38, y)
    shine.add_color_stop_rgba(0.00, 1, 1, 1, 0.00)
    shine.add_color_stop_rgba(0.50, 1, 1, 1, 0.62)
    shine.add_color_stop_rgba(1.00, 1, 1, 1, 0.00)
    ctx.set_source(shine)
    ctx.paint()
    ctx.restore()

    ctx.save()
    ctx.move_to(x + pad_x, y + pad_y)
    PangoCairo.layout_path(ctx, lay)
    rgb(ctx, INK, 0.55)
    ctx.set_line_width(2.4)
    ctx.stroke()
    ctx.restore()
    show(ctx, text, x + pad_x, y + pad_y, size, "bold", WHITE)
    return bw, bh


def pair(ctx, x, y, w, h, color, now, later_value, scale, grown, t, phase):
    """Solid bar to the rate in force. Pale tail to the scheduled rate."""
    ctx.save()
    round_rect(ctx, x, y, w, h, h / 2)
    ctx.set_source_rgba(1, 1, 1, 0.55)
    ctx.fill_preserve()
    ctx.set_source_rgba(*INK, 0.08)
    ctx.set_line_width(1)
    ctx.stroke()
    if grown <= 0 or scale <= 0:
        ctx.restore()
        return

    def span(value):
        return w * (value / scale) * grown

    ctx.save()
    round_rect(ctx, x, y, w, h, h / 2)
    ctx.clip()
    if later_value and later_value > now:
        ctx.set_source_rgba(*color, 0.38)
        ctx.rectangle(x, y, span(later_value), h)
        ctx.fill()
    rgb(ctx, color)
    ctx.rectangle(x, y, span(now), h)
    ctx.fill()
    sweep = (t * 0.55 + phase) % 1.0
    sx = x + (sweep * 1.6 - 0.3) * w
    shine = cairo.LinearGradient(sx, y, sx + max(36, w * 0.12), y)
    shine.add_color_stop_rgba(0.00, 1, 1, 1, 0.00)
    shine.add_color_stop_rgba(0.50, 1, 1, 1, 0.55)
    shine.add_color_stop_rgba(1.00, 1, 1, 1, 0.00)
    ctx.set_source(shine)
    ctx.rectangle(x, y, span(later_value or now), h)
    ctx.fill()
    ctx.restore()
    ctx.restore()


def draw_title(ctx, today, t, title):
    """Centered blue Orbitron masthead. Same traveling shine as the other reels."""
    title = (title or "GEMINI 4 PRICE").upper()
    date = pretty_date(today)
    y = 52
    size = 64
    tracking = size * 0.06
    glyphs, total = measure_orbitron(ctx, title, size, tracking=tracking)
    if total > W - 64:
        size = size * (W - 64) / total
        tracking = size * 0.06
        glyphs, total = measure_orbitron(ctx, title, size, tracking=tracking)
    x0 = (W - total) / 2
    th = max(g[3] for g in glyphs)
    shift = (t * 0.85) % 1.0
    sweep = (t * 1.05) % 1.0

    glow = cairo.RadialGradient(W / 2, y + th * 0.48, 12, W / 2, y + th * 0.48, total * 0.62)
    glow.add_color_stop_rgba(0.00, 0.45, 0.72, 1.00, 0.28)
    glow.add_color_stop_rgba(1.00, 0.45, 0.72, 1.00, 0.00)
    ctx.set_source(glow)
    ctx.paint()

    for i, (ch, lay, tw, gh, ox) in enumerate(glyphs):
        if ch == " ":
            continue
        gx, gy = x0 + ox, y
        ctx.save()
        ctx.move_to(gx, gy)
        PangoCairo.layout_path(ctx, lay)
        rgb(ctx, (0.05, 0.16, 0.46), 0.62)
        ctx.set_line_join(cairo.LINE_JOIN_ROUND)
        ctx.set_line_width(11)
        ctx.stroke()
        ctx.restore()

        ctx.save()
        ctx.move_to(gx, gy)
        PangoCairo.layout_path(ctx, lay)
        ctx.clip()
        ctx.set_source(blue_wash(gx - tw * 0.15, gy, gx + tw * 1.35, gy + gh, (shift + i * 0.045) % 1.0))
        ctx.paint()
        sx = gx + (sweep * 1.8 - 0.4) * max(tw, 24)
        shine = cairo.LinearGradient(sx, gy, sx + max(tw, 24) * 0.42, gy)
        shine.add_color_stop_rgba(0.00, 1, 1, 1, 0.00)
        shine.add_color_stop_rgba(0.50, 1, 1, 1, 0.78)
        shine.add_color_stop_rgba(1.00, 1, 1, 1, 0.00)
        ctx.set_source(shine)
        ctx.paint()
        ctx.restore()

    date_size = 42
    dw, dh = layout(ctx, date, date_size, "bold").get_pixel_size()
    date_y = y + th + 18
    lifted(ctx, date, (W - dw) / 2, date_y, date_size, "bold", (0.08, 0.28, 0.58))
    return date_y + dh


def draw_card(ctx, item, today, x, y, w, h, t, index, scale):
    (inp, out, _cache), later = quote(item, today)
    grown = ease(min(1.0, (t + 0.08) / 0.55))
    pad = 32
    phase = index * 0.25

    ctx.save()
    frost(ctx, x, y, w, h, t, phase)

    name = item["name"].upper()
    name_size = 38
    name_h = layout(ctx, name, name_size, "bold", font="Orbitron").get_pixel_size()[1]
    price = 92
    label = 36
    in_text = money(inp)
    out_text = money(out)
    _in_w, in_h = layout(ctx, in_text, price, "bold").get_pixel_size()
    _out_w, out_h = layout(ctx, out_text, price, "bold").get_pixel_size()
    label_h = layout(ctx, "OUTPUT", label, "bold").get_pixel_size()[1]
    price_h = max(in_h, out_h)
    bar_h = 20
    block_h = name_h + 28 + label_h + 2 + price_h + 18 + bar_h
    top_pad = max(24, (h - block_h) / 2)

    lifted(ctx, name, x + pad, y + top_pad, name_size, "bold", INK, font="Orbitron")
    off = promo_off(item, today)
    if off:
        discount_tag(
            ctx,
            off,
            x + w - pad,
            y + top_pad + name_h / 2,
            t,
            phase=(index % 2) * 0.5,
        )

    price_y = y + top_pad + name_h + 28
    col = (w - pad * 2) / 2
    in_x = x + pad
    out_x = x + pad + col
    lifted(ctx, "INPUT", in_x, price_y, label, "bold", INK_SOFT)
    lifted(ctx, in_text, in_x, price_y + label_h + 2, price, "bold", INK)
    lifted(ctx, "OUTPUT", out_x, price_y, label, "bold", INK_SOFT)
    lifted(ctx, out_text, out_x, price_y + label_h + 2, price, "bold", INK)

    bar_y = price_y + label_h + 2 + price_h + 18
    pair(ctx, x + pad, bar_y, w - pad * 2, bar_h, PANE, out, later[1] if later else None, scale, grown, t, phase)
    ctx.restore()


def draw(ctx, items, today, t, icons, title):
    del icons
    bg(ctx, t)
    header = draw_title(ctx, today, t, title)
    rows = list(items) or load_gemini(today)
    top = header + 28
    foot = 1820
    gap = 16
    card_h = (foot - top - gap * (len(rows) - 1)) / max(1, len(rows))
    priced = [quote(row, today) for row in rows]
    scale = 1.0
    for (_inp, out, _cache), later in priced:
        scale = max(scale, out)
        if later:
            scale = max(scale, later[1])
    for i, item in enumerate(rows):
        draw_card(
            ctx,
            item,
            today,
            LEFT,
            top + i * (card_h + gap),
            CARD_W,
            card_h,
            t,
            i,
            scale,
        )
    draw_copyright(ctx, INK_SOFT)
