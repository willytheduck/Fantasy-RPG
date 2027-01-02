import random
from . import cfg
from .term import hp_bar
from . import sfx
ARROW = {"w": "^", "a": "<", "s": "v", "d": ">"}
HIT_D = 4
BASE_T = 2.5
TIME_P_A = 0.9
SP_TIME = 4.0
_legend_shown = False
def hit_dmg(player, enemy, hit_d=HIT_D):
    return max(1, (enemy.atk - player.defense)//hit_d + random.randint(0,1))
def dodge_atk(term,player,enemy,kind,on_done,hit_d=HIT_D,crt=None):
    global _legend_shown
    per_hit = hit_dmg(player, enemy, hit_d)
    def finish(hits):
        if hits == 0:
            term.say("   Dam you're good. You managed to dodge it all! HOLY", col=cfg.BORDER)
            sfx.play("confirm")
            on_done()
            return
        dmg = hits * per_hit
        player.hp -= dmg
        sfx.play("hurt")
        if crt:
            crt.shake(min(6,2+hits),0.18)
        term.say(
            f"  You took {hits} hit(s)! -{dmg} HP   {hp_bar(player.hp, player.max_hp)}",
            col=cfg.BAD,
        )
        on_done()
    if kind == "dodge":
        n = random.randint(*enemy.seq_len)
        seq = [random.choice("wasd") for _ in range(n)]
        term.say("\n>> ATK INCOMING! " + " ".join(ARROW[c] for c in seq),col=cfg.ACCENT)
        if not _legend_shown:
            term.say(
                "   Type the matching keys FAST: w: ^, a: <, s: v, d: >    ", col=cfg.DIM
            )
            _legend_shown = True
        limit = BASE_T + TIME_P_A * n
        def on_ans(ans,elapsed,timed_out):
            ans = "".join(ans.split())
            miss= sum(1 for i, c in enumerate(seq) if i >= len(ans) or ans[i] != c)
            miss += max(0,len(ans) -n)
            if timed_out or elapsed > limit:
                miss += 1
                term.say(
                    f"  Bruh.. You're too slow! Welp. ({elapsed:.1f}s/{limit:.1f}s)", col=cfg.BAD,
                )
            finish(min(miss,n))
        def preview(buf):
            return " ".join(ARROW.get(c, "?") for c in buf.lower() if not c.isspace())
        
        term.timed_ask("    dodge> ",limit,on_ans, col=cfg.ACCENT, preview_fn=preview)
    elif kind == "blue":
        term.say(
            "\n>> BLUE ATK! DON'T MOVE! type  stop  to hold still.", col=cfg.BLUE_ATK
        )
        def on_blue(ans, elapsed, timed_out):
            hits = 2 if (timed_out or ans != "stop" or elapsed > SP_TIME) else 0
            finish(hits)
        term.timed_ask("    dodge> ", SP_TIME, on_blue, col=cfg.BLUE_ATK)
    else:
        term.say(
            "\n>> ORANGE ATK! KEEP MOVING! type  go  to keep moving.", col=cfg.ORG_ATK
        )
        def on_orange(ans, elapsed, timed_out):
            hits = 2 if (timed_out or ans !="go" or elapsed > SP_TIME) else 0
            finish(hits)
        term.timed_ask("    dodge> ", SP_TIME, on_orange, col=cfg.ORG_ATK)
def enemy_turn(term,player,enemy,on_done,hit_d=HIT_D,crt=None):
    total = random.randint(*enemy.volleys)
    def next_volley(i):
        if i >= total or player.hp <= 0:
            on_done()
            return
        kind = random.choice(enemy.kinds)
        dodge_atk(term,player,enemy,kind,lambda:next_volley(i+1),hit_d,crt)
    next_volley(0)