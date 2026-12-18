# Cornbread Alexios Simulator V4.2
# Persistent self-contained engine for the user's current deck.

from __future__ import annotations

import math
import random
from dataclasses import dataclass, field
from collections import Counter, defaultdict
from pathlib import Path
import pandas as pd

# Cornbread V4.0
# A reusable, stateful four-player Alexios simulator.
#
# It models:
# - a real shuffled 99-card library and London mulligans
# - four players, life totals, commander damage and poison
# - lands, mana rocks, Treasures and commander tax
# - Alexios changing controllers at each upkeep
# - individual Equipment objects and attachments
# - owner-controlled Equipment triggers versus abilities granted to Alexios
# - combat, blockers, goad pressure, removal, protection and re-equipping
# - draw/ramp/tutor/recursion effects and per-card observed contribution
#
# It is intentionally "stack-lite": opponents and combat are probabilistic agents,
# not full Commander decks. The file is structured so individual card handlers can
# be refined without rewriting the whole engine.

SEED = 20260727
GAMES = 10_000
MAX_TURNS = 10
rng = random.Random(SEED)

COMMANDER = "Alexios, Deimos of Kosmos"

DECK = [
    # Planeswalker
    "Jeska, Thrice Reborn",

    # Creatures (17)
    "Agitator Ant", "Armory Automaton", "Baeloth Barrityl, Entertainer",
    "Bladegraft Aspirant", "Bothersome Quasit", "Dwarven Mauler",
    "Fervent Champion", "Firion, Wild Rose Warrior", "Foundry Inspector",
    "Goblin Engineer", "Goblin Welder", "Godo, Bandit Warlord",
    "Imperial Recruiter", "Kazuul's Toll Collector",
    "Kediss, Emberclaw Familiar", "Puppet Master, String Puller",
    "Rograkh, Son of Rohgahh",

    # Artifacts (35)
    "Arcane Signet", "Beamtown Beatstick", "Blackblade Reforged",
    "Bloodthirsty Blade", "Brotherhood Regalia", "Champion's Helm",
    "Commander's Plate", "Darksteel Plate", "Excalibur, Sword of Eden",
    "Fellwar Stone", "Goldvein Pick", "Grafted Exoskeleton",
    "Hammer of Nazahn", "Helm of the Host", "Infiltration Lens",
    "Liquimetal Torque", "Mask of Memory", "Mind Stone", "Mirage Mirror",
    "Mithril Coat", "Mjölnir, Hammer of Thor", "Pip-Boy 3000",
    "Prying Blade", "Quietus Spike", "Rogue's Gloves", "Sol Ring",
    "Swiftfoot Boots", "Sword of Feast and Famine", "Sword of Fire and Ice",
    "Sword of Sinew and Steel", "Sword of the Animist",
    "Sword of Wealth and Power", "Thought Vessel", "Tome of Legends",
    "Trailblazer's Boots",

    # Enchantment
    "Shiny Impetus",

    # Sorceries (5)
    "Blasphemous Act", "Chandra's Ignition", "Coronation of Chaos",
    "Disrupt Decorum", "Vandalblast",

    # Instants (3)
    "Abrade", "Magnetic Theft", "Untimely Malfunction",

    # Lands (37)
    "Arena of Glory", "Buried Ruin", "Command Beacon", "Demolition Field",
    "Dwarven Mine", "Homeward Path", "Karn's Bastion", "Kher Keep",
    *["Mountain"] * 23,
    "Myriad Landscape", "Plaza of Heroes", "Rogue's Passage",
    "Shinka, the Bloodsoaked Keep", "Spinerock Knoll", "War Room",
]

assert len(DECK) == 99, len(DECK)

LANDS = {
    "Arena of Glory", "Buried Ruin", "Command Beacon", "Demolition Field",
    "Dwarven Mine", "Homeward Path", "Karn's Bastion", "Kher Keep", "Mountain",
    "Myriad Landscape", "Plaza of Heroes", "Rogue's Passage",
    "Shinka, the Bloodsoaked Keep", "Spinerock Knoll", "War Room",
}
RED_LANDS = {
    "Arena of Glory", "Dwarven Mine", "Kher Keep", "Mountain",
    "Plaza of Heroes", "Shinka, the Bloodsoaked Keep", "Spinerock Knoll",
}

# Mana values. Exact values matter for sequencing; card text is handled separately below.
MV = defaultdict(lambda: 3, {
    "Rograkh, Son of Rohgahh": 0,
    "Sol Ring": 1, "Goblin Welder": 1, "Fervent Champion": 1,
    "Prying Blade": 1, "Goldvein Pick": 2, "Blackblade Reforged": 2,
    "Bloodthirsty Blade": 2, "Arcane Signet": 2, "Fellwar Stone": 2,
    "Liquimetal Torque": 2, "Mind Stone": 2, "Thought Vessel": 2,
    "Swiftfoot Boots": 2, "Mask of Memory": 2, "Infiltration Lens": 1,
    "Abrade": 2, "Magnetic Theft": 1, "Untimely Malfunction": 2,
    "Kediss, Emberclaw Familiar": 2, "Bladegraft Aspirant": 3,
    "Bothersome Quasit": 3, "Dwarven Mauler": 3, "Firion, Wild Rose Warrior": 3,
    "Foundry Inspector": 3, "Goblin Engineer": 2, "Imperial Recruiter": 3,
    "Puppet Master, String Puller": 3, "Jeska, Thrice Reborn": 3,
    "Champion's Helm": 3, "Darksteel Plate": 3, "Brotherhood Regalia": 3,
    "Tome of Legends": 2, "Cursed Mirror": 3,
    "Agitator Ant": 3, "Brass Squire": 3,
    "Baeloth Barrityl, Entertainer": 5, "Godo, Bandit Warlord": 6,
    "Kazuul's Toll Collector": 3, "Armory Automaton": 3,
    "Hammer of Nazahn": 4, "Helm of the Host": 4,
    "Grafted Exoskeleton": 4, "Quietus Spike": 3,
    "Sword of Feast and Famine": 3, "Sword of Fire and Ice": 3,
    "Sword of Sinew and Steel": 3, "Sword of the Animist": 2,
    "Sword of Wealth and Power": 3, "Trailblazer's Boots": 2,
    "Excalibur, Sword of Eden": 12, "Mjölnir, Hammer of Thor": 4,
    "Pip-Boy 3000": 3, "Mirage Mirror": 3,
    "Shiny Impetus": 3, "Disrupt Decorum": 4,
    "Coronation of Chaos": 3, "Vandalblast": 1,
    "Blasphemous Act": 9, "Chandra's Ignition": 5,
})
MV["Cursed Mirror"] = 3  # not in current list, retained only for engine compatibility

ROCKS = {
    "Sol Ring": (1, 2, False),
    "Arcane Signet": (2, 1, True),
    "Fellwar Stone": (2, 1, True),
    "Liquimetal Torque": (2, 1, False),
    "Mind Stone": (2, 1, False),
    "Thought Vessel": (2, 1, False),
}

EQUIPMENT = {
    "Beamtown Beatstick", "Blackblade Reforged", "Bloodthirsty Blade",
    "Brotherhood Regalia", "Champion's Helm", "Commander's Plate",
    "Darksteel Plate", "Excalibur, Sword of Eden", "Goldvein Pick",
    "Grafted Exoskeleton", "Hammer of Nazahn", "Helm of the Host",
    "Infiltration Lens", "Mask of Memory", "Mithril Coat",
    "Mjölnir, Hammer of Thor", "Pip-Boy 3000", "Prying Blade",
    "Quietus Spike", "Rogue's Gloves", "Swiftfoot Boots",
    "Sword of Feast and Famine", "Sword of Fire and Ice",
    "Sword of Sinew and Steel", "Sword of the Animist",
    "Sword of Wealth and Power", "Trailblazer's Boots",
}

# Equip costs and simplified combat characteristics.
EQUIP_COST = defaultdict(lambda: 2, {
    "Beamtown Beatstick": 2, "Blackblade Reforged": 3, "Bloodthirsty Blade": 3,
    "Brotherhood Regalia": 2, "Champion's Helm": 1, "Commander's Plate": 3,
    "Darksteel Plate": 2, "Excalibur, Sword of Eden": 2, "Goldvein Pick": 1,
    "Grafted Exoskeleton": 2, "Hammer of Nazahn": 4, "Helm of the Host": 5,
    "Infiltration Lens": 1, "Mask of Memory": 1, "Mithril Coat": 3,
    "Mjölnir, Hammer of Thor": 3, "Pip-Boy 3000": 2, "Prying Blade": 2,
    "Quietus Spike": 3, "Rogue's Gloves": 2, "Swiftfoot Boots": 1,
    "Sword of Feast and Famine": 2, "Sword of Fire and Ice": 2,
    "Sword of Sinew and Steel": 2, "Sword of the Animist": 2,
    "Sword of Wealth and Power": 2, "Trailblazer's Boots": 2,
})

POWER_BONUS = defaultdict(int, {
    "Beamtown Beatstick": 1, "Blackblade Reforged": 5,
    "Brotherhood Regalia": 1, "Champion's Helm": 2,
    "Commander's Plate": 3, "Excalibur, Sword of Eden": 10,
    "Goldvein Pick": 1, "Grafted Exoskeleton": 2,
    "Hammer of Nazahn": 2, "Mithril Coat": 0,
    "Mjölnir, Hammer of Thor": 3, "Prying Blade": 1,
    "Quietus Spike": 1, "Swiftfoot Boots": 0,
    "Sword of Feast and Famine": 2, "Sword of Fire and Ice": 2,
    "Sword of Sinew and Steel": 2, "Sword of the Animist": 1,
    "Sword of Wealth and Power": 2, "Trailblazer's Boots": 0,
})

PROTECTION_EQ = {
    "Champion's Helm", "Commander's Plate", "Darksteel Plate",
    "Hammer of Nazahn", "Mithril Coat", "Swiftfoot Boots",
}
EVASION_EQ = {
    "Brotherhood Regalia", "Commander's Plate", "Trailblazer's Boots",
    "Sword of Feast and Famine", "Sword of Fire and Ice",
    "Sword of Sinew and Steel",
}
DRAW_EQ = {"Mask of Memory", "Rogue's Gloves", "Sword of Fire and Ice", "Infiltration Lens"}
TREASURE_OWNER_TRIGGER = {"Goldvein Pick", "Prying Blade", "Beamtown Beatstick"}
MANA_OWNER_TRIGGER = {"Sword of the Animist"}
INFECT_EQ = {"Grafted Exoskeleton"}
HALF_LIFE_EQ = {"Quietus Spike"}

GOAD_CARDS = {
    "Agitator Ant", "Baeloth Barrityl, Entertainer", "Bothersome Quasit",
    "Bloodthirsty Blade", "Shiny Impetus", "Disrupt Decorum",
    "Coronation of Chaos", "Puppet Master, String Puller",
}
DRAW_CARDS = {
    "Mask of Memory", "Rogue's Gloves", "Sword of Fire and Ice",
    "Infiltration Lens", "Tome of Legends", "War Room", "Mind Stone",
    "Pip-Boy 3000",
}
RECURSION_CARDS = {"Goblin Engineer", "Goblin Welder", "Buried Ruin"}
TUTOR_CARDS = {"Godo, Bandit Warlord", "Goblin Engineer", "Imperial Recruiter"}
FINISHERS = {
    "Blackblade Reforged", "Excalibur, Sword of Eden", "Grafted Exoskeleton",
    "Quietus Spike", "Jeska, Thrice Reborn", "Chandra's Ignition",
    "Kediss, Emberclaw Familiar", "Helm of the Host",
}
SUPPORT_CREATURES = {
    "Armory Automaton", "Bladegraft Aspirant", "Fervent Champion",
    "Firion, Wild Rose Warrior", "Foundry Inspector",
    "Kazuul's Toll Collector",
}

@dataclass
class Opponent:
    life: int = 40
    poison: int = 0
    commander_damage: int = 0
    board_power: float = 2.5
    creatures: int = 2
    alive: bool = True

