from config import *
from assets import *

class UI:
    def __init__(self):
        self.mouse = (0, 0)
        self.down = False
        self.click = None
        self.enabled = True

    def hover(self, rect):
        return self.enabled and rect.collidepoint(self.mouse)

    def clicked(self, rect):
        if self.enabled and self.click and rect.collidepoint(self.click):
            self.click = None
            return True
        return False

    def hold(self, rect):
        return self.enabled and self.down and rect.collidepoint(self.mouse)


ui = UI()


def alpha_rect(rect, rgba, radius=0, width=0):
    rect = pygame.Rect(rect)
    s = pygame.Surface(rect.size, pygame.SRCALPHA)
    pygame.draw.rect(s, rgba, s.get_rect(), width, border_radius=radius)
    screen.blit(s, rect.topleft)


def alpha_circle(center, radius, rgba):
    s = pygame.Surface((radius * 2, radius * 2), pygame.SRCALPHA)
    pygame.draw.circle(s, rgba, (radius, radius), radius)
    screen.blit(s, (center[0] - radius, center[1] - radius))


def veil(rgba=(40, 20, 60, 175)):
    alpha_rect((0, 0, WIDTH, HEIGHT), rgba)


def glyph(name, center, s, color=WHITE):
    cx, cy = center
    if name == "play":
        pygame.draw.polygon(screen, color, [
            (cx - s * 0.45, cy - s * 0.55), (cx - s * 0.45, cy + s * 0.55),
            (cx + s * 0.55, cy)])
    elif name == "home":
        pygame.draw.polygon(screen, color, [
            (cx, cy - s * 0.6), (cx + s * 0.62, cy - s * 0.02),
            (cx - s * 0.62, cy - s * 0.02)])
        pygame.draw.rect(screen, color, (cx - s * 0.42, cy - s * 0.05,
                                         s * 0.84, s * 0.62))
    elif name == "retry":
        r = int(s * 0.5)
        rect = pygame.Rect(0, 0, r * 2, r * 2)
        rect.center = (cx, cy)
        pygame.draw.arc(screen, color, rect, 0.6, 5.6, max(4, int(s * 0.18)))
        ax, ay = cx + r * math.cos(0.6), cy - r * math.sin(0.6)
        pygame.draw.polygon(screen, color, [
            (ax - s * 0.3, ay - s * 0.05), (ax + s * 0.2, ay - s * 0.15),
            (ax + s * 0.02, ay + s * 0.32)])
    elif name == "levels":
        q = s * 0.42
        for dx in (-1, 1):
            for dy in (-1, 1):
                pygame.draw.rect(screen, color, (
                    cx + (dx - 1) * q * 0.55 + (q * 0.12 if dx > 0 else 0),
                    cy + (dy - 1) * q * 0.55 + (q * 0.12 if dy > 0 else 0),
                    q * 0.95, q * 0.95), border_radius=4)
    elif name in ("left", "right"):
        d = 1 if name == "right" else -1
        pygame.draw.polygon(screen, color, [
            (cx - d * s * 0.5, cy - s * 0.18), (cx, cy - s * 0.18),
            (cx, cy - s * 0.5), (cx + d * s * 0.55, cy),
            (cx, cy + s * 0.5), (cx, cy + s * 0.18),
            (cx - d * s * 0.5, cy + s * 0.18)])
    elif name == "up":
        pygame.draw.polygon(screen, color, [
            (cx - s * 0.18, cy + s * 0.5), (cx - s * 0.18, cy),
            (cx - s * 0.5, cy), (cx, cy - s * 0.55), (cx + s * 0.5, cy),
            (cx + s * 0.18, cy), (cx + s * 0.18, cy + s * 0.5)])


