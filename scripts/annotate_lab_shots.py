#!/usr/bin/env python3
"""Annotate raw Perelandra screenshots in WDF lab style using WDF assets."""
import os
from PIL import Image, ImageDraw, ImageFont

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS_DIR = os.path.join(BASE_DIR, "scripts", "wdf-assets")
RAW_DIR = os.environ.get("RAW_SHOTS_DIR", os.path.join(BASE_DIR, "raw-shots"))
OUT_DIR = os.path.join(BASE_DIR, "scripts", "lab-shots")
os.makedirs(OUT_DIR, exist_ok=True)

WDF_GREEN = (84, 190, 66, 255)

# Load step.gif as RGBA (transparent background)
_step_raw = Image.open(os.path.join(ASSETS_DIR, "step.gif")).convert("RGBA")


def load_font(size):
    candidates = [
        "/System/Library/Fonts/Helvetica.ttc",
        "/System/Library/Fonts/SFNS.ttf",
        "/Library/Fonts/Arial Bold.ttf",
        "/Library/Fonts/Arial.ttf",
    ]
    for path in candidates:
        if os.path.exists(path):
            try:
                return ImageFont.truetype(path, size)
            except Exception:
                pass
    return ImageFont.load_default()


def draw_box(img, rect, width=3, radius=4):
    """Draw a WDF-style green outline box."""
    draw = ImageDraw.Draw(img)
    x0, y0, x1, y1 = rect
    draw.rounded_rectangle([x0, y0, x1, y1], radius=radius, outline=WDF_GREEN, width=width)


def draw_step(img, letter, tip_x, tip_y, direction="left", height=38):
    """
    Place WDF teardrop `step.gif` with `letter` centered in the circular bulb.
    direction: which way the pointy tip points ('left', 'right', 'up', 'down').
    (tip_x, tip_y) is the exact coordinate where the pointy tip lands.
    """
    # Original step.gif points RIGHT (tip at right, bulb at left), aspect ~418x280
    aspect = _step_raw.width / _step_raw.height
    w = int(round(height * aspect))
    h = height
    badge = _step_raw.resize((w, h), Image.Resampling.LANCZOS)

    if direction == "left":
        badge = badge.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
        paste_x = int(round(tip_x))
        paste_y = int(round(tip_y - h / 2))
        cx = paste_x + int(round(w * 0.65))
        cy = paste_y + int(round(h * 0.50))
    elif direction == "right":
        paste_x = int(round(tip_x - w))
        paste_y = int(round(tip_y - h / 2))
        cx = paste_x + int(round(w * 0.35))
        cy = paste_y + int(round(h * 0.50))
    elif direction == "down":
        badge = badge.rotate(-90, expand=True)
        bw, bh = badge.size
        paste_x = int(round(tip_x - bw / 2))
        paste_y = int(round(tip_y - bh))
        cx = paste_x + int(round(bw * 0.50))
        cy = paste_y + int(round(bh * 0.35))
    elif direction == "up":
        badge = badge.rotate(90, expand=True)
        bw, bh = badge.size
        paste_x = int(round(tip_x - bw / 2))
        paste_y = int(round(tip_y))
        cx = paste_x + int(round(bw * 0.50))
        cy = paste_y + int(round(bh * 0.65))
    else:
        raise ValueError(direction)

    # Clamp slightly inside canvas so badge never clips off edge
    bw, bh = badge.size
    dx = max(0, -paste_x) + min(0, img.width - (paste_x + bw))
    dy = max(0, -paste_y) + min(0, img.height - (paste_y + bh))
    paste_x += dx
    paste_y += dy
    cx += dx
    cy += dy

    img.alpha_composite(badge, (paste_x, paste_y))

    draw = ImageDraw.Draw(img)
    font = load_font(int(round(height * 0.62)))
    bbox = draw.textbbox((0, 0), letter, font=font)
    tw = bbox[2] - bbox[0]
    th = bbox[3] - bbox[1]
    tx = cx - tw / 2 - bbox[0]
    ty = cy - th / 2 - bbox[1] - 1
    draw.text((tx, ty), letter, fill=(10, 14, 18, 255), font=font)


