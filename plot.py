import random
import pygame
from settings import *
from items import tool_power

CROPS = {
    "Radish Seed": {"crop": "Radish", "days": 1, "xp": 3, "color": (220,80,110)},
    "Carrot Seed": {"crop": "Carrot", "days": 2, "xp": 6, "color": (240,140,40)},
    "Pumpkin Seed": {"crop": "Pumpkin", "days": 3, "xp": 10, "color": (230,110,20)},
    "Sunberry Seed": {"crop": "Sunberry", "days": 1, "xp": 5, "color": (255,190,70), "special": True},
    "Lemon Seed": {"crop": "Sour Lemon", "days": 2, "xp": 7, "color": (240,230,70), "special": True},
    "Pepper Seed": {"crop": "Ember Pepper", "days": 2, "xp": 8, "color": (235,65,50), "special": True},
    "Nightcap Spore": {"crop": "Nightcap Shroom", "days": 3, "xp": 11, "color": (160,80,220), "special": True},
    "Bitter Seed": {"crop": "Bitter Root", "days": 3, "xp": 12, "color": (150,95,65), "special": True},
}

def clock_txt(now):
    t = now + DAY_SHOUR*DAY_LEN/24
    day = int(t//DAY_LEN) + 1
    hours = (t%DAY_LEN)/DAY_LEN*24
    return ("Day "+str(day)+" "+str(int(hours)).zfill(2)+":"+str(int((hours%1)*60)).zfill(2))
class Plot:
    def __init__(self,x,y,special=False):
        self.pos = pygame.Vector2(x,y)
        self.size = TILE_SIZE
        self.name = "Plot"
        self.special = special
        self.state = "empty" #empty, tilled, planted
        self.seed = None
        self.planted_at = 0.0 #play_time when planted
    def rect(self):
        return pygame.Rect(int(self.pos.x), int(self.pos.y), self.size, self.size)
    def growth(self, now):
        if self.state != "planted":
            return 0.0
        total = CROPS[self.seed]["days"]*DAY_LEN
        return min(1.0, (now-self.planted_at)/total)
    def action_label(self,now,seed):
        if self.state == "empty":
            return "[E] Till"
        if self.state == "tilled":
            return "[E] Plant"
        g = self.growth(now)
        if g >= 1:
            return "[E] Harvest"
        return "Growing " + str(int(g*100)) + "%"
    def interact(self,player,seed,now):
        if self.state == "empty":
            if tool_power(player.inventory, "hoe") ==0:
                return False, "You need a hoe."
            self.state = "tilled"
            return True, None
        if self.state == "tilled":
            if seed is None:
                return False, "You have no seeds. (Go buy 1)"
            if seed not in CROPS:
                return False, "Uknown seed."
            is_special = CROPS[seed].get("special", False)
            if is_special != self.special:
                msg = "Use the lower alchemy beds!" if is_special else "Plant regular crops in the upper plots!"
                return False, msg
            player.inventory[seed] -= 1
            self.seed = seed
            self.state = "planted"
            self.planted_at = now
            return True, "Planted " + CROPS[seed]["crop"] + "."
        g = self.growth(now)
        if g < 1:
            total = CROPS[self.seed]["days"] *DAY_LEN
            mins = int((total*(1-g))//60) +1
            return False, "Not ready. About " +str(mins) +" min left. (kalm)"
        return True, self.harvest(player)
    def harvest(self,player):
        d = CROPS[self.seed]
        n=1
        double = random.random() < player.dup_chance()
        if double:
            n = 2
        crop = d["crop"]
        player.gather(crop, n)
        lvls = player.gain_farmxp(d["xp"])
        self.state = "tilled"
        self.seed = None
        msg = "+" + str(n) + " " +crop
        if double:
            msg += " (double! Lucky..)"
        if lvls > 0:
            msg += "  Farming LV " + str(player.farm_lvl) +"!"
        return msg
    def draw(self,surface,camera,now):
        x=int(self.pos.x) - int(camera.x)
        y = int(self.pos.y) - int(camera.y)
        r = pygame.Rect(x,y, self.size,self.size)
        if self.state == "empty":
            border = (95, 65,115) if self.special else (50,78,50)
            pygame.draw.rect(surface, border, r,1)
            return
        pygame.draw.rect(surface, (110,75,45), r)
        pygame.draw.rect(surface, (80,55,32),r,1)
        if self.state == "planted":
            g = self.growth(now)
            stage = 4 if g >= 1 else int(g*4) # 0-3 growin, 4 ready
            h = 3 + stage*2
            w = 2+stage*2
            col = CROPS[self.seed]["color"] if stage == 4 else (80,170,70)
            pygame.draw.rect(surface, col, (x+8-w//2,y+14-h,w,h))
def make_farm_plots():
    regular = [
        Plot((6+2*i)*TILE_SIZE, (5+2*j)*TILE_SIZE, special=False)
        for j in range(4)
        for i in range(6)
    ]
    alchemy = [
        Plot((6+2*i)*TILE_SIZE, (14+2*j)*TILE_SIZE, special=True)
        for j in range(2)
        for i in range(6)
    ]
    return regular + alchemy
