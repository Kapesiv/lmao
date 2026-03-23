# PartyDeck Release Package

This repository contains a production-ready App Store release package for `PartyDeck`.

Main files:

- `demo/server.py`: local backend for the runnable demo.
- `demo/static/`: mobile-style PartyDeck demo frontend.
- `demo/data/demo_cards.json`: bilingual demo deck used by the local API.
- `docs/PartyDeck_App_Store_Paketti_FI.pdf`: Finnish App Store package.
- `docs/PartyDeck_App_Store_Package_EN.pdf`: English App Store package.
- `docs/partydeck_app_store_paketti_fi.md`: editable Finnish store copy.
- `docs/partydeck_app_store_package_en.md`: editable English store copy.
- `docs/disclaimer_fi.txt`: Finnish disclaimer text for onboarding or settings.
- `docs/disclaimer_en.txt`: English disclaimer text for onboarding or settings.
- `assets/icon/partydeck_app_icon.png`: final app icon mockup, `1024x1024`.
- `assets/screenshots/screenshot_01_hook_fi.png` to `screenshot_06_premium_fi.png`: final Finnish screenshot mockups, `1290x2796`.
- `assets/screenshots/screenshot_01_hook_en.png` to `screenshot_06_premium_en.png`: final English screenshot mockups, `1290x2796`.
- `data/cards.json`: generated starter card library with 292 prompts.

Generators:

```bash
python3 scripts/generate_cards.py
python3 scripts/generate_marketing_assets.py
swift scripts/render_marketing_pngs.swift
```

Run the demo:

```bash
python3 demo/server.py
```

Open:

```text
http://127.0.0.1:8091
```

Notes:

- `.svg` files are editable source assets.
- `.svg.png` files are Quick Look preview exports and are not the final App Store images.
