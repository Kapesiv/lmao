#!/usr/bin/env python3

from __future__ import annotations

import json
import random
import uuid
from http import HTTPStatus
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse


ROOT = Path(__file__).resolve().parent
PROJECT_ROOT = ROOT.parent
STATIC_DIR = ROOT / "static"
DATA_FILE = ROOT / "data" / "demo_cards.json"
APP_ICON = PROJECT_ROOT / "assets" / "icon" / "partydeck_app_icon.png"
HOST = "0.0.0.0"
PORT = 8091

CATEGORY_ORDER = [
    "warmup",
    "spotlight",
    "chaos",
    "vote",
    "group",
    "choice",
    "speed",
    "duo",
    "elite",
    "story",
]

TARGET_MODES = {
    "warmup": "single",
    "spotlight": "single",
    "vote": "group",
    "duo": "single",
    "chaos": "group",
    "group": "group",
    "elite": "single",
    "choice": "single",
    "speed": "single",
    "story": "single",
}

TEXTS = {
    "fi": {
        "title": "PartyDeck",
        "subtitle": "✨ Bilepeli, joka lähtee heti käyntiin",
        "tagline": "🥂 Valitse porukka ja anna korttien tehdä loput.",
        "premium": "",
        "ads": "",
        "deck_label": "Valmis demo",
        "hero_title": "Nopea aloittaa. Hauska pelata.",
        "hero_body": "PartyDeck hoitaa setupin, kortit ja kierroksen rytmin samassa selkeässä sessiossa.",
        "cta_start": "Aloita setup",
        "cta_resume": "Jatka sessiota",
        "cta_setup_back": "Takaisin",
        "cta_pick_categories": "Valitse kategoriat",
        "cta_start_session": "Käynnistä kierros",
        "cta_shuffle": "Uusi pakka",
        "cta_play_again": "Pelaa uudestaan",
        "cta_edit_setup": "Muokkaa asetuksia",
        "cta_skip": "Ohita",
        "cta_play": "Pelaa",
        "cta_undo": "Peruuta",
        "setup_title": "🔥 Rakenna ilta",
        "setup_body": "Valitse ensin porukka ja pelin tyyli. Kategoriat valitaan seuraavassa vaiheessa.",
        "category_screen_title": "Valitse kategoriat",
        "category_screen_body": "Valitse mita kategorioita kierroksella pelataan. Voit yhdistaa kevyita, spicyja ja nopeita kortteja samaan pakkaan.",
        "players_title": "Pelaajat",
        "players_hint": "2–6 pelaajaa tekee tästä jo aidon session.",
        "add_player": "Lisää pelaaja",
        "optional_sip": "Salli vapaaehtoinen huikka",
        "optional_sip_hint": "Pois päältä poistaa huikka-viittaukset demopakan korteista.",
        "categories_title": "Kategoriat",
        "summary_title": "Kierros valmis",
        "summary_body": "Demo loppui hallitusti: nyt näet miltä oikea session end state voisi tuntua.",
        "summary_cards": "Pelatut kortit",
        "summary_players": "Pelaajat",
        "summary_categories": "Kategoriat",
        "current_player": "Vuorossa",
        "next_up": "Seuraavana",
        "progress": "Edistyminen",
        "session_live": "Sessio käynnissä",
        "preview_note": "Preview-tila aktiivinen",
        "loading": "Ladataan demoa...",
        "empty": "Kortit loppuivat. Tee uusi pakka tai palaa setupiin.",
        "disclaimer_title": "Pelaa fiksusti",
        "disclaimer_body": "PartyDeck toimii myös ilman alkoholia. Mahdolliset huikka-viittaukset ovat vapaaehtoisia, eikä ketään saa painostaa juomaan tai paljastamaan yksityisiä asioita.",
        "disclaimer_accept": "Jatka",
        "api_status": "Paikallinen backend käynnissä",
        "card_badge": "Kortti",
        "manifest_name": "PartyDeck Demo",
        "categories": {
            "warmup": {"label": "Totuus", "description": "Kevyet ja hauskat paljastukset alkuun."},
            "spotlight": {"label": "Haaste", "description": "Selkeät dare-tyyliset tempaukset yhdelle pelaajalle."},
            "chaos": {"label": "Never Have I Ever", "description": "Klassiset paljastusväittämät koko porukalle."},
            "vote": {"label": "Kuka todennäköisimmin", "description": "Porukka valitsee kenelle väite sopii parhaiten."},
            "group": {"label": "This or That", "description": "Nopeat joko-tai-valinnat, joista syntyy keskustelu."},
            "choice": {"label": "Truth or Dare", "description": "Pelaaja valitsee paljastuksen tai haasteen."},
            "speed": {"label": "Quickfire", "description": "Nopeita vastauksia aikapaineella."},
            "duo": {"label": "2 Pelaajaa", "description": "Kahden pelaajan yhteiset tehtavat ja heitot."},
            "elite": {"label": "Spicy", "description": "Rohkeammat ja flirttailevammat kysymykset."},
            "story": {"label": "Storytime", "description": "Parhaat nolojen hetkien ja kaaoksen tarinat."},
        },
    },
    "en": {
        "title": "PartyDeck",
        "subtitle": "✨ Party game that starts fast",
        "tagline": "🥂 Pick the group and let the cards do the rest.",
        "premium": "",
        "ads": "",
        "deck_label": "Demo deck",
        "hero_title": "Fast to start. Fun to play.",
        "hero_body": "PartyDeck keeps setup, cards, and round flow in one clean session.",
        "cta_start": "Start setup",
        "cta_resume": "Resume session",
        "cta_setup_back": "Back",
        "cta_pick_categories": "Choose categories",
        "cta_start_session": "Start round",
        "cta_shuffle": "New deck",
        "cta_play_again": "Play again",
        "cta_edit_setup": "Edit setup",
        "cta_skip": "Skip",
        "cta_play": "Play",
        "cta_undo": "Undo",
        "setup_title": "🔥 Build the night",
        "setup_body": "Choose the group and game mode first. Categories come in the next step.",
        "category_screen_title": "Choose categories",
        "category_screen_body": "Pick which card categories go into this round. Mix light, spicy, and fast cards however you want.",
        "players_title": "Players",
        "players_hint": "2-6 players already feels like a real session.",
        "add_player": "Add player",
        "optional_sip": "Allow optional sip cards",
        "optional_sip_hint": "Turning this off removes sip references from the demo deck.",
        "categories_title": "Categories",
        "summary_title": "Round complete",
        "summary_body": "The demo ends with a proper session summary instead of just stopping at the last card.",
        "summary_cards": "Cards played",
        "summary_players": "Players",
        "summary_categories": "Categories",
        "current_player": "Now up",
        "next_up": "Next up",
        "progress": "Progress",
        "session_live": "Session live",
        "preview_note": "Preview mode active",
        "loading": "Loading demo...",
        "empty": "The deck is over. Build a fresh one or go back to setup.",
        "disclaimer_title": "Play smart",
        "disclaimer_body": "PartyDeck also works without alcohol. Any sip references are optional, and nobody should be pressured to drink or reveal private content.",
        "disclaimer_accept": "Continue",
        "api_status": "Local backend running",
        "card_badge": "Card",
        "manifest_name": "PartyDeck Demo",
        "categories": {
            "warmup": {"label": "Truth", "description": "Light and funny reveal questions to start the round."},
            "spotlight": {"label": "Dare", "description": "Clear spotlight dares for one player at a time."},
            "chaos": {"label": "Never Have I Ever", "description": "Classic confession-style statements for the group."},
            "vote": {"label": "Most Likely To", "description": "The group decides who fits the statement best."},
            "group": {"label": "This or That", "description": "Fast either-or picks that spark reactions."},
            "choice": {"label": "Truth or Dare", "description": "The player chooses a reveal or a challenge."},
            "speed": {"label": "Quickfire", "description": "Fast answers under time pressure."},
            "duo": {"label": "Two Player", "description": "Two-player prompts, bits, and shared challenges."},
            "elite": {"label": "Spicy", "description": "Bolder and flirtier questions for later in the night."},
            "story": {"label": "Storytime", "description": "Short stories about chaos, cringe, and near-disasters."},
        },
    },
}