@dataclass
class Metrics:
    alexios_cast_turn: int = 99
    alexios_casts: int = 0
    attacks: int = 0
    connections: int = 0
    commander_damage: int = 0
    regular_damage: int = 0
    poison: int = 0
    kills: int = 0
    treasures: int = 0
    cards_drawn: int = 0
    lands_ramped: int = 0
    removal_absorbed: int = 0
    alexios_removed: int = 0
    reequips: int = 0
    forced_attacks: int = 0
    goad_treasures: int = 0
    owner_trigger_events: int = 0
    granted_trigger_events: int = 0
    win: bool = False
    card_seen: Counter = field(default_factory=Counter)
    card_cast: Counter = field(default_factory=Counter)
    card_value: Counter = field(default_factory=Counter)
    card_dead: Counter = field(default_factory=Counter)

@dataclass
class Game:
    library: list[str]
    hand: list[str]
    graveyard: list[str] = field(default_factory=list)
    battlefield: set[str] = field(default_factory=set)
    lands: list[str] = field(default_factory=list)
    rocks: set[str] = field(default_factory=set)
    equipment_in_play: list[str] = field(default_factory=list)
    attached: list[str] = field(default_factory=list)
    treasure: int = 0
    alexios_on_field: bool = False
    alexios_controller: int = 0  # 0 is owner; 1-3 opponents
    alexios_counters: int = 0
    commander_tax: int = 0
    equipped_this_turn: bool = False
    opponents: list[Opponent] = field(default_factory=lambda: [Opponent(), Opponent(), Opponent()])
    metrics: Metrics = field(default_factory=Metrics)
    active_goad: int = 0
    turn: int = 0

def london_mulligan(deck: list[str]) -> tuple[list[str], list[str], int]:
    for mull in range(4):
        rng.shuffle(deck)
        seven = deck[:7]
        land_count = sum(c in LANDS for c in seven)
        ramp_count = sum(c in ROCKS for c in seven)
        keep = (2 <= land_count <= 4 and (land_count >= 3 or ramp_count >= 1)) or mull == 3
        if keep:
            hand = seven[:]
            for _ in range(mull):
                # Bottom the least useful early card.
                idx = max(
                    range(len(hand)),
                    key=lambda i: (
                        hand[i] not in LANDS,
                        hand[i] not in ROCKS,
                        MV[hand[i]],
                    ),
                )
                hand.pop(idx)
            return hand, deck[7:], mull
    raise RuntimeError("Mulligan loop failed")

def mana_available(g: Game) -> tuple[int, int]:
    total = len(g.lands) + sum(ROCKS[c][1] for c in g.rocks) + g.treasure
    red = sum(c in RED_LANDS for c in g.lands) + sum(1 for c in g.rocks if ROCKS[c][2]) + g.treasure
    return total, red

def spend(g: Game, amount: int, red_needed: int = 0) -> bool:
    total, red = mana_available(g)
    if total < amount or red < red_needed:
        return False
    # Abstract tapping: Treasures are spent only if permanent sources are insufficient.
    permanent = len(g.lands) + sum(ROCKS[c][1] for c in g.rocks)
    use_treasure = max(0, amount - permanent)
    g.treasure -= min(g.treasure, use_treasure)
    # Temporary spent mana is tracked by a turn-local pool elsewhere.
    return True

def draw(g: Game, n: int, source: str | None = None):
    for _ in range(n):
        if g.library:
            c = g.library.pop(0)
            g.hand.append(c)
            g.metrics.card_seen[c] += 1
            g.metrics.cards_drawn += 1
            if source:
                g.metrics.card_value[source] += 1.0

def choose_land(g: Game) -> str | None:
    candidates = [c for c in g.hand if c in LANDS]
    if not candidates:
        return None
    have_red = any(c in RED_LANDS for c in g.lands)
    if not have_red:
        red = next((c for c in candidates if c in RED_LANDS), None)
        if red:
            return red
    # Utility lands after red is secured.
    priority = ["Arena of Glory", "War Room", "Homeward Path", "Rogue's Passage", "Buried Ruin"]
    for p in priority:
        if p in candidates:
            return p
    return candidates[0]

def cast_card(g: Game, card: str, mana_pool: int) -> int:
    cost = MV[card]
    if "Foundry Inspector" in g.battlefield and card in EQUIPMENT:
        cost = max(0, cost - 1)
    if mana_pool < cost:
        return mana_pool
    if card not in g.hand:
        return mana_pool

    g.hand.remove(card)
    mana_pool -= cost
    g.metrics.card_cast[card] += 1

    if card in ROCKS:
        g.rocks.add(card)
        g.battlefield.add(card)
        g.metrics.card_value[card] += 0.7
        return mana_pool

    if card in EQUIPMENT:
        g.equipment_in_play.append(card)
        g.battlefield.add(card)
        g.metrics.card_value[card] += 0.3

        # Firion copies nontoken Equipment. The token is sacrificed at next upkeep;
        # model it as one-turn duplicate value and a possible immediate attachment.
        if "Firion, Wild Rose Warrior" in g.battlefield:
            g.metrics.card_value["Firion, Wild Rose Warrior"] += 0.8
            g.metrics.card_value[card] += 0.4

        # Hammer automatically attaches Equipment entering under owner's control.
        if g.alexios_on_field and "Hammer of Nazahn" in g.battlefield:
            if card not in g.attached:
                g.attached.append(card)
                g.metrics.card_value["Hammer of Nazahn"] += 0.7
        # Mithril Coat has flash and auto-attaches to a legendary creature.
        if card == "Mithril Coat" and g.alexios_on_field and card not in g.attached:
            g.attached.append(card)
            g.metrics.card_value[card] += 1.0
        return mana_pool

    g.battlefield.add(card)

    if card == "Godo, Bandit Warlord":
        choices = [c for c in g.library if c in EQUIPMENT]
        if choices:
            # Prefer a closer based on board state.
            priority = [
                "Grafted Exoskeleton", "Excalibur, Sword of Eden",
                "Hammer of Nazahn", "Sword of Feast and Famine",
                "Mask of Memory",
            ]
            target = next((c for c in priority if c in choices), choices[0])
            g.library.remove(target)
            g.equipment_in_play.append(target)
            g.battlefield.add(target)
            g.metrics.card_seen[target] += 1
            g.metrics.card_value[card] += 2.0
            if g.alexios_on_field and "Hammer of Nazahn" in g.battlefield:
                g.attached.append(target)

    elif card == "Goblin Engineer":
        choices = [c for c in g.library if c in EQUIPMENT]
        if choices:
            target = max(choices, key=lambda c: MV[c])
            g.library.remove(target)
            g.graveyard.append(target)
            g.metrics.card_value[card] += 0.8

    elif card == "Imperial Recruiter":
        choices = [c for c in g.library if c in SUPPORT_CREATURES or c in {"Kediss, Emberclaw Familiar", "Goblin Engineer"}]
        if choices:
            priority = ["Firion, Wild Rose Warrior", "Goblin Engineer", "Kediss, Emberclaw Familiar", "Fervent Champion"]
            target = next((c for c in priority if c in choices), choices[0])
            g.library.remove(target)
            g.hand.append(target)
            g.metrics.card_seen[target] += 1
            g.metrics.card_value[card] += 1.2

    elif card == "Disrupt Decorum":
        g.active_goad += 6
        g.metrics.forced_attacks += 6
        g.metrics.card_value[card] += 2.0

    elif card == "Coronation of Chaos":
        g.active_goad += 3
        g.metrics.forced_attacks += 3
        g.metrics.card_value[card] += 1.2

    elif card == "Blasphemous Act":
        # Clear opposing creature pressure and most support creatures.
        for o in g.opponents:
            o.creatures = max(0, o.creatures - 3)
            o.board_power = max(1.0, o.board_power - 1.0)
        lost = [c for c in g.battlefield if c not in EQUIPMENT and c not in ROCKS and c not in LANDS]
        for c in lost:
            if c not in {"Darksteel Plate"}:
                g.battlefield.discard(c)
                g.graveyard.append(c)
        if g.alexios_on_field and not any(c in g.attached for c in {"Darksteel Plate", "Mithril Coat", "Hammer of Nazahn"}):
            remove_alexios(g)
        g.metrics.card_value[card] += 1.5

    elif card == "Vandalblast":
        # Abstract one relevant artifact removed.
        g.metrics.card_value[card] += 0.8

    elif card == "Chandra's Ignition":
        if g.alexios_on_field:
            power = alexios_power(g)
            for o in g.opponents:
                if o.alive:
                    o.life -= power
                    g.metrics.regular_damage += power
            g.metrics.card_value[card] += power / 5

    elif card == "Shiny Impetus":
        g.active_goad += 2
        g.metrics.card_value[card] += 0.8

    elif card == "Puppet Master, String Puller":
        g.active_goad += 1

    return mana_pool

def remove_alexios(g: Game):
    if not g.alexios_on_field:
        return
    g.alexios_on_field = False
    g.alexios_controller = 0
    g.commander_tax += 2
    g.metrics.alexios_removed += 1
    # Equipment remain under the owner's control and become unattached.
    g.attached.clear()

def alexios_power(g: Game) -> int:
    p = 4 + g.alexios_counters
    for e in g.attached:
        if e == "Blackblade Reforged":
            p += max(1, len(g.lands))
        else:
            p += POWER_BONUS[e]
    if "Jeska, Thrice Reborn" in g.battlefield:
        # Jeska is treated as a once-per-owner-turn triple-damage amplifier,
        # not permanent power.
        pass
    return max(1, p)

def has_protection(g: Game) -> bool:
    return any(e in PROTECTION_EQ for e in g.attached)

def has_evasion(g: Game) -> bool:
    return any(e in EVASION_EQ for e in g.attached) or "Rogue's Passage" in g.lands

def equip_phase(g: Game, mana_pool: int) -> int:
    if not g.alexios_on_field:
        return mana_pool

    unattached = [e for e in g.equipment_in_play if e not in g.attached]
    if not unattached:
        return mana_pool

    # Rank by current tactical need.
    def equip_score(e: str) -> float:
        score = POWER_BONUS[e]
        if e in PROTECTION_EQ and not has_protection(g):
            score += 7
        if e in EVASION_EQ and not has_evasion(g):
            score += 5
        if e in DRAW_EQ:
            score += 3
        if e in INFECT_EQ:
            score += 8
        if e in HALF_LIFE_EQ:
            score += 5
        if e in TREASURE_OWNER_TRIGGER or e in MANA_OWNER_TRIGGER:
            score += 2
        return score / max(1, EQUIP_COST[e])

    for e in sorted(unattached, key=equip_score, reverse=True):
        cost = EQUIP_COST[e]
        # Alternate attachment engines.
        if "Kazuul's Toll Collector" in g.battlefield:
            cost = 0
        elif "Fervent Champion" in g.battlefield:
            cost = max(0, cost - 3)
        elif "Brass Squire" in g.battlefield and not g.equipped_this_turn:
            cost = 0
        elif e == "Blackblade Reforged" and g.alexios_on_field:
            cost = 3

        if mana_pool >= cost:
            mana_pool -= cost
            g.attached.append(e)
            g.equipped_this_turn = True
            g.metrics.reequips += 1
            g.metrics.card_value[e] += 0.5
            if "Brass Squire" in g.battlefield and cost == 0:
                g.metrics.card_value["Brass Squire"] += 0.5
    return mana_pool

def resolve_owner_triggers(g: Game, connected: bool):
    if not connected:
        return
    for e in g.attached:
        if e in TREASURE_OWNER_TRIGGER:
            g.treasure += 1
            g.metrics.treasures += 1
            g.metrics.owner_trigger_events += 1
            g.metrics.card_value[e] += 1.0
        if e in MANA_OWNER_TRIGGER and g.library:
            land = next((c for c in g.library if c == "Mountain"), None)
            if land:
                g.library.remove(land)
                g.lands.append(land)
                g.metrics.lands_ramped += 1
                g.metrics.owner_trigger_events += 1
                g.metrics.card_value[e] += 1.2
        if e == "Mask of Memory":
            draw(g, 2, e)
            if g.hand:
                discard = max(g.hand, key=lambda c: (c in LANDS and len(g.lands) >= 5, MV[c]))
                g.hand.remove(discard)
                g.graveyard.append(discard)
        elif e == "Rogue's Gloves":
            draw(g, 1, e)
        elif e == "Sword of Fire and Ice":
            draw(g, 1, e)
            target = next((o for o in g.opponents if o.alive), None)
            if target:
                target.life -= 2
                g.metrics.regular_damage += 2
                g.metrics.card_value[e] += 0.7
        elif e == "Sword of Feast and Famine":
            # Untap lands: represented as Treasures usable by the owner.
            bonus = min(5, len(g.lands))
            g.treasure += bonus
            g.metrics.treasures += bonus
            g.metrics.card_value[e] += bonus * 0.35