def process(name, src_file, crop=None, boxes=None, steps=None, max_width=920):
    img = Image.open(os.path.join(RAW_DIR, src_file)).convert("RGBA")
    if crop:
        img = img.crop(crop)
    for b in (boxes or []):
        draw_box(img, b)
    for s in (steps or []):
        draw_step(img, *s)

    if img.width > max_width:
        ratio = max_width / img.width
        img = img.resize((max_width, int(round(img.height * ratio))), Image.Resampling.LANCZOS)

    png_path = os.path.join(OUT_DIR, f"{name}.png")
    webp_path = os.path.join(OUT_DIR, f"{name}.webp")
    img.convert("RGB").save(png_path, optimize=True)
    img.convert("RGB").save(webp_path, "WEBP", quality=82, method=6)
    print(f"{name}: {img.size[0]}x{img.size[1]} | webp={os.path.getsize(webp_path)//1024}KB")


# 1. All > Retrieved Update Sets
process(
    "sc_01_nav_update_sets",
    "step_10_shot_1_raw_01_nav_update_sets.png",
    crop=(0, 0, 360, 340),
    boxes=[(35, 62, 240, 96)],
    steps=[
        ("a", 244, 79, "left", 36),
        ("b", 238, 272, "left", 36),
    ],
)

# 2. Retrieved Update Sets -> Import Update Set from XML
process(
    "sc_02_import_update_set",
    "step_16_shot_1_raw_02_retrieved_update_sets.png",
    crop=(0, 620, 939, 971),
    boxes=[(6, 224, 198, 252)],
    steps=[
        ("a", 204, 238, "left", 38),
    ],
)

# 3. Incident list -> Right-click header -> Import XML
process(
    "sc_03_incident_import_xml",
    "step_20_shot_1_raw_03_incident_import_xml.png",
    crop=(0, 120, 680, 675),
    boxes=[
        (68, 44, 182, 74),
        (110, 444, 310, 470),
    ],
    steps=[
        ("a", 186, 59, "left", 38),
        ("b", 316, 457, "left", 38),
    ],
)

# 4. Verify 19 seeded demo incidents
process(
    "sc_04_seeded_incidents",
    "step_22_shot_1_raw_04_seeded_incidents.png",
    boxes=[
        (4, 134, 306, 162),
        (405, 916, 562, 952),
    ],
    steps=[
        ("a", 312, 148, "left", 38),
        ("b", 568, 934, "left", 38),
    ],
)

# 5. All > ServiceNow Studio
process(
    "sc_05_nav_studio",
    "step_24_shot_1_raw_05_nav_studio.png",
    crop=(0, 0, 360, 355),
    boxes=[(35, 62, 240, 96)],
    steps=[
        ("a", 244, 79, "left", 36),
        ("b", 232, 272, "left", 36),
    ],
)

# 6. ServiceNow Studio -> Build Agent panel (cropped, old conversations redacted, middle whitespace collapsed)
def build_shot_06():
    img = Image.open(os.path.join(RAW_DIR, "step_32_shot_1_raw_06_studio_build_agent.png")).convert("RGBA")
    # Crop off the squished right-hand app files panel cleanly (no Publish button edge peeking in)
    img = img.crop((0, 0, 690, img.height))
    # Redact previous conversation titles cleanly with the exact sidebar background color
    bg_sidebar = img.getpixel((100, 560))
    draw = ImageDraw.Draw(img)
    draw.rectangle([58, 170, 282, 520], fill=bg_sidebar)
    # Collapse the tall empty middle gap (y=585..735) so the prompt box sits closer to the cards
    top_part = img.crop((0, 0, img.width, 585))
    bot_part = img.crop((0, 735, img.width, img.height))
    spliced = Image.new("RGBA", (img.width, top_part.height + bot_part.height))
    spliced.paste(top_part, (0, 0))
    spliced.paste(bot_part, (0, top_part.height))
    # Prompt box shifted up by 150px (756-150=606, 918-150=768)
    draw_box(spliced, (6, 54, 46, 98))
    draw_box(spliced, (62, 64, 210, 94))
    draw_box(spliced, (298, 606, 678, 768))
    draw_step(spliced, "a", 26, 102, "up", 36)
    draw_step(spliced, "b", 214, 79, "left", 36)
    draw_step(spliced, "c", 545, 602, "down", 38)
    png_path = os.path.join(OUT_DIR, "sc_06_studio_build_agent.png")
    webp_path = os.path.join(OUT_DIR, "sc_06_studio_build_agent.webp")
    spliced.convert("RGB").save(png_path, optimize=True)
    spliced.convert("RGB").save(webp_path, "WEBP", quality=82, method=6)
    print(f"sc_06_studio_build_agent: {spliced.size[0]}x{spliced.size[1]} | webp={os.path.getsize(webp_path)//1024}KB")

