import random
from . import cfg
from .term import hp_bar
from .items import WEAPON
from .inv import inv_menu
PLAYER_DMG_MULT = 3
MISS_CHANCE = 0.10
CRIT_CHANCE = 0.12
FLEE_CHANCE = 0.60
class Battle:
    def __init__(self,term,player,enemy,on_done,dmg_mult=PLAYER_DMG_MULT,crt=None,on_enemy_turn=None):
        self.term = term
        self.player = player
        self.enemy = enemy
        self.on_done = on_done
        self.dmg_mult = dmg_mult
        self.crt = crt
        self.on_enemy_turn = on_enemy_turn
        self.taunt_shown = [False]*len(enemy.taunts)
    def start(self):
        self.term.rule("*", col=cfg.ACCENT)
        self.term.say(self.enemy.intro, slow=True, col=cfg.ACCENT)
        self.term.rule("*", col=cfg.ACCENT)
        self.turn_menu()
    def turn_menu(self):
        e, p = self.enemy, self.player
        self.term.say(
            f"\n{e.name}: {hp_bar(e.hp,e.max_hp)} mercy {e.mercy}%", col=cfg.ACCENT
        )
        self.term.say(f"{p.name}: {hp_bar(p.hp,p.max_hp)}", col=cfg.BORDER)
        opts = ["FIGHT", "ACT", "ITEM", "MERCY"]
        self.term.menu("Hmm...", opts, self._on_choice)
    def _on_choice(self,idx):
        choice = ["FIGHT", "ACT", "ITEM", "MERCY"][idx]
        #temp (coming later)
        if choice == "FIGHT":
            self.do_fight()
        elif choice == "ACT":
            self.term.say("ACT", col=cfg.DIM)
            self.end_turn()
        elif choice == "ITEM":
            self.term.say("ITEM", col=cfg.DIM)
            self.end_turn()
        else:
            self.term.say("MERCY", col=cfg.DIM)
            self.end_turn()
    def end_turn(self):
        e = self.enemy
        for i, (frac, line) in enumerate(e.taunts):
            if not self.taunt_shown[i] and e.hp <= e.max_hp *frac:
                self.taunt_shown[i] = True
                self.term.say(line, slow=True, col=cfg.ACCENT)
        if not e.boss or random.random() < 0.5:
            self.term.say(random.choice(e.flavor), col=cfg.DIM)
        self.turn_menu()
    def calc_dmg(self):
        raw = (self.player.atk + random.randint(-2,2)) * self.dmg_mult
        return max(1,raw-self.enemy.defense)
    def do_fight(self):
        e, p = self.enemy, self.player
        self.term.say(f"\nYou atk {e.name} with {WEAPON[p.weapon].name}!")
        if random.random() < MISS_CHANCE:
            self.term.say("...and you miss. RIP", col=cfg.DIM)
            self.end_turn()
            return
        dmg = self.calc_dmg()
        if random.random() < CRIT_CHANCE:
            dmg = int(dmg*1.5)+1
            self.term.say("CRITICAL HIT! lucky...", col=cfg.ACCENT)
            if self.crt:
                self.crt.shake(5,0.18)
        elif self.crt:
            self.crt.shake(2,0.10)
        e.hp -= dmg
        self.term.say(
            f"{e.name} takes {dmg} damage!  {hp_bar(e.hp,e.max_hp)}",
            col=cfg.FG,
        )
        if e.hp <= 0:
            self.term.say(e.die_txt, slow=True, col=cfg.BAD)
            p.kills += 1
            self.on_done("killed")
        else: self.end_turn()
    def do_act(self):
        e = self.enemy
        