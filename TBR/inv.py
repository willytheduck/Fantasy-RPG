from . import cfg
from .items import WEAPON, ARMOR, FOOD

def food_lbl(key):
    f = FOOD[key]
    return f"{f.name} (+{'ALL' if f.heal == 999 else f.heal})"
def inv_menu(term, player, on_done, in_battle=False):
    opts = (
        ["Eat food", "Back"]
        if in_battle
        else ["Eat food", "Equip weapon", "Equip armor", "Back"]
    )
    def reopen():
        inv_menu(term, player, on_done, in_battle)
    def on_pick(idx):
        choice = opts[idx]
        if choice == "Back":
            on_done(False)
            return
        if choice == "Eat food":
            if not player.items:
                term.say("hmm.... You have nothing...", col=cfg.DIM)
                reopen()
                return
            names = [food_lbl(k) for k in player.items] + ["Cancel"]
            def on_food(p):
                if p == len(player.items):
                    reopen()
                    return
                player.eat(term, p)
                if in_battle:
                    on_done(True)
                else:
                    reopen()
            term.menu("What you gonna eat?", names, on_food)
        elif choice == "Equip weapon":
            names = [
                f"{WEAPON[w].name} (+{WEAPON[w].dmg})"
                + (" [equipped]" if w == player.weapon else "")
                for w in player. wpns_owned
            ] + ["Cancel"]
            def on_wpn(p):
                if p < len(player.wpns_owned):
                    player.weapon = player.wpns_owned[p]
                    term.say(f"You equipped {WEAPON[player.weapon].name}.", col=cfg.ACCENT)
                reopen()
            term.menu("Which weapon?", names, on_wpn)
        elif choice == "Equip armor":
            if not player.arms_owned:
                term.say("hmm... You have no armor.", col=cfg.DIM)
                reopen()
                return
            names = [
                f"{ARMOR[a].name} (DEF {ARMOR[a].defense})"
                + (" [equipped]" if a == player.armor else "")
                for a in player.arms_owned
            ] + ["Cancel"]
            def on_arm(p):
                if p < len(player.arms_owned):
                    player.armor = player.arms_owned[p]
                    term.say(
                        f"You equipped {ARMOR[player.armor].name}.", col=cfg.ACCENT
                    )
                reopen()
            term.menu("Which armor?", names, on_arm)
    term.menu("-- INVENTORY --", opts, on_pick)
