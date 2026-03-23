#!/usr/bin/env python3

from __future__ import annotations

import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "data" / "cards.json"
PLAYER = "{player}"


def main() -> None:
    cards = []
    seen = set()

    def add(category: str, prompt: str, intensity: str, tags: list[str]) -> None:
        normalized = " ".join(prompt.split())
        if normalized in seen:
            return
        seen.add(normalized)
        cards.append(
            {
                "id": f"{category}-{len(cards) + 1:03d}",
                "category": category,
                "intensity": intensity,
                "alcohol_optional": True,
                "prompt": normalized,
                "tags": tags,
            }
        )

    warmup_subjects = [
        "late-night snack",
        "karaoke song",
        "weekend plan",
        "group chat name",
        "road trip job",
        "party entrance",
        "dessert",
        "vacation city",
    ]
    for subject in warmup_subjects:
        add("warmup", f"{PLAYER} gives the group a 15-second sales pitch for their ideal {subject}.", "low", ["icebreaker", "talk"])
        add("warmup", f"{PLAYER} explains why one {subject} deserves far more respect than it gets.", "low", ["icebreaker", "opinion"])
        add("warmup", f"{PLAYER} shares their most controversial opinion about the perfect {subject}.", "low", ["icebreaker", "opinion"])
        add("warmup", f"{PLAYER} ranks three versions of a {subject} from elite to cursed and defends the top pick.", "low", ["icebreaker", "ranking"])

    spotlight_subjects = [
        "best celebrity impression",
        "most dramatic slow-motion walk",
        "worst fake product ad",
        "cleanest dance move",
        "movie trailer voice",
        "overconfident weather forecast",
        "victory speech",
        "dramatic apology",
    ]
    for subject in spotlight_subjects:
        add("spotlight", f"{PLAYER} performs their {subject} for 10 seconds.", "medium", ["performance", "solo"])
        add("spotlight", f"{PLAYER} commits to a full-power {subject} until someone laughs.", "medium", ["performance", "comedy"])
        add("spotlight", f"{PLAYER} turns the room into a stage with a {subject}.", "medium", ["performance", "solo"])
        add("spotlight", f"{PLAYER} delivers a {subject} like the whole app depends on it.", "medium", ["performance", "bold"])

    vote_scenarios = [
        "survive a zombie movie",
        "forget the charger first on a trip",
        "become famous by accident",
        "start drama in a group chat without meaning to",
        "win a reality show through pure chaos",
        "get caught laughing at the worst moment",
        "plan the best surprise party",
        "panic first in an escape room",
        "keep a secret the longest",
        "take the longest to order food",
        "have the wildest camera roll",
        "accidentally flirt with the waiter",
        "own the most cursed screenshot collection",
        "turn a tiny problem into a dramatic speech",
        "leave everyone on read by mistake",
        "create the most aggressive playlist",
    ]
    for scenario in vote_scenarios:
        add("vote", f"Everyone points at the player most likely to {scenario}. The chosen player picks: quick challenge or optional sip.", "medium", ["vote", "social"])
        add("vote", f"Vote for the player most likely to {scenario}. They reveal a fun fact or take an optional sip.", "medium", ["vote", "social"])

    duo_tasks = [
        "invent a luxury perfume brand",
        "design a terrible superhero",
        "pitch a road-trip movie",
        "create a secret handshake",
        "name a suspiciously rich yacht",
        "sell a fake mobile app",
        "write a campaign slogan for the night",
    ]
    duo_setups = [
        "Choose a partner. Together, {task} in 20 seconds.",
        "Team up with the player on your right and {task} before the count of 10 ends.",
        "Pick a duo partner. Both of you {task} and present it to the group.",
        "Grab a teammate. {task}, then let the table vote if it is genius or cursed.",
    ]
    for task in duo_tasks:
        for setup in duo_setups:
            add("duo", setup.format(task=task), "medium", ["duo", "creative"])

    chaos_actions = [
        "swap seats",
        "trade places with the player across from them",
        "freeze in the most dramatic pose possible",
        "speak only in questions",
        "keep one hand on their head",
        "form a line by birthday month",
        "pick a team captain",
        "stand up and spin once",
    ]
    for action in chaos_actions:
        add("chaos", f"Everyone must {action}. Last player to do it faces the next challenge.", "high", ["chaos", "group"])
        add("chaos", f"Instant chaos: {action}. Anyone who hesitates loses the round.", "high", ["chaos", "reaction"])
        add("chaos", f"Group challenge: {action} without arguing. First complaint loses.", "high", ["chaos", "group"])
        add("chaos", f"On this card, everyone must {action} in silence. Break the rule and do a challenge.", "high", ["chaos", "silence"])

    speed_subjects = [
        "movies you can quote",
        "reasons to cancel plans",
        "things that do not belong at a party",
        "excuses for being late",
        "famous duos",
        "songs everyone knows",
        "red flags on a first date",
    ]
    for subject in speed_subjects:
        add("speed", f"{PLAYER} has 5 seconds to name 3 {subject}.", "medium", ["speed", "trivia"])
        add("speed", f"Rapid fire: {PLAYER} names 2 {subject} before the table finishes counting to five.", "medium", ["speed", "trivia"])
        add("speed", f"{PLAYER} starts immediately: list 3 {subject} or lose the round.", "medium", ["speed", "pressure"])
        add("speed", f"Speed round for {PLAYER}: give 2 {subject} with no repeats.", "medium", ["speed", "pressure"])

    story_subjects = [
        "the weirdest thing they believed as a kid",
        "their most chaotic school moment",
        "a trip that almost went wrong",
        "the best surprise they ever pulled off",
        "their funniest bad idea",
        "the most awkward public moment they survived",
    ]
    for subject in story_subjects:
        add("story", f"{PLAYER} tells the group about {subject} in under 20 seconds.", "low", ["story", "talk"])
        add("story", f"{PLAYER} shares {subject}, but makes the ending sound heroic.", "low", ["story", "creative"])
        add("story", f"{PLAYER} explains {subject} as if it were breaking news.", "low", ["story", "creative"])
        add("story", f"{PLAYER} turns {subject} into a dramatic trailer voice-over.", "low", ["story", "creative"])

    group_subjects = [
        "build the best team name",
        "agree on one song that saves any playlist",
        "pick the most chaotic fictional roommate",
        "choose the worst possible vacation spot",
        "decide which snack wins every time",
        "settle the best late-night food order",
        "elect the night's unofficial DJ",
    ]
    for subject in group_subjects:
        add("group", f"The whole group has 20 seconds to {subject}. If you fail, everyone does a mini challenge.", "medium", ["group", "debate"])
        add("group", f"Group task: {subject} with one final answer only.", "medium", ["group", "debate"])
        add("group", f"Everyone joins in: {subject} before the next swipe.", "medium", ["group", "timed"])
        add("group", f"The table must {subject} unanimously. No consensus means chaos.", "medium", ["group", "consensus"])

    elite_subjects = [
        "show a non-private recent message preview to the group",
        "hand their phone to the player beside them for one minute",
        "reveal a hot take nobody here expects",
        "let the group assign them a bold challenge",
        "confess the most random thing in their notes app",
        "recreate their last selfie pose",
        "read out their most-used emoji combo",
        "admit the most embarrassing song they know by heart",
    ]
    for subject in elite_subjects:
        add("elite", f"Elite card: {PLAYER} must {subject}, or pick a harder challenge.", "high", ["elite", "pressure"])
        add("elite", f"High stakes: {PLAYER} will {subject}, unless they choose an optional sip and a backup challenge.", "high", ["elite", "choice"])
        add("elite", f"Spotlight card: {PLAYER} can {subject} for bragging rights, or refuse and face chaos.", "high", ["elite", "spotlight"])
        add("elite", f"Pressure play: {PLAYER} has to {subject} or let the group choose a challenge.", "high", ["elite", "group"])

    choice_subjects = [
        "take a mellow challenge",
        "pass the spotlight to someone else",
        "share a safe confession",
        "choose the next category",
        "start a group clap pattern",
        "rename the group for the next round",
    ]
    for subject in choice_subjects:
        add("choice", f"{PLAYER} can {subject}, or take an optional sip.", "low", ["choice", "optional-sip"])
        add("choice", f"{PLAYER} chooses: {subject}, or skip with an optional sip.", "low", ["choice", "optional-sip"])
        add("choice", f"Low-pressure card: {PLAYER} may {subject}.", "low", ["choice", "safe"])
        add("choice", f"Choice card for {PLAYER}: {subject}, then pick who goes next.", "low", ["choice", "safe"])

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "app": "PartyDeck",
        "version": 1,
        "disclaimer": "This game works without alcohol. Any sip references are optional. Do not pressure anyone to drink or share private content.",
        "card_count": len(cards),
        "categories": sorted({card["category"] for card in cards}),
        "cards": cards,
    }
    OUTPUT.write_text(json.dumps(payload, indent=2, ensure_ascii=True) + "\n")
    print(f"Wrote {len(cards)} cards to {OUTPUT}")


if __name__ == "__main__":
    main()
