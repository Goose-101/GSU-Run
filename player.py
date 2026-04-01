import pygame
import math

# ── Panther color palette ──────────────────────────────────────────────────────
PANTHER_BLACK  = (18,  18,  18)
PANTHER_GREY   = (45,  45,  45)
PANTHER_GREY2  = (65,  65,  65)
GSU_BLUE       = (0,   51,  160)
GSU_BLUE_LT    = (30,  90,  200)
GSU_GOLD       = (255, 215, 0)
CLAW_WHITE     = (230, 230, 230)


def _draw_rounded_poly(surf, color, points, radius=3):
    """Fill a polygon with anti-aliased-ish rounded feel using gfxdraw if available."""
    pygame.draw.polygon(surf, color, points)


class Player:
    """
    GSU Panther mascot — fully procedurally animated.
    Features: run bob, tail swish, arm swing, jump squash/stretch, landing impact frames.
    """

    def __init__(self, start_lane, images=None):
        self.lane   = start_lane
        self.x_3d   = 0.0
        self.z      = 0.0
        self.y      = 0.0

        self.base_width  = 14
        self.base_height = 20

        self.run_time   = 0.0
        self.anim_time  = 0.0   # raw ms accumulator

        # Jump state
        self.is_jumping    = False
        self.jump_velocity = 0.0
        self.gravity       = -0.7
        self.land_squash   = 0.0   # 0..1, squash on landing

        # Lane slide lerp
        self._lerp_speed = 0.014

        # Particle trails
        self.dust_particles = []

    # ── Controls ──────────────────────────────────────────────────────────────
    def move_left(self):
        if self.lane > 0:
            self.lane -= 1

    def move_right(self):
        if self.lane < 2:
            self.lane += 1

    def jump(self):
        if not self.is_jumping:
            self.is_jumping    = True
            self.jump_velocity = 5.5
            self._spawn_dust(5)

    # ── Update ────────────────────────────────────────────────────────────────
    def update(self, dt, target_x_3d):
        # Smooth lane slide
        diff      = target_x_3d - self.x_3d
        self.x_3d += diff * min(1.0, self._lerp_speed * dt)

        # Jump physics
        if self.is_jumping:
            self.y             += self.jump_velocity
            self.jump_velocity += self.gravity
            if self.y <= 0:
                self.y             = 0
                self.is_jumping    = False
                self.jump_velocity = 0
                self.land_squash   = 1.0
                self._spawn_dust(8)
        else:
            self.run_time += dt * 0.016
            self.anim_time += dt

        # Landing squash decay
        if self.land_squash > 0:
            self.land_squash = max(0.0, self.land_squash - dt * 0.008)

        # Dust particle update
        for p in self.dust_particles[:]:
            p['life'] -= dt * 0.002
            p['x']    += p['vx']
            p['y']    += p['vy']
            p['vy']   -= 0.05
            if p['life'] <= 0:
                self.dust_particles.remove(p)

    def _spawn_dust(self, n):
        import random
        for _ in range(n):
            self.dust_particles.append({
                'x': 0, 'y': 0,
                'vx': random.uniform(-1.2, 1.2),
                'vy': random.uniform(0.3, 1.8),
                'life': random.uniform(0.4, 1.0),
                'r': random.randint(3, 7)
            })

    # ── Draw ──────────────────────────────────────────────────────────────────
    def draw(self, surface, world):
        x_2d, y_2d, scale = world.project(self.x_3d, self.y, self.z)

        # Drop shadow on floor
        sx, sy, ss = world.project(self.x_3d, 0, self.z)
        swy = int(7 * ss * max(0.3, 1 - self.y * 0.05))
        shx = int(swy * 2.2)
        shr = pygame.Rect(0, 0, shx, swy)
        shr.center = (int(sx), int(sy))
        pygame.draw.ellipse(surface, (10, 10, 10), shr)

        # Dust particles (on floor)
        for p in self.dust_particles:
            dx = int(sx + p['x'] * ss * 4)
            dy = int(sy + p['y'] * ss * 2)
            pr = max(1, int(p['r'] * ss * p['life']))
            alpha = int(200 * p['life'])
            ds = pygame.Surface((pr*2, pr*2), pygame.SRCALPHA)
            pygame.draw.circle(ds, (200, 180, 140, alpha), (pr, pr), pr)
            surface.blit(ds, (dx - pr, dy - pr))

        # ── Canvas: much smaller — scale * 1.5 instead of 4.2 ────────────
        W = int(self.base_width  * scale * 0.8)
        H = int(self.base_height * scale * 0.8)
        if W < 4 or H < 4:
            return pygame.Rect(int(x_2d)-1, int(y_2d)-1, 2, 2)

        # Landing squash/stretch
        squash_x = 1.0 + self.land_squash * 0.20
        squash_y = 1.0 - self.land_squash * 0.15
        draw_w = max(4, int(W * squash_x))
        draw_h = max(4, int(H * squash_y))

        psurf = pygame.Surface((draw_w, draw_h), pygame.SRCALPHA)

        # Coordinate space: 100 × 140 virtual units
        cw = draw_w / 100.0
        ch = draw_h / 140.0

        t   = self.run_time
        bob = math.fabs(math.sin(t * 1.5)) * 8 if not self.is_jumping else 0

        # ── BACK VIEW — drawing order: tail → legs → arms → torso → head/ears ──

        # ── Tail (curls up and sways — visible from behind) ───────────────
        tail_sway = math.sin(t * 0.9) * 22
        # Tail base at lower-middle back, curves upward and sideways
        tail_pts = [
            (int(52*cw), int((118 - bob)*ch)),                          # base (above hips)
            (int((52 + tail_sway * 0.5)*cw), int((95 - bob)*ch)),       # mid
            (int((50 + tail_sway)*cw),        int((72 - bob)*ch)),       # upper curve
            (int((48 + tail_sway * 0.8)*cw),  int((52 - bob)*ch)),       # tip
        ]
        tail_pts = [(max(0, min(draw_w-1, p[0])), max(0, min(draw_h-1, p[1]))) for p in tail_pts]
        for i in range(len(tail_pts) - 1):
            thick = max(1, int((6 - i * 1.2) * cw))
            pygame.draw.line(psurf, PANTHER_BLACK, tail_pts[i], tail_pts[i+1], thick)
        # Fluffy tail tip
        tip = tail_pts[-1]
        pygame.draw.circle(psurf, PANTHER_GREY2, tip, max(1, int(4*cw)))

        # ── Legs — back view: legs pump straight down, alternating ────────
        if not self.is_jumping:
            stride = math.sin(t * 1.5) * 28
            for base_x, sign in [(36, 1), (64, -1)]:
                thigh_x = int(base_x * cw)
                thigh_y = int((112 - bob) * ch)
                # Knee slightly outward on back view
                knee_x  = int((base_x + sign * 3) * cw)
                knee_y  = min(draw_h - 2, int((126 - bob + abs(stride)*0.1) * ch))
                foot_x  = int((base_x + sign * stride * 0.15) * cw)
                foot_y  = min(draw_h - 2, int((138 - bob) * ch))
                pygame.draw.line(psurf, PANTHER_GREY,  (thigh_x, thigh_y), (knee_x,  knee_y),  max(2, int(9*cw)))
                pygame.draw.line(psurf, PANTHER_BLACK, (knee_x,  knee_y),  (foot_x,  foot_y),  max(1, int(7*cw)))
                # Paw — small oval at foot
                pr = max(1, int(5*cw))
                pygame.draw.ellipse(psurf, PANTHER_BLACK, (foot_x - pr, foot_y - pr//2, pr*2, pr))
        else:
            spread = min(28, max(0, self.y * 2.2))
            for base_x, sign in [(36, -1), (64, 1)]:
                thigh_x = int(base_x * cw)
                thigh_y = int(112 * ch)
                knee_x  = int((base_x + sign * spread * 0.4) * cw)
                knee_y  = min(draw_h - 2, int((126 + spread * 0.3) * ch))
                foot_x  = int((base_x + sign * spread * 0.8) * cw)
                foot_y  = min(draw_h - 2, int((136 + spread * 0.5) * ch))
                pygame.draw.line(psurf, PANTHER_GREY,  (thigh_x, thigh_y), (knee_x, knee_y), max(2, int(9*cw)))
                pygame.draw.line(psurf, PANTHER_BLACK, (knee_x,  knee_y),  (foot_x, foot_y), max(1, int(7*cw)))

        # ── Arms — back view: pump forward/back from shoulders ────────────
        if not self.is_jumping:
            arm_swing = math.cos(t * 1.5) * 18
            for shoulder_x, sign in [(24, -1), (76, 1)]:
                # Elbow goes slightly outward on back view
                elbow_x = int((shoulder_x + sign * 6) * cw)
                elbow_y = min(draw_h - 2, int((90 - bob + arm_swing * sign * 0.3) * ch))
                hand_x  = int((shoulder_x + sign * 8) * cw)
                hand_y  = min(draw_h - 2, int((108 - bob + arm_swing * sign * 0.6) * ch))
                pygame.draw.line(psurf, PANTHER_GREY,  (int(shoulder_x*cw), int((72-bob)*ch)), (elbow_x, elbow_y), max(1, int(8*cw)))
                pygame.draw.line(psurf, PANTHER_BLACK, (elbow_x, elbow_y), (hand_x, hand_y), max(1, int(6*cw)))
        else:
            # Arms thrust forward and up when jumping (seen from back = arms go outward/up)
            for shoulder_x, sign in [(24, -1), (76, 1)]:
                hand_x = max(0, min(draw_w-1, int((shoulder_x + sign * 14) * cw)))
                hand_y = max(1, int(45 * ch))
                pygame.draw.line(psurf, PANTHER_GREY, (int(shoulder_x*cw), int(72*ch)), (hand_x, hand_y), max(1, int(8*cw)))

        # ── Torso / back ──────────────────────────────────────────────────
        torso_rect = pygame.Rect(int(26*cw), int((60-bob)*ch), int(48*cw), int(58*ch))
        if torso_rect.width > 0 and torso_rect.height > 0:
            pygame.draw.ellipse(psurf, PANTHER_BLACK, torso_rect)

        # GSU jersey — back view shows the full back panel
        jersey_rect = pygame.Rect(int(30*cw), int((63-bob)*ch), int(40*cw), int(50*ch))
        if jersey_rect.width > 0 and jersey_rect.height > 0:
            pygame.draw.ellipse(psurf, GSU_BLUE, jersey_rect)
            # Subtle highlight on upper back
            hi_rect = pygame.Rect(jersey_rect.x+3, jersey_rect.y+2, jersey_rect.w-6, jersey_rect.h//3)
            if hi_rect.width > 0 and hi_rect.height > 0:
                pygame.draw.ellipse(psurf, GSU_BLUE_LT, hi_rect)

        # Jersey number on the BACK
        num_x = int(50 * cw)
        num_y = int((75 - bob) * ch)
        if 0 < num_x < draw_w and 0 < num_y < draw_h:
            num_f = pygame.font.SysFont("Arial", max(5, int(14*ch)), bold=True)
            ns = num_f.render("1", True, GSU_GOLD)
            psurf.blit(ns, (num_x - ns.get_width()//2, num_y))

        # White vertical stripe down the back
        stripe_rect = pygame.Rect(int(46*cw), int((64-bob)*ch), int(8*cw), int(40*ch))
        if stripe_rect.width > 0 and stripe_rect.height > 0:
            pygame.draw.rect(psurf, (255, 255, 255), stripe_rect)

        # ── Head — back view: round black head, two pointed ears, no face ─
        hcx = int(50 * cw)
        hcy = max(int(22*ch), int((36 - bob) * ch))
        hr  = max(2, int(22 * cw))
        if 0 <= hcx < draw_w and 0 <= hcy < draw_h:
            pygame.draw.circle(psurf, PANTHER_BLACK, (hcx, hcy), hr)
            # Subtle back-of-head sheen
            pygame.draw.circle(psurf, PANTHER_GREY2, (hcx - max(1,int(4*cw)), hcy - max(1,int(4*ch))), max(1, int(8*cw)))

        # Pointed ears — back view, ears stick straight up
        for ear_x in [int(32*cw), int(68*cw)]:
            ear_y = max(1, int((14 - bob)*ch))
            if 0 <= ear_x < draw_w and 0 <= ear_y < draw_h:
                # Outer ear (black)
                ear_pts = [
                    (ear_x,                            max(0, ear_y - max(1,int(12*ch)))),
                    (max(0, ear_x - max(1,int(8*cw))), min(draw_h-1, ear_y + max(1,int(4*ch)))),
                    (min(draw_w-1, ear_x + max(1,int(8*cw))), min(draw_h-1, ear_y + max(1,int(4*ch)))),
                ]
                pygame.draw.polygon(psurf, PANTHER_BLACK, ear_pts)
                # Inner ear (grey)
                inner = [
                    (ear_x,                            max(0, ear_y - max(1,int(7*ch)))),
                    (max(0, ear_x - max(1,int(4*cw))), min(draw_h-1, ear_y + max(1,int(2*ch)))),
                    (min(draw_w-1, ear_x + max(1,int(4*cw))), min(draw_h-1, ear_y + max(1,int(2*ch)))),
                ]
                pygame.draw.polygon(psurf, PANTHER_GREY, inner)

        # ── Blit to screen ────────────────────────────────────────────────
        rect = psurf.get_rect()
        rect.midbottom = (int(x_2d), int(y_2d))
        surface.blit(psurf, rect)
        return rect