def pill_button(rect, label, color="purple", icon=None, size=28):
    hovered = ui.hover(rect)
    r = rect.inflate(8, 6) if hovered else rect.copy()
    main, dark = BUTTON_COLORS[color]
    radius = r.height // 2
    pygame.draw.rect(screen, dark, r.move(0, 6), border_radius=radius)
    pygame.draw.rect(screen, main, r, border_radius=radius)
    shine = pygame.Rect(r.x + 10, r.y + 6, r.width - 20, r.height * 0.42)
    lighter = tuple(min(255, c + 45) for c in main)
    pygame.draw.rect(screen, lighter, shine, border_radius=int(shine.height // 2))
    pygame.draw.rect(screen, WHITE, r, 3, border_radius=radius)
    if icon:
        icon_x = r.x + r.height * 0.62
        glyph(icon, (icon_x, r.centery), r.height * 0.5)
        tx = (icon_x + r.height * 0.4 + r.right - 14) / 2
    else:
        tx = r.centerx
    draw_text(label, size, WHITE, (tx, r.centery), outline=dark, ow=2)
    return ui.clicked(rect)


def icon_button(name, rect):
    img = icons.get(name)
    hovered = ui.hover(rect)
    if img:
        if hovered:
            img = pygame.transform.rotozoom(img, 0, 1.08)
        screen.blit(img, img.get_rect(center=rect.center))
    else:
        pygame.draw.rect(screen, PURPLE, rect, border_radius=12)
        draw_text(name[:2].upper(), 20, WHITE, rect.center)
    return ui.clicked(rect)


def round_button(rect, glyph_name, color="purple", active=True,
                 image=None, badge=None):
    main, dark = BUTTON_COLORS[color]
    if not active:
        main, dark = (165, 150, 185), (115, 100, 135)
    pressed = ui.hold(rect)
    c = rect.center
    rad = rect.width // 2
    oy = 3 if pressed else 0
    pygame.draw.circle(screen, dark, (c[0], c[1] + 5), rad)
    pygame.draw.circle(screen, main, (c[0], c[1] + oy), rad)
    pygame.draw.circle(screen, tuple(min(255, v + 40) for v in main),
                       (c[0], c[1] - rad // 3 + oy), int(rad * 0.62))
    pygame.draw.circle(screen, main, (c[0], c[1] + 4 + oy), int(rad * 0.7))
    pygame.draw.circle(screen, WHITE, (c[0], c[1] + oy), rad, 3)
    if image:
        screen.blit(image, image.get_rect(center=(c[0], c[1] + oy)))
    else:
        glyph(glyph_name, (c[0], c[1] + oy), rad * 0.95)
    if badge is not None:
        pygame.draw.circle(screen, PINK, (c[0] + rad - 6, c[1] - rad + 8), 15)
        pygame.draw.circle(screen, WHITE, (c[0] + rad - 6, c[1] - rad + 8), 15, 2)
        draw_text(str(badge), 18, WHITE, (c[0] + rad - 6, c[1] - rad + 8))


# ==========================================
# DECORATIONS
# ==========================================

def draw_paw(cx, cy, s, color=YELLOW, outline=(185, 110, 30)):
    for (dx, dy, r) in ((0, 0.25, 0.42), (-0.48, -0.22, 0.2),
                        (-0.17, -0.5, 0.2), (0.17, -0.5, 0.2),
                        (0.48, -0.22, 0.2)):
        pygame.draw.circle(screen, outline, (cx + dx * s, cy + dy * s),
                           r * s + 2)
    for (dx, dy, r) in ((0, 0.25, 0.42), (-0.48, -0.22, 0.2),
                        (-0.17, -0.5, 0.2), (0.17, -0.5, 0.2),
                        (0.48, -0.22, 0.2)):
        pygame.draw.circle(screen, color, (cx + dx * s, cy + dy * s), r * s)


def wood_sign(center, w, h, label, size=50, purple=False, crown=False):
    rect = pygame.Rect(0, 0, w, h)
    rect.center = center
    if purple:
        body, edge, hi = (125, 70, 190), (70, 30, 120), (160, 105, 220)
    else:
        body, edge, hi = (205, 135, 85), (125, 72, 40), (232, 172, 115)
    pygame.draw.rect(screen, (50, 25, 60), rect.move(0, 7),
                     border_radius=h // 3)
    pygame.draw.rect(screen, body, rect, border_radius=h // 3)
    pygame.draw.rect(screen, hi, (rect.x + 10, rect.y + 6, rect.width - 20,
                                  h * 0.32), border_radius=h // 6)
    for i in range(1, 3):
        y = rect.y + h * i / 3 + 4
        pygame.draw.line(screen, edge, (rect.x + 30, y),
                         (rect.right - 30, y), 1)
    pygame.draw.rect(screen, edge, rect, 5, border_radius=h // 3)
    ps = h * 0.38
    draw_paw(rect.x + ps * 1.25, rect.centery + 4, ps)
    draw_paw(rect.right - ps * 1.25, rect.centery + 4, ps)
    if crown:
        draw_crown(rect.centerx, rect.y - 8, 34)
    draw_text(label, size, YELLOW, (rect.centerx, rect.centery + 2),
              outline=DARK_PURPLE, ow=4)
    return rect


def draw_crown(cx, bottom, s):
    pts = [(cx - s, bottom), (cx - s, bottom - s * 0.9),
           (cx - s * 0.5, bottom - s * 0.45), (cx, bottom - s * 1.1),
           (cx + s * 0.5, bottom - s * 0.45), (cx + s, bottom - s * 0.9),
           (cx + s, bottom)]
    pygame.draw.polygon(screen, (200, 140, 20), [(x, y + 3) for x, y in pts])
    pygame.draw.polygon(screen, YELLOW, pts)
    pygame.draw.polygon(screen, (190, 120, 20), pts, 3)
    pygame.draw.circle(screen, PINK, (cx, bottom - s * 0.45), s * 0.16)


def draw_star_shape(cx, cy, r, color, angle=0.0, inner=0.45):
    pts = []
    for i in range(10):
        a = angle - math.pi / 2 + i * math.pi / 5
        rr = r if i % 2 == 0 else r * inner
        pts.append((cx + math.cos(a) * rr, cy + math.sin(a) * rr))
    pygame.draw.polygon(screen, color, pts)


def draw_lock(cx, cy, s, color=(255, 200, 60), dark=(170, 110, 20)):
    sh = pygame.Rect(0, 0, s * 0.9, s * 1.0)
    sh.midbottom = (cx, cy + s * 0.05)
    pygame.draw.ellipse(screen, (150, 150, 170), sh, max(4, int(s * 0.16)))
    body = pygame.Rect(0, 0, s * 1.3, s * 0.95)
    body.midtop = (cx, cy - s * 0.12)
    pygame.draw.rect(screen, dark, body.move(0, 4), border_radius=int(s * 0.2))
    pygame.draw.rect(screen, color, body, border_radius=int(s * 0.2))
    pygame.draw.rect(screen, dark, body, 3, border_radius=int(s * 0.2))
    pygame.draw.circle(screen, (90, 50, 30), (cx, body.centery - s * 0.08),
                       s * 0.13)
    pygame.draw.rect(screen, (90, 50, 30), (cx - s * 0.06, body.centery - 2,
                                            s * 0.12, s * 0.25))


def draw_bomb(cx, cy, t, r=22):
    pygame.draw.circle(screen, (35, 30, 55), (cx, cy + 2), r + 2)
    pygame.draw.circle(screen, (60, 55, 90), (cx, cy), r)
    pygame.draw.circle(screen, (100, 95, 140), (cx - r * 0.35, cy - r * 0.35),
                       r * 0.32)
    pygame.draw.circle(screen, WHITE, (cx - r * 0.4, cy - r * 0.42), r * 0.13)
    pygame.draw.rect(screen, (140, 140, 160), (cx - 7, cy - r - 7, 14, 10),
                     border_radius=3)
    pygame.draw.line(screen, (160, 115, 70), (cx, cy - r - 6),
                     (cx + 9, cy - r - 17), 4)
    fl = 6 + 3 * math.sin(t * 0.03)
    pygame.draw.circle(screen, (255, 140, 30), (cx + 10, cy - r - 19), fl)
    pygame.draw.circle(screen, (255, 240, 120), (cx + 10, cy - r - 19), fl * 0.5)
    # عيون غاضبة صغيرة
    for d in (-1, 1):
        pygame.draw.circle(screen, WHITE, (cx + d * 7, cy + 4), 5)
        pygame.draw.circle(screen, (20, 10, 30), (cx + d * 6, cy + 5), 2.5)
        pygame.draw.line(screen, WHITE, (cx + d * 12, cy - 4),
                         (cx + d * 3, cy - 1), 3)


def draw_spike(cx, cy, angle, r=24):
    pts = []
    for i in range(16):
        a = angle + i * math.pi / 8
        rr = r if i % 2 == 0 else r * 0.55
        pts.append((cx + math.cos(a) * rr, cy + math.sin(a) * rr))
    pygame.draw.polygon(screen, (175, 180, 200), pts)
    pygame.draw.polygon(screen, (80, 85, 110), pts, 2)
    pygame.draw.circle(screen, (125, 130, 155), (cx, cy), r * 0.5)
    pygame.draw.circle(screen, (210, 215, 230), (cx - r * 0.15, cy - r * 0.15),
                       r * 0.18)


def draw_yarn(cx, cy, r, angle):
    pygame.draw.circle(screen, (170, 60, 120), (cx, cy), r + 2)
    pygame.draw.circle(screen, (245, 125, 180), (cx, cy), r)
    for off in (-0.5, 0, 0.5):
        dx, dy = math.cos(angle), math.sin(angle)
        px, py = -dy, dx
        ox, oy = cx + px * off * r, cy + py * off * r
        half = math.sqrt(max(0, 1 - off * off)) * r * 0.92
        pygame.draw.line(screen, (200, 70, 135), (ox - dx * half, oy - dy * half),
                         (ox + dx * half, oy + dy * half), 2)
    pygame.draw.circle(screen, (255, 200, 225), (cx - r * 0.35, cy - r * 0.4),
                       r * 0.2)


def rot_pts(pts, cx, cy, a):
    ca, sa = math.cos(a), math.sin(a)
    return [(cx + x * ca - y * sa, cy + x * sa + y * ca) for x, y in pts]


def draw_fish(cx, cy, a):
    body = [(math.cos(t) * 20, math.sin(t) * 11)
            for t in [i * math.pi / 8 for i in range(16)]]
    tail = [(16, 0), (30, -12), (30, 12)]
    pygame.draw.polygon(screen, (60, 120, 200), rot_pts(tail, cx, cy, a))
    pygame.draw.polygon(screen, (110, 185, 245), rot_pts(body, cx, cy, a))
    pygame.draw.polygon(screen, (60, 120, 200), rot_pts(body, cx, cy, a), 2)
    ex, ey = rot_pts([(-10, -3)], cx, cy, a)[0]
    pygame.draw.circle(screen, WHITE, (ex, ey), 4)
    pygame.draw.circle(screen, (20, 20, 40), (ex, ey), 2)


def draw_bubble(cx, bottom, label, size=22):
    surf = render_text(label, size, INK)
    r = surf.get_rect()
    box = pygame.Rect(0, 0, r.width + 30, r.height + 18)
    box.midbottom = (cx, bottom - 14)
    box.clamp_ip(pygame.Rect(8, 8, WIDTH - 16, HEIGHT - 16))
    tail = [(cx - 10, box.bottom - 2), (cx + 10, box.bottom - 2),
            (cx, bottom)]
    pygame.draw.polygon(screen, WHITE, tail)
    pygame.draw.rect(screen, WHITE, box, border_radius=16)
    pygame.draw.rect(screen, (200, 160, 220), box, 3, border_radius=16)
    screen.blit(surf, surf.get_rect(center=box.center))


def draw_cage(cx, bottom, open_t=0.0, inside=None, t=0):
    w, h = 130, 150
    left = cx - w // 2
    top = bottom - h
    if inside:
        screen.blit(inside, inside.get_rect(midbottom=(cx, bottom - 10)))
    gold, dark = (240, 190, 70), (160, 105, 30)
    # القاعدة
    pygame.draw.rect(screen, dark, (left - 8, bottom - 14, w + 16, 18),
                     border_radius=6)
    pygame.draw.rect(screen, gold, (left - 8, bottom - 18, w + 16, 14),
                     border_radius=6)
    # القضبان
    n = 7
    for i in range(n):
        x = left + 6 + i * (w - 12) / (n - 1)
        is_door = 2 <= i <= 4
        lift = open_t * (h - 10) if is_door else 0
        y1 = top + 26 - lift
        y2 = bottom - 16 - lift
        if is_door and open_t >= 0.99:
            continue
        pygame.draw.line(screen, dark, (x + 2, y1), (x + 2, y2), 5)
        pygame.draw.line(screen, gold, (x, y1), (x, y2), 5)
    # القبة
    dome = pygame.Rect(left - 4, top, w + 8, 56)
    pygame.draw.arc(screen, dark, dome.move(0, 2), 0, math.pi, 8)
    pygame.draw.arc(screen, gold, dome, 0, math.pi, 8)
    pygame.draw.rect(screen, gold, (left - 6, top + 24, w + 12, 9),
                     border_radius=4)
    pygame.draw.circle(screen, gold, (cx, top - 6), 9, 4)
    if open_t <= 0:
        draw_lock(cx, bottom - h * 0.45, 26)


def key_bar(topleft, keys, highlight=None, t=0):
    x, y = topleft
    w, h = 250, 64
    alpha_rect((x, y, w, h), (60, 25, 100, 190), radius=22)
    pygame.draw.rect(screen, (255, 215, 120), (x, y, w, h), 3, border_radius=22)
    draw_text("KEYS", 20, YELLOW, (x + 40, y + h // 2), outline=DARK_PURPLE,
              ow=2)
    for i in range(3):
        sx = x + 82 + i * 56
        slot = pygame.Rect(sx, y + 8, 48, 48)
        alpha_rect(slot, (255, 255, 255, 55), radius=12)
        pygame.draw.rect(screen, (190, 150, 230), slot, 2, border_radius=12)
        if keys[i]:
            img = key_slot_img
            if highlight == i:
                k = 1.0 + 0.18 * abs(math.sin(t * 0.006))
                alpha_circle(slot.center, 26, (255, 230, 120, 90))
                img = pygame.transform.rotozoom(img, 0, k) if img else None
            if img:
                screen.blit(img, img.get_rect(center=slot.center))
        elif key_shadow:
            screen.blit(key_shadow, key_shadow.get_rect(center=slot.center))
    return pygame.Rect(x, y, w, h)


_glow_cache = {}


def glow(center, radius, color):
    key = (radius, color)
    g = _glow_cache.get(key)
    if g is None:
        g = pygame.Surface((radius * 2, radius * 2), pygame.SRCALPHA)
        steps = 8
        for i in range(steps):
            rr = int(radius * (1 - i / steps))
            a = int(22 + i * 10)
            pygame.draw.circle(g, color + (a,), (radius, radius), rr)
        _glow_cache[key] = g
    screen.blit(g, (center[0] - radius, center[1] - radius))


def draw_background(img, fallback=(255, 220, 240)):
    if img:
        screen.blit(img, (0, 0))
    else:
        screen.fill(fallback)