def combat(g: Game, controller: int):
    if not g.alexios_on_field:
        return
    alive_targets = [i for i, o in enumerate(g.opponents) if o.alive and (i + 1) != controller]
    if controller == 0:
        alive_targets = [i for i, o in enumerate(g.opponents) if o.alive]
    if not alive_targets:
        return

    g.metrics.attacks += 1
    power = alexios_power(g)

    # Rational target: lowest effective life, except Alexios cannot attack owner.
    target_idx = min(
        alive_targets,
        key=lambda i: min(g.opponents[i].life, 21 - g.opponents[i].commander_damage),
    )
    target = g.opponents[target_idx]

    evasion = has_evasion(g)
    block_chance = min(0.78, 0.18 + 0.10 * target.creatures + 0.04 * target.board_power)
    if evasion:
        block_chance *= 0.28
    blocked = rng.random() < block_chance

    # Removal before damage. Protection reduces but does not erase exile/wipe risk.
    base_removal = 0.055 + 0.012 * max(0, power - 6)
    if has_protection(g):
        base_removal *= 0.32
    if rng.random() < min(0.28, base_removal):
        if has_protection(g) and rng.random() < 0.55:
            g.metrics.removal_absorbed += 1
            for e in g.attached:
                if e in PROTECTION_EQ:
                    g.metrics.card_value[e] += 1.0
        else:
            remove_alexios(g)
            return

    if blocked:
        # Trample pushes some damage through.
        damage = max(0, power - int(target.board_power + rng.randint(1, 4)))
        if "Infiltration Lens" in g.attached:
            draw(g, 2, "Infiltration Lens")
        # Occasional lethal combat to Alexios without indestructible.
        if damage == 0 and not has_protection(g) and rng.random() < 0.18:
            remove_alexios(g)
            return
    else:
        damage = power

    if damage <= 0:
        return

    g.metrics.connections += 1
    jeska_multiplier = 3 if controller == 0 and "Jeska, Thrice Reborn" in g.battlefield else 1
    damage *= jeska_multiplier

    if any(e in INFECT_EQ for e in g.attached):
        target.poison += damage
        g.metrics.poison += damage
        g.metrics.granted_trigger_events += 1
        for e in INFECT_EQ.intersection(g.attached):
            g.metrics.card_value[e] += damage / 3
    else:
        target.life -= damage
        target.commander_damage += damage
        g.metrics.commander_damage += damage
        g.metrics.granted_trigger_events += 1

    if any(e in HALF_LIFE_EQ for e in g.attached) and target.life > 0:
        lost = target.life // 2
        target.life -= lost
        for e in HALF_LIFE_EQ.intersection(g.attached):
            g.metrics.card_value[e] += lost / 4

    # Kediss damages the other opponents when Alexios hits.
    if "Kediss, Emberclaw Familiar" in g.battlefield:
        for i, o in enumerate(g.opponents):
            if i != target_idx and o.alive:
                o.life -= damage
                g.metrics.regular_damage += damage
        g.metrics.card_value["Kediss, Emberclaw Familiar"] += damage / 4

    resolve_owner_triggers(g, True)

    if target.life <= 0 or target.poison >= 10 or target.commander_damage >= 21:
        target.alive = False
        g.metrics.kills += 1

def opponent_world(g: Game):
    # Opponents develop boards.
    for o in g.opponents:
        if o.alive:
            if rng.random() < 0.58:
                o.creatures += 1
                o.board_power = min(8.0, o.board_power + rng.uniform(0.15, 0.65))

    # Goaded combat sends damage around the table and can generate Puppet/Baeloth value.
    if g.active_goad > 0:
        attacks = min(g.active_goad, sum(o.creatures for o in g.opponents if o.alive))
        g.metrics.forced_attacks += attacks
        deaths = sum(rng.random() < 0.20 for _ in range(attacks))
        if "Baeloth Barrityl, Entertainer" in g.battlefield:
            g.treasure += deaths
            g.metrics.treasures += deaths
            g.metrics.goad_treasures += deaths
            g.metrics.card_value["Baeloth Barrityl, Entertainer"] += deaths
        if "Puppet Master, String Puller" in g.battlefield:
            hits = sum(rng.random() < 0.55 for _ in range(attacks))
            treasure = min(1, hits)  # one-or-more trigger approximation per combat
            g.treasure += treasure
            g.metrics.treasures += treasure
            g.metrics.goad_treasures += treasure
            g.metrics.card_value["Puppet Master, String Puller"] += treasure
        g.active_goad = max(0, g.active_goad - 2)

def simulate_game(seed_offset: int) -> Metrics:
    local = random.Random(SEED + seed_offset)
    global rng
    old_rng = rng
    rng = local
    try:
        deck = DECK[:]
        hand, library, _ = london_mulligan(deck)
        g = Game(library=library, hand=hand)
        for c in hand:
            g.metrics.card_seen[c] += 1

        for turn in range(1, MAX_TURNS + 1):
            g.turn = turn
            g.equipped_this_turn = False
            if turn > 1:
                draw(g, 1)

            land = choose_land(g)
            if land:
                g.hand.remove(land)
                g.lands.append(land)

            # At the owner's upkeep Alexios passes to the next living opponent.
            if g.alexios_on_field:
                living = [i + 1 for i, o in enumerate(g.opponents) if o.alive]
                if living:
                    if g.alexios_controller == 0:
                        g.alexios_controller = living[0]
                    else:
                        pos = living.index(g.alexios_controller) if g.alexios_controller in living else -1
                        g.alexios_controller = living[(pos + 1) % len(living)]

            total, red = mana_available(g)
            mana_pool = total

            # Cast Alexios first when possible.
            commander_cost = 4 + g.commander_tax
            if not g.alexios_on_field and mana_pool >= commander_cost and red >= 1:
                mana_pool -= commander_cost
                g.alexios_on_field = True
                g.alexios_controller = 0
                g.metrics.alexios_casts += 1
                if g.metrics.alexios_cast_turn == 99:
                    g.metrics.alexios_cast_turn = turn

            # Ramp first, then durable engines, then equipment/finishers.
            priorities = []
            for c in g.hand:
                score = 0.0
                if c in ROCKS:
                    score += 100 - MV[c]
                if c in {"Goblin Engineer", "Goblin Welder", "Firion, Wild Rose Warrior", "Foundry Inspector"}:
                    score += 70
                if c in PROTECTION_EQ and not has_protection(g):
                    score += 60
                if c in DRAW_CARDS:
                    score += 45
                if c in GOAD_CARDS:
                    score += 30
                if c in EQUIPMENT:
                    score += 25 + POWER_BONUS[c]
                if c in FINISHERS:
                    score += 20
                if c in {"Blasphemous Act", "Vandalblast", "Abrade", "Untimely Malfunction"}:
                    score += 10
                priorities.append((score, c))

            for _, c in sorted(priorities, reverse=True):
                if c not in g.hand:
                    continue
                cost = MV[c] - (1 if "Foundry Inspector" in g.battlefield and c in EQUIPMENT else 0)
                cost = max(0, cost)
                if mana_pool >= cost:
                    mana_pool = cast_card(g, c, mana_pool)

            mana_pool = equip_phase(g, mana_pool)

            # Owner combat if Alexios has just been cast, then each opponent's combat.
            # Alexios has haste only when Firion is present and equipped; otherwise newly
            # cast Alexios waits until later combats.
            if g.alexios_on_field:
                combat(g, g.alexios_controller)

            opponent_world(g)

            # War Room activation when mana is spare and hand is low.
            if "War Room" in g.lands and len(g.hand) <= 3 and mana_pool >= 3:
                draw(g, 1, "War Room")

            # Buried Ruin recovery.
            if "Buried Ruin" in g.lands and g.graveyard and rng.random() < 0.18:
                artifacts = [c for c in g.graveyard if c in EQUIPMENT or c in ROCKS]
                if artifacts:
                    target = max(artifacts, key=lambda c: MV[c])
                    g.graveyard.remove(target)
                    g.hand.append(target)
                    g.metrics.card_value["Buried Ruin"] += 1.0

            # Win if all three opponents are dead.
            if all(not o.alive for o in g.opponents):
                g.metrics.win = True
                break

        # Mark cards seen but never cast as dead-ish draws, weighted by game length.
        for c, n in g.metrics.card_seen.items():
            if c not in LANDS and g.metrics.card_cast[c] == 0:
                g.metrics.card_dead[c] += n

        return g.metrics
    finally:
        rng = old_rng



from dataclasses import dataclass, field
from collections import Counter, defaultdict
import random, math
import pandas as pd
from pathlib import Path

# Cornbread V4.1
# This rerun adds explicit removal-source attribution and a transparent per-card
# performance ranking. Removal frequencies are generated by the simulator's
# opponent model, not claimed as universal Commander-metagame frequencies.

V41_GAMES = 10_000
V41_MAX_TURNS = 10
V41_SEED = 20260728

# Opponent interaction mix used by the model whenever a table has an answer.
# These weights can be adjusted later to match a known playgroup.
REMOVAL_MIX = {
    "targeted_destroy": 0.29,
    "targeted_exile": 0.22,
    "bounce": 0.13,
    "blink": 0.05,
    "sacrifice": 0.10,
    "damage_spell": 0.08,
    "board_wipe_destroy": 0.08,
    "board_wipe_exile": 0.05,
}
assert abs(sum(REMOVAL_MIX.values()) - 1.0) < 1e-9

@dataclass
class V41Metrics:
    alexios_cast_turn: int = 99
    alexios_casts: int = 0
    attacks: int = 0
    connections: int = 0
    commander_damage: int = 0
    regular_damage: int = 0
    poison: int = 0
    kills: int = 0
    treasures: int = 0
    cards_drawn: int = 0
    lands_ramped: int = 0
    alexios_removed: int = 0
    removal_sources: Counter = field(default_factory=Counter)
    removal_attempts: Counter = field(default_factory=Counter)
    protection_saves: Counter = field(default_factory=Counter)
    equipment_stripped: Counter = field(default_factory=Counter)
    reequips: int = 0
    forced_attacks: int = 0
    goad_treasures: int = 0
    owner_trigger_events: int = 0
    granted_trigger_events: int = 0
    win: bool = False

    # Per-card telemetry
    card_seen: Counter = field(default_factory=Counter)
    card_cast: Counter = field(default_factory=Counter)
    card_turns_in_hand: Counter = field(default_factory=Counter)
    card_value: Counter = field(default_factory=Counter)
    card_damage: Counter = field(default_factory=Counter)
    card_draw: Counter = field(default_factory=Counter)
    card_mana: Counter = field(default_factory=Counter)
    card_protection: Counter = field(default_factory=Counter)
    card_attacks: Counter = field(default_factory=Counter)
    card_dead: Counter = field(default_factory=Counter)

@dataclass
class V41Game:
    library: list[str]
    hand: list[str]
    graveyard: list[str] = field(default_factory=list)
    battlefield: set[str] = field(default_factory=set)
    lands: list[str] = field(default_factory=list)
    rocks: set[str] = field(default_factory=set)
    equipment_in_play: list[str] = field(default_factory=list)
    attached: list[str] = field(default_factory=list)
    treasure: int = 0
    alexios_on_field: bool = False
    alexios_controller: int = 0
    alexios_counters: int = 0
    commander_tax: int = 0
    equipped_this_turn: bool = False
    opponents: list = field(default_factory=lambda: [Opponent(), Opponent(), Opponent()])
    metrics: V41Metrics = field(default_factory=V41Metrics)
    active_goad: int = 0
    turn: int = 0
    cast_this_turn: bool = False

def v41_draw(g, n, source=None):
    for _ in range(n):
        if not g.library:
            return
        c = g.library.pop(0)
        g.hand.append(c)
        g.metrics.card_seen[c] += 1
        g.metrics.cards_drawn += 1
        if source:
            g.metrics.card_draw[source] += 1
            g.metrics.card_value[source] += 1.0

def v41_choose_land(g):
    candidates = [c for c in g.hand if c in LANDS]
    if not candidates:
        return None
    if not any(c in RED_LANDS for c in g.lands):
        red = next((c for c in candidates if c in RED_LANDS), None)
        if red:
            return red
    for p in ["Arena of Glory", "War Room", "Homeward Path", "Rogue's Passage", "Buried Ruin"]:
        if p in candidates:
            return p
    return candidates[0]

