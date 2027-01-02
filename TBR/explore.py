from . import cfg
from .term import hp_bar
from .items import WEAPON, ARMOR, FOOD
from .inv import inv_menu
from .enemy import make_enemy
INV_LIMIT = 8
def give_loot(term,player,room):
    kind, key = room["loot"], room["key"]
    if room["text"]:
        term.say(room["text"], slow=True)
    if kind == "weapon":
        w = WEAPON[key]
        term.say(f"You found: {w.name} (+{w.dmg})! {w.desc}", col=cfg.ACCENT)
        if key not in player.wpns_owned:
            player.wpns_owned.append(key)
        if w.dmg > WEAPON[player.weapon].dmg:
            player.weapon = key
            term.say(f"You equipped the {w.name}.", col=cfg.BORDER)
    elif kind == "armor":
        a = ARMOR[key]
        term.say(f"You found: {a.name} (DEF {a.defense})! {a.desc}", col=cfg.ACCENT)
        if key not in player.arms_owned:
            player.arms_owned.append(key)
            if a.defense > player.defense:
                player.armor = key
                term.say(f"You equipped the {a.name}.", col=cfg.BORDER)
    elif kind == "food":
        f = FOOD[key]
        term.say(f"You found: {f.name}! {f.desc}", col=cfg.ACCENT)
        if len(player.items) >= INV_LIMIT:
            term.say(
                "OOF... Your pocket are full... you have to leave something behind..",
                col=cfg.BAD,
            )
        else:
            player.items.append(key)
            term.say("Added to your inventory. nice!", col=cfg.BORDER)
    elif kind == "hpup":
        player.max_hp += key
        player.hp += key
        term.say(f"MAx HP UP! +{key} (now {player.max_hp}) WOW!", col=cfg.ACCENT)
def room_menu(term, player, room, state, quiet, on_continue, on_gym=None):
    opts = ["Continue", "Inv", "Status"]
    if room["kind"] == "gym":
        opts.append("Train (weightlifting)")
    if quiet and not state["heal_used"]:
        opts.append("Rest (one-time full heal for this route)")
    def reopen():
        room_menu(term, player,room,state,quiet, on_continue,on_gym)
    def on_pick(idx):
        choice = opts[idx]
        if choice == "Continue":
            on_continue()
        elif choice == "Inv":
            inv_menu(term,player,lambda _: reopen(), in_battle=False)
        elif choice == "Status":
            player.status(term)
            reopen()
        elif choice.startswith("Train"):
            if on_gym:
                on_gym(room["name"], state,reopen)
            else:
                term.say("(Gym coming later)", col=cfg.DIM) #later on
                reopen()
        elif choice.startswith("Rest"):
            state["heal_used"] = True
            player.hp = player.max_hp
            term.say(
                "You rest. A warm feeling fills you with D e t e r m i n a t i o n .",
                slow=True,
                col=cfg.ACCENT,
            )
            term.say(
                f"HP fully restored!    {hp_bar(player.hp, player.max_hp)}",
                col=cfg.BORDER,
            )
            reopen()
    term.menu("\nWhat now? hmm...", opts, on_pick)
def run_route(term, player, route, index, on_done, on_battle=None, on_gym=None):
    state = {"heal_used": False, "gym": {}}
    term.clear()
    term.rule("=", col=cfg.ACCENT)
    term.say(f"ROUTE {index + 1}: {route.title}", col=cfg.ACCENT)
    term.rule("=", col=cfg.ACCENT)
    term.say(route.intro, slow=True)
    def step_room(idx):
        if idx >= len(route.rooms):
            if route.outro:
                term.rule()
                term.say(route.outro, slow=True)
                term.pause("(press Enter)", lambda: on_done("cleared"))
            else:
                on_done("cleared")
            return
        room = route.rooms[idx]
        kind = room["kind"]
        term.rule()
        term.say(f"[{route.title}    room {idx + 1}/{len(route.rooms)}]", col=cfg.DIM)
        def next_room():
            step_room(idx + 1)
        if kind in ("story", "gym"):
            term.say(room["text"], slow=True)
            room_menu(term, player,room,state,True,next_room,on_gym)
        elif kind == "loot":
            give_loot(term,player,room)
            room_menu(term,player,room,state,True,next_room,on_gym)
        else:
            enemy = make_enemy(room["enemy"],player)
            def start_fight():
                if on_battle:
                    on_battle(enemy, kind,after_fight)
                else:
                    term.say(
                        f"[Placeholder Fight: {enemy.name} | HP {enemy.hp}]",
                        col=cfg.ACCENT,
                    )
                    term.say(enemy.intro, slow=True)
                    term.pause("(press Enter to skip)", lambda: after_fight("spared"))
            def after_fight(result):
                if result == "dead":
                    on_done("dead")
                    return
                if kind == "boss":
                    player.last_boss = result
                msg = {
                    "killed": "\nYou won... but at what cost?.. (the enemy has been killed..)",
                    "spared": "\nYou chose mercy. They can live another day..",
                    "fled": "\nYou escaped. They can find you another day..",
                }[result]
                term.say(msg, col=cfg.BORDER if result == "spared" else cfg.FG)
                room_menu(term,player,room,state,False,next_room,on_gym)
            if room["text"]:
                term.say(room["text"], slow=True)
                term.pause("(press Enter)", start_fight)
            else:
                start_fight()
    term.pause("(press Enter)", lambda: step_room(0))