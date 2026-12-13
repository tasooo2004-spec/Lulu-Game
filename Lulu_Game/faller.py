from config import *
from assets import *
from ui import *
from audio import sfx

FALL_SIZE = {"star": 40, "key": 54, "heart": 36, "magnet": 48,
             "bomb": 40, "spike": 38}


class Faller:
    def __init__(self, kind, x, vy):
        self.kind = kind
        self.x = x
        self.y = -40
        self.vy = vy
        self.angle = random.uniform(0, 360)
        self.spin = random.uniform(-90, 90)
        self.t = random.uniform(0, 1000)

    def rect(self):
        s = FALL_SIZE[self.kind]
        r = pygame.Rect(0, 0, s, s)
        r.center = (self.x, self.y)
        return r

    def update(self, dt):
        self.y += self.vy * dt / 1000
        self.angle += self.spin * dt / 1000
        self.t += dt

    def draw(self):
        k = self.kind
        c = (int(self.x), int(self.y))
        if k == "star" and star_img:
            img = pygame.transform.rotozoom(
                star_img, math.sin(self.t * 0.004) * 15, 1)
            screen.blit(img, img.get_rect(center=c))
        elif k == "key" and key_img:
            glow(c, 48, (255, 225, 110))
            img = pygame.transform.rotozoom(
                key_img, math.sin(self.t * 0.005) * 18, 1)
            screen.blit(img, img.get_rect(center=c))
        elif k == "heart" and heart_img:
            glow(c, 30, (255, 150, 180))
            screen.blit(heart_img, heart_img.get_rect(center=c))
        elif k == "magnet" and magnet_img:
            glow(c, 34, (170, 200, 255))
            screen.blit(magnet_img, magnet_img.get_rect(center=c))
        elif k == "bomb":
            draw_bomb(c[0], c[1], self.t)
        elif k == "spike":
            draw_spike(c[0], c[1], math.radians(self.angle * 2))

