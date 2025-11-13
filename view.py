# view.py
# Contains all rendering and UI functions (View)
import pygame
import os

# UI and font constants (View only)
WIDTH, HEIGHT = 900, 600
UI_BG = (28, 28, 38)
UI_ACCENT = (90, 180, 250)
UI_TEXT = (240, 240, 245)
LOCK_COLOR = (160, 160, 170)
WIN_COLOR = (80, 200, 120)
LOSE_COLOR = (220, 90, 90)
PIXEL_FONT_PATH = os.path.join(os.path.dirname(__file__), "assets", "PressStart2P-Regular.ttf")
PIXEL_FONT_CACHE = {}

def draw_text(surf, text, size, pos, color=UI_TEXT, center=False, bold=False):
    key = (size, bold)
    font = PIXEL_FONT_CACHE.get(key)
    if not font:
        try:
            font = pygame.font.Font(PIXEL_FONT_PATH, size)
        except Exception:
            font = pygame.font.SysFont("arial", size, bold=bold)
        PIXEL_FONT_CACHE[key] = font
    txt = font.render(text, True, color)
    rect = txt.get_rect()
    if center:
        rect.center = pos
    else:
        rect.topleft = pos
    surf.blit(txt, rect)
    return rect

def button(surf, text, rect: pygame.Rect, enabled=True):
    mouse = pygame.mouse.get_pos()
    clicked = pygame.mouse.get_pressed()[0]
    color = UI_ACCENT if rect.collidepoint(mouse) and enabled else (60, 60, 80)
    pygame.draw.rect(surf, color, rect, border_radius=10)
    draw_text(surf, text, 22, (rect.centerx, rect.centery), center=True, bold=True)
    was_clicked = rect.collidepoint(mouse) and clicked and enabled
    return was_clicked, rect

def icon_lock(surf, center):
    x, y = center
    pygame.draw.rect(surf, LOCK_COLOR, pygame.Rect(x - 12, y, 24, 16), border_radius=4)
    pygame.draw.arc(surf, LOCK_COLOR, (x - 10, y - 16, 20, 20), 3.14159, 6.28318, 3)
