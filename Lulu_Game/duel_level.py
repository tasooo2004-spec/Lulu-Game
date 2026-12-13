from config import *
from assets import *
from ui import *
from audio import sfx

from effects import Effects
from player import Player
from faller import Faller
from hud import *
from level import Level

class DuelLevel(Level):
    win_delay = 600
    BOSS_X = 760
    CAGE_X = 915
    CAGE_BOTTOM = 330

    def __init__(self):
        self.num = 3
        self.bg = LEVEL_BG.get(3)
        self.lives = 3
        self.player = Player(200, basket=False)
        self.fx = Effects()
        self.t = 0
        self.intro = 2800
        self.boss_max = 12
        self.boss_hp = self.boss_max
        self.boss_y = 420
        self.boss_hit = 0
        self.bubble = ""
        self.bubble_ms = 0
        self.mimi_bubble = 2500
        self.attack_timer = 1500
        self.throw_cd = 0
        self.shots = []
        self.enemy = []
        self.phase = "fight"
        self.phase_ms = 0
        self.key = None
        self.cage_open = 0.0
        self.mimi_pos = (self.CAGE_X, self.CAGE_BOTTOM - 10)
        self.end_ms = 0
        self.end_win = None
        self.reason = ""
        self.outcome = None

    def say(self, text, ms=1300):
        self.bubble = text
        self.bubble_ms = ms

    def boss_rect(self):
        r = pygame.Rect(0, 0, 150, 150)
        r.center = (self.BOSS_X, self.boss_y - 20)
        return r


    def on_key(self, key):
        pass

    def throw(self):
        if self.throw_cd > 0:
            return
        self.throw_cd = 330
        self.player.facing = 1
        self.shots.append([self.player.x + 35, self.player.feet - 70])
        sfx("throw")

    def attack(self):
        low = self.boss_hp <= self.boss_max // 2
        kind = "yarn" if random.random() < 0.55 else "fish"
        count = 2 if (low and random.random() < 0.35) else 1
        for i in range(count):
            if kind == "yarn":
                self.enemy.append({
                    "k": "yarn", "x": self.BOSS_X - 70 + i * 70,
                    "y": self.boss_y + 10, "vx": -random.uniform(270, 340),
                    "vy": -120, "r": 21, "a": 0.0})
            else:
                sx, sy = self.BOSS_X - 80, self.boss_y - 40
                tx = self.player.x + random.uniform(-40, 40) + i * 110
                tx = max(40, min(620, tx))
                T = random.uniform(1.0, 1.3)
                g = 900
                ty = GROUND_Y - 25
                self.enemy.append({
                    "k": "fish", "x": sx, "y": sy, "vx": (tx - sx) / T,
                    "vy": (ty - sy - 0.5 * g * T * T) / T, "g": g, "a": 0.0})
        if random.random() < 0.3:
            self.say(random.choice(["Take that!", "Meow-ha!", "Grrr!",
                                    "Yarn attack!"]))

    def update(self, dt):
        self.t += dt
        s = dt / 1000
        self.fx.update(dt)
        self.bubble_ms = max(0, self.bubble_ms - dt)
        self.boss_hit = max(0, self.boss_hit - dt)
        self.throw_cd = max(0, self.throw_cd - dt)

        # الطوف الطائر حق القط الشرير
        if self.phase == "fight":
            speed = 0.0011 if self.boss_hp > self.boss_max // 2 else 0.0016
            self.boss_y = 400 + 85 * math.sin(self.t * speed)
        else:
            self.boss_y += (430 - self.boss_y) * min(1, s * 3)

        if self.end_ms > 0:
            self.end_ms -= dt
            if self.end_ms <= 0:
                self.outcome = {"win": self.end_win, "stars": self.lives,
                                "reason": self.reason}
            return

        keys = pygame.key.get_pressed()
        left = keys[pygame.K_LEFT] or keys[pygame.K_a] or ui.hold(BTN_LEFT)
        right = keys[pygame.K_RIGHT] or keys[pygame.K_d] or ui.hold(BTN_RIGHT)
        jump = (keys[pygame.K_UP] or keys[pygame.K_w] or ui.hold(BTN_JUMP))
        fire = (keys[pygame.K_SPACE] or keys[pygame.K_x] or keys[pygame.K_j]
                or ui.hold(BTN_THROW))

        if self.phase == "rescue":
            self.update_rescue(dt)
            return
        self.player.update(dt, left, right, jump, 50, 580)

        if self.intro > 0:
            self.intro -= dt
            return

        if self.phase == "fight":
            self.mimi_bubble -= dt
            if self.mimi_bubble <= -1600:
                self.mimi_bubble = random.uniform(4000, 7000)
            if fire:
                self.throw()
            self.attack_timer -= dt
            if self.attack_timer <= 0:
                k = self.boss_hp / self.boss_max
                self.attack_timer = (1300 + 900 * k) * random.uniform(0.85, 1.15)
                self.attack()

        # قلوب لولو
        br = self.boss_rect()
        for sh in self.shots[:]:
            sh[0] += 720 * s
            r = pygame.Rect(0, 0, 28, 28)
            r.center = sh
            if self.phase == "fight" and r.colliderect(br):
                self.shots.remove(sh)
                self.boss_hp -= 1
                self.boss_hit = 220
                sfx("bonk")
                self.fx.hearts(sh[0], sh[1], 4)
                if random.random() < 0.35:
                    self.say(random.choice(["Hmph!", "Hey!", "Not fair!",
                                            "Meow?!", "Stop it!"]))
                if self.boss_hp <= 0:
                    self.make_friends()
            elif sh[0] > WIDTH + 40:
                self.shots.remove(sh)

        # هجمات القط الشرير
        body = self.player.hitbox().inflate(-10, -8)
        for e in self.enemy[:]:
            if e["k"] == "yarn":
                e["vy"] += 1500 * s
                e["x"] += e["vx"] * s
                e["y"] += e["vy"] * s
                e["a"] += e["vx"] * s / e["r"]
                if e["y"] > GROUND_Y - e["r"]:
                    e["y"] = GROUND_Y - e["r"]
                    e["vy"] = -abs(e["vy"]) * 0.3 if abs(e["vy"]) > 200 else 0
                r = pygame.Rect(0, 0, e["r"] * 2 - 6, e["r"] * 2 - 6)
            else:
                e["vy"] += e["g"] * s
                e["x"] += e["vx"] * s
                e["y"] += e["vy"] * s
                e["a"] = math.atan2(e["vy"], e["vx"]) + math.pi
                r = pygame.Rect(0, 0, 36, 22)
            r.center = (e["x"], e["y"])
            if r.colliderect(body) and self.player.inv <= 0:
                self.enemy.remove(e)
                self.lives -= 1
                self.player.inv = 1500
                sfx("hurt")
                self.fx.burst(e["x"], e["y"], 12, [(255, 180, 210), WHITE])
                self.fx.text(self.player.x, self.player.feet - 150, "Ouch!", RED)
                if self.lives <= 0:
                    self.finish(False, "Grumpy won this time!")
                    return
                continue
            if e["k"] == "fish" and e["y"] > GROUND_Y - 12:
                self.enemy.remove(e)
                self.fx.burst(e["x"], GROUND_Y - 10, 8, [(140, 200, 255), WHITE],
                              speed=(40, 140))
            elif e["x"] < -50:
                self.enemy.remove(e)

        if self.phase == "friendly":
            self.update_friendly(dt)

    def make_friends(self):
        self.phase = "friendly"
        self.phase_ms = 0
        sfx("magic")
        for e in self.enemy:
            self.fx.sparkles(e["x"], e["y"], 6)
        self.enemy = []
        self.shots = []
        self.say("Okay, okay... you win! Friends?", 2600)
        self.fx.hearts(self.BOSS_X, self.boss_y - 40, 16)

    def update_friendly(self, dt):
        s = dt / 1000
        self.phase_ms += dt
        if self.phase_ms % 400 < dt:
            self.fx.hearts(self.BOSS_X, self.boss_y - 60, 2)
        if self.phase_ms > 1800 and self.key is None:
            self.key = {"x": self.BOSS_X - 70, "y": self.boss_y - 30,
                        "vx": -330, "vy": -420, "landed": False}
            self.say("Here is the last key!", 2200)
            sfx("pop")
        if self.key:
            k = self.key
            if not k["landed"]:
                k["vy"] += 900 * s
                k["x"] += k["vx"] * s
                k["y"] += k["vy"] * s
                k["x"] = max(120, k["x"])
                if k["y"] >= GROUND_Y - 30:
                    k["y"] = GROUND_Y - 30
                    k["landed"] = True
                    self.fx.sparkles(k["x"], k["y"], 10)
            r = pygame.Rect(0, 0, 54, 54)
            r.center = (k["x"], k["y"])
            if r.colliderect(self.player.hitbox()):
                sfx("key")
                self.fx.sparkles(k["x"], k["y"], 24)
                self.phase = "rescue"
                self.phase_ms = 0
                self.key["sx"], self.key["sy"] = k["x"], k["y"]

    def update_rescue(self, dt):
        self.phase_ms += dt
        m = self.phase_ms
        k = self.key
        if m < 1100:
            f = m / 1100
            ex, ey = self.CAGE_X, self.CAGE_BOTTOM - 65
            k["x"] = k["sx"] + (ex - k["sx"]) * f
            k["y"] = k["sy"] + (ey - k["sy"]) * f - math.sin(f * math.pi) * 180
        elif m < 2200:
            if k is not None and m - dt < 1100:
                sfx("chest")
                self.fx.sparkles(self.CAGE_X, self.CAGE_BOTTOM - 65, 30)
            self.cage_open = (m - 1100) / 1100
        else:
            self.cage_open = 1.0
            f = min(1.0, (m - 2200) / 900)
            sx, sy = self.CAGE_X, self.CAGE_BOTTOM - 10
            ex, ey = self.CAGE_X - 200, GROUND_Y
            self.mimi_pos = (sx + (ex - sx) * f,
                             sy + (ey - sy) * f - math.sin(f * math.pi) * 120)
            if m % 300 < dt:
                self.fx.hearts(self.mimi_pos[0], self.mimi_pos[1] - 80, 3)
            if m > 4200:
                self.finish(True, "Mimi is free!")

    def draw(self):
        draw_background(self.bg)
        # نجوم الليل
        for i in range(14):
            x = (i * 137) % WIDTH
            y = 30 + (i * 53) % 180
            a = 0.5 + 0.5 * math.sin(self.t * 0.003 + i)
            draw_star_shape(x, y + 70, 3 + 2 * a, (255, 250, 210), 0, 0.5)

        # القفص و ميمي
        mimi = mimi_img
        sway = math.sin(self.t * 0.002) * 3
        cx = self.CAGE_X + sway
        top = self.CAGE_BOTTOM - 156
        for y in range(80, top, 16):     # السلسلة
            pygame.draw.ellipse(screen, (120, 110, 140), (self.CAGE_X - 5 + sway * (y / top), y, 10, 16), 3)
        if self.phase == "rescue" and self.phase_ms > 2200:
            draw_cage(cx, self.CAGE_BOTTOM, self.cage_open, None, self.t)
            if mimi:
                hop = 0
                if self.phase_ms > 3100:
                    hop = abs(math.sin(self.phase_ms * 0.012)) * 16
                screen.blit(mimi, mimi.get_rect(midbottom=(
                    self.mimi_pos[0], self.mimi_pos[1] - 4 - hop)))
        else:
            draw_cage(cx, self.CAGE_BOTTOM, self.cage_open, mimi, self.t)

        # القط الشرير على الطوف الطائر
        glow((self.BOSS_X, int(self.boss_y + 85)), 60, (190, 140, 255))
        img = evil_flash if self.boss_hit > 0 and (self.boss_hit // 60) % 2 else evil_img
        shake = math.sin(self.t * 0.08) * 6 if self.boss_hit > 0 else 0
        if img:
            screen.blit(img, img.get_rect(center=(self.BOSS_X + shake,
                                                  self.boss_y)))
        if self.phase != "fight":
            for i in range(3):
                a = self.t * 0.003 + i * math.tau / 3
                if heart_tiny:
                    screen.blit(heart_tiny, heart_tiny.get_rect(center=(
                        self.BOSS_X + math.cos(a) * 90,
                        self.boss_y - 60 + math.sin(a) * 25)))

        for e in self.enemy:
            if e["k"] == "yarn":
                draw_yarn(e["x"], e["y"], e["r"], e["a"])
            else:
                draw_fish(e["x"], e["y"], e["a"])
        for sh in self.shots:
            if heart_shot:
                img = pygame.transform.rotozoom(
                    heart_shot, math.sin(self.t * 0.02) * 20, 1)
                screen.blit(img, img.get_rect(center=sh))
        if self.key and self.cage_open <= 0:
            glow((int(self.key["x"]), int(self.key["y"])), 46, (255, 225, 110))
            if key_img:
                screen.blit(key_img, key_img.get_rect(
                    center=(self.key["x"], self.key["y"])))

        self.player.draw()
        self.fx.draw()

        if self.bubble_ms > 0:
            draw_bubble(self.BOSS_X - 20, self.boss_y - 105, self.bubble)
        if self.phase == "fight" and self.intro <= 0 and self.mimi_bubble < 0:
            draw_bubble(self.CAGE_X - 60, self.CAGE_BOTTOM - 150, "Help me!", 20)
        if self.phase == "rescue" and self.phase_ms > 3100:
            draw_bubble(self.mimi_pos[0], self.mimi_pos[1] - 95,
                        "Thank you, Lulu!", 20)

        # HUD
        hud_portrait_and_hearts(self.lives)
        hud_level_plaque(3)
        self.draw_boss_bar()
        round_button(BTN_LEFT, "left")
        round_button(BTN_RIGHT, "right")
        round_button(BTN_JUMP, "up", "orange")
        round_button(BTN_THROW, "", "pink", image=heart_img)

        if self.intro > 0:
            self.draw_intro()
        if self.end_ms > 0 and self.end_win:
            draw_text("Mimi is free!", 56, YELLOW, (WIDTH // 2, 250),
                      outline=DARK_PURPLE, ow=4)

    def draw_boss_bar(self):
        r = pygame.Rect(650, 22, 262, 52)
        pygame.draw.rect(screen, (70, 30, 120), r.move(0, 4), border_radius=26)
        pygame.draw.rect(screen, (115, 60, 175), r, border_radius=26)
        pygame.draw.rect(screen, WHITE, r, 3, border_radius=26)
        if evil_face:
            screen.blit(evil_face, evil_face.get_rect(center=(r.x + 32, r.centery)))
        bar = pygame.Rect(r.x + 62, r.y + 25, 182, 16)
        pygame.draw.rect(screen, (60, 25, 90), bar, border_radius=8)
        fill = bar.copy()
        fill.width = int(bar.width * max(0, self.boss_hp) / self.boss_max)
        if fill.width > 0:
            pygame.draw.rect(screen, (255, 110, 170), fill, border_radius=8)
        draw_text("GRUMPY", 16, YELLOW, (bar.x + 2, r.y + 14), anchor="midleft")

    def draw_intro(self):
        a = min(1, self.intro / 500)
        panel = pygame.Rect(0, 0, 600, 250)
        panel.center = (WIDTH // 2 - 120, 300)
        alpha_rect(panel, (60, 25, 100, int(205 * a)), radius=28)
        al = int(255 * a)
        draw_text("Level 3: Cat Duel", 40, YELLOW, (panel.centerx, panel.y + 45),
                  outline=DARK_PURPLE, ow=3, alpha=al)
        lines = [("Grumpy locked Mimi in a cage!", WHITE),
                 ("SPACE = throw hearts at Grumpy", (255, 200, 230)),
                 ("UP = jump over yarn balls", (255, 220, 160)),
                 ("Dodge the flying fish!", (190, 220, 255))]
        for i, (txt, col) in enumerate(lines):
            draw_text(txt, 24, col, (panel.centerx, panel.y + 100 + i * 36),
                      alpha=al)

