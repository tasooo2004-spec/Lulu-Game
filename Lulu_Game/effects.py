from config import *
from assets import *
from ui import *
from audio import sfx

class Effects:
    def __init__(self):
        self.items = []

    def burst(self, x, y, n, colors, speed=(80, 260), size=(3, 7),
              life=(400, 800), gravity=300):
        for _ in range(n):
            a = random.uniform(0, math.tau)
            v = random.uniform(*speed)
            self.items.append({
                "k": "dot", "x": x, "y": y,
                "vx": math.cos(a) * v, "vy": math.sin(a) * v,
                "life": random.uniform(*life), "age": 0,
                "c": random.choice(colors), "s": random.uniform(*size),
                "g": gravity})

    def sparkles(self, x, y, n=10):
        for _ in range(n):
            a = random.uniform(0, math.tau)
            v = random.uniform(60, 200)
            self.items.append({
                "k": "star", "x": x, "y": y, "vx": math.cos(a) * v,
                "vy": math.sin(a) * v, "life": random.uniform(400, 700),
                "age": 0, "s": random.uniform(5, 10), "g": 120,
                "c": random.choice([YELLOW, WHITE, (255, 240, 160)])})

    def hearts(self, x, y, n=6):
        for _ in range(n):
            self.items.append({
                "k": "heart", "x": x + random.uniform(-30, 30),
                "y": y + random.uniform(-20, 20),
                "vx": random.uniform(-40, 40), "vy": random.uniform(-140, -60),
                "life": random.uniform(700, 1200), "age": 0, "g": -20,
                "s": 1, "c": PINK})

    def ring(self, x, y, color, r=90):
        self.items.append({"k": "ring", "x": x, "y": y, "vx": 0, "vy": 0,
                           "life": 450, "age": 0, "s": r, "g": 0, "c": color})

    def text(self, x, y, s, color=WHITE, size=30):
        self.items.append({"k": "text", "x": x, "y": y, "vx": 0, "vy": -70,
                           "life": 900, "age": 0, "s": size, "g": 0,
                           "c": color, "t": s})

    def update(self, dt):
        s = dt / 1000
        for p in self.items:
            p["age"] += dt
            p["vy"] += p["g"] * s
            p["x"] += p["vx"] * s
            p["y"] += p["vy"] * s
        self.items = [p for p in self.items if p["age"] < p["life"]]

    def draw(self):
        for p in self.items:
            f = 1 - p["age"] / p["life"]
            if p["k"] == "dot":
                pygame.draw.circle(screen, p["c"], (p["x"], p["y"]),
                                   max(1, p["s"] * f))
            elif p["k"] == "star":
                draw_star_shape(p["x"], p["y"], max(2, p["s"] * f), p["c"],
                                p["age"] * 0.01)
            elif p["k"] == "heart" and heart_tiny:
                img = heart_tiny.copy()
                img.set_alpha(int(255 * min(1, f * 2)))
                screen.blit(img, img.get_rect(center=(p["x"], p["y"])))
            elif p["k"] == "ring":
                r = int(p["s"] * (1 - f) + 10)
                pygame.draw.circle(screen, p["c"], (p["x"], p["y"]), r,
                                   max(1, int(8 * f)))
            elif p["k"] == "text":
                draw_text(p["t"], p["s"], p["c"], (p["x"], p["y"]),
                          outline=DARK_PURPLE, ow=3,
                          alpha=int(255 * min(1, f * 2)))

