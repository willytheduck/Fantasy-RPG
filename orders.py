import random

ADVENTURES = [
    {"who": "Bram (Cave Scout)", "dun": "Hollow Cave", "col": (190, 140, 90)},
    {"who": "Pip (Moss Herbalist)", "dun": "Mossy Grotto", "col": (95, 175, 115)},
    {"who": "Sera (Frost Delver)", "dun": "Frost Mine", "col": (120, 175, 225)},
    {"who": "Vorn (Furnace Guard)", "dun": "Keep Furnace", "col": (205, 95, 75)},
]

SEEDS = ("Sunberry Seed", "Lemon Seed", "Pepper Seed", "Nightcap Spore", "Bitter Seed")
TIER_NAMES = {1: "Sloppy", 2: "Clean", 3: "Pure Nectar"}


def make_order(rep):
    adv = random.choice(ADVENTURES)
    pool = ["sweet", "sour", "spicy"]
    if rep >= 40:
        pool.append("bitter")
    n_flavs = 2 if (rep >= 20 and random.random() < 0.6) else 1
    flavs = random.sample(pool, n_flavs)
    if rep >= 75 and random.random() < 0.45:
        min_tier = 3
    elif rep >= 25 and random.random() < 0.65:
        min_tier = 2
    else:
        min_tier = 1
    ftxt = " + ".join(f.title() for f in flavs)
    tname = TIER_NAMES[min_tier]
    coins = 16 + 12 * n_flavs + 14 * min_tier

    return {
        "who": adv["who"],
        "dun": adv["dun"],
        "col": adv["col"],
        "flavs": flavs,
        "min_tier": min_tier,
        "coins": coins,
        "line": "Heading to "
        + adv["dun"]
        + "! Need a "
        + ftxt
        + " brew ("
        + tname
        + "+).",
    }


def eval_brew(order, brew):
    req = set(order["flavs"])
    got = set(brew["flavors"])
    hits = len(req & got)
    tainted = brew["name"].startswith("Bitter ") and "bitter" not in req
    good_tier = brew["tier"] >= order["min_tier"]
    if tainted or hits == 0:
        pay = max(3, order["coins"] // 8)
        return (
            "bad",
            pay,
            0,
            None,
            "Ack! What the hell is this?? Take " + str(pay) + "c and forget it.",
        )
    if hits == len(req) and good_tier:
        bonus = 10 if brew["tier"] > order["min_tier"] else 0
        pay = order["coins"] + bonus
        seed = random.choice(SEEDS) if random.random() < 0.65 else None
        mood = "spicy" if "spicy" in got else ("sour" if "sour" in got else "great")
        return (
            mood,
            pay,
            15,
            seed,
            "Incredible! Exactly what I needed! (+" + str(pay) + "c) nice!",
        )
    pay = max(6, order["coins"] // 2)
    return "ok", pay, 5, None, "Not quite what I asked, but ok ig. (+" + str(pay) + "c)"
