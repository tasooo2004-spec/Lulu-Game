from config import *
from assets import *
from ui import *
from audio import sfx

PAUSE_RECT = pygame.Rect(928, 18, ICON, ICON)
BTN_LEFT = pygame.Rect(28, 556, 76, 76)
BTN_RIGHT = pygame.Rect(120, 556, 76, 76)
BTN_MAGNET = pygame.Rect(896, 556, 76, 76)
BTN_THROW = pygame.Rect(896, 556, 76, 76)
BTN_JUMP = pygame.Rect(804, 556, 76, 76)


def hud_portrait_and_hearts(lives):
    pygame.draw.circle(screen, DARK_PURPLE, (52, 50), 38)
    pygame.draw.circle(screen, (255, 235, 245), (52, 50), 34)
    if lulu_face:
        screen.blit(lulu_face, lulu_face.get_rect(center=(52, 52)))
    pygame.draw.circle(screen, WHITE, (52, 50), 36, 3)
    for i in range(3):
        img = heart_img if i < lives else heart_empty
        pos = (118 + i * 42, 50)
        if img:
            screen.blit(img, img.get_rect(center=pos))
        else:
            pygame.draw.circle(screen, RED if i < lives else (180, 160, 190),
                               pos, 15)


def hud_level_plaque(num):
    wood_sign((WIDTH // 2, 46), 230, 60, f"Level {num}", size=32, purple=True)


def hud_star_counter(score, target):
    r = pygame.Rect(722, 22, 186, 50)
    pygame.draw.rect(screen, (70, 30, 120), r.move(0, 4), border_radius=25)
    pygame.draw.rect(screen, (115, 60, 175), r, border_radius=25)
    pygame.draw.rect(screen, WHITE, r, 3, border_radius=25)
    if star_icon:
        screen.blit(star_icon, star_icon.get_rect(center=(r.x + 30, r.centery)))
    draw_text(f"{min(score, target)} / {target}", 28, WHITE,
              (r.x + 112, r.centery), outline=DARK_PURPLE, ow=2)