def v41_power(g):
    p = 4 + g.alexios_counters
    for e in g.attached:
        p += len(g.lands) if e == "Blackblade Reforged" else POWER_BONUS[e]
    return max(1, p)

def v41_has_indestructible(g):
    return any(e in g.attached for e in {"Darksteel Plate", "Hammer of Nazahn", "Mithril Coat"})

def v41_has_hexproofish(g):
    return any(e in g.attached for e in {"Champion's Helm", "Swiftfoot Boots", "Commander's Plate"})

def v41_has_protection(g):
    return v41_has_indestructible(g) or v41_has_hexproofish(g)

def v41_has_evasion(g):
    return any(e in EVASION_EQ for e in g.attached) or "Rogue's Passage" in g.lands

def v41_detach_all(g, source):
    if g.attached:
        g.metrics.equipment_stripped[source] += len(g.attached)
    g.attached.clear()

def v41_remove_alexios(g, source, goes_to_command=True):
    if not g.alexios_on_field:
        return
    g.alexios_on_field = False
    g.alexios_controller = 0
    g.metrics.alexios_removed += 1
    g.metrics.removal_sources[source] += 1
    v41_detach_all(g, source)
    if goes_to_command:
        g.commander_tax += 2

def v41_attempt_removal(g, source):
    """Return True when Alexios actually leaves."""
    g.metrics.removal_attempts[source] += 1

    prevented = False
    savior = None

    # What each defensive family answers.
    if source in {"targeted_destroy", "damage_spell"}:
        if v41_has_hexproofish(g) or v41_has_indestructible(g):
            prevented = True
    elif source == "targeted_exile":
        if v41_has_hexproofish(g):
            prevented = True
    elif source in {"bounce", "blink"}:
        if v41_has_hexproofish(g):
            prevented = True
    elif source == "board_wipe_destroy":
        if v41_has_indestructible(g):
            prevented = True
    elif source in {"sacrifice", "board_wipe_exile"}:
        prevented = False

    if prevented:
        g.metrics.protection_saves[source] += 1
        for e in g.attached:
            if e in PROTECTION_EQ:
                g.metrics.card_protection[e] += 1
                g.metrics.card_value[e] += 2.0
        return False

    # Blink returns Alexios as a new object under owner's control. It strips all
    # Equipment but does not increase commander tax.
    if source == "blink":
        g.metrics.removal_sources[source] += 1
        g.metrics.alexios_removed += 1
        v41_detach_all(g, source)
        g.alexios_controller = 0
        g.alexios_counters = 0
        return True

    # Bounce is assumed to be redirected to command zone most of the time.
    v41_remove_alexios(g, source, goes_to_command=True)
    return True

def v41_pick_removal_source(rng):
    x = rng.random()
    acc = 0.0
    for source, w in REMOVAL_MIX.items():
        acc += w
        if x <= acc:
            return source
    return "targeted_destroy"

def v41_cast_card(g, card, mana_pool):
    cost = MV[card]
    if "Foundry Inspector" in g.battlefield and card in EQUIPMENT:
        cost = max(0, cost - 1)
    if mana_pool < cost or card not in g.hand:
        return mana_pool

    g.hand.remove(card)
    mana_pool -= cost
    g.metrics.card_cast[card] += 1

    if card in ROCKS:
        g.rocks.add(card)
        g.battlefield.add(card)
        produced = ROCKS[card][1]
        g.metrics.card_mana[card] += produced
        g.metrics.card_value[card] += 0.8 + 0.2 * produced
        return mana_pool

    if card in EQUIPMENT:
        g.equipment_in_play.append(card)
        g.battlefield.add(card)
        g.metrics.card_value[card] += 0.25

        if "Firion, Wild Rose Warrior" in g.battlefield:
            g.metrics.card_value["Firion, Wild Rose Warrior"] += 0.7
            g.metrics.card_value[card] += 0.35

        if g.alexios_on_field and "Hammer of Nazahn" in g.battlefield and card not in g.attached:
            g.attached.append(card)
            g.metrics.card_value["Hammer of Nazahn"] += 0.8
        if card == "Mithril Coat" and g.alexios_on_field and card not in g.attached:
            g.attached.append(card)
            g.metrics.card_value[card] += 1.0
        return mana_pool

    g.battlefield.add(card)

    if card == "Godo, Bandit Warlord":
        choices = [c for c in g.library if c in EQUIPMENT]
        if choices:
            priority = ["Grafted Exoskeleton", "Excalibur, Sword of Eden", "Hammer of Nazahn",
                        "Sword of Feast and Famine", "Mask of Memory"]
            target = next((c for c in priority if c in choices), choices[0])
            g.library.remove(target)
            g.equipment_in_play.append(target)
            g.battlefield.add(target)
            g.metrics.card_seen[target] += 1
            g.metrics.card_value[card] += 2.2

    elif card == "Goblin Engineer":
        choices = [c for c in g.library if c in EQUIPMENT]
        if choices:
            target = max(choices, key=lambda c: MV[c])
            g.library.remove(target)
            g.graveyard.append(target)
            g.metrics.card_value[card] += 0.8

    elif card == "Imperial Recruiter":
        choices = [c for c in g.library if c in SUPPORT_CREATURES or c in {"Kediss, Emberclaw Familiar", "Goblin Engineer"}]
        if choices:
            priority = ["Firion, Wild Rose Warrior", "Goblin Engineer", "Kediss, Emberclaw Familiar", "Fervent Champion"]
            target = next((c for c in priority if c in choices), choices[0])
            g.library.remove(target)
            g.hand.append(target)
            g.metrics.card_seen[target] += 1
            g.metrics.card_value[card] += 1.3

    elif card == "Disrupt Decorum":
        g.active_goad += 6
        g.metrics.card_value[card] += 2.0
    elif card == "Coronation of Chaos":
        g.active_goad += 3
        g.metrics.card_value[card] += 1.2
    elif card == "Shiny Impetus":
        g.active_goad += 2
        g.metrics.card_value[card] += 0.8
    elif card == "Puppet Master, String Puller":
        g.active_goad += 1
        g.metrics.card_value[card] += 0.4
    elif card == "Blasphemous Act":
        for o in g.opponents:
            o.creatures = max(0, o.creatures - 3)
            o.board_power = max(1.0, o.board_power - 1.0)
        if g.alexios_on_field and not v41_has_indestructible(g):
            v41_remove_alexios(g, "own_blasphemous_act", goes_to_command=True)
        g.metrics.card_value[card] += 1.4
    elif card == "Chandra's Ignition" and g.alexios_on_field:
        power = v41_power(g)
        for o in g.opponents:
            if o.alive:
                o.life -= power
                g.metrics.regular_damage += power
        g.metrics.card_damage[card] += power * sum(o.alive for o in g.opponents)
        g.metrics.card_value[card] += power / 4
    elif card in {"Vandalblast", "Abrade", "Untimely Malfunction"}:
        g.metrics.card_value[card] += 0.9
    elif card == "Jeska, Thrice Reborn":
        g.metrics.card_value[card] += 0.5
    elif card == "Agitator Ant":
        g.active_goad += 1
    elif card == "Baeloth Barrityl, Entertainer":
        g.active_goad += 2
    elif card == "Bothersome Quasit":
        g.active_goad += 1

    return mana_pool

def v41_equip_phase(g, mana_pool):
    if not g.alexios_on_field:
        return mana_pool
    unattached = [e for e in g.equipment_in_play if e not in g.attached]

    def score(e):
        s = POWER_BONUS[e]
        if e in PROTECTION_EQ and not v41_has_protection(g): s += 8
        if e in EVASION_EQ and not v41_has_evasion(g): s += 5
        if e in DRAW_EQ: s += 3
        if e in INFECT_EQ: s += 9
        if e in HALF_LIFE_EQ: s += 5
        if e in TREASURE_OWNER_TRIGGER or e in MANA_OWNER_TRIGGER: s += 2
        return s / max(1, EQUIP_COST[e])

    for e in sorted(unattached, key=score, reverse=True):
        cost = EQUIP_COST[e]
        free_source = None
        if "Kazuul's Toll Collector" in g.battlefield:
            cost, free_source = 0, "Kazuul's Toll Collector"
        elif "Fervent Champion" in g.battlefield:
            cost = max(0, cost - 3)
            free_source = "Fervent Champion"
        elif "Brass Squire" in g.battlefield and not g.equipped_this_turn:
            cost, free_source = 0, "Brass Squire"
        if mana_pool >= cost:
            mana_pool -= cost
            g.attached.append(e)
            g.equipped_this_turn = True
            g.metrics.reequips += 1
            g.metrics.card_value[e] += 0.45
            if free_source:
                g.metrics.card_value[free_source] += 0.5
    return mana_pool

def v41_owner_triggers(g, connected):
    if not connected:
        return
    for e in list(g.attached):
        if e in TREASURE_OWNER_TRIGGER:
            g.treasure += 1
            g.metrics.treasures += 1
            g.metrics.card_mana[e] += 1
            g.metrics.card_value[e] += 1.0
        if e in MANA_OWNER_TRIGGER:
            land = next((c for c in g.library if c == "Mountain"), None)
            if land:
                g.library.remove(land)
                g.lands.append(land)
                g.metrics.lands_ramped += 1
                g.metrics.card_mana[e] += 1
                g.metrics.card_value[e] += 1.2
        if e == "Mask of Memory":
            v41_draw(g, 2, e)
            if g.hand:
                discard = max(g.hand, key=lambda c: (c in LANDS and len(g.lands) >= 5, MV[c]))
                g.hand.remove(discard)
                g.graveyard.append(discard)
        elif e == "Rogue's Gloves":
            v41_draw(g, 1, e)
        elif e == "Sword of Fire and Ice":
            v41_draw(g, 1, e)
            target = next((o for o in g.opponents if o.alive), None)
            if target:
                target.life -= 2
                g.metrics.card_damage[e] += 2
                g.metrics.card_value[e] += 0.7
        elif e == "Sword of Feast and Famine":
            bonus = min(5, len(g.lands))
            g.treasure += bonus
            g.metrics.treasures += bonus
            g.metrics.card_mana[e] += bonus
            g.metrics.card_value[e] += bonus * 0.35

def v41_combat(g, controller, rng):
    if not g.alexios_on_field:
        return
    alive_targets = [i for i, o in enumerate(g.opponents) if o.alive and (controller == 0 or i + 1 != controller)]
    if not alive_targets:
        return

    g.metrics.attacks += 1
    for e in g.attached:
        g.metrics.card_attacks[e] += 1

    power = v41_power(g)
    target_idx = min(alive_targets, key=lambda i: min(g.opponents[i].life, 21 - g.opponents[i].commander_damage))
    target = g.opponents[target_idx]

    # The table becomes increasingly likely to have an answer as Alexios grows.
    answer_chance = min(0.30, 0.035 + 0.013 * max(0, power - 4) + 0.012 * len(g.attached))
    if any(e in INFECT_EQ for e in g.attached):
        answer_chance += 0.08
    if rng.random() < answer_chance:
        source = v41_pick_removal_source(rng)
        if v41_attempt_removal(g, source):
            return

    block_chance = min(0.80, 0.18 + 0.10 * target.creatures + 0.04 * target.board_power)
    if v41_has_evasion(g):
        block_chance *= 0.28
    blocked = rng.random() < block_chance

    if blocked:
        damage = max(0, power - int(target.board_power + rng.randint(1, 4)))
        if "Infiltration Lens" in g.attached:
            v41_draw(g, 2, "Infiltration Lens")
        if damage == 0 and rng.random() < 0.18:
            # Combat damage is stopped by indestructible, but not by hexproof.
            if v41_has_indestructible(g):
                g.metrics.protection_saves["combat_damage"] += 1
                for e in g.attached:
                    if e in {"Darksteel Plate", "Hammer of Nazahn", "Mithril Coat"}:
                        g.metrics.card_protection[e] += 1
                        g.metrics.card_value[e] += 1.5
            else:
                g.metrics.removal_attempts["combat_damage"] += 1
                v41_remove_alexios(g, "combat_damage", goes_to_command=True)
                return
    else:
        damage = power

    if damage <= 0:
        return

    g.metrics.connections += 1
    mult = 3 if controller == 0 and "Jeska, Thrice Reborn" in g.battlefield else 1
    damage *= mult

    if "Grafted Exoskeleton" in g.attached:
        target.poison += damage
        g.metrics.poison += damage
        g.metrics.card_damage["Grafted Exoskeleton"] += damage
        g.metrics.card_value["Grafted Exoskeleton"] += damage / 3
    else:
        target.life -= damage
        target.commander_damage += damage
        g.metrics.commander_damage += damage
        # Attribute bonus damage from Equipment, conservatively capped at total.
        bonus_total = max(0, power - 4 - g.alexios_counters)
        if bonus_total:
            for e in g.attached:
                b = len(g.lands) if e == "Blackblade Reforged" else POWER_BONUS[e]
                share = damage * (b / bonus_total) if bonus_total else 0
                g.metrics.card_damage[e] += share
                g.metrics.card_value[e] += share / 8

    if "Quietus Spike" in g.attached and target.life > 0:
        lost = target.life // 2
        target.life -= lost
        g.metrics.card_damage["Quietus Spike"] += lost
        g.metrics.card_value["Quietus Spike"] += lost / 4

    if "Kediss, Emberclaw Familiar" in g.battlefield:
        for i, o in enumerate(g.opponents):
            if i != target_idx and o.alive:
                o.life -= damage
                g.metrics.regular_damage += damage
                g.metrics.card_damage["Kediss, Emberclaw Familiar"] += damage
        g.metrics.card_value["Kediss, Emberclaw Familiar"] += damage / 4

    v41_owner_triggers(g, True)

    if target.life <= 0 or target.poison >= 10 or target.commander_damage >= 21:
        target.alive = False
        g.metrics.kills += 1

