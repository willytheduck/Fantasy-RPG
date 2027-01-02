from . import cfg
from .items import WEAPON, ARMOR, FOOD
from .term import hp_bar
from . import sfx
XP_P_STRENGTH = 8

class Player:
    def __init__(self, name="Frisk"):
        self.name = name
        self.max_hp = 30
        self.hp = 30
        self.strength = 1
        self.muscle = 0
        self.weapon = "stick"
        self.armor = None
        self.wpns_owned = ["stick"]
        self.arms_owned = []
        self.items = ["monster_candy", "monster_candy"]
        self.kills = 0
        self.spares = 0
        self.last_boss = "killed"
    @property
    def atk(self):
        return WEAPON[self.weapon].dmg + self.strength
    @property
    def defense(self):
        return ARMOR[self.armor].defense if self.armor else 0
    def heal(self,amount):
        before = self.hp
        self.hp = min(self.max_hp, self.hp + amount)
        return self.hp - before
    def eat(self,term, idx):
        food = FOOD[self.items.pop(idx)]
        heald = self.heal(food.heal)
        term.say(f"Yum! You ate {food.name}.", col=cfg.BORDER)
        sfx.play("heal")
        if heald == 0:
            term.say("HP is already full... why? but it was tasty though. YUM!")
        elif self.hp == self.max_hp:
            term.say(f"HP fully restored! (+{heald})", col=cfg.ACCENT)
        else:
            term.say(f"You recovered {heald} HP!", col=cfg.ACCENT)
    def status(self, term):
        term.rule("-")
        term.say(f"{self.name}  HP {hp_bar(self.hp, self.max_hp)}", col=cfg.BORDER)
        term.say(f"STRENGTH {self.strength} (muscle {self.muscle}/{XP_P_STRENGTH} to next)")
        w = WEAPON[self.weapon]
        term.say(f"WEAPON   {w.name} (+{w.dmg})    -> total ATK {self.atk}")
        arm = ARMOR[self.armor].name if self.armor else "none"
        term.say(f"ARMOR    {arm} (DEF {self.defense})")
        term.say(f"Kills: {self.kills}  Spared: {self.spares}")
        term.rule("=")