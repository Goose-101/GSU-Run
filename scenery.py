import pygame
import random

# ── Pre-generate scenery surfaces once at import time ─────────────────────────

def _make_building():
    """Red brick GSU campus building."""
    surf = pygame.Surface((180, 280), pygame.SRCALPHA)
    # Base
    pygame.draw.rect(surf, (145, 55, 35), (0, 0, 180, 280))
    pygame.draw.rect(surf, (170, 75, 50), (5, 8, 170, 272))
    # Rooftop parapet
    pygame.draw.rect(surf, (110, 40, 25), (-3, 0, 186, 12))
    # Small turret / clock tower on top
    pygame.draw.rect(surf, (110, 40, 25), (70, -40, 40, 45))
    pygame.draw.rect(surf, (130, 50, 30), (73, -38, 34, 40))
    # Windows
    for wx in range(20, 165, 38):
        for wy in range(20, 265, 48):
            pygame.draw.rect(surf, (190, 220, 255), (wx, wy, 24, 32))
            pygame.draw.rect(surf, (140, 180, 230), (wx+2, wy+2, 20, 28))
            pygame.draw.line(surf, (80, 120, 170), (wx+12, wy), (wx+12, wy+32), 1)
            pygame.draw.line(surf, (80, 120, 170), (wx, wy+16), (wx+24, wy+16), 1)
    # Entry arch
    pygame.draw.arc(surf, (90, 35, 20), (65, 230, 50, 50), 0, 3.14, 3)
    pygame.draw.rect(surf, (50, 30, 15), (72, 245, 36, 35))
    return surf

def _make_glass_tower():
    """Modern glass office tower."""
    surf = pygame.Surface((120, 320), pygame.SRCALPHA)
    pygame.draw.rect(surf, (50, 90, 150), (0, 0, 120, 320))
    for wy in range(4, 316, 24):
        for wx in range(4, 116, 20):
            col = (160, 210, 255) if (wx//20 + wy//24) % 2 == 0 else (100, 160, 220)
            pygame.draw.rect(surf, col, (wx, wy, 16, 20))
    pygame.draw.rect(surf, (200, 230, 255), (55, 0, 10, 320))
    return surf

def _make_tree():
    """Large GSU campus oak tree."""
    surf = pygame.Surface((140, 240), pygame.SRCALPHA)
    # Trunk
    pygame.draw.rect(surf, (100, 55, 15), (56, 140, 28, 100))
    # Shadow side of trunk
    pygame.draw.rect(surf, (70, 35, 10), (70, 140, 14, 100))
    # Canopy layers
    for r, cy, cx, col in [
        (68, 90, 70, (25, 115, 35)),
        (58, 75, 68, (35, 140, 45)),
        (42, 60, 72, (50, 160, 55)),
        (30, 50, 66, (70, 180, 65)),
    ]:
        pygame.draw.circle(surf, col, (cx, cy), r)
    # Light highlight on canopy
    pygame.draw.circle(surf, (90, 200, 80), (80, 55), 18)
    return surf

def _make_lamp_post():
    """Campus lamp post."""
    surf = pygame.Surface((30, 180), pygame.SRCALPHA)
    pygame.draw.rect(surf, (80, 80, 90), (13, 20, 4, 160))
    # Lamp head
    pygame.draw.rect(surf, (60, 60, 70), (4, 10, 22, 12))
    pygame.draw.ellipse(surf, (255, 240, 180), (8, 5, 14, 12))
    # Glow
    gsurf = pygame.Surface((30, 30), pygame.SRCALPHA)
    pygame.draw.circle(gsurf, (255, 240, 180, 60), (15, 15), 14)
    surf.blit(gsurf, (0, 0))
    return surf

BUILDING_SURFS = [_make_building(), _make_glass_tower()]
TREE_SURF      = _make_tree()
LAMP_SURF      = _make_lamp_post()


class Scenery:
    """
    Randomly chosen campus decorations flanking the track.
    """
    def __init__(self, x_3d, start_z):
        self.x_3d   = x_3d
        self.z      = start_z
        self.y      = 0.0
        self.rect2d = None

        roll = random.random()
        if roll < 0.40:
            self.image      = BUILDING_SURFS[0]
            self.base_width = 80
            self.base_height= 120
        elif roll < 0.60:
            self.image      = BUILDING_SURFS[1]
            self.base_width = 60
            self.base_height= 140
        elif roll < 0.85:
            self.image      = TREE_SURF
            self.base_width = 55
            self.base_height= 95
        else:
            self.image      = LAMP_SURF
            self.base_width = 12
            self.base_height= 75

    def update(self, speed):
        self.z -= speed

    def draw(self, surface, world):
        x_2d, y_2d, scale = world.project(self.x_3d, self.y, self.z)
        if self.z < world.camera_z + 1:
            return None
        w = max(1, int(self.base_width  * scale))
        h = max(1, int(self.base_height * scale))
        if self.image:
            scaled      = pygame.transform.scale(self.image, (w, h))
            self.rect2d = scaled.get_rect(midbottom=(int(x_2d), int(y_2d)))
            surface.blit(scaled, self.rect2d)