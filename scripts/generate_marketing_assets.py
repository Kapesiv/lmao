#!/usr/bin/env python3

from __future__ import annotations

from pathlib import Path
from xml.sax.saxutils import escape


ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets"
ICON_DIR = ASSETS / "icon"
SCREENSHOT_DIR = ASSETS / "screenshots"


def ensure_dirs() -> None:
    ICON_DIR.mkdir(parents=True, exist_ok=True)
    SCREENSHOT_DIR.mkdir(parents=True, exist_ok=True)


def svg_wrap(width: int, height: int, body: str) -> str:
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" fill="none">
  <defs>
    <linearGradient id="bg" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#181320"/>
      <stop offset="55%" stop-color="#0F0F0F"/>
      <stop offset="100%" stop-color="#070707"/>
    </linearGradient>
    <radialGradient id="glow" cx="50%" cy="30%" r="60%">
      <stop offset="0%" stop-color="#A970FF" stop-opacity="0.65"/>
      <stop offset="60%" stop-color="#7C3AED" stop-opacity="0.20"/>
      <stop offset="100%" stop-color="#7C3AED" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="cardStroke" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#E6D5FF" stop-opacity="0.70"/>
      <stop offset="100%" stop-color="#8B5CF6" stop-opacity="0.30"/>
    </linearGradient>
    <linearGradient id="cardFill" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#FFFFFF" stop-opacity="0.17"/>
      <stop offset="100%" stop-color="#FFFFFF" stop-opacity="0.05"/>
    </linearGradient>
    <filter id="softGlow" x="-50%" y="-50%" width="200%" height="200%">
      <feGaussianBlur stdDeviation="36" result="blur"/>
      <feMerge>
        <feMergeNode in="blur"/>
        <feMergeNode in="SourceGraphic"/>
      </feMerge>
    </filter>
  </defs>
  {body}
</svg>
"""


def icon_svg() -> str:
    body = """
  <rect width="1024" height="1024" rx="220" fill="url(#bg)"/>
  <circle cx="512" cy="380" r="280" fill="url(#glow)"/>
  <g filter="url(#softGlow)">
    <rect x="292" y="190" width="440" height="644" rx="78" fill="url(#cardFill)" stroke="url(#cardStroke)" stroke-width="8"/>
    <rect x="332" y="230" width="360" height="564" rx="60" fill="#120D1E" fill-opacity="0.42" stroke="#D7BEFF" stroke-opacity="0.40" stroke-width="3"/>
  </g>
  <path d="M512 332c-30 0-54 24-54 54 0 17 7 31 18 41-20 8-34 28-34 50v16h140v-16c0-22-14-42-34-50 11-10 18-24 18-41 0-30-24-54-54-54Z" fill="#B983FF" fill-opacity="0.92"/>
  <rect x="492" y="490" width="40" height="108" rx="20" fill="#CDA8FF"/>
  <rect x="456" y="596" width="112" height="28" rx="14" fill="#CDA8FF"/>
  <path d="M424 676c47-20 129-20 176 0" stroke="#E7D6FF" stroke-width="12" stroke-linecap="round" opacity="0.85"/>
  <circle cx="382" cy="294" r="10" fill="#ECDDFF" fill-opacity="0.90"/>
  <circle cx="642" cy="706" r="8" fill="#ECDDFF" fill-opacity="0.72"/>
