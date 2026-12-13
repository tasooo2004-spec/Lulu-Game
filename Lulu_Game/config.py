
import os
import json
import math
import random

import pygame

# ==========================================
# SETTINGS
# ==========================================

BASE = os.path.dirname(os.path.abspath(__file__))
ASSET = os.path.join(BASE, "assets")
SAVE_FILE = os.path.join(BASE, "progress.json")

WIDTH, HEIGHT, FPS = 1000, 650, 60
GROUND_Y = 600          # مستوى أرجل لولو
TARGET_STARS = 20

pygame.init()
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Lulu - Cat Adventure")
clock = pygame.time.Clock()

WHITE = (255, 255, 255)
INK = (70, 35, 95)
PURPLE = (140, 80, 205)
DARK_PURPLE = (85, 40, 140)
PINK = (245, 90, 155)
YELLOW = (255, 218, 70)
RED = (235, 70, 95)
CREAM = (255, 246, 232)

BUTTON_COLORS = {
    "green": ((95, 200, 70), (45, 135, 40)),
    "purple": ((150, 95, 225), (90, 45, 160)),
    "pink": ((245, 95, 160), (180, 40, 105)),
    "orange": ((255, 165, 55), (205, 105, 25)),
}

