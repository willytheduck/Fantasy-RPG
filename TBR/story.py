from dataclasses import dataclass
def S(txt):
    return {"kind": "story", "text": txt}
def F(enemy, pre=""):
    return {"kind": "fight", "enemy": enemy, "text": pre}
def B(enemy, pre=""):
    return {"kind": "boss", "enemy": enemy, "text": pre}
def L(kind, key, txt=""):
    return {"kind": "loot", "loot": kind, "key": key, "text": txt}
def G(name, txt=""):
    return {"kind": "gym", "name": name, "text": txt}

@dataclass
class Route:
    title: str
    intro: str
    rooms: list
    outro: str
ROUTES = [
    Route(
        title="THE RUINS",
        intro=(
            "Long ago, humans and monsters shared the Earth. The humans, afraid of the one "
            "thing that could hurt them, attacked. The monsters lost, and seven great "
            "magicians sealed them beneath Mount Ebott. \n"
            "They say anyone who climbs the mountain never comes back. Achild climed it "
            "anyway. And fell."
        ),
        rooms=[
            S(
                "You land on a bed of golden flowers. They broke your fall. Somewhere in the "
                "dark a small flower with a face smiles at you. 'Howdy! You're new to the "
                "Underground, aren't ya?' He teaches you how things work here. Something in his "
                "smile feels wrong."
            ),
            L(
                "food",
                "monster_candy",
                "A candy dish sits on a stone table. Someone is looking after this place.",
            ),
            G(
                "Ruins - Stone Block Room",
                "Giant stone blocks sit in a puzzle room, scuffed from years of pushing. You could use them as weights.",
            ),
            F(
                "froggit",
                "Something hops in the dark. It doesn't look dangerous. It doesn't look confident, either.",
            ),
            L(
                "weapon",
                "toy_knife",
                "A plastic knife lies in a corner, left behind by a child who came here before you.",
            ),
            L(
                "armor",
                "ribbon",
                "A faded ribbon, tied to a dead vine. It belonged to the same child, you think.",
            ),
            S(
                "A shelf of old books. One tells how, after the war, the monsters walked deep "
                "into the earth until they reached the end of the cavern and called it 'Home.' "
                "It smells like cinnamon here."
            ),
            L(
                "hpup",
                4,
                "A golden glow pulses above a small pedestal. You feel more determined.",
            ),
            F(
                "whimsun",
                "A tiny moth-like monster flutters toward you, already apologizing.",
            ),
            F("moldsmal", "A mound of gelatin wobbles out of the shadows."),
            B(
                "toriel",
                "A tall goat-like woman steps out of the hallfway. She once ruled the Underground beside the king. She left when he decided that every human who fell here must die. She's been waiting at the exit ever since.",
            ),
        ],
        outro=(
            "The Ruins' door opens. A cold wind blows snowflakes in. Far behind you, "
            "a flower watches you go."
        ),
    ),
    Route(
        title="SNOWDIN",
        intro=(
            "Snow crunches under your feet. A tall, loud silhouette waves from the trees. "
            "A short one in a blue jacket stands a little further away, hands in his pockets."
        ),
        rooms=[
            S(
                "A broken sentry station. A skeleton named Sans sits behind it, 'working.' "
                "His brother Papyrus keeps setting puzzles for you, because he dreams of "
                "capturing a human and joining the Royal Guard."
            ),
            L("armor", "bandage", "A first aid kit sticks out of a snow drift."),
            F(
                "snowdrake",
                "A bird-shaped silhouette swoops overhead, laughing at its own joke.",
            ),
            G(
                "Snowding - Papyrus's Cool Dude Gym",
                "Papyrus has set up weights in the snow. 'THIS IS FOR SPECIAL TRAINING!' says his hand-painted sign. 'FOR BECOMING A GREAT GUARDSMAN!'"
            )
        ]
    )
]