def v41_opponent_world(g, rng):
    for o in g.opponents:
        if o.alive and rng.random() < 0.58:
            o.creatures += 1
            o.board_power = min(8.0, o.board_power + rng.uniform(0.15, 0.65))

    if g.active_goad > 0:
        attacks = min(g.active_goad, sum(o.creatures for o in g.opponents if o.alive))
        g.metrics.forced_attacks += attacks
        deaths = sum(rng.random() < 0.20 for _ in range(attacks))
        if "Baeloth Barrityl, Entertainer" in g.battlefield:
            g.treasure += deaths
            g.metrics.treasures += deaths
            g.metrics.card_mana["Baeloth Barrityl, Entertainer"] += deaths
            g.metrics.card_value["Baeloth Barrityl, Entertainer"] += deaths
        if "Puppet Master, String Puller" in g.battlefield:
            treasure = int(attacks > 0 and rng.random() < 0.55)
            g.treasure += treasure
            g.metrics.treasures += treasure
            g.metrics.card_mana["Puppet Master, String Puller"] += treasure
            g.metrics.card_value["Puppet Master, String Puller"] += treasure
        g.active_goad = max(0, g.active_goad - 2)

    # Occasional table-level wipe independent of combat.
    if g.alexios_on_field and g.turn >= 5 and rng.random() < 0.018:
        source = "board_wipe_exile" if rng.random() < 0.32 else "board_wipe_destroy"
        v41_attempt_removal(g, source)

def v41_simulate_game(seed_offset):
    rng = random.Random(V41_SEED + seed_offset)
    deck = DECK[:]
    # Local London mulligan to avoid global RNG coupling.
    for mull in range(4):
        rng.shuffle(deck)
        seven = deck[:7]
        lc = sum(c in LANDS for c in seven)
        rc = sum(c in ROCKS for c in seven)
        if (2 <= lc <= 4 and (lc >= 3 or rc >= 1)) or mull == 3:
            hand = seven[:]
            for _ in range(mull):
                idx = max(range(len(hand)), key=lambda i: (hand[i] not in LANDS, hand[i] not in ROCKS, MV[hand[i]]))
                hand.pop(idx)
            library = deck[7:]
            break

    g = V41Game(library=library, hand=hand)
    for c in hand:
        g.metrics.card_seen[c] += 1

    for turn in range(1, V41_MAX_TURNS + 1):
        g.turn = turn
        g.equipped_this_turn = False
        g.cast_this_turn = False

        # Hand-time bookkeeping for dead-draw pressure.
        for c in g.hand:
            if c not in LANDS:
                g.metrics.card_turns_in_hand[c] += 1

        if turn > 1:
            v41_draw(g, 1)

        land = v41_choose_land(g)
        if land:
            g.hand.remove(land)
            g.lands.append(land)

        if g.alexios_on_field:
            living = [i + 1 for i, o in enumerate(g.opponents) if o.alive]
            if living:
                if g.alexios_controller == 0:
                    g.alexios_controller = living[0]
                else:
                    pos = living.index(g.alexios_controller) if g.alexios_controller in living else -1
                    g.alexios_controller = living[(pos + 1) % len(living)]

        mana_pool = len(g.lands) + sum(ROCKS[c][1] for c in g.rocks) + g.treasure
        red = sum(c in RED_LANDS for c in g.lands) + sum(1 for c in g.rocks if ROCKS[c][2]) + g.treasure

        commander_cost = 4 + g.commander_tax
        if not g.alexios_on_field and mana_pool >= commander_cost and red >= 1:
            mana_pool -= commander_cost
            g.alexios_on_field = True
            g.alexios_controller = 0
            g.cast_this_turn = True
            g.metrics.alexios_casts += 1
            if g.metrics.alexios_cast_turn == 99:
                g.metrics.alexios_cast_turn = turn

        priorities = []
        for c in g.hand:
            score = 0
            if c in ROCKS: score += 100 - MV[c]
            if c in {"Goblin Engineer", "Goblin Welder", "Firion, Wild Rose Warrior", "Foundry Inspector"}: score += 70
            if c in PROTECTION_EQ and not v41_has_protection(g): score += 65
            if c in DRAW_CARDS: score += 45
            if c in GOAD_CARDS: score += 30
            if c in EQUIPMENT: score += 25 + POWER_BONUS[c]
            if c in FINISHERS: score += 20
            if c in {"Blasphemous Act", "Vandalblast", "Abrade", "Untimely Malfunction"}: score += 10
            priorities.append((score, c))

        for _, c in sorted(priorities, reverse=True):
            if c not in g.hand:
                continue
            cost = max(0, MV[c] - (1 if "Foundry Inspector" in g.battlefield and c in EQUIPMENT else 0))
            if mana_pool >= cost:
                mana_pool = v41_cast_card(g, c, mana_pool)

        mana_pool = v41_equip_phase(g, mana_pool)

        # Newly cast Alexios is assumed to attack only with haste support.
        can_attack = g.alexios_on_field and (not g.cast_this_turn or "Swiftfoot Boots" in g.attached or "Arena of Glory" in g.lands)
        if can_attack:
            v41_combat(g, g.alexios_controller, rng)

        v41_opponent_world(g, rng)

        if "War Room" in g.lands and len(g.hand) <= 3 and mana_pool >= 3:
            v41_draw(g, 1, "War Room")

        if "Buried Ruin" in g.lands and g.graveyard and rng.random() < 0.18:
            arts = [c for c in g.graveyard if c in EQUIPMENT or c in ROCKS]
            if arts:
                target = max(arts, key=lambda c: MV[c])
                g.graveyard.remove(target)
                g.hand.append(target)
                g.metrics.card_value["Buried Ruin"] += 1.0

        if all(not o.alive for o in g.opponents):
            g.metrics.win = True
            break

    for c, n in g.metrics.card_seen.items():
        if c not in LANDS and g.metrics.card_cast[c] == 0:
            g.metrics.card_dead[c] += n
    return g.metrics



# Patch the active Cornbread engine to the user's new 99.
NEW_DECK = DECK[:]
NEW_DECK.remove("Blasphemous Act")
NEW_DECK.remove("Magnetic Theft")
NEW_DECK += ["Sword of Light and Shadow", "General's Kabuto"]
assert len(NEW_DECK) == 99
DECK = NEW_DECK

# Exact card configuration for the two additions.
MV["Sword of Light and Shadow"] = 3
MV["General's Kabuto"] = 4
EQUIPMENT.update({"Sword of Light and Shadow", "General's Kabuto"})
EQUIP_COST["Sword of Light and Shadow"] = 2
EQUIP_COST["General's Kabuto"] = 2
POWER_BONUS["Sword of Light and Shadow"] = 2
POWER_BONUS["General's Kabuto"] = 0
PROTECTION_EQ.update({"Sword of Light and Shadow", "General's Kabuto"})
EVASION_EQ.add("Sword of Light and Shadow")  # partial evasion via protection from W/B
RECURSION_CARDS.add("Sword of Light and Shadow")

# Patch helpers to represent the new cards.
_old_v41_has_hexproofish = v41_has_hexproofish
def v41_has_hexproofish(g):
    return _old_v41_has_hexproofish(g) or "General's Kabuto" in g.attached

_old_v41_has_indestructible = v41_has_indestructible
def v41_has_indestructible(g):
    return _old_v41_has_indestructible(g)

_old_v41_has_evasion = v41_has_evasion
def v41_has_evasion(g):
    # Sword of Light and Shadow only bypasses white/black blockers, so model it
    # as partial evasion rather than full unblockability.
    if _old_v41_has_evasion(g):
        return True
    return False

# Replace combat with a V4.2 variant that:
# - General's Kabuto prevents combat damage to Alexios
# - Sword of Light and Shadow has partial blocker evasion and recurring creature value
def v42_combat(g, controller, rng):
    if not g.alexios_on_field:
        return
    alive_targets = [i for i, o in enumerate(g.opponents)
                     if o.alive and (controller == 0 or i + 1 != controller)]
    if not alive_targets:
        return

    g.metrics.attacks += 1
    for e in g.attached:
        g.metrics.card_attacks[e] += 1

    power = v41_power(g)
    target_idx = min(alive_targets, key=lambda i: min(
        g.opponents[i].life, 21 - g.opponents[i].commander_damage))
    target = g.opponents[target_idx]

    answer_chance = min(0.30, 0.035 + 0.013 * max(0, power - 4) + 0.012 * len(g.attached))
    if "Grafted Exoskeleton" in g.attached:
        answer_chance += 0.08
    if rng.random() < answer_chance:
        source = v41_pick_removal_source(rng)
        if v41_attempt_removal(g, source):
            return

    block_chance = min(0.80, 0.18 + 0.10 * target.creatures + 0.04 * target.board_power)
    if any(e in EVASION_EQ - {"Sword of Light and Shadow"} for e in g.attached) or "Rogue's Passage" in g.lands:
        block_chance *= 0.28
    elif "Sword of Light and Shadow" in g.attached:
        block_chance *= 0.68  # partial evasion from protection from white/black

    blocked = rng.random() < block_chance
    if blocked:
        damage = max(0, power - int(target.board_power + rng.randint(1, 4)))
        if "Infiltration Lens" in g.attached:
            v41_draw(g, 2, "Infiltration Lens")
        if damage == 0 and rng.random() < 0.18:
            g.metrics.removal_attempts["combat_damage"] += 1
            if "General's Kabuto" in g.attached:
                g.metrics.protection_saves["combat_damage"] += 1
                g.metrics.card_protection["General's Kabuto"] += 1
                g.metrics.card_value["General's Kabuto"] += 2.2
            elif v41_has_indestructible(g):
                g.metrics.protection_saves["combat_damage"] += 1
                for e in g.attached:
                    if e in {"Darksteel Plate", "Hammer of Nazahn", "Mithril Coat"}:
                        g.metrics.card_protection[e] += 1
                        g.metrics.card_value[e] += 1.5
            else:
                v41_remove_alexios(g, "combat_damage", goes_to_command=True)
                return
    else:
        damage = power

    if damage <= 0:
        return

    g.metrics.connections += 1
    mult = 3 if controller == 0 and "Jeska, Thrice Reborn" in g.battlefield else 1
    damage *= mult

    if "Grafted Exoskeleton" in g.attached:
        target.poison += damage
        g.metrics.poison += damage
        g.metrics.card_damage["Grafted Exoskeleton"] += damage
        g.metrics.card_value["Grafted Exoskeleton"] += damage / 3
    else:
        target.life -= damage
        target.commander_damage += damage
        g.metrics.commander_damage += damage
        bonus_total = max(0, power - 4 - g.alexios_counters)
        if bonus_total:
            for e in g.attached:
                b = len(g.lands) if e == "Blackblade Reforged" else POWER_BONUS[e]
                share = damage * (b / bonus_total) if bonus_total else 0
                g.metrics.card_damage[e] += share
                g.metrics.card_value[e] += share / 8

    if "Quietus Spike" in g.attached and target.life > 0:
        lost = target.life // 2
        target.life -= lost
        g.metrics.card_damage["Quietus Spike"] += lost
        g.metrics.card_value["Quietus Spike"] += lost / 4

    if "Kediss, Emberclaw Familiar" in g.battlefield:
        for i, o in enumerate(g.opponents):
            if i != target_idx and o.alive:
                o.life -= damage
                g.metrics.regular_damage += damage
                g.metrics.card_damage["Kediss, Emberclaw Familiar"] += damage
        g.metrics.card_value["Kediss, Emberclaw Familiar"] += damage / 4

    # Sword of Light and Shadow trigger: gain 3, recur up to one creature.
    if "Sword of Light and Shadow" in g.attached:
        g.metrics.card_value["Sword of Light and Shadow"] += 0.45  # life buffer
        creatures = [c for c in g.graveyard if c in {
            "Agitator Ant","Armory Automaton","Baeloth Barrityl, Entertainer",
            "Bladegraft Aspirant","Bothersome Quasit","Dwarven Mauler",
            "Fervent Champion","Firion, Wild Rose Warrior","Foundry Inspector",
            "Goblin Engineer","Goblin Welder","Godo, Bandit Warlord",
            "Imperial Recruiter","Kazuul's Toll Collector",
            "Kediss, Emberclaw Familiar","Puppet Master, String Puller",
            "Rograkh, Son of Rohgahh"
        }]
        if creatures:
            target_card = max(creatures, key=lambda c: MV[c])
            g.graveyard.remove(target_card)
            g.hand.append(target_card)
            g.metrics.card_draw["Sword of Light and Shadow"] += 1
            g.metrics.card_value["Sword of Light and Shadow"] += 1.3

    v41_owner_triggers(g, True)

    if target.life <= 0 or target.poison >= 10 or target.commander_damage >= 21:
        target.alive = False
        g.metrics.kills += 1

