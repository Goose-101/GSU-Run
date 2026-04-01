import pygame
import math

class LowBarObstacle:
    """
    A low horizontal barrier the player must roll/duck under.
    Drawn as a red beam held up by two posts — player must NOT jump (stay grounded).
    """
    def __init__(self, lane, start_z):
        self.lane        = lane
        self.z           = start_z
        self.y           = 0.0
        self.base_width  = 22
        self.base_height = 6
        self.rect2d      = None
        self._flash      = 0.0
        self.beam_y      = 7.0  # 3D height of the beam

    def update(self, speed):
        self.z     -= speed
        self._flash = (self._flash + 0.12) % (math.pi * 2)

    def draw(self, surface, world):
        x_3d              = world.get_lane_x(self.lane)
        x_2d, y_2d, scale = world.project(x_3d, self.y, self.z)

        if self.z < world.camera_z + 1:
            return None

        w = int(self.base_width  * scale)
        h = int(self.base_height * scale)
        if w < 2 or h < 2:
            return None

        # Two vertical support posts
        post_w = max(2, int(4 * scale))
        post_h = max(3, int(self.beam_y * scale * 2.2))
        for px_off in [-self.base_width // 2 + 1, self.base_width // 2 - 1]:
            px3d       = x_3d + px_off
            px2d, py2d, _ = world.project(px3d, 0, self.z)
            post_rect  = pygame.Rect(int(px2d) - post_w//2, int(py2d) - post_h, post_w, post_h)
            pygame.draw.rect(surface, (180, 40, 40),  post_rect, border_radius=2)
            pygame.draw.rect(surface, (220, 80, 80),  post_rect.inflate(-2, 0), border_radius=2)

        # Horizontal beam
        bx2d, by2d, bscale = world.project(x_3d, self.beam_y, self.z)
        beam_w  = max(4, int(self.base_width * bscale * 1.1))
        beam_h  = max(3, int(5 * bscale))
        beam_rect = pygame.Rect(int(bx2d) - beam_w//2, int(by2d) - beam_h//2, beam_w, beam_h)

        pygame.draw.rect(surface, (160, 30, 30), beam_rect, border_radius=3)
        top_stripe = pygame.Rect(beam_rect.x, beam_rect.y, beam_rect.w, max(1, beam_h//3))
        pygame.draw.rect(surface, (255, 80, 80), top_stripe, border_radius=3)
        # Yellow warning stripes on beam
        stripe_w = max(3, beam_w // 6)
        for i in range(0, beam_w, stripe_w * 2):
            sx = beam_rect.x + i
            pygame.draw.rect(surface, (255, 215, 0),
                pygame.Rect(sx, beam_rect.y, min(stripe_w, beam_rect.right - sx), beam_h))

        self.rect2d = beam_rect

        # Close-range warning flash
        if self.z < 25:
            flash = math.sin(self._flash)
            if flash > 0:
                warn = pygame.Surface((beam_w + 20, beam_h + 30), pygame.SRCALPHA)
                warn.fill((255, 50, 0, int(55 * flash)))
                wr = warn.get_rect(center=beam_rect.center)
                surface.blit(warn, wr)

        return self.rect2d


class Obstacle:
    """
    Traffic cone obstacle — spawns at horizon and rushes toward the camera.
    Drawn procedurally with 3D cone shape if no image is loaded.
    """
    def __init__(self, lane, start_z, image=None):
        self.lane        = lane
        self.z           = start_z
        self.y           = 0.0
        self.base_width  = 9
        self.base_height = 14
        self.image       = image
        self.rect2d      = None
        self._flash      = 0.0

    def update(self, speed):
        self.z     -= speed
        self._flash = (self._flash + 0.15) % (math.pi * 2)

    def draw(self, surface, world):
        x_3d              = world.get_lane_x(self.lane)
        x_2d, y_2d, scale = world.project(x_3d, self.y, self.z)

        if self.z < world.camera_z + 1:
            return None

        # Drop shadow
        sw = int(22 * scale)
        sh = int(7  * scale)
        sr = pygame.Rect(0, 0, sw, sh)
        sr.center = (int(x_2d), int(y_2d))
        pygame.draw.ellipse(surface, (10, 10, 10), sr)

        w = int(self.base_width  * scale)
        h = int(self.base_height * scale)
        if w < 2 or h < 2:
            return None

        if self.image:
            scaled      = pygame.transform.scale(self.image, (w, h))
            self.rect2d = scaled.get_rect(midbottom=(int(x_2d), int(y_2d)))
            surface.blit(scaled, self.rect2d)
        else:
            cone_surf   = pygame.Surface((w + 4, h + 4), pygame.SRCALPHA)
            cw, ch2     = w + 4, h + 4
            pts         = [(cw//2, 0), (0, ch2), (cw, ch2)]
            pygame.draw.polygon(cone_surf, (230, 80, 20), pts)
            stripe_y    = ch2 // 3
            stripe_pts  = [
                (cw//2 - cw//6, stripe_y),
                (cw//2 + cw//6, stripe_y),
                (cw//2 + cw//4, stripe_y + ch2//6),
                (cw//2 - cw//4, stripe_y + ch2//6),
            ]
            pygame.draw.polygon(cone_surf, (255, 255, 255), stripe_pts)
            pygame.draw.line(cone_surf, (255, 160, 60), (cw//2, 0), (0, ch2), 2)
            pygame.draw.rect(cone_surf, (50, 50, 50), (1, ch2-4, cw-2, 4))
            self.rect2d = cone_surf.get_rect(midbottom=(int(x_2d), int(y_2d)))
            surface.blit(cone_surf, self.rect2d)

            if self.z < 20:
                flash = math.sin(self._flash)
                if flash > 0:
                    warn_surf = pygame.Surface((int(w*2), int(h*1.5)), pygame.SRCALPHA)
                    warn_surf.fill((255, 50, 0, int(60 * flash)))
                    wr = warn_surf.get_rect(midbottom=(int(x_2d), int(y_2d)))
                    surface.blit(warn_surf, wr)

        return self.rect2d