def load_cards() -> dict[str, list[dict[str, str]]]:
    return json.loads(DATA_FILE.read_text(encoding="utf-8"))


CARDS = load_cards()


def get_locale(raw: str | None) -> str:
    return raw if raw in TEXTS else "fi"


def categories_payload(locale: str) -> list[dict[str, str]]:
    return [
        {
            "id": category_id,
            "label": TEXTS[locale]["categories"][category_id]["label"],
            "description": TEXTS[locale]["categories"][category_id]["description"],
        }
        for category_id in CATEGORY_ORDER
    ]


def normalize_players(players: list[str], locale: str) -> list[str]:
    cleaned = []
    fallback_names = ["Pelaaja", "Vieras"] if locale == "fi" else ["Player", "Guest"]
    for raw in players:
        value = " ".join(str(raw).strip().split())
        if value:
            cleaned.append(value[:18])

    if len(cleaned) < 2:
        base = fallback_names[0]
        while len(cleaned) < 2:
            cleaned.append(f"{base} {len(cleaned) + 1}")

    return cleaned[:6]


def normalize_categories(categories: list[str]) -> list[str]:
    normalized = [value for value in categories if value in CATEGORY_ORDER]
    if not normalized:
        return CATEGORY_ORDER[:4]
    return normalized


def sanitize_prompt(prompt: str, locale: str, optional_sip: bool) -> str:
    if optional_sip:
        return prompt

    replacements = {
        "fi": {
            " tai vapaaehtoinen huikka.": ".",
            ", minihaaste tai vapaaehtoinen huikka.": ", minihaaste tai ohitus.",
            "vapaaehtoinen huikka": "ohitus",
        },
        "en": {
            " or an optional sip.": ".",
            ", mini challenge, or an optional sip.": ", mini challenge, or a skip.",
            "optional sip": "skip",
        },
    }
    value = prompt
    for source, target in replacements[locale].items():
        value = value.replace(source, target)
    return value


