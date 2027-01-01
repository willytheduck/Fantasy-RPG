import copy
from dataclasses import dataclass, field

@dataclass
class Enemy:
    key: str
    name: str
    hp: int
    atk: int
    defense: int
    intro: str
    flavor: list
    acts: dict
    volleys: tuple = (1,2)
    seq_len: tuple = (2,3)
    kinds: list = field(default_factory=lambda: ["dodge"])
    spare_txt: str = "You spared them. Good job! They can live another day!"
    die_txt: str = "They crumbled into dust... why...?"
    boss: bool = False
    taunts: list = field(default_factory=list)
    block_spare: str = ""
    max_hp: int = 0
    mercy: int = 0
    def __post_init__(self):
        self.max_hp = self.hp
ENEMY_DATA = {
    #Ruins
    "froggit": dict(
        name="Froggit",
        hp=30,
        atk=4,
        defense=5,
        intro="Froggit hopped close!",
        flavor=[
            "Froggit doesn't seem to know why it's here.",
            "Froggit hops to and fro.",
            "The battlefield is filled with the smell of mustard seed.",
            "You are intimidated by Froggit's raw strength. Only kidding.",
        ],
        acts={
            "Compliment": (
                "Froggit didn't understand what you said, but was flattered anyway.",
                50,
            ),
            "Threaten": (
                "Froggit didn't understand what you said, but was scared anyway.",
                25,
            ),
        },
    ),
    "whimsun": dict(
        name="Whimsun",
        hp=10,
        atk=5,
        defense=0,
        intro="Whimsun approached meekly!",
        flavor=[
            "Whimsun continues to mutter apologies.",
            "Whimsun avoids eye contact.",
            "Whimsun is fluttering.",
            "It's starting to smell like lavender and monthballs.",
        ],
        acts={
            "Console": (
                "Halfway through your first word, Whimsun bursts into tears and runs away.",
                60,
            ),
            "Terrorize": (
                "You raise your arms and wiggle your fingers. Whimsun freaks out!",
                100,
            ),
        },
    ),
    "moldsmal": dict(
        name="Moldsmal",
        hp=50,
        atk=6,
        defense=0,
        intro="Moldsmal blocked the way!",
        flavor=[
            "Moldsmal waits pensively.",
            "Moldsmal burbles quietly.",
            "Moldsmal is ruminating.",
            "The aroma of lime gelating wafts through.",
        ],
        acts={
            "Flirt": (
                "You wiggle your hips. Mold smal wiggles back. What a meaningful conversation!",
                60,
            ),
            "Imitate": (
                "You lie immobile with Moldsmal. You feel like you understand the world a little better.",
                50,
            ),
        },
    ),
    "toriel": dict(
        name="Toriel",
        hp=110,
        atk=14,
        defense=15,
        boss=True,
        volleys=(2,2),
        intro="Toriel block the way!",
        flavor=[
            "Toriel looks through you.",
            "Toriel prepares a magical attack.",
            "Toriel takes a deep breath.",
            "Toriel is acting aloof.",
        ],
        acts={
            "Talk": ("You say you just want to go home. Toriel flinches", 30),
            "Hug": ("You step into the flames and hug her", 45),
            "Stay": ("You stand still. She can't bring herself to attack you (Stay with me Mayonaka no doa o tataki :P)", 40),
        },
        spare_txt="Toriel decided to let you go.. 'Ah.. go on then, my child.'",
        die_txt="Toriel's flames fade away... 'Be.. good, won't you...? M y  c h i l d .",
        taunts=[(0.5, "Toriel: 'Plase, just turn back, my child.'")],
    ),
    #Snowdin
    "snowdrake": dict(
        name="Snowdrake",
        hp=74,
        atk=12,
        defense=7,
        intro="Snowdrake flutters forth!",
        flavor=[
            "Snowdrake is assessing the crowd.",
            "Snowdrake is practicing its next pun.",
            "Snowdrake is smiling at its own bad joke.",
            "It smells like a wet pillow.",
        ],
        acts={
            "Heckle": ("You boo the Snowdrake", 50),
            "Joke": ("You make a bad ice pun.", 70),
        },
    ),
    "icecap": dict(
        name="Ice Cap",
        hp=48,
        atk=11,
        defense=4,
        intro="Icecap struts into view.",
        flavor=[
            "It's snowing dandruff.",
            "Ice Cap also wants a hat for its nose.",
            "Ice Cap makes sure its hat is still there.",
            "Ice Cap is thingking about a certain article of clothing.",
            "Here comes that new clothes smell.",
        ],
        acts={
            "Ignore": ("You manage to tear your eyes away from Ice Cap's hat.", 30),
            "Steal": (
                "You tried to steal Ice Cap's hat... And succeeded! (It melts in your hands...)",
                60,
            ),
        },
    ),
    "doggo": dict(
        name="Doggo",
        hp=70,
        atk=13,
        defense=7,
        intro="Doggo blocks the way!",
        flavor=[
            "Doggo is too suspicious of your movements.",
            "Doggo can't seem to find anything.",
        ],
        kinds=["dodge", "blue"],
        acts={
            "Pet": ("You pet Doggo.", 100),
            "Stick": (
                "You threw the stick and the dog ran to get it. You played fetch for a while.",
                60,
            ),
        },
    ),
    "greater_dog": dict(
        name="Greater Dog",
        hp=105,
        atk=15,
        defense=8,
        intro="It's the Greater Dog.",
        flavor=[
            "Greater Dog is watching you intently.",
            "Greater Dog is waiting for your command.",
            "It smells like freshly-squeezed puppy juice.",
            "Greater Dog is seeking affection.",
        ],
        acts= {
            "Pet": ("Greater Dog is too far away to pet. You just pet the air. But.. atleast you tried", 45)
            "Beckon": ("You call the Greater Dog. It bounds")
        }
    )

}