"""
    return svg_wrap(1024, 1024, body)


def screenshot_svg(
    title: str,
    subtitle: str,
    card_text: str,
    filename_hint: str,
    card_stack: bool = False,
    chips: list[str] | None = None,
    price: str | None = None,
    card_label: str = "KORTTI",
    file_label: str = "Tiedosto",
) -> str:
    lines = title.split("\n")
    title_parts = []
    base_y = 286
    for idx, line in enumerate(lines):
        title_parts.append(
            f'<text x="120" y="{base_y + idx * 128}" fill="#F8F3FF" font-family="Avenir Next, SF Pro Display, Helvetica, Arial, sans-serif" font-size="104" font-weight="700">{escape(line)}</text>'
        )

    subtitle_y = base_y + len(lines) * 128 + 28
    chips_markup = ""
    if chips:
        chip_x = 120
        chip_items = []
        for chip in chips:
            width = 160 + len(chip) * 12
            chip_items.append(
                f'<g><rect x="{chip_x}" y="1510" width="{width}" height="76" rx="38" fill="#8B5CF6" fill-opacity="0.16" stroke="#CFAEFF" stroke-opacity="0.35"/><text x="{chip_x + 34}" y="1560" fill="#F2E8FF" font-family="Avenir Next, SF Pro Text, Helvetica, Arial, sans-serif" font-size="32" font-weight="600">{escape(chip)}</text></g>'
            )
            chip_x += width + 24
        chips_markup = "".join(chip_items)

    stack_markup = ""
    if card_stack:
        stack_markup = """
  <rect x="360" y="1020" width="580" height="940" rx="64" fill="#FFFFFF" fill-opacity="0.05" stroke="#E9D9FF" stroke-opacity="0.18" transform="rotate(-8 650 1490)"/>
  <rect x="410" y="980" width="580" height="940" rx="64" fill="#FFFFFF" fill-opacity="0.05" stroke="#E9D9FF" stroke-opacity="0.18" transform="rotate(7 700 1450)"/>
"""

    price_markup = ""
    if price:
        price_markup = f"""
  <rect x="120" y="2080" width="430" height="112" rx="56" fill="#8B5CF6" fill-opacity="0.22" stroke="#E9D9FF" stroke-opacity="0.32"/>
  <text x="170" y="2153" fill="#F8F3FF" font-family="Avenir Next, SF Pro Display, Helvetica, Arial, sans-serif" font-size="54" font-weight="700">{escape(price)}</text>
"""

    body = f"""
  <rect width="1290" height="2796" fill="url(#bg)"/>
  <circle cx="645" cy="520" r="540" fill="url(#glow)"/>
  <circle cx="1040" cy="2240" r="300" fill="url(#glow)" opacity="0.50"/>
  <text x="120" y="120" fill="#CFAEFF" font-family="Avenir Next, SF Pro Text, Helvetica, Arial, sans-serif" font-size="36" font-weight="700" letter-spacing="6">PARTYDECK</text>
  {''.join(title_parts)}
  <text x="120" y="{subtitle_y}" fill="#C7BEDD" font-family="Avenir Next, SF Pro Text, Helvetica, Arial, sans-serif" font-size="44" font-weight="500">{escape(subtitle)}</text>
  {stack_markup}
  <g filter="url(#softGlow)">
    <rect x="300" y="960" width="690" height="1080" rx="72" fill="url(#cardFill)" stroke="url(#cardStroke)" stroke-width="7"/>
    <rect x="350" y="1010" width="590" height="980" rx="58" fill="#120D1E" fill-opacity="0.40" stroke="#E8D8FF" stroke-opacity="0.24"/>
  </g>
  <text x="420" y="1180" fill="#D9BFFF" font-family="Avenir Next, SF Pro Text, Helvetica, Arial, sans-serif" font-size="34" font-weight="700" letter-spacing="4">{escape(card_label)}</text>
  <text x="420" y="1320" fill="#F8F3FF" font-family="Avenir Next, SF Pro Display, Helvetica, Arial, sans-serif" font-size="72" font-weight="700">{escape(card_text)}</text>
  {chips_markup}
  {price_markup}
  <text x="120" y="2540" fill="#C7BEDD" font-family="Avenir Next, SF Pro Text, Helvetica, Arial, sans-serif" font-size="30" font-weight="500">{escape(file_label)}: {escape(filename_hint)}</text>
