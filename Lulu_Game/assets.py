from config import *

def pick_font_path():
    for name in ("arialroundedmtbold", "comicsansms", "trebuchetms",
                 "verdana", "arial"):
        try:
            path = pygame.font.match_font(name, bold=True)
        except Exception:
            path = None
        if path:
            return path
    return None


FONT_PATH = pick_font_path()
_fonts = {}
_text_cache = {}


def font(size):
    f = _fonts.get(size)
    if f is None:
        f = pygame.font.Font(FONT_PATH, size)
        _fonts[size] = f
    return f


def render_text(s, size, color, outline=None, ow=0):
    key = (s, size, color, outline, ow)
    surf = _text_cache.get(key)
    if surf is not None:
        return surf
    f = font(size)
    base = f.render(s, True, color)
    if outline and ow > 0:
        surf = pygame.Surface(
            (base.get_width() + ow * 2, base.get_height() + ow * 2),
            pygame.SRCALPHA)
        o = f.render(s, True, outline)
        for dx in range(-ow, ow + 1):
            for dy in range(-ow, ow + 1):
                if dx * dx + dy * dy <= ow * ow + 1:
                    surf.blit(o, (dx + ow, dy + ow))
        surf.blit(base, (ow, ow))
    else:
        surf = base
    if len(_text_cache) > 700:
        _text_cache.clear()
    _text_cache[key] = surf
    return surf


def draw_text(s, size, color, pos, anchor="center", outline=None, ow=0,
              scale=1.0, alpha=255):
    surf = render_text(s, size, color, outline, ow)
    if scale != 1.0:
        surf = pygame.transform.rotozoom(surf, 0, scale)
    if alpha < 255:
        surf = surf.copy()
        surf.set_alpha(alpha)
    rect = surf.get_rect(**{anchor: pos})
    screen.blit(surf, rect)
    return rect


# ==========================================
# IMAGE LOADING
# ==========================================

def scale_fit(img, box):
    k = min(box[0] / img.get_width(), box[1] / img.get_height())
    return pygame.transform.smoothscale(
        img, (max(1, int(img.get_width() * k)),
              max(1, int(img.get_height() * k))))


def load_img(name, fit=None, size=None, crop=True):
    path = os.path.join(ASSET, name)
    if not os.path.exists(path):
        print("Image not found:", name)
        return None
    try:
        img = pygame.image.load(path).convert_alpha()
    except pygame.error:
        return None
    if crop:
        r = img.get_bounding_rect(min_alpha=20)
        if r.width > 0 and r.height > 0:
            img = img.subsurface(r).copy()
    if size:
        img = pygame.transform.smoothscale(img, size)
    elif fit:
        img = scale_fit(img, fit)
    return img


def tinted(img, rgba):
    if img is None:
        return None
    out = img.copy()
    veil = pygame.Surface(out.get_size(), pygame.SRCALPHA)
    veil.fill(rgba)
    out.blit(veil, (0, 0))
    return out


start_bg = load_img("start_bg.png", size=(WIDTH, HEIGHT), crop=False)
stage1_bg = load_img("stage1_bg.jpg", size=(WIDTH, HEIGHT), crop=False)
stage2_bg = tinted(start_bg, (255, 140, 80, 50))     # غروب
stage3_bg = tinted(start_bg, (35, 15, 85, 125))      # ليل
LEVEL_BG = {1: stage1_bg, 2: stage2_bg, 3: stage3_bg}

logo = load_img("logo.png", fit=(470, 240))
lulu_menu = load_img("lulu_menu.png", fit=(250, 250))
lulu_face = load_img("lulu_face.png", fit=(66, 58))
evil_big = load_img("evil_cat.png", fit=(260, 250))
evil_img = load_img("evil_cat.png", fit=(215, 205))
evil_small = load_img("evil_cat.png", fit=(120, 110))
evil_face = load_img("evil_cat.png", fit=(52, 50))
evil_flash = None
if evil_img:
    evil_flash = evil_img.copy()
    evil_flash.fill((110, 110, 110), special_flags=pygame.BLEND_RGB_ADD)

mimi_img = load_img("mimi.png", fit=(95, 85))
if mimi_img:
    mimi_img = pygame.transform.flip(mimi_img, True, False)
mimi_big = load_img("mimi.png", fit=(190, 170))
if mimi_big:
    mimi_big = pygame.transform.flip(mimi_big, True, False)

basket_img = load_img("basket.png", fit=(104, 92))
basket_small = load_img("basket.png", fit=(60, 52))
star_img = load_img("star.png", size=(40, 40))
star_icon = load_img("star.png", size=(34, 34))
star_big = load_img("star.png", size=(70, 70))
magnet_img = load_img("magnet.png", fit=(48, 48))
key_img = load_img("key.png", fit=(54, 54))
key_slot_img = load_img("key.png", fit=(40, 40))
key_big = load_img("key.png", fit=(80, 80))
heart_img = load_img("heart.png", fit=(36, 36))
heart_empty = load_img("heart_empty.png", fit=(36, 36))
heart_shot = load_img("heart.png", fit=(30, 30))
heart_tiny = load_img("heart.png", fit=(18, 18))

key_shadow = None
if key_slot_img:
    key_shadow = key_slot_img.copy()
    key_shadow.fill((60, 40, 100, 90), special_flags=pygame.BLEND_RGBA_MULT)

star_grey = None
if star_big:
    star_grey = star_big.copy()
    star_grey.fill((120, 100, 150, 170), special_flags=pygame.BLEND_RGBA_MULT)


def load_lulu_frames(height):
    frames = []
    for i in range(1, 7):
        img = load_img(f"lulu_frame_{i:02d}.png")
        if img:
            k = height / img.get_height()
            w = min(int(img.get_width() * k), 175)
            frames.append(scale_fit(img, (w, height)))
    return frames


lulu_frames = load_lulu_frames(128)
lulu_frames_left = [pygame.transform.flip(f, True, False)
                    for f in lulu_frames]

ICON = 56
icons = {}
for _n in ("pause", "sound", "sound_off", "music", "music_off",
           "settings", "close", "home", "restart", "resume"):
    icons[_n] = load_img(f"btn_{_n}.png", fit=(ICON, ICON))