build_shot_06()

# 7. Flight Deck list route (/list/incident)
process(
    "sc_07_flight_deck_list",
    "step_47_shot_1_raw_08_flight_deck_list.png",
    boxes=[
        (8, 114, 244, 154),
        (278, 94, 434, 134),
        (414, 214, 536, 240),
    ],
    steps=[
        ("a", 248, 134, "left", 38),
        ("b", 440, 114, "left", 38),
        ("c", 542, 227, "left", 38),
    ],
)

# 8. Flight Deck home dashboard (/home) with D3 visuals
process(
    "sc_08_flight_deck_home",
    "step_61_shot_1_raw_07_flight_deck_home.png",
    boxes=[
        (264, 148, 754, 248),
        (264, 294, 868, 420),
        (264, 444, 976, 560),
        (264, 594, 976, 855),
    ],
    steps=[
        ("a", 760, 198, "left", 40),
        ("b", 874, 357, "left", 40),
        ("c", 620, 440, "down", 40),
        ("d", 620, 590, "down", 40),
    ],
)

# 9. Flight Deck record route (/record/incident/:id)
process(
    "sc_09_flight_deck_record",
    "step_51_shot_1_raw_09_flight_deck_record.png",
    boxes=[
        (292, 12, 420, 38),
        (298, 100, 886, 775),
        (298, 815, 875, 955),
    ],
    steps=[
        ("a", 424, 25, "left", 38),
        ("b", 590, 96, "down", 38),
        ("c", 590, 811, "down", 38),
    ],
)

# 10. Now Assist Deployment Channels table
process(
    "sc_10_deployment_channels",
    "step_57_shot_1_raw_10_deployment_channels.png",
    boxes=[
        (4, 68, 215, 92),
        (416, 152, 608, 350),
        (724, 152, 862, 350),
    ],
    steps=[
        ("a", 220, 80, "left", 38),
        ("b", 512, 148, "down", 38),
        ("c", 868, 250, "left", 38),
    ],
)

# 11. Clean up: select all + Actions on selected rows -> Delete
process(
    "sc_11_cleanup_delete",
    "step_22_shot_1_raw_04_seeded_incidents.png",
    crop=(0, 50, 939, 340),
    boxes=[
        (6, 118, 30, 142),
        (402, 42, 624, 78),
    ],
    steps=[
        ("a", 34, 130, "left", 36),
        ("b", 628, 60, "left", 38),
    ],
)

# --- VS Code + Lux Lab flavour screenshots (square 920x860) ---
VS_RAW = os.environ.get("VS_RAW_SHOTS_DIR", os.path.join(BASE_DIR, "raw-shots-vscode"))


def process_vs(name, src_file, crop=None, boxes=None, steps=None, max_width=860):
    img = Image.open(os.path.join(VS_RAW, src_file)).convert("RGBA")
    if crop:
        img = img.crop(crop)
    for b in (boxes or []):
        draw_box(img, b)
    for s in (steps or []):
        draw_step(img, *s)
    if img.width > max_width:
        ratio = max_width / img.width
        img = img.resize((max_width, int(round(img.height * ratio))), Image.Resampling.LANCZOS)
    png_path = os.path.join(OUT_DIR, f"{name}.png")
    webp_path = os.path.join(OUT_DIR, f"{name}.webp")
    img.convert("RGB").save(png_path, optimize=True)
    img.convert("RGB").save(webp_path, "WEBP", quality=82, method=6)
    print(f"{name}: {img.size[0]}x{img.size[1]} | webp={os.path.getsize(webp_path)//1024}KB")


