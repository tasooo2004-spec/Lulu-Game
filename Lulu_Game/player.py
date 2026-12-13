from config import *
from assets import *
from ui import *
from audio import sfx

class Player:
    SPEED = 400
    JUMP = 700
    GRAVITY = 1700

    def __init__(self, x, basket=True):
        self.x = x
        self.feet = GROUND_Y
        self.vy = 0
        self.on_ground = True
        self.facing = 1
        self.moving = False
        self.anim = 0
        self.frame = 0
        self.inv = 0
        self.basket = basket

    def update(self, dt, left, right, jump, xmin, xmax):
        s = dt / 1000
        self.moving = False
        if left and not right:
            self.x -= self.SPEED * s
            self.facing = -1
            self.moving = True
        elif right and not left:
            self.x += self.SPEED * s
            self.facing = 1
            self.moving = True
        self.x = max(xmin, min(xmax, self.x))

        if jump and self.on_ground:
            self.vy = -self.JUMP
            self.on_ground = False
            sfx("jump")
        if not self.on_ground:
            self.vy += self.GRAVITY * s
            self.feet += self.vy * s
            if self.feet >= GROUND_Y:
                self.feet = GROUND_Y
                self.vy = 0
                self.on_ground = True

        if self.moving or not self.on_ground:
            self.anim += dt
            if self.anim >= 85:
                self.anim -= 85
                self.frame += 1
        else:
            self.anim = 0
            self.frame = 0
        self.inv = max(0, self.inv - dt)

    def hitbox(self):
        r = pygame.Rect(0, 0, 70, 92)
        r.midbottom = (self.x, self.feet - 6)
        return r

    def basket_rect(self):
        r = pygame.Rect(0, 0, 100, 80)
        r.midtop = (self.x + self.facing * 40, self.feet - 82)
        return r

    def catch_rect(self):
        b = self.basket_rect()
        return pygame.Rect(b.x - 8, b.y - 22, b.width + 16, 52)

    def draw(self):
        # ظل
        shadow_w = 90 - int((GROUND_Y - self.feet) * 0.2)
        alpha_rect((self.x - shadow_w // 2, GROUND_Y - 8, shadow_w, 16),
                   (40, 20, 50, 70), radius=8)
        if self.inv > 0 and (self.inv // 90) % 2 == 0:
            return
        frames = lulu_frames if self.facing > 0 else lulu_frames_left
        if frames:
            idx = self.frame % len(frames) if (self.moving or not self.on_ground) else 0
            img = frames[idx]
            screen.blit(img, img.get_rect(midbottom=(self.x, self.feet + 4)))
        else:
            pygame.draw.circle(screen, (245, 165, 95),
                               (self.x, self.feet - 60), 55)
        if self.basket:
            b = self.basket_rect()
            if basket_img:
                screen.blit(basket_img, basket_img.get_rect(
                    midtop=(b.centerx, b.y - 8)))
            else:
                pygame.draw.rect(screen, (175, 110, 60), b, border_radius=12)

