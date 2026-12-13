from config import *
from assets import *
from ui import *
from audio import sfx

from audio import audio
from progress import ProgressStore
from catch_level import CatchLevel
from duel_level import DuelLevel
from hud import *

PLAY_RECT = pygame.Rect(0, 0, 260, 76)
PLAY_RECT.center = (WIDTH // 2, 445)
EXIT_RECT = pygame.Rect(0, 0, 180, 56)
EXIT_RECT.center = (WIDTH // 2, 535)
SETTINGS_RECT = pygame.Rect(924, 18, ICON, ICON)
BACK_RECT = pygame.Rect(22, 18, ICON, ICON)

CARD_RECTS = [pygame.Rect(0, 0, 250, 310) for _ in range(3)]
for _i, _r in enumerate(CARD_RECTS):
    _r.center = (230 + _i * 270, 350)

RES_LEFT = pygame.Rect(0, 0, 220, 66)
RES_RIGHT = pygame.Rect(0, 0, 220, 66)
RES_LEFT.center = (WIDTH // 2 - 125, 590)
RES_RIGHT.center = (WIDTH // 2 + 125, 590)

PANEL_PAUSE = pygame.Rect(0, 0, 360, 430)
PANEL_PAUSE.center = (WIDTH // 2, HEIGHT // 2)
P_RESUME = pygame.Rect(0, 0, 250, 62)
P_RESTART = pygame.Rect(0, 0, 250, 62)
P_MENU = pygame.Rect(0, 0, 250, 62)
P_RESUME.center = (WIDTH // 2, 215)
P_RESTART.center = (WIDTH // 2, 295)
P_MENU.center = (WIDTH // 2, 375)
P_SOUND = pygame.Rect(0, 0, ICON, ICON)
P_MUSIC = pygame.Rect(0, 0, ICON, ICON)
P_SOUND.center = (WIDTH // 2 - 50, 460)
P_MUSIC.center = (WIDTH // 2 + 50, 460)

PANEL_SET = pygame.Rect(0, 0, 420, 400)
PANEL_SET.center = (WIDTH // 2, HEIGHT // 2)
S_SOUND = pygame.Rect(0, 0, 70, 70)
S_MUSIC = pygame.Rect(0, 0, 70, 70)
S_SOUND.center = (WIDTH // 2 - 75, 280)
S_MUSIC.center = (WIDTH // 2 + 75, 280)
S_RESET = pygame.Rect(0, 0, 290, 58)
S_RESET.center = (WIDTH // 2, 420)
S_CLOSE = pygame.Rect(0, 0, ICON, ICON)
S_CLOSE.center = (PANEL_SET.right - 12, PANEL_SET.top + 12)

LEVEL_INFO = {
    1: ("Falling Stars", "Catch 20 stars"),
    2: ("Danger Sky", "Avoid bombs & spikes"),
    3: ("Cat Duel", "Free Mimi!"),
}


class App:
    def __init__(self):
        self.state = "menu"
        self.overlay = None
        self.level = None
        self.level_num = 1
        self.result = None
        self.progress = ProgressStore.load_progress()
        self.running = True
        self.t = 0
        self.state_t = 0
        self.confirm_reset = False
        self.sparkles = [[random.uniform(0, WIDTH), random.uniform(0, HEIGHT),
                          random.uniform(0, 6)] for _ in range(26)]

    # ---------- navigation ----------
    def go(self, state):
        self.state = state
        self.state_t = 0
        self.overlay = None

    def start_level(self, num):
        self.level_num = num
        self.level = CatchLevel(num) if num in (1, 2) else DuelLevel()
        self.go("play")

    def finish_level(self, outcome):
        num = self.level_num
        win = outcome["win"]
        new_key = False
        if win:
            if not self.progress["keys"][num - 1]:
                new_key = True
            self.progress["keys"][num - 1] = True
            self.progress["unlocked"] = max(self.progress["unlocked"],
                                            min(3, num + 1))
            ProgressStore.save_progress(self.progress)
            sfx("win")
        else:
            sfx("lose")
        self.result = {"win": win, "level": num, "stars": outcome["stars"],
                       "reason": outcome["reason"], "new_key": new_key}
        self.go("result")

    # ---------- main frame ----------
    def frame(self, dt, events):
        self.t += dt
        self.state_t += dt
        ui.click = None
        for e in events:
            if e.type == pygame.QUIT:
                self.running = False
            elif e.type == pygame.MOUSEMOTION:
                ui.mouse = e.pos
            elif e.type == pygame.MOUSEBUTTONDOWN and e.button == 1:
                ui.mouse = e.pos
                ui.down = True
                ui.click = e.pos
            elif e.type == pygame.MOUSEBUTTONUP and e.button == 1:
                ui.down = False
            elif e.type == pygame.KEYDOWN:
                self.on_key(e.key)
            elif e.type == getattr(pygame, "WINDOWFOCUSLOST", -1):
                if self.state == "play" and self.overlay is None:
                    self.overlay = "pause"

        if self.state == "play" and self.overlay is None and self.level:
            ui.enabled = True
            self.level.update(dt)
            if self.level.outcome:
                self.finish_level(self.level.outcome)

        if self.state == "menu":
            self.draw_menu()
        elif self.state == "levels":
            self.draw_levels()
        elif self.state == "play":
            self.draw_play()
        elif self.state == "result":
            self.draw_result()
        ui.enabled = True

    def on_key(self, key):
        if key == pygame.K_ESCAPE:
            if self.overlay == "settings":
                self.overlay = None
            elif self.state == "play":
                self.overlay = None if self.overlay == "pause" else "pause"
            elif self.state in ("levels", "result"):
                self.go("menu")
        elif key == pygame.K_p and self.state == "play":
            self.overlay = None if self.overlay == "pause" else "pause"
        elif key in (pygame.K_RETURN, pygame.K_KP_ENTER):
            if self.state == "menu" and self.overlay is None:
                sfx("click")
                self.go("levels")
            elif self.state == "result":
                self.result_primary()
        elif self.state == "levels" and key in (pygame.K_1, pygame.K_2, pygame.K_3):
            n = {pygame.K_1: 1, pygame.K_2: 2, pygame.K_3: 3}[key]
            if n <= self.progress["unlocked"]:
                self.start_level(n)
        elif self.state == "play" and self.overlay is None and self.level:
            self.level.on_key(key)

    # ---------- menu ----------
    def draw_sparkles(self):
        for s in self.sparkles:
            s[1] -= 0.25
            if s[1] < -10:
                s[1] = HEIGHT + 10
                s[0] = random.uniform(0, WIDTH)
            a = 0.5 + 0.5 * math.sin(self.t * 0.003 + s[2])
            draw_star_shape(s[0], s[1], 2 + 4 * a, (255, 250, 220), 0, 0.4)

    def draw_menu(self):
        ui.enabled = self.overlay is None
        draw_background(start_bg)
        alpha_rect((0, 0, WIDTH, HEIGHT), (255, 255, 255, 25))
        self.draw_sparkles()

        f = math.sin(self.t * 0.002)
        glow((WIDTH // 2, 150), 200, (255, 240, 255))
        if logo:
            k = 1 + 0.025 * math.sin(self.t * 0.0025)
            img = pygame.transform.rotozoom(logo, 0, k)
            screen.blit(img, img.get_rect(center=(WIDTH // 2, 150)))
        else:
            draw_text("Cat Adventure", 70, YELLOW, (WIDTH // 2, 150),
                      outline=DARK_PURPLE, ow=5)

        if lulu_menu:
            screen.blit(lulu_menu, lulu_menu.get_rect(
                midbottom=(175, 610 + f * 10)))
        if evil_big:
            screen.blit(evil_big, evil_big.get_rect(
                midbottom=(830, 605 - f * 10)))

        draw_text("Help Lulu collect 3 keys and free Mimi!", 24, WHITE,
                  (WIDTH // 2, 330), outline=DARK_PURPLE, ow=3)

        k = 1 + 0.04 * math.sin(self.t * 0.006)
        r = PLAY_RECT.inflate(PLAY_RECT.width * (k - 1), PLAY_RECT.height * (k - 1))
        if pill_button(r, "PLAY", "green", icon="play", size=36):
            sfx("click")
            self.go("levels")
            return
        if pill_button(EXIT_RECT, "EXIT", "pink", size=26):
            self.running = False

        key_bar((22, 18), self.progress["keys"])
        if icon_button("settings", SETTINGS_RECT):
            sfx("click")
            self.overlay = "settings"
            self.confirm_reset = False

        if self.overlay == "settings":
            self.draw_settings()

    def draw_settings(self):
        ui.enabled = True
        veil()
        pygame.draw.rect(screen, CREAM, PANEL_SET, border_radius=30)
        pygame.draw.rect(screen, (200, 150, 230), PANEL_SET, 5, border_radius=30)
        wood_sign((WIDTH // 2, PANEL_SET.top + 5), 300, 64, "Settings", 34,
                  purple=True)
        if icon_button("sound" if audio.sound_enabled else "sound_off", S_SOUND):
            audio.sound_enabled = not audio.sound_enabled
            sfx("click")
        if icon_button("music" if audio.music_enabled else "music_off", S_MUSIC):
            audio.set_music(not audio.music_enabled)
            sfx("click")
        draw_text("Sound", 22, INK, (S_SOUND.centerx, S_SOUND.bottom + 22))
        draw_text("Music", 22, INK, (S_MUSIC.centerx, S_MUSIC.bottom + 22))
        label = "Sure? Click again" if self.confirm_reset else "Reset Progress"
        if pill_button(S_RESET, label, "orange", size=24):
            if self.confirm_reset:
                self.progress = {"unlocked": 1, "keys": [False] * 3}
                ProgressStore.save_progress(self.progress)
                self.confirm_reset = False
                sfx("pop")
            else:
                self.confirm_reset = True
        if icon_button("close", S_CLOSE):
            sfx("click")
            self.overlay = None

    # ---------- level select ----------
    def draw_levels(self):
        draw_background(start_bg)
        veil((70, 30, 110, 110))
        self.draw_sparkles()
        wood_sign((WIDTH // 2, 70), 430, 82, "Choose a Level", 40)
        if icon_button("home", BACK_RECT):
            sfx("click")
            self.go("menu")
            return
        key_bar((728, 18), self.progress["keys"])

        for i, rect in enumerate(CARD_RECTS):
            num = i + 1
            unlocked = num <= self.progress["unlocked"]
            done = self.progress["keys"][i]
            hovered = unlocked and ui.hover(rect)
            r = rect.move(0, -8) if hovered else rect
            pygame.draw.rect(screen, (60, 25, 95), r.move(0, 8), border_radius=28)
            pygame.draw.rect(screen, CREAM, r, border_radius=28)
            pygame.draw.rect(screen, YELLOW if hovered else (190, 140, 230), r, 5,
                             border_radius=28)
            # رقم المستوى
            pygame.draw.circle(screen, PURPLE, (r.centerx, r.y + 52), 36)
            pygame.draw.circle(screen, WHITE, (r.centerx, r.y + 52), 36, 4)
            draw_text(str(num), 40, WHITE, (r.centerx, r.y + 52),
                      outline=DARK_PURPLE, ow=2)
            # صورة المستوى
            cy = r.y + 150
            if num == 1:
                if basket_small:
                    screen.blit(basket_small, basket_small.get_rect(
                        center=(r.centerx, cy + 18)))
                for j, dx in enumerate((-50, 0, 50)):
                    if star_icon:
                        screen.blit(star_icon, star_icon.get_rect(center=(
                            r.centerx + dx, cy - 30 + math.sin(self.t * 0.004 + j) * 6)))
            elif num == 2:
                draw_bomb(r.centerx - 42, cy, self.t)
                draw_spike(r.centerx + 42, cy, self.t * 0.003)
                if star_icon:
                    screen.blit(star_icon, star_icon.get_rect(
                        center=(r.centerx, cy - 30)))
            else:
                if evil_small:
                    screen.blit(evil_small, evil_small.get_rect(
                        center=(r.centerx, cy)))
            name, desc = LEVEL_INFO[num]
            if unlocked:
                draw_text(name, 28, DARK_PURPLE, (r.centerx, r.y + 225))
                draw_text(desc, 18, (150, 100, 170), (r.centerx, r.y + 254))
            if done and key_slot_img:
                screen.blit(key_slot_img, key_slot_img.get_rect(
                    center=(r.centerx - 38, r.y + 288)))
                draw_text("Done!", 22, (60, 160, 60), (r.centerx + 18, r.y + 288))
            elif unlocked:
                draw_text("Play!", 24, PINK, (r.centerx, r.y + 288))

            if not unlocked:
                alpha_rect(r, (50, 30, 80, 165), radius=28)
                draw_lock(r.centerx, r.centery - 10, 58)
                draw_text("Locked", 26, WHITE, (r.centerx, r.centery + 62),
                          outline=DARK_PURPLE, ow=2)
                if ui.clicked(rect):
                    sfx("pop")
            elif ui.clicked(rect):
                sfx("click")
                self.start_level(num)
                return

        if all(self.progress["keys"]):
            msg = "You saved Mimi! Play any level again."
        else:
            msg = "Finish a level to unlock the next one!"
        draw_text(msg, 24, WHITE, (WIDTH // 2, 548), outline=DARK_PURPLE, ow=3)
        if mimi_img and not all(self.progress["keys"]):
            pass

    # ---------- play ----------
    def draw_play(self):
        ui.enabled = self.overlay is None
        self.level.draw()
        if self.overlay is None and icon_button("pause", PAUSE_RECT):
            sfx("click")
            self.overlay = "pause"
        elif self.overlay is not None:
            icon_button("pause", PAUSE_RECT)
        if self.overlay == "pause":
            self.draw_pause()

    def draw_pause(self):
        ui.enabled = True
        veil()
        pygame.draw.rect(screen, CREAM, PANEL_PAUSE, border_radius=30)
        pygame.draw.rect(screen, (200, 150, 230), PANEL_PAUSE, 5, border_radius=30)
        wood_sign((WIDTH // 2, PANEL_PAUSE.top + 5), 280, 64, "Paused", 36,
                  purple=True)
        if pill_button(P_RESUME, "Resume", "green", icon="play"):
            sfx("click")
            self.overlay = None
        elif pill_button(P_RESTART, "Restart", "orange", icon="retry"):
            sfx("click")
            self.start_level(self.level_num)
        elif pill_button(P_MENU, "Levels", "purple", icon="levels"):
            sfx("click")
            self.go("levels")
        if icon_button("sound" if audio.sound_enabled else "sound_off", P_SOUND):
            audio.sound_enabled = not audio.sound_enabled
        if icon_button("music" if audio.music_enabled else "music_off", P_MUSIC):
            audio.set_music(not audio.music_enabled)

    # ---------- result ----------
    def result_primary(self):
        r = self.result
        if r["win"] and r["level"] < 3:
            self.start_level(r["level"] + 1)
        elif r["win"]:
            self.go("levels")
        else:
            self.start_level(r["level"])

    def draw_result(self):
        r = self.result
        t = self.state_t
        draw_background(LEVEL_BG.get(r["level"]) or start_bg)
        veil((60, 25, 95, 150))
        self.draw_sparkles()
        final = r["win"] and r["level"] == 3

        if r["win"]:
            glow((WIDTH // 2, 330), 230, (255, 235, 150))
            wood_sign((WIDTH // 2, 96), 440, 88, "You Win!", 56, crown=True)
            draw_text("Mimi is free!" if final else "Great Job!", 40, WHITE,
                      (WIDTH // 2, 172), outline=PURPLE, ow=4)
        else:
            wood_sign((WIDTH // 2, 86), 440, 88, "Game Over", 52)
            draw_text("Don't give up!", 40, WHITE, (WIDTH // 2, 172),
                      outline=PURPLE, ow=4)

        bob = math.sin(self.t * 0.004) * 8

        if r["win"] and not final:
            # نجوم التقييم
            for i in range(3):
                appear = t - 300 - i * 250
                if appear < 0:
                    continue
                k = min(1.0, appear / 220)
                k = 1.25 - 0.25 * k if k < 1 else 1.0
                img = star_big if i < r["stars"] else star_grey
                if img:
                    img = pygame.transform.rotozoom(img, 0, k)
                    y = 244 if i == 1 else 258
                    screen.blit(img, img.get_rect(center=(WIDTH // 2 + (i - 1) * 95, y)))
            if lulu_menu:
                img = pygame.transform.rotozoom(lulu_menu, 0, 0.66)
                screen.blit(img, img.get_rect(midbottom=(WIDTH // 2 - 20, 470 + bob)))
            if key_big:
                img = pygame.transform.rotozoom(key_big, math.sin(self.t * 0.004) * 15, 1)
                glow((WIDTH // 2 + 95, 360), 55, (255, 230, 130))
                screen.blit(img, img.get_rect(center=(WIDTH // 2 + 95, 360 + bob)))
            msg = "You collected a key!"
        elif final:
            if lulu_menu:
                img = pygame.transform.rotozoom(lulu_menu, 0, 0.7)
                screen.blit(img, img.get_rect(midbottom=(WIDTH // 2 - 120, 480 + bob)))
            if mimi_big:
                screen.blit(mimi_big, mimi_big.get_rect(
                    midbottom=(WIDTH // 2 + 120, 470 - bob)))
            if evil_small:
                screen.blit(evil_small, evil_small.get_rect(
                    midbottom=(WIDTH // 2 + 300, 470 + bob * 0.5)))
            if self.t % 500 < 20:
                pass
            for i in range(5):
                a = self.t * 0.002 + i * math.tau / 5
                if heart_img:
                    screen.blit(heart_img, heart_img.get_rect(center=(
                        WIDTH // 2 + math.cos(a) * 250,
                        340 + math.sin(a) * 60)))
            msg = "You collected all 3 keys!"
        else:
            if lulu_menu:
                img = pygame.transform.rotozoom(lulu_menu, -8, 0.62)
                screen.blit(img, img.get_rect(midbottom=(WIDTH // 2, 470 + bob * 0.4)))
            # غيمة حزينة فوق راس لولو
            cx, cy = WIDTH // 2 + 10, 232
            for dx, dy, rr in ((-30, 6, 22), (0, -6, 30), (32, 6, 22), (0, 12, 24)):
                pygame.draw.circle(screen, (150, 150, 185), (cx + dx, cy + dy), rr)
            for i in range(4):
                yy = cy + 35 + ((self.t * 0.12 + i * 23) % 60)
                pygame.draw.line(screen, (140, 190, 255), (cx - 30 + i * 20, yy),
                                 (cx - 34 + i * 20, yy + 10), 3)
            msg = r["reason"]

        # لوحة الرسالة
        panel = pygame.Rect(0, 0, 600, 62)
        panel.center = (WIDTH // 2, 510)
        pygame.draw.rect(screen, (120, 80, 60), panel.move(0, 5), border_radius=24)
        pygame.draw.rect(screen, CREAM, panel, border_radius=24)
        pygame.draw.rect(screen, (230, 180, 110), panel, 4, border_radius=24)
        if r["win"]:
            if key_slot_img:
                screen.blit(key_slot_img, key_slot_img.get_rect(
                    center=(panel.x + 50, panel.centery)))
            draw_text(msg, 28, DARK_PURPLE, (panel.centerx + 20, panel.centery))
        else:
            draw_text(msg, 24, DARK_PURPLE, (panel.x + 30, panel.centery),
                      anchor="midleft")
            for i in range(3):
                if heart_empty:
                    screen.blit(heart_empty, heart_empty.get_rect(
                        center=(panel.right - 120 + i * 40, panel.centery)))

        # شريط المفاتيح فوق: المفتاح الجديد يلمع
        hl = r["level"] - 1 if r["win"] else None
        key_bar((728, 18), self.progress["keys"], hl, self.t)
        if r["win"] and r.get("new_key"):
            draw_text("New key!", 22, YELLOW, (853, 100), outline=DARK_PURPLE, ow=2,
                      scale=1 + 0.06 * math.sin(self.t * 0.01))

        # الأزرار
        if pill_button(RES_LEFT, "Home", "purple", icon="home"):
            sfx("click")
            self.go("menu")
            return
        if r["win"] and r["level"] < 3:
            if pill_button(RES_RIGHT, "Next Level", "pink", icon="play", size=26):
                sfx("click")
                self.result_primary()
        elif r["win"]:
            if pill_button(RES_RIGHT, "Levels", "pink", icon="levels"):
                sfx("click")
                self.result_primary()
        else:
            if pill_button(RES_RIGHT, "Retry", "pink", icon="retry"):
                sfx("click")
                self.result_primary()

    # ---------- loop ----------
    def run(self):
        audio.start_music()
        while self.running:
            dt = min(clock.tick(FPS), 50)
            self.frame(dt, pygame.event.get())
            pygame.display.flip()
        pygame.quit()