def session_deck(locale: str, categories: list[str], optional_sip: bool, desired_count: int) -> list[dict[str, str]]:
    source = [
        {
            **card,
            "target_mode": TARGET_MODES.get(card["category"], "single"),
            "prompt": sanitize_prompt(card["prompt"], locale, optional_sip),
        }
        for card in CARDS[locale]
        if card["category"] in categories
    ]

    fallback = [
        {
            **card,
            "target_mode": TARGET_MODES.get(card["category"], "single"),
            "prompt": sanitize_prompt(card["prompt"], locale, optional_sip),
        }
        for card in CARDS[locale]
        if card["category"] not in categories
    ]

    random.shuffle(source)
    if len(source) < desired_count:
        random.shuffle(fallback)
        source.extend(fallback[: desired_count - len(source)])

    return source[:desired_count]


class DemoHandler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(STATIC_DIR), **kwargs)

    def do_GET(self) -> None:
        parsed = urlparse(self.path)
        if parsed.path == "/api/bootstrap":
            self.handle_bootstrap(parsed.query)
            return
        if parsed.path == "/api/cards":
            self.handle_cards(parsed.query)
            return
        if parsed.path == "/manifest.webmanifest":
            self.handle_manifest(parsed.query)
            return
        if parsed.path == "/app-icon.png":
            self.handle_icon()
            return
        super().do_GET()

    def do_POST(self) -> None:
        parsed = urlparse(self.path)
        if parsed.path == "/api/session":
            self.handle_session()
            return
        self.send_error(HTTPStatus.NOT_FOUND)

    def log_message(self, fmt: str, *args) -> None:
        return

    def handle_bootstrap(self, query: str) -> None:
        params = parse_qs(query)
        locale = get_locale(params.get("lang", ["fi"])[0])
        payload = {
            "locale": locale,
            "texts": TEXTS[locale],
            "config": {
                "min_players": 2,
                "max_players": 6,
                "default_players": ["Kasperi", "Aada", "Leo"],
                "default_categories": ["warmup", "spotlight", "chaos", "vote", "choice"],
                "default_card_count": 12,
                "categories": categories_payload(locale),
            },
            "stats": {
                "card_count": len(CARDS[locale]),
                "categories": CATEGORY_ORDER,
            },
        }
        self.send_json(payload)

    def handle_cards(self, query: str) -> None:
        params = parse_qs(query)
        locale = get_locale(params.get("lang", ["fi"])[0])
        requested = params.get("count", ["12"])[0]
        try:
            count = max(1, min(24, int(requested)))
        except ValueError:
            count = 12
        cards = session_deck(locale, CATEGORY_ORDER, True, count)
        self.send_json({"locale": locale, "cards": cards})

    def handle_session(self) -> None:
        try:
            length = int(self.headers.get("Content-Length", "0"))
        except ValueError:
            length = 0

        raw = self.rfile.read(length)
        payload = json.loads(raw.decode("utf-8") or "{}")
        locale = get_locale(payload.get("lang"))
        players = normalize_players(payload.get("players", []), locale)
        categories = normalize_categories(payload.get("categories", []))
        optional_sip = bool(payload.get("optional_sip", True))
        card_count = int(payload.get("card_count", 12) or 12)
        card_count = max(10, min(18, card_count))

        deck = session_deck(locale, categories, optional_sip, card_count)

        response = {
            "session_id": str(uuid.uuid4()),
            "players": players,
            "deck": deck,
            "meta": {
                "total_cards": len(deck),
                "categories": categories,
                "optional_sip": optional_sip,
            },
        }
        self.send_json(response)

    def handle_manifest(self, query: str) -> None:
        params = parse_qs(query)
        locale = get_locale(params.get("lang", ["fi"])[0])
        payload = {
            "name": TEXTS[locale]["manifest_name"],
            "short_name": "PartyDeck",
            "display": "standalone",
            "background_color": "#09080c",
            "theme_color": "#181320",
            "start_url": f"/?lang={locale}",
            "icons": [
                {"src": "/app-icon.png", "sizes": "1024x1024", "type": "image/png"},
            ],
        }
        body = json.dumps(payload).encode("utf-8")
        self.send_response(HTTPStatus.OK)
        self.send_header("Content-Type", "application/manifest+json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def handle_icon(self) -> None:
        body = APP_ICON.read_bytes()
        self.send_response(HTTPStatus.OK)
        self.send_header("Content-Type", "image/png")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def send_json(self, payload: dict) -> None:
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(HTTPStatus.OK)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)


def main() -> None:
    server = ThreadingHTTPServer((HOST, PORT), DemoHandler)
    print(f"PartyDeck demo running on http://127.0.0.1:{PORT}")
    server.serve_forever()


if __name__ == "__main__":
    main()
