import random
from . import cfg
from .term import hp_bar
from .items import WEAPON
from .inv import inv_menu
from . import sfx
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
        sfx.play("encounter")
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
            self.do_act()
        elif choice == "ITEM":
            inv_menu(self.term,self.player,lambda used: self.end_turn() if used else self.turn_menu(),in_battle=True)
        else:
            self.do_mercy()
    def end_turn(self):
        e,p = self.enemy, self.player
        for i, (frac, line) in enumerate(e.taunts):
            if not self.taunt_shown[i] and e.hp <= e.max_hp *frac:
                self.taunt_shown[i] = True
                self.term.say(line, slow=True, col=cfg.ACCENT)
        if not e.boss or random.random() < 0.5:
            self.term.say(random.choice(e.flavor), col=cfg.DIM)
        def after_atk():
            if p.hp <= 0:
                self.on_done("dead")
            else:
                self.turn_menu()
        if self.on_enemy_turn:
            self.on_enemy_turn(p,e,after_atk)
        else:
            dmg = max(1, (e.atk-p.defense)//2)
            p.hp -= dmg
            if self.crt:
                self.crt.shake(3,0.14)
            self.term.say(
                f"  {e.name} hits you! -{dmg} HP   {hp_bar(p.hp, p.max_hp)}",
                col=cfg.BAD,
            )
            after_atk()
    def calc_dmg(self):
        raw = (self.player.atk + random.randint(-2,2)) * self.dmg_mult
        return max(1,raw-self.enemy.defense)
    def do_fight(self):
        e, p = self.enemy, self.player
        self.term.say(f"\nYou atk {e.name} with {WEAPON[p.weapon].name}!")
        if random.random() < MISS_CHANCE:
            sfx.play("deny")
            self.term.say("...and you miss. RIP", col=cfg.DIM)
            self.end_turn()
            return
        dmg = self.calc_dmg()
        crt = random.random() < CRIT_CHANCE
        if crt:
            dmg = int(dmg*1.5)+1
            self.term.say("CRITICAL HIT! lucky...", col=cfg.ACCENT)
            if self.crt:
                self.crt.shake(5,0.18)
        elif self.crt:
            self.crt.shake(2,0.10)
        sfx.play("crit" if crt else "hit")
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
        names = ["Check"] + list(e.acts.keys()) + ["Back"]
        def on_act(idx):
            pick = names[idx]
            if pick == "Back":
                self.turn_menu()
                return
            if pick == "Check":
                self.term.say(
                    f"{e.name.upper()} HP {e.hp}/{e.max_hp} ATK {e.atk} DEF {e.defense}",
                    col=cfg.ACCENT,
                )
                self.term.say(f"Mercy: {e.mercy}%   (reach 100% to spare)")
                self.end_turn()
                return
            txt, gain = e.acts[pick]
            self.term.say(txt)
            if e.block_spare:
                self.term.say(e.block_spare, col=cfg.BAD)
                self.end_turn()
                return
            e.mercy = min(100,e.mercy+gain)
            if e.mercy >= 100:
                self.term.say(
                    f"{e.name} doesn't want to fight anymore. (You can SPARE em! (DO IT!))",
                    col=cfg.BORDER,
                )
            else:
                self.term.say(f"(Mercy {e.mercy}%)", col=cfg.DIM)
            self.end_turn()
        self.term.menu(f"ACT on {e.name}:", names, on_act)
    def do_mercy(self):
        e,p = self.enemy, self.player
        opts = ["Spare", "Flee", "Back"]
        def on_mercy(idx):
            pick = opts[idx]
            if pick == "Back":
                self.turn_menu()
                return
            if pick == "Spare":
                if e.block_spare:
                    self.term.say(e.block_spare, col=cfg.BAD)
                    self.end_turn()
                    return
                if e.mercy >= 100:
                    self.term.say(e.spare_txt, slow=True, col=cfg.BORDER)
                    p.spares += 1
                    self.on_done("spared")
                    return
                self.term.say(
                    f"{e.name} isn't ready to be spared yet...", col=cfg.DIM
                )
                self.end_turn()
                return
            if e.boss:
                self.term.say("NUH UH", col=cfg.BAD)
                self.end_turn()
                return
            if random.random() < FLEE_CHANCE:
                self.term.say("You flee.", col=cfg.DIM)
                self.on_done("fled")
            else:
                self.term.say("NUH UH", col=cfg.BAD)
                self.end_turn()
        self.term.menu("MERCY:", opts,on_mercy)