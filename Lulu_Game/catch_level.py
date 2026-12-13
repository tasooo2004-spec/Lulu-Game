from config import *
from assets import *
from ui import *
from audio import sfx

from effects import Effects
from player import Player
from faller import Faller
from hud import *
from level import Level

class CatchLevel(Level):
    win_delay = 1500
    def __init__(self, num):
        self.num = num
        self.hazards = (num == 2)
        self.bg = LEVEL_BG.get(num)
        self.target = TARGET_STARS
        self.score = 0
        self.lives = 3
        self.player = Player(WIDTH / 2, basket=True)
        self.objs = []
        self.fx = Effects()
        self.t = 0
        self.intro = 2600
        self.star_timer = 400
        self.last_star_x = WIDTH / 2
        self.magnet_timer = random.uniform(9000, 12000)
        self.heart_timer = 15000
        self.bomb_timer = 2500
        self.spike_timer = 1500
        self.magnets = 0
        self.magnet_ms = 0
        self.key_out = False
        self.key_timer = 0
        self.msg = ""
        self.msg_ms = 0
        self.flash = 0
        self.end_ms = 0
        self.end_win = None
        self.reason = ""
        self.outcome = None

    # ---------- helpers ----------
    def say(self, text, ms=1800):
        self.msg = text
        self.msg_ms = ms

    def count(self, kind):
        return sum(1 for o in self.objs if o.kind == kind)

    def spawn(self, kind, vy):
        x = random.uniform(55, WIDTH - 55)
        if kind == "star":
            # النجمة الجاية قريبة من اللي قبلها حتى تلحقها لولو
            step = random.uniform(90, 300 if self.num == 1 else 340)
            x = self.last_star_x + random.choice((-1, 1)) * step
            if x < 60 or x > WIDTH - 60:
                x = self.last_star_x - (x - self.last_star_x)
            x = max(60, min(WIDTH - 60, x))
            self.last_star_x = x
            self.objs.append(Faller(kind, x, vy))
            return
        # لا تنزل فوق بعضها مباشرة
        for _ in range(10):
            if (all(abs(o.x - x) > 90 or o.y > 160 for o in self.objs)
                    and abs(x - self.last_star_x) > 140):
                break
            x = random.uniform(55, WIDTH - 55)
        self.objs.append(Faller(kind, x, vy))

    def hurt(self, amount, label):
        self.lives = max(0, self.lives - amount)
        self.player.inv = 1500
        self.fx.text(self.player.x, self.player.feet - 150, label, RED)
        sfx("hurt")
        if self.lives <= 0:
            self.finish(False, "You lost all your hearts!")


    def use_magnet(self):
        if self.magnets > 0 and self.magnet_ms <= 0 and self.end_ms <= 0:
            self.magnets -= 1
            self.magnet_ms = 6500
            sfx("magnet")
            self.fx.ring(self.player.x, self.player.feet - 60, (150, 190, 255))

    def on_key(self, key):
        if key in (pygame.K_m, pygame.K_SPACE, pygame.K_LSHIFT):
            self.use_magnet()

    # ---------- update ----------
    def update(self, dt):
        self.t += dt
        self.fx.update(dt)
        self.msg_ms = max(0, self.msg_ms - dt)
        self.flash = max(0, self.flash - dt)

        if self.end_ms > 0:
            self.end_ms -= dt
            if self.end_ms <= 0:
                self.outcome = {"win": self.end_win, "stars": self.lives,
                                "reason": self.reason}
            return

        keys = pygame.key.get_pressed()
        left = keys[pygame.K_LEFT] or keys[pygame.K_a] or ui.hold(BTN_LEFT)
        right = keys[pygame.K_RIGHT] or keys[pygame.K_d] or ui.hold(BTN_RIGHT)
        if ui.clicked(BTN_MAGNET):
            self.use_magnet()
        self.player.update(dt, left, right, False, 60, WIDTH - 60)

        if self.intro > 0:
            self.intro -= dt
            return

        progress = self.score / self.target
        ramp = 1 - 0.3 * progress

        # ---- النجوم ----
        if self.score < self.target:
            self.star_timer -= dt
            if self.star_timer <= 0:
                base = 1050 if self.num == 1 else 900
                self.star_timer = base * ramp * random.uniform(0.85, 1.15)
                v = (random.uniform(85, 125) if self.num == 1
                     else random.uniform(100, 145))
                self.spawn("star", v * (1 + 0.25 * progress))
        elif not self.key_out:
            self.key_timer -= dt
            if self.key_timer <= 0:
                self.spawn("key", 105)
                self.key_out = True

        # ---- المغناطيس ----
        self.magnet_timer -= dt
        if self.magnet_timer <= 0:
            self.magnet_timer = random.uniform(13000, 17000)
            if self.magnets < 3 and self.count("magnet") == 0:
                self.spawn("magnet", 110)
        if self.magnet_ms > 0:
            self.magnet_ms = max(0, self.magnet_ms - dt)

        # ---- قلب إضافي ----
        if self.lives < 3 and self.count("heart") == 0:
            self.heart_timer -= dt
            if self.heart_timer <= 0:
                self.heart_timer = random.uniform(16000, 21000)
                self.spawn("heart", 115)

        # ---- العوائق (المستوى الثاني) ----
        if self.hazards:
            self.bomb_timer -= dt
            if self.bomb_timer <= 0:
                self.bomb_timer = random.uniform(4200, 5400) * ramp
                self.spawn("bomb", random.uniform(115, 150))
            self.spike_timer -= dt
            if self.spike_timer <= 0:
                self.spike_timer = random.uniform(2400, 3200) * ramp
                self.spawn("spike", random.uniform(130, 170))

        # ---- الحركة والتصادم ----
        catch = self.player.catch_rect()
        body = self.player.hitbox()
        basket = self.player.basket_rect()
        bx, by = catch.center
        s = dt / 1000

        for o in self.objs[:]:
            o.update(dt)
            if self.magnet_ms > 0 and o.kind in ("star", "key", "heart"):
                dx, dy = bx - o.x, by - o.y
                dist = max(1, math.hypot(dx, dy))
                if dist < 750:
                    o.x += dx / dist * 330 * s
                    o.y += dy / dist * 200 * s

            r = o.rect()
            if o.kind == "star" and r.colliderect(catch):
                self.objs.remove(o)
                self.score += 1
                sfx("star")
                self.fx.sparkles(o.x, o.y, 8)
                self.fx.text(o.x, o.y - 30, "+1", YELLOW, 26)
                if self.score >= self.target:
                    self.reach_target()
                continue
            if o.kind in ("key", "heart", "magnet") and (
                    r.colliderect(catch) or r.colliderect(body)):
                self.objs.remove(o)
                self.collect(o)
                continue
            if o.kind in ("bomb", "spike") and (
                    r.inflate(-8, -8).colliderect(body) or
                    r.inflate(-8, -8).colliderect(basket)):
                self.objs.remove(o)
                if o.kind == "bomb":
                    self.explode(o.x, o.y)
                elif self.player.inv <= 0:
                    self.fx.burst(o.x, o.y, 14, [(190, 195, 215), WHITE])
                    self.hurt(1, "Ouch! -1")
                if self.end_ms > 0:
                    return
                continue
            if o.y > GROUND_Y + 10:
                self.objs.remove(o)
                self.fx.burst(o.x, GROUND_Y + 5, 8,
                              [(255, 255, 255), (230, 220, 255)],
                              speed=(40, 120), life=(250, 450))
                if o.kind == "star" and self.num == 1:
                    self.hurt(1, "Missed!")
                    if self.end_ms > 0:
                        return
                elif o.kind == "key":
                    self.key_out = False
                    self.key_timer = 700
                    self.say("Oops! Catch the key!")

    def reach_target(self):
        # النجوم المتبقية تختفي حتى لا تخسر قلوب بعد ما كملت
        for o in self.objs[:]:
            if o.kind == "star":
                self.fx.sparkles(o.x, o.y, 5)
                self.objs.remove(o)
        self.key_timer = 900
        self.say("20 stars! Now catch the KEY!", 2600)
        sfx("magic")

    def collect(self, o):
        if o.kind == "key":
            sfx("key")
            self.fx.sparkles(o.x, o.y, 26)
            self.fx.ring(o.x, o.y, YELLOW)
            self.finish(True, "You collected a key!")
        elif o.kind == "heart":
            self.lives = min(3, self.lives + 1)
            sfx("heart")
            self.fx.hearts(o.x, o.y, 8)
            self.fx.text(o.x, o.y - 30, "+1 Heart", PINK)
        elif o.kind == "magnet":
            self.magnets = min(3, self.magnets + 1)
            sfx("pop")
            self.fx.text(o.x, o.y - 30, "Magnet!", (150, 200, 255))
            self.say("Press M or the magnet button!", 2200)

    def explode(self, x, y):
        sfx("boom")
        self.flash = 350
        self.fx.burst(x, y, 40, [(255, 150, 40), (255, 220, 80), (255, 90, 60),
                                 (90, 80, 110)], speed=(120, 420),
                      size=(4, 10), life=(500, 900))
        self.fx.ring(x, y, (255, 200, 90), 140)
        self.lives = 0
        self.player.inv = 1300
        self.fx.text(x, y - 40, "BOOM!", (255, 170, 60), 46)
        self.finish(False, "Boom! The bomb got you!")

    # ---------- draw ----------
    def draw(self):
        draw_background(self.bg)
        for o in self.objs:
            o.draw()
        if self.magnet_ms > 0:
            pulse = 70 + 8 * math.sin(self.t * 0.012)
            pygame.draw.circle(screen, (150, 190, 255),
                               self.player.catch_rect().center, int(pulse), 3)
        self.player.draw()
        self.fx.draw()

        if self.flash > 0:
            veil((255, 240, 220, int(200 * self.flash / 350)))

        hud_portrait_and_hearts(self.lives)
        hud_level_plaque(self.num)
        hud_star_counter(self.score, self.target)
        if self.magnet_ms > 0:
            draw_text(f"Magnet {math.ceil(self.magnet_ms / 1000)}s", 20,
                      (200, 225, 255), (815, 92), outline=DARK_PURPLE, ow=2)
        round_button(BTN_LEFT, "left")
        round_button(BTN_RIGHT, "right")
        round_button(BTN_MAGNET, "", "pink", active=self.magnets > 0,
                     image=magnet_img, badge=self.magnets or None)

        if self.msg_ms > 0 and self.intro <= 0:
            a = int(255 * min(1, self.msg_ms / 400))
            draw_text(self.msg, 32, YELLOW, (WIDTH // 2, 130),
                      outline=DARK_PURPLE, ow=3, alpha=a)

        if self.intro > 0:
            self.draw_intro()

        if self.end_ms > 0 and self.end_win:
            k = 1 + 0.08 * math.sin(self.t * 0.015)
            draw_text("You got the key!", 54, YELLOW, (WIDTH // 2, 260),
                      outline=DARK_PURPLE, ow=4, scale=k)

    def draw_intro(self):
        a = min(1, self.intro / 500)
        panel = pygame.Rect(0, 0, 560, 250 if self.hazards else 190)
        panel.center = (WIDTH // 2, 300)
        alpha_rect(panel, (60, 25, 100, int(200 * a)), radius=28)
        title = "Level 1: Falling Stars" if self.num == 1 else "Level 2: Danger Sky"
        draw_text(title, 38, YELLOW, (panel.centerx, panel.y + 48),
                  outline=DARK_PURPLE, ow=3, alpha=int(255 * a))
        draw_text(f"Catch {self.target} stars with your basket!", 26, WHITE,
                  (panel.centerx, panel.y + 100), alpha=int(255 * a))
        if self.num == 1:
            draw_text("Don't let the stars fall!", 24, (255, 200, 230),
                      (panel.centerx, panel.y + 145), alpha=int(255 * a))
        else:
            draw_bomb(panel.x + 120, panel.y + 160, self.t)
            draw_text("Bomb = lose ALL hearts", 22, (255, 200, 200),
                      (panel.x + 155, panel.y + 160), anchor="midleft",
                      alpha=int(255 * a))
            draw_spike(panel.x + 120, panel.y + 212, self.t * 0.004)
            draw_text("Spikes = lose 1 heart", 22, (220, 225, 255),
                      (panel.x + 155, panel.y + 212), anchor="midleft",
                      alpha=int(255 * a))