# Point the simulator at the patched combat function.
v41_combat = v42_combat

print("Updated deck loaded:", len(DECK), "cards in the 99")
print("Cuts: Blasphemous Act, Magnetic Theft")
print("Adds: Sword of Light and Shadow, General's Kabuto")

if __name__ == '__main__':
    # Run Cornbread V4.2 on the updated list.
    V42_GAMES = 10_000
    v42_results = [v41_simulate_game(i + 100_000) for i in range(V42_GAMES)]

    # Removal breakdown
    total_removals = sum(sum(r.removal_sources.values()) for r in v42_results)
    total_attempts = sum(sum(r.removal_attempts.values()) for r in v42_results)
    rows = []
    all_sources = sorted(set().union(*(r.removal_sources.keys() | r.removal_attempts.keys() | r.protection_saves.keys() for r in v42_results)))
    for source in all_sources:
        attempts = sum(r.removal_attempts[source] for r in v42_results)
        removed = sum(r.removal_sources[source] for r in v42_results)
        saved = sum(r.protection_saves[source] for r in v42_results)
        stripped = sum(r.equipment_stripped[source] for r in v42_results)
        rows.append({
            "Source": source.replace("_", " ").title(),
            "Attempts": attempts,
            "Actual removals": removed,
            "% of all removals": removed / total_removals if total_removals else 0,
            "Prevented": saved,
            "Prevention rate": saved / attempts if attempts else 0,
            "Equipment stripped": stripped,
        })
    v42_removal = pd.DataFrame(rows).sort_values("Actual removals", ascending=False)

    # Full ranking
    ROLE_BONUS = defaultdict(float)
    for c in PROTECTION_EQ: ROLE_BONUS[c] += 0.50
    for c in RECURSION_CARDS: ROLE_BONUS[c] += 0.55
    for c in DRAW_CARDS: ROLE_BONUS[c] += 0.30
    for c in GOAD_CARDS: ROLE_BONUS[c] -= 0.08
    for c in FINISHERS: ROLE_BONUS[c] -= 0.10
    for c in SUPPORT_CREATURES: ROLE_BONUS[c] -= 0.08

    rank_rows = []
    for c in sorted(set(DECK) - LANDS):
        seen = sum(r.card_seen[c] for r in v42_results)
        cast = sum(r.card_cast[c] for r in v42_results)
        turns_hand = sum(r.card_turns_in_hand[c] for r in v42_results)
        value = sum(r.card_value[c] for r in v42_results)
        damage = sum(r.card_damage[c] for r in v42_results)
        draw_n = sum(r.card_draw[c] for r in v42_results)
        mana_n = sum(r.card_mana[c] for r in v42_results)
        saves = sum(r.card_protection[c] for r in v42_results)
        attacks = sum(r.card_attacks[c] for r in v42_results)
        dead = sum(r.card_dead[c] for r in v42_results)
        denom = max(1, seen)
        cast_rate = cast / denom
        dead_rate = dead / denom
        hand_drag = turns_hand / denom

        raw = (
            2.8 * (value / V42_GAMES)
            + 0.045 * (damage / V42_GAMES)
            + 0.55 * (draw_n / V42_GAMES)
            + 0.38 * (mana_n / V42_GAMES)
            + 1.25 * (saves / V42_GAMES)
            + 0.06 * (attacks / V42_GAMES)
            + 0.80 * cast_rate
            - 0.95 * dead_rate
            - 0.035 * hand_drag
            + ROLE_BONUS[c]
        )
        rank_rows.append({
            "Card": c,
            "Seen": seen,
            "Cast rate when seen": cast_rate,
            "Dead-draw rate": dead_rate,
            "Avg turns held when seen": hand_drag,
            "Damage/game": damage / V42_GAMES,
            "Cards drawn/game": draw_n / V42_GAMES,
            "Mana/game": mana_n / V42_GAMES,
            "Protection saves/game": saves / V42_GAMES,
            "Observed value/game": value / V42_GAMES,
            "Raw score": raw,
        })

    v42_rank = pd.DataFrame(rank_rows)
    lo, hi = v42_rank["Raw score"].min(), v42_rank["Raw score"].max()
    v42_rank["Score / 100"] = 100 * (v42_rank["Raw score"] - lo) / (hi - lo if hi > lo else 1)
    v42_rank = v42_rank.sort_values("Score / 100", ascending=False).reset_index(drop=True)
    v42_rank.insert(0, "Rank", range(1, len(v42_rank) + 1))
    v42_bottom20 = v42_rank.tail(20).sort_values("Score / 100")

    summary = pd.DataFrame([
        ("Games", V42_GAMES),
        ("Total actual removals", total_removals),
        ("Actual removals/game", total_removals / V42_GAMES),
        ("Alexios cast by turn 3", sum(r.alexios_cast_turn <= 3 for r in v42_results) / V42_GAMES),
        ("Alexios cast by turn 4", sum(r.alexios_cast_turn <= 4 for r in v42_results) / V42_GAMES),
        ("Alexios cast by turn 5", sum(r.alexios_cast_turn <= 5 for r in v42_results) / V42_GAMES),
        ("Average attacks", sum(r.attacks for r in v42_results) / V42_GAMES),
        ("Average connections", sum(r.connections for r in v42_results) / V42_GAMES),
        ("Average commander damage", sum(r.commander_damage for r in v42_results) / V42_GAMES),
        ("Average poison", sum(r.poison for r in v42_results) / V42_GAMES),
        ("Average opponents killed", sum(r.kills for r in v42_results) / V42_GAMES),
    ], columns=["Metric", "Result"])

    out = Path("/mnt/data")
    summary.to_csv(out / "cornbread_v4_2_summary.csv", index=False)
    v42_removal.to_csv(out / "cornbread_v4_2_removal_sources.csv", index=False)
    v42_rank.to_csv(out / "cornbread_v4_2_full_card_ranking.csv", index=False)
    v42_bottom20.to_csv(out / "cornbread_v4_2_bottom20.csv", index=False)

    print("Cornbread V4.2 finished:", V42_GAMES, "games")
    print("\nSUMMARY")
    print(summary.to_string(index=False, formatters={"Result": lambda x: f"{x:.3f}"}))
    print("\nREMOVAL SOURCES")
    print(v42_removal.to_string(index=False, formatters={
        "% of all removals": lambda x: f"{x:.1%}",
        "Prevention rate": lambda x: f"{x:.1%}",
    }))
    print("\nBOTTOM 20")
    print(v42_bottom20[["Rank","Card","Score / 100","Cast rate when seen","Dead-draw rate",
                        "Observed value/game","Protection saves/game"]].to_string(
        index=False,
        formatters={
            "Score / 100": lambda x: f"{x:.1f}",
            "Cast rate when seen": lambda x: f"{x:.1%}",
            "Dead-draw rate": lambda x: f"{x:.1%}",
            "Observed value/game": lambda x: f"{x:.3f}",
            "Protection saves/game": lambda x: f"{x:.4f}",
        }
    ))


# ---- V4.3 Oracle-audit upgrade ----
from __future__ import annotations
from collections import defaultdict
from pathlib import Path
import random
import pandas as pd

# Cornbread V4.3: Oracle-audit corrections
#
# Major corrections:
# 1. Excalibur's casting cost is reduced by the TOTAL MANA VALUE of historic
#    permanents controlled by the deck owner.
# 2. Alexios changes controller and gets a +1/+1 counter at EACH player's upkeep,
#    producing up to four combats per table round.
# 3. Fervent Champion and Kazuul's Toll Collector only move/reduce Equipment
#    attached to themselves, not Alexios.
# 4. Bladegraft Aspirant reduces Equipment SPELLS, not Alexios's equip costs.
# 5. Firion creates temporary token copies when nontoken Equipment enter.
# 6. General's Kabuto prevents combat damage to the equipped creature and grants shroud.
# 7. Alexios cannot be sacrificed, so "sacrifice" removal no longer removes him.

V43_GAMES = 10_000
V43_SEED = 20260729
V43_MAX_ROUNDS = 8

LEGENDARY_PERMANENTS = {
    "Alexios, Deimos of Kosmos",
    "Baeloth Barrityl, Entertainer",
    "Firion, Wild Rose Warrior",
    "Godo, Bandit Warlord",
    "Jeska, Thrice Reborn",
    "Kediss, Emberclaw Familiar",
    "Rograkh, Son of Rohgahh",
    "Excalibur, Sword of Eden",
    "Hammer of Nazahn",
    "Mjölnir, Hammer of Thor",
    "Sword of Feast and Famine",
    "Sword of Fire and Ice",
    "Sword of Light and Shadow",
    "Sword of Sinew and Steel",
    "Sword of Wealth and Power",
    "Shinka, the Bloodsoaked Keep",
}

def v43_token_list(g):
    if not hasattr(g, "firion_tokens"):
        g.firion_tokens = []
    return g.firion_tokens

def v43_historic_mana_value(g):
    # All artifacts are historic, plus legendary nonartifact permanents.
    total = 0
    counted = set()

    for c in g.rocks:
        total += MV[c]
        counted.add(c)

    for c in g.equipment_in_play:
        # Temporary Firion copies have the copied mana value.
        base = c.split("Firion copy:", 1)[1] if c.startswith("Firion copy:") else c
        total += MV[base]

    for c in g.battlefield:
        if c in counted or c in EQUIPMENT or c in ROCKS:
            continue
        if c in LEGENDARY_PERMANENTS:
            total += MV[c]

    # Alexios is historic while on the battlefield.
    if g.alexios_on_field:
        total += 4

    # Legendary lands have mana value 0, so no numerical contribution.
    return total

def v43_card_cost(g, card):
    cost = MV[card]

    if card in EQUIPMENT:
        if "Foundry Inspector" in g.battlefield:
            cost -= 1
        if "Bladegraft Aspirant" in g.battlefield:
            cost -= 1

    if card == "Excalibur, Sword of Eden":
        cost = 12 - v43_historic_mana_value(g)
        if "Foundry Inspector" in g.battlefield:
            cost -= 1
        if "Bladegraft Aspirant" in g.battlefield:
            cost -= 1

    return max(0, cost)

def v43_remove_alexios(g, source, goes_to_command=True):
    if not g.alexios_on_field:
        return False
    # Alexios explicitly can't be sacrificed.
    if source == "sacrifice":
        g.metrics.protection_saves["sacrifice_illegal"] += 1
        return False
    g.alexios_on_field = False
    g.alexios_controller = 0
    g.metrics.alexios_removed += 1
    g.metrics.removal_sources[source] += 1
    v41_detach_all(g, source)
    if goes_to_command:
        g.commander_tax += 2
    return True

