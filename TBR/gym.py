import random
from . import cfg
from .player import XP_P_STRENGTH
from . import sfx

SETS = 3
REPS = 5
MAX_STR = 30
STRAIN_DMG = 3


def success_ch(player, weight):
    return max(30, min(95, 95 - weight * 14 + player.strength * 1.5))


def gym(term, player, name, state, on_done):
    state.setdefault("gym", {}).setdefault(name, SETS)
    term.say(f"\n== {name} == (sets left: {state['gym'][name]})", col=cfg.ACCENT)

    def ask_weight():
        left = state["gym"][name]
        if left <= 0:
            term.say(
                "Your arms are like a jelly now. No more lifting here bro.",
                col=cfg.DIM,
            )
            on_done()
            return
        opts = [
            "Light weight (safe, but little progress)",  # slow and steady wins the race
            "Medium weight (balanced)",
            "Heavy weight (high risk high reward)",
            "Leave",
        ]

        def on_pick(pick):
            if pick == 3:
                on_done()
                return
            weight = pick + 1
            chance = success_ch(player, weight)
            term.say(f"{REPS} reps. Success chance per rep ~{int(chance)}%.")
            do_rep(1, 0, 0, weight, chance)

        term.menu("CHOOSE YOUR WEIGHT:", opts, on_pick)

    def do_rep(rep, reps_ok, fails, weight, chance):
        if rep > REPS:
            finish_set(reps_ok, fails, weight)
            return

        def on_push():
            if random.random() * 100 < chance:
                term.say(f"   Rep {rep}: smooth.. like butter (+)", col=cfg.BORDER)
                do_rep(rep + 1, reps_ok + 1, fails, weight, chance)
            else:
                term.say(f"   Rep {rep}: you wobble... (x)", col=cfg.BAD)
                do_rep(rep + 1, reps_ok, fails + 1, weight, chance)

        term.pause(f"Rep {rep}: PUSH! (Enter)", on_push)

    def finish_set(reps_ok, fails, weight):
        state["gym"][name] -= 1
        left = state["gym"][name]
        gaind = weight * reps_ok
        player.muscle += gaind
        term.say(f"Set done: {reps_ok}/{REPS} reps -> +{gaind} muscle.")
        while player.muscle >= XP_P_STRENGTH and player.strength < MAX_STR:
            player.muscle -= XP_P_STRENGTH
            player.strength += 1
            term.say(
                f"STRENGTH UP! You've gotten stronger.. ({player.strength})",
                col=cfg.ACCENT,
            )
            sfx.play("levelup")
        if fails >= 3:
            strain = min(STRAIN_DMG, player.hp - 1)
            if strain > 0:
                player.hp -= strain
                term.say(f"You strained something. -{strain} HP welp.", col=cfg.BAD)
                sfx.play("hurt")
        term.say(f"(sets left: {left})", col=cfg.DIM)
        ask_weight()

    ask_weight()