# VS 1: Extensions Marketplace -> ServiceNow Lux Lab for VS Code
process_vs(
    "sc_vs_01_extensions",
    "raw_vs_01_extensions_luxlab.png",
    boxes=[
        (4, 252, 44, 294),
        (56, 70, 268, 98),
        (468, 84, 886, 250),
    ],
    steps=[
        ("a", 48, 273, "left", 36),
        ("b", 272, 84, "left", 36),
        ("c", 675, 254, "up", 38),
    ],
)

# VS 2: Lux Lab -> Connect to ServiceNow -> Instance URL
process_vs(
    "sc_vs_02_connect_url",
    "raw_vs_03_connect_perelandra.png",
    boxes=[
        (4, 386, 44, 430),
        (68, 194, 256, 224),
        (184, 38, 738, 66),
    ],
    steps=[
        ("a", 48, 408, "left", 36),
        ("b", 260, 209, "left", 36),
        ("c", 742, 52, "left", 36),
    ],
)

# VS 3: OAuth Allow screen in browser (exact pixel bounds of red Allow button)
def build_vs_03():
    img = Image.open(os.path.join(VS_RAW, "raw_vs_03e_oauth_allow.png")).convert("RGBA")
    # Locate exact bounding box of the red Allow button
    px = img.load()
    xs, ys = [], []
    for y in range(480, img.height):
        for x in range(650, img.width):
            r, g, b, _ = px[x, y]
            if r > 150 and g < 40 and b < 40:
                xs.append(x)
                ys.append(y)
    pad = 4
    rect = (min(xs) - pad, min(ys) - pad, max(xs) + pad, max(ys) + pad)
    cx = (rect[0] + rect[2]) // 2
    draw_box(img, rect)
    draw_step(img, "a", cx, rect[1] - 4, "down", 36)
    png_path = os.path.join(OUT_DIR, "sc_vs_03_oauth_allow.png")
    webp_path = os.path.join(OUT_DIR, "sc_vs_03_oauth_allow.webp")
    img.convert("RGB").save(png_path, optimize=True)
    img.convert("RGB").save(webp_path, "WEBP", quality=82, method=6)
    print(f"sc_vs_03_oauth_allow: {img.size[0]}x{img.size[1]} rect={rect} | webp={os.path.getsize(webp_path)//1024}KB")

build_vs_03()

# VS 4: Connected Lux Lab home -> Instance Explorer, + New project & status bar
process_vs(
    "sc_vs_04_luxlab_home",
    "raw_vs_06_wizard_1.png",
    boxes=[
        (62, 92, 268, 182),
        (302, 228, 440, 258),
        (672, 836, 774, 858),
    ],
    steps=[
        ("a", 272, 137, "left", 36),
        ("b", 446, 243, "left", 36),
        ("c", 723, 832, "down", 36),
    ],
)

# VS 5: Claude Code sidebar -> + New session
process_vs(
    "sc_vs_05_claude_code",
    "raw_vs_08_claude_code.png",
    boxes=[
        (4, 298, 44, 342),
        (56, 102, 204, 130),
    ],
    steps=[
        ("a", 48, 320, "left", 36),
        ("b", 208, 116, "left", 36),
    ],
)

# VS 6: Script Runner (Dev / Build / Deploy) + Quick Preview
process_vs(
    "sc_vs_06_script_runner",
    "raw_vs_07_script_runner.png",
    boxes=[
        (54, 326, 272, 412),
        (54, 598, 272, 740),
    ],
    steps=[
        ("a", 276, 369, "left", 38),
        ("b", 276, 669, "left", 38),
    ],
)