def v43_attempt_removal(g, source):
    g.metrics.removal_attempts[source] += 1

    if source == "sacrifice":
        g.metrics.protection_saves["sacrifice_illegal"] += 1
        return False

    prevented = False
    if source in {"targeted_destroy", "damage_spell"}:
        prevented = v41_has_hexproofish(g) or v41_has_indestructible(g)
    elif source in {"targeted_exile", "bounce", "blink"}:
        prevented = v41_has_hexproofish(g)
    elif source == "board_wipe_destroy":
        prevented = v41_has_indestructible(g)
    elif source == "board_wipe_exile":
        prevented = False

    if prevented:
        g.metrics.protection_saves[source] += 1
        for e in g.attached:
            if e in PROTECTION_EQ:
                g.metrics.card_protection[e] += 1
                g.metrics.card_value[e] += 2.0
        return False

    if source == "blink":
        # Returns immediately as a new object under owner's control; Equipment falls off.
        g.metrics.removal_sources[source] += 1
        g.metrics.alexios_removed += 1
        v41_detach_all(g, source)
        g.alexios_controller = 0
        g.alexios_counters = 0
        return True

    return v43_remove_alexios(g, source, True)

def v43_cast_card(g, card, mana_pool):
    cost = v43_card_cost(g, card)
    if card not in g.hand or mana_pool < cost:
        return mana_pool

    g.hand.remove(card)
    mana_pool -= cost
    g.metrics.card_cast[card] += 1

    if card in ROCKS:
        g.rocks.add(card)
        g.battlefield.add(card)
        g.metrics.card_mana[card] += ROCKS[card][1]
        g.metrics.card_value[card] += 0.8 + 0.2 * ROCKS[card][1]
        return mana_pool

    if card in EQUIPMENT:
        g.equipment_in_play.append(card)
        g.battlefield.add(card)
        g.metrics.card_value[card] += 0.25

        # Firion's actual trigger: token copy on Equipment entry, dies next upkeep.
        if "Firion, Wild Rose Warrior" in g.battlefield:
            token = f"Firion copy:{card}"
            g.equipment_in_play.append(token)
            v43_token_list(g).append(token)
            EQUIP_COST[token] = max(0, EQUIP_COST[card] - 2)
            POWER_BONUS[token] = POWER_BONUS[card]
            g.metrics.card_value["Firion, Wild Rose Warrior"] += 0.9

        if g.alexios_on_field and "Hammer of Nazahn" in g.battlefield:
            if card not in g.attached:
                g.attached.append(card)
                g.metrics.card_value["Hammer of Nazahn"] += 0.8
        if card == "Mithril Coat" and g.alexios_on_field and card not in g.attached:
            g.attached.append(card)
            g.metrics.card_value[card] += 1.0
        return mana_pool

    # Use the old non-Equipment handlers, but avoid paying twice.
    # Temporarily reinsert and let the old function see its nominal cost as zero.
    g.hand.append(card)
    old_mv = MV[card]
    MV[card] = 0
    try:
        mana_pool = v41_cast_card(g, card, mana_pool)
    finally:
        MV[card] = old_mv
    return mana_pool

def v43_equip_score(g, e):
    base = e.split("Firion copy:", 1)[1] if e.startswith("Firion copy:") else e
    score = POWER_BONUS[e]
    if base in PROTECTION_EQ and not v41_has_protection(g):
        score += 8
    if base in EVASION_EQ and not v41_has_evasion(g):
        score += 5
    if base in DRAW_EQ:
        score += 3
    if base in INFECT_EQ:
        score += 9
    if base in HALF_LIFE_EQ:
        score += 5
    if base in TREASURE_OWNER_TRIGGER or base in MANA_OWNER_TRIGGER:
        score += 2
    return score / max(1, EQUIP_COST[e])

def v43_equip_phase(g, mana_pool):
    if not g.alexios_on_field or g.alexios_controller != 0:
        return mana_pool

    unattached = [e for e in g.equipment_in_play if e not in g.attached]
    for e in sorted(unattached, key=lambda x: v43_equip_score(g, x), reverse=True):
        cost = EQUIP_COST[e]
        # Fervent and Kazuul affect only themselves, not Alexios.
        if mana_pool >= cost:
            mana_pool -= cost
            g.attached.append(e)
            g.metrics.reequips += 1
            base = e.split("Firion copy:", 1)[1] if e.startswith("Firion copy:") else e
            g.metrics.card_value[base] += 0.45
    return mana_pool

def v43_sacrifice_firion_tokens(g):
    tokens = list(v43_token_list(g))
    for token in tokens:
        if token in g.attached:
            g.attached.remove(token)
        if token in g.equipment_in_play:
            g.equipment_in_play.remove(token)
    g.firion_tokens = []

def v43_power(g):
    p = 4 + g.alexios_counters
    for e in g.attached:
        base = e.split("Firion copy:", 1)[1] if e.startswith("Firion copy:") else e
        if base == "Blackblade Reforged":
            p += len(g.lands)
        else:
            p += POWER_BONUS[e]
    return max(1, p)

# Override power reference used by combat.
v41_power = v43_power

def v43_combat(g, controller, rng):
    if not g.alexios_on_field:
        return

    alive_targets = [
        i for i, o in enumerate(g.opponents)
        if o.alive and (controller == 0 or i + 1 != controller)
    ]
    if not alive_targets:
        return

    g.metrics.attacks += 1
    for e in g.attached:
        base = e.split("Firion copy:", 1)[1] if e.startswith("Firion copy:") else e
        g.metrics.card_attacks[base] += 1

    power = v43_power(g)
    target_idx = min(
        alive_targets,
        key=lambda i: min(g.opponents[i].life, 21 - g.opponents[i].commander_damage),
    )
    target = g.opponents[target_idx]

    answer_chance = min(0.32, 0.03 + 0.011 * max(0, power - 4) + 0.010 * len(g.attached))
    if any((e.endswith("Grafted Exoskeleton") or e == "Grafted Exoskeleton") for e in g.attached):
        answer_chance += 0.08

    if rng.random() < answer_chance:
        source = v41_pick_removal_source(rng)
        if v43_attempt_removal(g, source):
            return

    attached_bases = [
        e.split("Firion copy:", 1)[1] if e.startswith("Firion copy:") else e
        for e in g.attached
    ]

    block_chance = min(0.82, 0.18 + 0.10 * target.creatures + 0.04 * target.board_power)
    if any(e in (EVASION_EQ - {"Sword of Light and Shadow"}) for e in attached_bases) or "Rogue's Passage" in g.lands:
        block_chance *= 0.28
    elif "Sword of Light and Shadow" in attached_bases:
        block_chance *= 0.68

    blocked = rng.random() < block_chance
    if blocked:
        damage = max(0, power - int(target.board_power + rng.randint(1, 4)))
        if "Infiltration Lens" in attached_bases:
            v41_draw(g, 2, "Infiltration Lens")

        if damage == 0 and rng.random() < 0.18:
            g.metrics.removal_attempts["combat_damage"] += 1
            if "General's Kabuto" in attached_bases:
                g.metrics.protection_saves["combat_damage"] += 1
                g.metrics.card_protection["General's Kabuto"] += 1
                g.metrics.card_value["General's Kabuto"] += 2.2
            elif v41_has_indestructible(g):
                g.metrics.protection_saves["combat_damage"] += 1
                for e in attached_bases:
                    if e in {"Darksteel Plate", "Hammer of Nazahn", "Mithril Coat"}:
                        g.metrics.card_protection[e] += 1
                        g.metrics.card_value[e] += 1.5
            else:
                v43_remove_alexios(g, "combat_damage", True)
                return
    else:
        damage = power

    if damage <= 0:
        return

    g.metrics.connections += 1
    multiplier = 3 if controller == 0 and "Jeska, Thrice Reborn" in g.battlefield else 1
    damage *= multiplier

    if "Grafted Exoskeleton" in attached_bases:
        target.poison += damage
        g.metrics.poison += damage
        g.metrics.card_damage["Grafted Exoskeleton"] += damage
        g.metrics.card_value["Grafted Exoskeleton"] += damage / 3
    else:
        target.life -= damage
        target.commander_damage += damage
        g.metrics.commander_damage += damage

        bonus_total = max(0, power - 4 - g.alexios_counters)
        if bonus_total:
            for e in g.attached:
                base = e.split("Firion copy:", 1)[1] if e.startswith("Firion copy:") else e
                b = len(g.lands) if base == "Blackblade Reforged" else POWER_BONUS[e]
                share = damage * b / bonus_total if bonus_total else 0
                g.metrics.card_damage[base] += share
                g.metrics.card_value[base] += share / 8

    if "Quietus Spike" in attached_bases and target.life > 0:
        lost = target.life // 2
        target.life -= lost
        g.metrics.card_damage["Quietus Spike"] += lost
        g.metrics.card_value["Quietus Spike"] += lost / 4

    if "Kediss, Emberclaw Familiar" in g.battlefield:
        for i, o in enumerate(g.opponents):
            if i != target_idx and o.alive:
                o.life -= damage
                g.metrics.regular_damage += damage
                g.metrics.card_damage["Kediss, Emberclaw Familiar"] += damage
        g.metrics.card_value["Kediss, Emberclaw Familiar"] += damage / 4

    if "Sword of Light and Shadow" in attached_bases:
        g.metrics.card_value["Sword of Light and Shadow"] += 0.45
        creatures = [c for c in g.graveyard if c in set(DECK) and c not in EQUIPMENT and c not in ROCKS and c not in LANDS]
        if creatures:
            recurred = max(creatures, key=lambda c: MV[c])
            g.graveyard.remove(recurred)
            g.hand.append(recurred)
            g.metrics.card_draw["Sword of Light and Shadow"] += 1
            g.metrics.card_value["Sword of Light and Shadow"] += 1.3

    v41_owner_triggers(g, True)

    if target.life <= 0 or target.poison >= 10 or target.commander_damage >= 21:
        target.alive = False
        g.metrics.kills += 1

