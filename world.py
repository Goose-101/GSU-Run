import pygame
import math
import random

class World:
    """
    Subway-Surfers 3D Perspective Engine — GSU Panther Run Edition.
    Features: sky gradient, GSU campus skyline, animated clouds, rich track rendering.
    """
    def __init__(self, width, height):
        self.width = width
        self.height = height

        self.horizon_y     = height * 0.30
        self.camera_y      = 30.0
        self.camera_z      = -10.0
        self.focal_length  = 160.0
        self.scroll_offset = 0.0

        # Fixed-seed skyline so buildings are consistent
        rng = random.Random(42)
        self.bg_buildings = []
        for _ in range(16):
            bw = rng.randint(50, 120)
            bh = rng.randint(80, 210)
            bx = rng.randint(0, width - bw)
            nwx = rng.randint(2, 5)
            nwy = rng.randint(3, 7)
            variant = rng.randint(0, 2)  # 0=brick, 1=glass, 2=concrete
            self.bg_buildings.append((bx, bw, bh, nwx, nwy, variant))

        # Sort so wider buildings render first (depth feel)
        self.bg_buildings.sort(key=lambda b: b[2])

        # Clouds
        self.clouds = [(rng.randint(0, width), rng.randint(15, 80), rng.randint(40, 90)) for _ in range(7)]
        self.cloud_scroll = 0.0

        # Cached font for GSU sign
        self._font_cache = {}

    def _get_font(self, size, bold=False):
        key = (size, bold)
        if key not in self._font_cache:
            self._font_cache[key] = pygame.font.SysFont("Arial", size, bold=bold)
        return self._font_cache[key]

    def update(self, speed):
        self.scroll_offset -= speed
        if self.scroll_offset < 0.0:
            self.scroll_offset += 20.0
        self.cloud_scroll = (self.cloud_scroll + speed * 0.08) % (self.width + 200)

    def project(self, x_3d, y_3d, z_3d):
        dz = z_3d - self.camera_z
        if dz <= 0:
            dz = 0.01
        scale = self.focal_length / dz
        bend  = (z_3d * 0.006) ** 2
        x_2d  = self.width / 2 + x_3d * scale
        y_2d  = self.horizon_y - y_3d * scale + self.camera_y * scale + bend
        return x_2d, y_2d, scale

    def get_lane_x(self, lane_index):
        return [-26, 0, 26][lane_index]

    # ------------------------------------------------------------------
    def draw_background(self, surface, bg_image=None):
        hz = int(self.horizon_y)

        # ── Sky gradient (GSU deep blue → lighter near horizon) ───────────
        sky_top = (20, 70, 160)
        sky_bot = (110, 175, 235)
        for y in range(hz):
            t = y / max(1, hz)
            r = int(sky_top[0] * (1-t) + sky_bot[0] * t)
            g = int(sky_top[1] * (1-t) + sky_bot[1] * t)
            b = int(sky_top[2] * (1-t) + sky_bot[2] * t)
            pygame.draw.line(surface, (r, g, b), (0, y), (self.width, y))

        # ── Animated clouds ───────────────────────────────────────────────
        for i, (cx, cy, cr) in enumerate(self.clouds):
            rx = (cx - self.cloud_scroll + self.width * 2) % (self.width + 200) - 100
            alpha_surf = pygame.Surface((cr * 4, cr * 2), pygame.SRCALPHA)
            pygame.draw.ellipse(alpha_surf, (255, 255, 255, 160), (0, 0, cr * 4, cr * 2))
            pygame.draw.ellipse(alpha_surf, (255, 255, 255, 100), (cr // 2, -cr // 3, cr * 3, cr * 2))
            surface.blit(alpha_surf, (int(rx) - cr * 2, cy - cr))

        # ── Optional campus photo blend ────────────────────────────────────
        if bg_image:
            scaled = pygame.transform.scale(bg_image, (self.width, hz))
            scaled.set_alpha(110)
            surface.blit(scaled, (0, 0))

        # ── GSU theme colors ──────────────────────────────────────────────
        GSU_BLUE      = (0,   51,  160)
        GSU_BLUE_LT   = (30,  80,  200)
        GSU_GOLD      = (255, 215, 0)
        GSU_GOLD_DK   = (200, 160, 0)
        BRICK_BASE    = (130, 55,  35)
        BRICK_FACE    = (158, 72,  50)
        BRICK_DARK    = (100, 40,  25)
        CONCRETE_BASE = (110, 110, 115)
        CONCRETE_FACE = (140, 140, 145)

        PALETTES = [
            [GSU_BLUE, GSU_BLUE_LT, (20, 35, 110)],
            [BRICK_BASE, BRICK_FACE, BRICK_DARK],
            [CONCRETE_BASE, CONCRETE_FACE, (80, 80, 85)],
        ]

        gsu_logo_font  = self._get_font(10, bold=True)
        gsu_label_font = self._get_font(8,  bold=True)

        for idx, (bx, bw, bh, nwx, nwy, variant) in enumerate(self.bg_buildings):
            by  = hz - bh
            pal = PALETTES[variant]

            pygame.draw.rect(surface, pal[0], (bx, by, bw, bh))
            pygame.draw.rect(surface, pal[1], (bx + 3, by + 6, bw - 6, bh - 6))
            pygame.draw.rect(surface, pal[2], (bx - 3, by, bw + 6, 8))
            pygame.draw.rect(surface, GSU_GOLD, (bx, by + 8, bw, 3))

            wpx       = max(1, bw // (nwx + 1))
            wpy       = max(1, bh // (nwy + 1))
            win_color = (200, 225, 255) if variant == 0 else (190, 215, 250) if variant == 1 else (210, 210, 215)
            for wx in range(nwx):
                for wy in range(nwy):
                    wxp = bx + wpx * (wx + 1) - 5
                    wyp = by + wpy * (wy + 1) - 7
                    if wyp > by + 14 and wyp + 14 < by + bh - 5:
                        pygame.draw.rect(surface, win_color, (wxp, wyp, 10, 14))
                        pygame.draw.line(surface, pal[2], (wxp+5, wyp),   (wxp+5, wyp+14), 1)
                        pygame.draw.line(surface, pal[2], (wxp,   wyp+7), (wxp+10, wyp+7), 1)

            if bw >= 55:
                banner_y = by + bh // 3
                banner_h = max(12, bh // 8)
                pygame.draw.rect(surface, GSU_BLUE, (bx, banner_y, bw, banner_h))
                pygame.draw.rect(surface, GSU_GOLD, (bx, banner_y, bw, 2))
                pygame.draw.rect(surface, GSU_GOLD, (bx, banner_y + banner_h - 2, bw, 2))
                gsu_s = gsu_logo_font.render("GSU", True, GSU_GOLD)
                if gsu_s.get_width() < bw - 4:
                    surface.blit(gsu_s, (bx + bw//2 - gsu_s.get_width()//2,
                                         banner_y + banner_h//2 - gsu_s.get_height()//2))

            if bw >= 80 and bh >= 150 and idx % 4 == 0:
                sign_box_w = min(bw - 6, 78)
                sign_box_h = 16
                sign_bx    = bx + bw//2 - sign_box_w//2
                sign_by    = by - sign_box_h - 2
                pygame.draw.rect(surface, GSU_BLUE, (sign_bx, sign_by, sign_box_w, sign_box_h), border_radius=2)
                pygame.draw.rect(surface, GSU_GOLD, (sign_bx, sign_by, sign_box_w, sign_box_h), 1, border_radius=2)
                gs_s = gsu_label_font.render("GEORGIA STATE", True, GSU_GOLD)
                if gs_s.get_width() <= sign_box_w - 4:
                    surface.blit(gs_s, (sign_bx + sign_box_w//2 - gs_s.get_width()//2,
                                        sign_by + sign_box_h//2 - gs_s.get_height()//2))

            if idx == 2 and bw >= 60:
                paw_cx = bx + bw // 2
                paw_cy = by + bh * 2 // 3
                pr     = max(3, bw // 10)
                pygame.draw.circle(surface, GSU_GOLD, (paw_cx, paw_cy), pr)
                for tdx, tdy in [(-pr, -pr-2), (0, -pr-4), (pr, -pr-2)]:
                    tp = max(1, pr // 2)
                    pygame.draw.circle(surface, GSU_GOLD, (paw_cx + tdx, paw_cy + tdy), tp)

        # ── Ground gradient (concrete plaza) ─────────────────────────────
        gnd_top = (80, 110, 75)
        gnd_bot = (50,  75, 50)
        for y in range(hz, self.height):
            t = (y - hz) / max(1, self.height - hz)
            r = int(gnd_top[0] * (1-t) + gnd_bot[0] * t)
            g = int(gnd_top[1] * (1-t) + gnd_bot[1] * t)
            b = int(gnd_top[2] * (1-t) + gnd_bot[2] * t)
            pygame.draw.line(surface, (r, g, b), (0, y), (self.width, y))

        # ── Track ties ────────────────────────────────────────────────────
        for i in range(22):
            tz = self.scroll_offset + i * 20
            if tz > self.camera_z + 2:
                lx, ly, _ = self.project(-38, 0, tz)
                rx, ry, _ = self.project( 38, 0, tz)
                dz        = max(0.1, tz - self.camera_z)
                thick     = max(1, int(110 / dz))
                pygame.draw.line(surface, (90, 60, 35), (lx, ly), (rx, ry), thick)

        # ── Steel rails ───────────────────────────────────────────────────
        zs = list(range(int(self.camera_z), 270, 7))
        for offset in [-11, 11]:
            for li in range(3):
                pts = [(int(self.project(self.get_lane_x(li)+offset, 0, z)[0]),
                        int(self.project(self.get_lane_x(li)+offset, 0, z)[1])) for z in zs]
                if len(pts) > 1:
                    pygame.draw.lines(surface, (120, 120, 120), False, [(x+1,y+1) for x,y in pts], 4)
                    pygame.draw.lines(surface, (215, 215, 215), False, pts, 3)

        # ── Subtle lane center guides ─────────────────────────────────────
        for lx3d in [-26, 0, 26]:
            prev = None
            draw = True
            for z in range(int(self.camera_z), 270, 6):
                pt = (int(self.project(lx3d, 0, z)[0]),
                      int(self.project(lx3d, 0, z)[1]))
                if prev and draw:
                    pygame.draw.line(surface, (200, 200, 80), prev, pt, 1)
                draw = not draw
                prev = pt