"""
    return svg_wrap(1290, 2796, body)


def write(path: Path, content: str) -> None:
    path.write_text(content, encoding="utf-8")


def main() -> None:
    ensure_dirs()

    write(ICON_DIR / "partydeck_app_icon.svg", icon_svg())

    screenshots_fi = [
        (
            "Muuta mikä\n tahansa ilta\n bileiksi",
            "Nopea alku. Yksi pyyhkäisy riittää.",
            "Haasta kaveri tai aloita kierros.",
            "screenshot_01_hook_fi.svg",
            False,
            None,
            None,
        ),
        (
            "Pyyhkäise\n kortteja.\n Aloita kaaos.",
            "Nopeat kierrokset pitävät energian ylhäällä.",
            "Vedä vasemmalle tai oikealle ja jatka suoraan seuraavaan.",
            "screenshot_02_swipe_fi.svg",
            True,
            None,
            None,
        ),
        (
            "Ei mainoksia.\n Ei häiriöitä.",
            "Premium-kokemus ilman turhaa sotkua.",
            "Yksi kortti. Yksi tehtävä. Täysi fokus peliin.",
            "screenshot_03_no_ads_fi.svg",
            False,
            None,
            None,
        ),
        (
            "Satoja\n uniikkeja\n haasteita",
            "Vaihtelua joka iltaan ja joka porukalle.",
            "Valitse, äänestä, reagoi ja nosta panoksia.",
            "screenshot_04_variety_fi.svg",
            True,
            ["Warmup", "Chaos", "Vote", "Elite"],
            None,
        ),
        (
            "Täydellinen\n ystäville ja\n peli-iltoihin",
            "Helppo avata. Helppo pelata. Helppo nauraa.",
            "Paras kierros alkaa yleensä yhdestä liian itsevarmasta kortista.",
            "screenshot_05_friends_fi.svg",
            False,
            ["Ystävät", "Peli-ilta", "Nopea"],
            None,
        ),
        (
            "Yksi hinta.\n Koko kokemus.",
            "Maksa kerran. Pelaa ilman rajoja.",
            "Ei mainoksia. Ei tilauksia. Ei paywallia kesken illan.",
            "screenshot_06_premium_fi.svg",
            False,
            None,
            "4,99 € kertamaksu",
        ),
    ]

    screenshots_en = [
        (
            "Turn any\n night into\n a party",
            "Fast start. One swipe is enough.",
            "Challenge a friend or kick off the round.",
            "screenshot_01_hook_en.svg",
            False,
            None,
            None,
        ),
        (
            "Swipe cards.\n Start chaos.",
            "Fast rounds keep the energy up.",
            "Throw the card away and move straight to the next one.",
            "screenshot_02_swipe_en.svg",
            True,
            None,
            None,
        ),
        (
            "No ads.\n No distractions.",
            "Premium feel without any clutter.",
            "One card. One challenge. Full focus on the game.",
            "screenshot_03_no_ads_en.svg",
            False,
            None,
            None,
        ),
        (
            "Hundreds of\n unique\n challenges",
            "Fresh variety for every night and every group.",
            "Choose, vote, react, and raise the stakes.",
            "screenshot_04_variety_en.svg",
            True,
            ["Warmup", "Chaos", "Vote", "Elite"],
            None,
        ),
        (
            "Perfect for\n friends and\n game nights",
            "Easy to open. Easy to play. Easy to laugh.",
            "The best round usually starts with one overconfident card.",
            "screenshot_05_friends_en.svg",
            False,
            ["Friends", "Game Night", "Fast"],
            None,
        ),
        (
            "One price.\n Full experience.",
            "Pay once. Play without limits.",
            "No ads. No subscriptions. No paywall in the middle of the night.",
            "screenshot_06_premium_en.svg",
            False,
            None,
            "EUR 4.99 one-time",
        ),
    ]

    for title, subtitle, card_text, filename, card_stack, chips, price in screenshots_fi:
        write(
            SCREENSHOT_DIR / filename,
            screenshot_svg(
                title,
                subtitle,
                card_text,
                filename,
                card_stack=card_stack,
                chips=chips,
                price=price,
                card_label="KORTTI",
                file_label="Tiedosto",
            ),
        )

    for title, subtitle, card_text, filename, card_stack, chips, price in screenshots_en:
        write(
            SCREENSHOT_DIR / filename,
            screenshot_svg(
                title,
                subtitle,
                card_text,
                filename,
                card_stack=card_stack,
                chips=chips,
                price=price,
                card_label="CARD",
                file_label="File",
            ),
        )

    print("Generated marketing SVG assets.")


if __name__ == "__main__":
    main()
