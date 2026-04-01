import pygame
import math

class Coin:
    """
    Collectible coin — spins and glows, floats slightly above the track.
    """
    def __init__(self, lane, start_z):
        self.lane        = lane
        self.z           = start_z
        self.y           = 9.0         # hover above track
        self.base_width  = 5
        self.base_height = 5
        self.rect2d      = None
        self._spin       = 0.0         # spin phase (for 2D squeeze effect)
        self._bob        = 0.0         # bob phase

    def update(self, speed):
        self.z     -= speed
        self._spin  = (self._spin + 0.08) % (math.pi * 2)
        self._bob   = (self._bob  + 0.05) % (math.pi * 2)

    def draw(self, surface, world):
        x_3d          = world.get_lane_x(self.lane)
        bob_y         = self.y + math.sin(self._bob) * 1.5
        x_2d, y_2d, scale = world.project(x_3d, bob_y, self.z)

        if self.z < world.camera_z + 1:
            return None

        # Shadow on track
        sx, sy, ss = world.project(x_3d, 0, self.z)
        shw = int(12 * ss)
        shh = int(4  * ss)
        if shw > 0 and shh > 0:
            sr = pygame.Rect(0, 0, shw, shh)
            sr.center = (int(sx), int(sy))
            pygame.draw.ellipse(surface, (10, 10, 10), sr)

        # Coin dimensions — spin compress the width with abs(sin)
        full_w = int(self.base_width  * scale)
        full_h = int(self.base_height * scale)
        squeeze = max(0.1, abs(math.sin(self._spin)))
        w = max(1, int(full_w * squeeze))
        h = max(1, full_h)

        # Glow halo (soft gold circle slightly larger)
        glow_r = int(full_w * 1.6)
        if glow_r > 1:
            gsurf = pygame.Surface((glow_r*2, glow_r*2), pygame.SRCALPHA)
            pygame.draw.circle(gsurf, (255, 215, 0, 40), (glow_r, glow_r), glow_r)
            surface.blit(gsurf, (int(x_2d) - glow_r, int(y_2d) - h//2 - glow_r + h//2))

        self.rect2d = pygame.Rect(int(x_2d) - w//2, int(y_2d) - h, w, h)

        # Main coin body
        pygame.draw.ellipse(surface, (200, 150, 0),   self.rect2d)        # dark gold base
        pygame.draw.ellipse(surface, (255, 215, 0),   self.rect2d.inflate(-max(1,w//5), 0))  # gold
        pygame.draw.ellipse(surface, (255, 255, 180), self.rect2d.inflate(-max(1,w//3), -max(1,h//4)))  # highlight

        return self.rect2d