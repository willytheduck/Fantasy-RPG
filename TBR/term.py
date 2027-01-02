import pygame
from . import cfg
from . import sfx
def load_font(size=13):
    return pygame.font.SysFont("consolas,dejavusansmono,couriernew,monospace", size)
def hp_bar(hp, max_hp, size=20):
    hp = max(0, hp)
    filld =int(size*hp/max_hp) if max_hp else 0
    return "[" + "#" * filld + "-" * (size - filld) + f"] {hp}/{max_hp}"
class Term:
    def __init__(self,box=cfg.BOX):
        self.box = pygame.Rect(box)
        self.ft = load_font(13)
        self.line_h = self.ft.get_height() + 2
        self.pad = 8
        self.max_w = self.box.w - self.pad * 2
        self.lines = []
        self.q = []
        self.cur = None
        self.shown = 0.0
        self.fast = False
        self.mode = None
        self.prompt = ""
        self.buf = ""
        self.valid = None
        self.on_done = None
        self.blink = 0.0
        self.m_title = ""
        self.m_opts = []
        self.m_cur = 0
        self.t_limit = 0.0
        self.t_elapsed = 0.0
        self.t_col = cfg.ACCENT
        self.t_preview = None
        self.scroll = 0
    @property
    def busy(self):
        return self.cur is not None or bool(self.q)
    def _push(self, txt, col):
        self.scroll = 0
        self.lines.append((txt, col))
        if len(self.lines) > cfg.MAX_HIST:
            self.lines = self.lines[-cfg.MAX_HIST :]
    def _wrap(self,txt):
        out = []
        for para in str(txt).split("\n"):
            words = para.split(" ")
            cur = ""
            for w in words:
                test = w if not cur else cur + " " + w
                if self.ft.size(test)[0] <= self.max_w:
                    cur = test
                else:
                    if cur:
                        out.append(cur)
                    cur = w
            out.append(cur)
        return out
    def say(self, txt="", slow=False, col=cfg.FG):
        for ln in self._wrap(txt):
            self.q.append((ln,col,slow))
    def rule(self, ch="-", col=cfg.DIM):
        cw = max(1, self.ft.size(ch)[0])
        self.q.append((ch*(self.max_w//cw), col, False))
    def skip_type(self):
        if self.cur is not None:
            self._push(self.cur[0], self.cur[1])
            self.cur = None
        while self.q:
            ln, col, _ = self.q.pop(0)
            self._push(ln, col)
    def update(self,dt):
        self.blink += dt
        while self.cur is None and self.q:
            ln, col, slow = self.q.pop(0)
            if not slow or self.fast or cfg.CHAR_D <= 0:
                self._push(ln, col)
            else:
                self.cur = (ln, col)
                self.shown = 0.0
        if self.cur is not None:
            before = int(self.shown)
            self.shown += dt/cfg.CHAR_D
            after = int(self.fast)
            if after > before and after % 3 ==0:
                sfx.play("blip")
            self.shown += dt/cfg.CHAR_D
            if int(self.shown) >= len (self.cur[0]):
                self._push(self.cur[0], self.cur[1])
                self.cur = None
        if not self.busy and self.mode == "timed_ask":
            self.t_elapsed += dt
            if self.t_elapsed >= self.t_limit:
                self._finish_timed(True)
    def draw(self,surf):
        pygame.draw.rect(surf, cfg.BG, self.box)
        pygame.draw.rect(surf, cfg.BORDER, self.box, 1)
        rows = (self.box.h - self.pad*2)//self.line_h
        all_vis = list(self.lines)
        if self.cur is not None:
            all_vis.append((self.cur[0][: int(self.shown)], self.cur[1]))
        elif not self.q:
            if self.mode == "menu":
                for i, opt in enumerate(self.m_opts):
                    sel = i == self.m_cur
                    prefix = "  > " if sel else "   "
                    col = cfg.ACCENT if sel else cfg.FG
                    all_vis.append((f"{prefix}{i+1}) {opt}", col))
            elif self.mode in ("pause", "ask", "timed_ask"):
                cur_ch = "_" if int(self.blink* 2) % 2 == 0 else ""
                if self.mode == "pause":
                    all_vis.append((f" {self.prompt} {cur_ch}", cfg.ACCENT))
                elif self.mode == "ask":
                    all_vis.append((f"{self.prompt}{self.buf}{cur_ch}", cfg.ACCENT))
                else:
                    pv = self.t_preview(self.buf) if self.t_preview else ""
                    line = f"{self.prompt}{self.buf}{cur_ch}"
                    if pv:
                        line += f"   [{pv}]"
                    all_vis.append((line, self.t_col))
                    rem = max(0.0, self.t_limit - self.t_elapsed)
                    ratio = rem/self.t_limit if self.t_limit > 0 else 0.0
                    fill = int(16*ratio)
                    bar = "[" + "#" *fill + "-" *(16-fill) + f"] {rem:.1f}s"
                    bcol = cfg.BAD if ratio <= 0.35 else self.t_col
                    all_vis.append(("   " + bar, bcol))
        max_sc = max(0,len(all_vis)-rows)
        self.scroll = min(self.scroll, max_sc)
        end = len(all_vis) - self.scroll
        start = max(0, end - rows)
        vis = all_vis[start:end]
        y = self.box.y + self.pad
        for txt, col in vis:
            if txt:
                surf.blit(self.ft.render(txt,False, col), (self.box.x+self.pad,y))
            y+= self.line_h
        if self.scroll > 0:
            sc = self.ft.render(f"[^ +{self.scroll}]", False, cfg.ACCENT)
            surf.blit(sc, (self.box.right - sc.get_width() - 6, self.box.bottom - 16))
    def clear(self):
        self.lines.clear()
        self.q.clear()
        self.cur = None
        self.mode = None
        self.buf = ""
        self.on_done = None
        self.t_preview = None
        self.scroll = 0
    def pause(self,msg="(press Enter)", on_done=None):
        self.mode = "pause"
        self.prompt = msg
        self.buf = ""
        self.on_done = on_done
    def ask(self,prompt="> ", valid=None, on_done=None):
        self.mode = "ask"
        self.prompt = prompt
        self.buf = ""
        self.valid = valid
        self.on_done = on_done
    def _key_char(self, key, uni=""):
        if uni and len(uni) == 1 and uni.isprintable():
            return uni
        name = pygame.key.name(key)
        if len(name) == 1 and name.isalnum():
            return name
        if key == pygame.K_SPACE:
            return " "
        return ""
    def handle_key(self, key, uni=""):
        if key in (pygame.K_PAGEUP, pygame.K_LEFTBRACKET):
            self.scroll += 3
            return
        if key in (pygame.K_PAGEDOWN, pygame.K_RIGHTBRACKET):
            self.scroll = max(0,self.scroll-3)
        if self.busy:
            if key in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE):
                self.skip_type()
            return
        if self.mode == "pause":
            if key in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE, pygame.K_e):
                cb = self.on_done
                self.mode = None
                self.on_done = None
                if cb:
                    cb()
        elif self.mode == "ask":
            if key == pygame.K_BACKSPACE:
                self.buf = self.buf[:-1]
            elif key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                ans = self.buf.strip().lower()
                if self.valid is None or ans in self.valid:
                    self._push(self.prompt + self.buf, cfg.DIM)
                    cb = self.on_done
                    self.mode = None
                    self.buf = ""
                    self.on_done = None
                    if cb:
                        cb(ans)
                else:
                    self.buf = ""
                    self._push("...option? I dont think so bro.", cfg.BAD)
                    sfx.play("deny")
            else:
                ch = self._key_char(key, uni)
                if ch and len(self.buf) < 32:
                    self.buf += ch
        elif self.mode == "menu":
            if key in (pygame.K_w, pygame.K_UP):
                self.m_cur = (self.m_cur - 1)%len(self.m_opts)
                sfx.play("select")
            elif key in (pygame.K_s, pygame.K_DOWN):
                self.m_cur = (self.m_cur + 1) % len(self.m_opts)
                sfx.play("select")
            elif key in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_e):
                self._pick_menu(self.m_cur)
            elif pygame.K_1 <= key <= pygame.K_9:
                idx = key - pygame.K_1
                if idx < len(self.m_opts):
                    self._pick_menu(idx)
            return
        elif self.mode == "timed_ask":
            if key == pygame.K_BACKSPACE:
                self.buf = self.buf[:-1]
            elif key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                self._finish_timed(False)
            else:
                ch = self._key_char(key, uni)
                if ch and len(self.buf) < 24:
                    self.buf += ch
    def menu(self,title, options, on_done):
        self.say(title)
        self.mode = "menu"
        self.m_title = title
        self.m_opts = list(options)
        self.m_cur = 0
        self.on_done = on_done
    def _pick_menu(self,idx):
        self._push(f"   > {idx+1}) {self.m_opts[idx]}", cfg.DIM)
        cb = self.on_done
        self.mode = None
        self.m_opts = []
        self.on_done = None
        if cb:
            cb(idx)
        sfx.play("confirm")
    def timed_ask(self,prompt,limit,on_done,col=cfg.ACCENT, preview_fn=None):
        self.mode = "timed_ask"
        self.prompt = prompt
        self.buf = ""
        self.t_limit = limit
        self.t_elapsed = 0.0
        self.t_col = col
        self.t_preview = preview_fn
        self.on_done = on_done
    def _finish_timed(self, timed_out):
        ans = self.buf.strip().lower()
        self._push(self.prompt + self.buf, cfg.DIM)
        cb = self.on_done
        self.mode = None
        self.buf = ""
        self.on_done = None
        self.t_preview = None
        if cb:
            cb(ans, self.t_elapsed, timed_out)