def v43_simulate_game(seed_offset):
    rng = random.Random(V43_SEED + seed_offset)
    deck = DECK[:]

    # London mulligan
    for mull in range(4):
        rng.shuffle(deck)
        seven = deck[:7]
        lc = sum(c in LANDS for c in seven)
        rc = sum(c in ROCKS for c in seven)
        if (2 <= lc <= 4 and (lc >= 3 or rc >= 1)) or mull == 3:
            hand = seven[:]
            for _ in range(mull):
                idx = max(range(len(hand)), key=lambda i: (
                    hand[i] not in LANDS,
                    hand[i] not in ROCKS,
                    v43_card_cost(type("Tmp", (), {
                        "rocks": set(), "equipment_in_play": [], "battlefield": set(),
                        "alexios_on_field": False
                    })(), hand[i])
                ))
                hand.pop(idx)
            library = deck[7:]
            break

    g = V41Game(library=library, hand=hand)
    g.firion_tokens = []
    for c in hand:
        g.metrics.card_seen[c] += 1

    for round_no in range(1, V43_MAX_ROUNDS + 1):
        g.turn = round_no
        g.equipped_this_turn = False
        g.cast_this_turn = False

        # Owner's upkeep. Existing Alexios returns, untaps, and grows.
        if g.alexios_on_field:
            g.alexios_controller = 0
            g.alexios_counters += 1

        # Firion copies made last round expire at this upkeep.
        v43_sacrifice_firion_tokens(g)

        for c in g.hand:
            if c not in LANDS:
                g.metrics.card_turns_in_hand[c] += 1

        if round_no > 1:
            v41_draw(g, 1)

        land = v43_choose_land(g)
        if land:
            g.hand.remove(land)
            g.lands.append(land)

        mana_pool = len(g.lands) + sum(ROCKS[c][1] for c in g.rocks) + g.treasure
        red = sum(c in RED_LANDS for c in g.lands) + sum(1 for c in g.rocks if ROCKS[c][2]) + g.treasure

        commander_cost = 4 + g.commander_tax
        if not g.alexios_on_field and mana_pool >= commander_cost and red >= 1:
            mana_pool -= commander_cost
            g.alexios_on_field = True
            g.alexios_controller = 0
            g.cast_this_turn = True
            g.metrics.alexios_casts += 1
            if g.metrics.alexios_cast_turn == 99:
                g.metrics.alexios_cast_turn = round_no

        # Iterative casting so Excalibur can become affordable after historic permanents enter.
        progress = True
        while progress:
            progress = False
            choices = []
            for c in g.hand:
                cost = v43_card_cost(g, c)
                if cost > mana_pool:
                    continue
                score = 0
                if c in ROCKS: score += 100 - cost
                if c in {"Goblin Engineer", "Goblin Welder", "Firion, Wild Rose Warrior", "Foundry Inspector"}: score += 70
                if c == "Bladegraft Aspirant": score += 60
                if c in PROTECTION_EQ and not v41_has_protection(g): score += 65
                if c in DRAW_CARDS: score += 45
                if c in GOAD_CARDS: score += 30
                if c in EQUIPMENT: score += 25 + POWER_BONUS[c]
                if c in FINISHERS: score += 20
                # Excalibur receives a large boost once affordable.
                if c == "Excalibur, Sword of Eden": score += 55
                choices.append((score, -cost, c))

            if choices:
                _, _, card = max(choices)
                old_pool = mana_pool
                mana_pool = v43_cast_card(g, card, mana_pool)
                progress = card not in g.hand and mana_pool <= old_pool

        mana_pool = v43_equip_phase(g, mana_pool)

        # Owner combat. A newly cast Alexios needs haste from Firion, Boots, or Arena.
        attached_bases = [
            e.split("Firion copy:", 1)[1] if e.startswith("Firion copy:") else e
            for e in g.attached
        ]
        owner_haste = (
            "Swiftfoot Boots" in attached_bases
            or ("Firion, Wild Rose Warrior" in g.battlefield and bool(g.attached))
            or "Arena of Glory" in g.lands
        )
        if g.alexios_on_field and (not g.cast_this_turn or owner_haste):
            v43_combat(g, 0, rng)

        # Three opponent upkeeps and combats per table round.
        for opp_controller in (1, 2, 3):
            if not g.alexios_on_field:
                break
            if not g.opponents[opp_controller - 1].alive:
                continue

            # Firion copies expire at the first next upkeep after creation.
            if g.firion_tokens:
                v43_sacrifice_firion_tokens(g)

            g.alexios_controller = opp_controller
            g.alexios_counters += 1
            v43_combat(g, opp_controller, rng)

        v41_opponent_world(g, rng)

        if "War Room" in g.lands and len(g.hand) <= 3 and mana_pool >= 3:
            v41_draw(g, 1, "War Room")

        if "Buried Ruin" in g.lands and g.graveyard and rng.random() < 0.18:
            arts = [c for c in g.graveyard if c in EQUIPMENT or c in ROCKS]
            if arts:
                target = max(arts, key=lambda c: MV[c])
                g.graveyard.remove(target)
                g.hand.append(target)
                g.metrics.card_value["Buried Ruin"] += 1.0

        if all(not o.alive for o in g.opponents):
            g.metrics.win = True
            break

    for c, n in g.metrics.card_seen.items():
        if c not in LANDS and g.metrics.card_cast[c] == 0:
            g.metrics.card_dead[c] += n
    return g.metrics

v43_choose_land = v41_choose_land
v43_results = [v43_simulate_game(i) for i in range(V43_GAMES)]

# Build summary and card ranking.
total_removals = sum(sum(r.removal_sources.values()) for r in v43_results)
summary43 = pd.DataFrame([
    ("Games", V43_GAMES),
    ("Win by round 8", sum(r.win for r in v43_results) / V43_GAMES),
    ("Alexios cast by round 3", sum(r.alexios_cast_turn <= 3 for r in v43_results) / V43_GAMES),
    ("Alexios cast by round 4", sum(r.alexios_cast_turn <= 4 for r in v43_results) / V43_GAMES),
    ("Actual removals/game", total_removals / V43_GAMES),
    ("Average attacks", sum(r.attacks for r in v43_results) / V43_GAMES),
    ("Average connections", sum(r.connections for r in v43_results) / V43_GAMES),
    ("Average commander damage", sum(r.commander_damage for r in v43_results) / V43_GAMES),
    ("Average poison", sum(r.poison for r in v43_results) / V43_GAMES),
    ("Average opponents killed", sum(r.kills for r in v43_results) / V43_GAMES),
], columns=["Metric", "Result"])

sources = sorted(set().union(*(r.removal_sources.keys() | r.removal_attempts.keys() | r.protection_saves.keys() for r in v43_results)))
removal43_rows = []
for s in sources:
    attempts = sum(r.removal_attempts[s] for r in v43_results)
    removed = sum(r.removal_sources[s] for r in v43_results)
    prevented = sum(r.protection_saves[s] for r in v43_results)
    removal43_rows.append({
        "Source": s.replace("_", " ").title(),
        "Attempts": attempts,
        "Actual removals": removed,
        "% of removals": removed / total_removals if total_removals else 0,
        "Prevented": prevented,
        "Prevention rate": prevented / attempts if attempts else 0,
    })
removal43 = pd.DataFrame(removal43_rows).sort_values("Actual removals", ascending=False)

ROLE_BONUS43 = defaultdict(float)
for c in PROTECTION_EQ: ROLE_BONUS43[c] += 0.50
for c in RECURSION_CARDS: ROLE_BONUS43[c] += 0.55
for c in DRAW_CARDS: ROLE_BONUS43[c] += 0.30
for c in GOAD_CARDS: ROLE_BONUS43[c] -= 0.08
for c in FINISHERS: ROLE_BONUS43[c] -= 0.10

rank_rows = []
for c in sorted(set(DECK) - LANDS):
    seen = sum(r.card_seen[c] for r in v43_results)
    cast = sum(r.card_cast[c] for r in v43_results)
    value = sum(r.card_value[c] for r in v43_results)
    damage = sum(r.card_damage[c] for r in v43_results)
    draw_n = sum(r.card_draw[c] for r in v43_results)
    mana_n = sum(r.card_mana[c] for r in v43_results)
    saves = sum(r.card_protection[c] for r in v43_results)
    attacks = sum(r.card_attacks[c] for r in v43_results)
    dead = sum(r.card_dead[c] for r in v43_results)
    turns = sum(r.card_turns_in_hand[c] for r in v43_results)
    denom = max(1, seen)
    cast_rate = cast / denom
    dead_rate = dead / denom
    hand_drag = turns / denom

    raw = (
        2.8 * value / V43_GAMES
        + 0.045 * damage / V43_GAMES
        + 0.55 * draw_n / V43_GAMES
        + 0.38 * mana_n / V43_GAMES
        + 1.25 * saves / V43_GAMES
        + 0.06 * attacks / V43_GAMES
        + 0.80 * cast_rate
        - 0.95 * dead_rate
        - 0.035 * hand_drag
        + ROLE_BONUS43[c]
    )
    rank_rows.append({
        "Card": c,
        "Seen": seen,
        "Cast rate when seen": cast_rate,
        "Dead-draw rate": dead_rate,
        "Damage/game": damage / V43_GAMES,
        "Observed value/game": value / V43_GAMES,
        "Protection saves/game": saves / V43_GAMES,
        "Raw score": raw,
    })

rank43 = pd.DataFrame(rank_rows)
lo, hi = rank43["Raw score"].min(), rank43["Raw score"].max()
rank43["Score / 100"] = 100 * (rank43["Raw score"] - lo) / (hi - lo if hi > lo else 1)
rank43 = rank43.sort_values("Score / 100", ascending=False).reset_index(drop=True)
rank43.insert(0, "Rank", range(1, len(rank43) + 1))
bottom43 = rank43.tail(20).sort_values("Score / 100")

out = Path("/mnt/data")
summary43.to_csv(out / "cornbread_v4_3_summary.csv", index=False)
removal43.to_csv(out / "cornbread_v4_3_removal_sources.csv", index=False)
rank43.to_csv(out / "cornbread_v4_3_full_card_ranking.csv", index=False)
bottom43.to_csv(out / "cornbread_v4_3_bottom20.csv", index=False)

print("Cornbread V4.3 completed:", V43_GAMES, "games")
print("\nSUMMARY")
print(summary43.to_string(index=False, formatters={"Result": lambda x: f"{x:.3f}"}))
print("\nEXCALIBUR")
print(rank43[rank43["Card"] == "Excalibur, Sword of Eden"].to_string(index=False, formatters={
    "Cast rate when seen": lambda x: f"{x:.1%}",
    "Dead-draw rate": lambda x: f"{x:.1%}",
    "Damage/game": lambda x: f"{x:.3f}",
    "Observed value/game": lambda x: f"{x:.3f}",
    "Score / 100": lambda x: f"{x:.1f}",
}))
print("\nBOTTOM 20")
print(bottom43[["Rank","Card","Score / 100","Cast rate when seen","Dead-draw rate","Observed value/game"]].to_string(
    index=False,
    formatters={
        "Score / 100": lambda x: f"{x:.1f}",
        "Cast rate when seen": lambda x: f"{x:.1%}",
        "Dead-draw rate": lambda x: f"{x:.1%}",
        "Observed value/game": lambda x: f"{x:.3f}",
    }
))

# Recompute card ranking with game-level denominators so recursion/tutors cannot
# produce misleading cast rates above 100%.
rank_rows_fixed = []
for c in sorted(set(DECK) - LANDS):
    games_seen = sum(r.card_seen[c] > 0 for r in v43_results)
    games_cast = sum(r.card_cast[c] > 0 for r in v43_results)
    games_dead = sum(r.card_seen[c] > 0 and r.card_cast[c] == 0 for r in v43_results)
    value = sum(r.card_value[c] for r in v43_results)
    damage = sum(r.card_damage[c] for r in v43_results)
    draw_n = sum(r.card_draw[c] for r in v43_results)
    mana_n = sum(r.card_mana[c] for r in v43_results)
    saves = sum(r.card_protection[c] for r in v43_results)
    attacks = sum(r.card_attacks[c] for r in v43_results)
    turns = sum(r.card_turns_in_hand[c] for r in v43_results)

    denom = max(1, games_seen)
    cast_rate = games_cast / denom
    dead_rate = games_dead / denom
    hand_drag = turns / max(1, sum(r.card_seen[c] for r in v43_results))

    raw = (
        2.8 * value / V43_GAMES
        + 0.045 * damage / V43_GAMES
        + 0.55 * draw_n / V43_GAMES
        + 0.38 * mana_n / V43_GAMES
        + 1.25 * saves / V43_GAMES
        + 0.06 * attacks / V43_GAMES
        + 0.80 * cast_rate
        - 0.95 * dead_rate
        - 0.035 * hand_drag
        + ROLE_BONUS43[c]
    )
    rank_rows_fixed.append({
        "Card": c,
        "Games seen": games_seen,
        "Cast rate when seen": cast_rate,
        "Dead-draw rate": dead_rate,
        "Damage/game": damage / V43_GAMES,
        "Observed value/game": value / V43_GAMES,
        "Protection saves/game": saves / V43_GAMES,
        "Raw score": raw,
    })

rank43 = pd.DataFrame(rank_rows_fixed)
lo, hi = rank43["Raw score"].min(), rank43["Raw score"].max()
rank43["Score / 100"] = 100 * (rank43["Raw score"] - lo) / (hi - lo if hi > lo else 1)
rank43 = rank43.sort_values("Score / 100", ascending=False).reset_index(drop=True)
rank43.insert(0, "Rank", range(1, len(rank43) + 1))
bottom43 = rank43.tail(20).sort_values("Score / 100")

rank43.to_csv("/mnt/data/cornbread_v4_3_full_card_ranking.csv", index=False)
bottom43.to_csv("/mnt/data/cornbread_v4_3_bottom20.csv", index=False)

print("EXCALIBUR (corrected ranking)")
print(rank43[rank43["Card"] == "Excalibur, Sword of Eden"].to_string(index=False, formatters={
    "Cast rate when seen": lambda x: f"{x:.1%}",
    "Dead-draw rate": lambda x: f"{x:.1%}",
    "Damage/game": lambda x: f"{x:.3f}",
    "Observed value/game": lambda x: f"{x:.3f}",
    "Score / 100": lambda x: f"{x:.1f}",
}))
print("\nCORRECTED BOTTOM 20")
print(bottom43[["Rank","Card","Score / 100","Cast rate when seen","Dead-draw rate","Observed value/game"]].to_string(
    index=False,
    formatters={
        "Score / 100": lambda x: f"{x:.1f}",
        "Cast rate when seen": lambda x: f"{x:.1%}",
        "Dead-draw rate": lambda x: f"{x:.1%}",
        "Observed value/game": lambda x: f"{x:.3f}",
    }
))