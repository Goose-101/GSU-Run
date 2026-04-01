"""
GSU Run — Main Game Loop
Georgia State University endless runner inspired by Subway Surfers.
"""
import pygame
import random
import os
import math
from world      import World
from player     import Player
from obstacle   import Obstacle, LowBarObstacle
from coin       import Coin
from scenery    import Scenery
from save_system import get_high_score, save_high_score


# ── Helpers ────────────────────────────────────────────────────────────────────

def load_image(filepath, colorkey=None, size=(50, 50)):
    if os.path.exists(filepath):
        img = pygame.image.load(filepath).convert_alpha()
        if colorkey == "auto":
            colorkey = img.get_at((0, 0))
        if colorkey is not None:
            img.set_colorkey(colorkey)
        return img
    
    # Fallback: Create a colored placeholder if file is missing
    surf = pygame.Surface(size)
    surf.fill((255, 0, 255)) # Bright magenta placeholder
    return surf


def draw_text_shadow(surface, text, font, color, x, y, shadow_color=(0,0,0), offset=2):
    sh = font.render(text, True, shadow_color)
    surface.blit(sh, (x + offset, y + offset))
    sf = font.render(text, True, color)
    surface.blit(sf, (x, y))
    return sf.get_rect(topleft=(x, y))


def draw_rounded_rect(surface, color, rect, radius=12, border_color=None, border_width=0):
    pygame.draw.rect(surface, color, rect, border_radius=radius)
    if border_color and border_width:
        pygame.draw.rect(surface, border_color, rect, border_width, border_radius=radius)


def draw_panther_paw(surface, x, y, size, color, alpha=255):
    """Draw a panther paw print for decorative elements."""
    paw_surf = pygame.Surface((size * 2, size * 2), pygame.SRCALPHA)
    center = size
    
    # Main pad (large circle)
    pygame.draw.circle(paw_surf, (*color, alpha), (center, center), size)
    
    # Toe pads (smaller circles)
    toe_size = size // 2
    offsets = [(-size//2, -size//3), (size//2, -size//3), 
               (-size//3, size//3), (size//3, size//3)]
    for ox, oy in offsets:
        pygame.draw.circle(paw_surf, (*color, alpha), (center + ox, center + oy), toe_size)
    
    surface.blit(paw_surf, (x - size, y - size))


def draw_panther_silhouette(surface, x, y, size, color):
    """Draw a simple panther silhouette for decoration."""
    surf = pygame.Surface((size, size), pygame.SRCALPHA)
    center = size // 2
    
    # Body (oval)
    pygame.draw.ellipse(surf, color, (center - size//3, center - size//4, size//1.5, size//1.2))
    
    # Head (circle)
    pygame.draw.circle(surf, color, (center, center - size//6), size//4)
    
    # Ears (triangles)
    ear_size = size // 6
    ear_points = [(center - ear_size, center - size//3),
                  (center, center - size//2),
                  (center + ear_size, center - size//3)]
    pygame.draw.polygon(surf, color, ear_points)
    
    surface.blit(surf, (x, y))


def draw_particle_background(surface, width, height, color1, color2, t):
    """Draw animated particle background."""
    for i in range(50):
        x = (i * 37 + t * 0.5) % width
        y = (i * 23 + t * 0.3) % height
        size = 1 + (i % 3)
        alpha = 50 + int(30 * math.sin(t * 0.02 + i))
        pygame.draw.circle(surface, (*color1, alpha), (int(x), int(y)), size)
        pygame.draw.circle(surface, (*color2, alpha), (int(x - width//3), int(y + height//4)), size)


class ScreenShake:
    def __init__(self):
        self.dur = 0
        self.mag = 0

    def trigger(self, magnitude, duration):
        self.mag = magnitude
        self.dur = duration

    def update(self, dt):
        if self.dur > 0:
            self.dur -= dt
        else:
            self.mag = 0

    def offset(self):
        if self.dur > 0 and self.mag > 0:
            return (random.randint(-int(self.mag), int(self.mag)),
                    random.randint(-int(self.mag), int(self.mag)))
        return (0, 0)


class FloatText:
    """Score pop-up that rises and fades."""
    def __init__(self, text, x, y, color=(255, 215, 0)):
        self.text  = text
        self.x     = float(x)
        self.y     = float(y)
        self.color = color
        self.life  = 1.0

    def update(self, dt):
        self.y    -= dt * 0.06
        self.life -= dt * 0.0018

    def draw(self, surface, font):
        if self.life <= 0:
            return
        alpha  = int(min(255, self.life * 255))
        s      = font.render(self.text, True, self.color)
        s.set_alpha(alpha)
        surface.blit(s, (int(self.x) - s.get_width()//2, int(self.y)))

    @property
    def dead(self):
        return self.life <= 0


# ── Main ───────────────────────────────────────────────────────────────────────

def main():
    pygame.init()
    pygame.mixer.init()

    WIDTH, HEIGHT = 800, 600
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("GSU Run")
    clock = pygame.time.Clock()
    
    # Custom cursor (optional)
    pygame.mouse.set_cursor(pygame.SYSTEM_CURSOR_HAND)

    # Fonts with custom sizes for unique design
    try:
        title_font = pygame.font.Font(None, 72) if not pygame.font.get_default_font() else pygame.font.SysFont("Georgia", 72, bold=True)
        sub_font   = pygame.font.SysFont("Arial", 28, bold=True)
        hud_font   = pygame.font.SysFont("Georgia", 30, bold=True)
        small_font = pygame.font.SysFont("Arial",   24)
        tiny_font  = pygame.font.SysFont("Arial",   18)
        popup_font = pygame.font.SysFont("Arial",   22, bold=True)
        menu_font  = pygame.font.SysFont("Arial Black", 20)
    except Exception:
        title_font = pygame.font.Font(None, 72)
        sub_font   = pygame.font.Font(None, 28)
        hud_font   = pygame.font.Font(None, 30)
        small_font = pygame.font.Font(None, 24)
        tiny_font  = pygame.font.Font(None, 18)
        popup_font = pygame.font.Font(None, 22)
        menu_font  = pygame.font.Font(None, 20)

    # Buttons with custom styling
    start_btn   = pygame.Rect(WIDTH//2 - 130, HEIGHT//2 + 80,  260, 55)
    restart_btn = pygame.Rect(WIDTH//2 - 130, HEIGHT//2 + 80,  260, 55)

    # Images
    bg_img      = load_image('assets/images/background.png')
    cone_img    = load_image('assets/images/cone.png')
    gsu_logo    = load_image('assets/images/gsu_logo.jpg', size=(400, 400))
    panther_frames = [
        load_image('assets/images/panther_run1.png', colorkey="auto"),
        load_image('assets/images/panther_run2.png', colorkey="auto"),
        load_image('assets/images/panther_jump.png', colorkey="auto"),
    ]

    # Game objects
    world     = World(WIDTH, HEIGHT)
    player    = Player(1, panther_frames)
    obstacles = []
    coins     = []
    scenery   = []

    # State
    base_speed   = 1.8
    speed        = base_speed
    score        = 0.0
    highscore    = get_high_score()
    spawn_timer  = 0
    speed_timer  = 0.0
    SPEED_STEP_MS = 15000
    SPEED_INCREMENT = 0.35
    game_state   = "SPLASH"     # SPLASH | MENU | PLAYING | GAMEOVER
    splash_timer = 2200.0       # ms for the logo screen

    # Polish systems
    shake       = ScreenShake()
    float_texts = []
    coin_streak = 0
    multiplier  = 1
    multi_timer = 0.0
    
    # Menu animation variables
    menu_time = 0.0
    paw_particles = []
    
    # HUD animation
    score_display = 0.0
    speed_lines   = []

    def reset_game():
        nonlocal score, speed, spawn_timer, speed_timer, coin_streak, multiplier, multi_timer, score_display
        obstacles.clear()
        coins.clear()
        scenery.clear()
        float_texts.clear()
        player.lane   = 1
        player.x_3d   = 0.0
        player.y      = 0.0
        player.is_jumping    = False
        player.jump_velocity = 0.0
        player.land_squash   = 0.0
        player.run_time = 0.0
        score       = 0.0
        speed       = base_speed
        spawn_timer = 0
        speed_timer = 0.0
        coin_streak = 0
        multiplier  = 1
        multi_timer = 0.0
        score_display = 0.0

    def spawn_wave():
        lane = random.randint(0, 2)
        if random.random() < 0.30:
            obstacles.append(LowBarObstacle(lane, 210))
        else:
            obstacles.append(Obstacle(lane, 210, cone_img))
            if speed > 4.0 and random.random() < 0.25:
                other = (lane + random.choice([1, 2])) % 3
                obstacles.append(Obstacle(other, 232, cone_img))
        scenery.append(Scenery(-92, 210))
        scenery.append(Scenery( 92, 210))
        coin_lane = (lane + 1) % 3
        for i in range(6):
            cz = 210 + i * 13
            coins.append(Coin(coin_lane, cz))
        if random.random() < 0.3:
            bonus_lane = (lane + 2) % 3
            for i in range(3):
                coins.append(Coin(bonus_lane, 210 + i * 18))

    running = True
    while running:
        dt = clock.tick(60)
        menu_time += dt

        # ── Events ──────────────────────────────────────────────────────────
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            if game_state == "SPLASH":
                if event.type == pygame.KEYDOWN or \
                   (event.type == pygame.MOUSEBUTTONDOWN and event.button == 1):
                    game_state = "MENU"

            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if game_state == "MENU" and start_btn.collidepoint(event.pos):
                    reset_game()
                    game_state = "PLAYING"
                elif game_state == "GAMEOVER" and restart_btn.collidepoint(event.pos):
                    reset_game()
                    game_state = "PLAYING"

            if event.type == pygame.KEYDOWN:
                if game_state == "MENU" and event.key in (pygame.K_SPACE, pygame.K_RETURN):
                    reset_game()
                    game_state = "PLAYING"

                elif game_state == "PLAYING":
                    if event.key in (pygame.K_LEFT,  pygame.K_a): player.move_left()
                    if event.key in (pygame.K_RIGHT, pygame.K_d): player.move_right()
                    if event.key in (pygame.K_UP, pygame.K_w, pygame.K_SPACE): player.jump()

                elif game_state == "GAMEOVER":
                    if event.key in (pygame.K_SPACE, pygame.K_RETURN):
                        reset_game()
                        game_state = "PLAYING"

        # ── Update ──────────────────────────────────────────────────────────
        shake.update(dt)

        if game_state == "SPLASH":
            splash_timer -= dt
            if splash_timer <= 0:
                game_state = "MENU"

        elif game_state == "PLAYING":
            world.update(speed)
            player.update(dt, world.get_lane_x(player.lane))

            spawn_timer -= dt
            if spawn_timer <= 0:
                spawn_wave()
                spawn_interval = max(300, 1600 - int(speed * 90))
                spawn_timer    = spawn_interval

            for lst in [obstacles, coins, scenery]:
                for obj in lst[:]:
                    obj.update(speed)
                    if obj.z < -25:
                        lst.remove(obj)

            if multi_timer > 0:
                multi_timer -= dt
                if multi_timer <= 0:
                    coin_streak = 0
                    multiplier  = 1

            score        += dt * 0.012 * speed
            speed_timer  += dt
            if speed_timer >= SPEED_STEP_MS:
                speed       += SPEED_INCREMENT
                speed_timer -= SPEED_STEP_MS
            score_display += (score - score_display) * min(1.0, dt * 0.01)

            for ft in float_texts[:]:
                ft.update(dt)
                if ft.dead:
                    float_texts.remove(ft)

        # ── Draw ────────────────────────────────────────────────────────────
        ox, oy = shake.offset()
        canvas = pygame.Surface((WIDTH, HEIGHT))
        
        if game_state == "PLAYING":
            world.draw_background(canvas, bg_img)

            for s in sorted(scenery, key=lambda x: -x.z):
                s.draw(canvas, world)

            player_rect = player.draw(canvas, world)

            for c in sorted(coins, key=lambda x: -x.z):
                c.draw(canvas, world)
                if c.rect2d and player_rect:
                    if abs(c.z - player.z) < 12 and player.lane == c.lane:
                        if player_rect.inflate(10, 10).colliderect(c.rect2d):
                            coin_streak += 1
                            multi_timer  = 3000
                            multiplier   = min(8, 1 + coin_streak // 5)
                            pts          = 50 * multiplier
                            score       += pts
                            coins.remove(c)
                            if player_rect:
                                float_texts.append(FloatText(
                                    f"+{pts}" + (f" ×{multiplier}" if multiplier > 1 else ""),
                                    player_rect.centerx,
                                    player_rect.top - 10,
                                    (255, 215, 0) if multiplier == 1 else (255, 100, 50)
                                ))

            for obs in sorted(obstacles, key=lambda x: -x.z):
                obs.draw(canvas, world)
                if obs.rect2d and player_rect:
                    if abs(obs.z - player.z) < 12 and player.lane == obs.lane:
                        hit = False
                        if isinstance(obs, LowBarObstacle):
                            if player.y > 2.0:
                                if player_rect.colliderect(obs.rect2d.inflate(-6, -4)):
                                    hit = True
                        else:
                            if player.y < obs.base_height * 0.75:
                                if player_rect.colliderect(obs.rect2d.inflate(-18, -18)):
                                    hit = True
                        if hit:
                            game_state = "GAMEOVER"
                            save_high_score(int(score))
                            highscore  = get_high_score()
                            shake.trigger(6, 400)

            for ft in float_texts:
                ft.draw(canvas, popup_font)

            # ── HUD ─────────────────────────────────────────────────────────
            hud_bg = pygame.Surface((260, 44), pygame.SRCALPHA)
            hud_bg.fill((0, 0, 0, 130))
            canvas.blit(hud_bg, (6, 6))
            draw_text_shadow(canvas, f"Score  {int(score_display):,}", hud_font,
                             (255, 215, 0), 12, 10)
            draw_text_shadow(canvas, f"Best  {highscore:,}", tiny_font,
                             (200, 200, 200), 12, 42)

            spd_pct = min(1.0, (speed - base_speed) / 8.0)
            pygame.draw.rect(canvas, (40, 40, 40), (12, 64, 120, 8), border_radius=4)
            pygame.draw.rect(canvas, (255, 80, 30), (12, 64, int(120 * spd_pct), 8), border_radius=4)
            draw_text_shadow(canvas, "SPEED", tiny_font, (200, 200, 200), 136, 60)

            if multiplier > 1:
                badge_surf = pygame.Surface((70, 30), pygame.SRCALPHA)
                badge_surf.fill((255, 100, 20, 200))
                pygame.draw.rect(badge_surf, (255, 200, 0), (0,0,70,30), 2, border_radius=6)
                canvas.blit(badge_surf, (WIDTH - 80, 10))
                draw_text_shadow(canvas, f"×{multiplier}", hud_font, (255, 255, 255), WIDTH - 72, 12)

            if score < 300:
                ctrl_s = tiny_font.render("← → to dodge   SPACE to jump", True, (200, 200, 200))
                ctrl_s.set_alpha(int(255 * max(0, 1 - score / 300)))
                canvas.blit(ctrl_s, (WIDTH//2 - ctrl_s.get_width()//2, HEIGHT - 28))

        elif game_state == "SPLASH":
            canvas.fill((255, 255, 255)) # Clean white background for logo
            # Draw logo centered
            lr = gsu_logo.get_rect(center=(WIDTH//2, HEIGHT//2))
            canvas.blit(gsu_logo, lr)
            
            # Subtle "Loading..." or branding text
            prog_surf = tiny_font.render("GEORGIA STATE UNIVERSITY", True, (100, 100, 100))
            canvas.blit(prog_surf, (WIDTH//2 - prog_surf.get_width()//2, HEIGHT - 60))
            
            # Animated fade in/out based on splash_timer
            alpha = 255
            if splash_timer < 500:
                alpha = int(255 * (splash_timer / 500.0))
            elif splash_timer > 1700:
                alpha = int(255 * ((2200 - splash_timer) / 500.0))
            
            if alpha < 255:
                overlay = pygame.Surface((WIDTH, HEIGHT))
                overlay.fill((255, 255, 255))
                overlay.set_alpha(255 - max(0, min(255, alpha)))
                canvas.blit(overlay, (0, 0))

        elif game_state == "MENU":
            # Animated gradient background
            for y in range(HEIGHT):
                t = y / HEIGHT
                r = max(0, min(255, int(20 + 35 * math.sin(menu_time * 0.002 + y * 0.02))))
                g = max(0, min(255, int(51 + 70 * math.sin(menu_time * 0.003 + y * 0.015))))
                b = max(0, min(255, int(100 + 80 * math.sin(menu_time * 0.001 + y * 0.01))))
                pygame.draw.line(canvas, (r, g, b), (0, y), (WIDTH, y))
            
            # Draw floating paw particles
            for i in range(15):
                px = (WIDTH // 2 + math.sin(menu_time * 0.002 + i) * 300 + i * 50) % WIDTH
                py = (HEIGHT // 2 + math.cos(menu_time * 0.003 + i) * 200 + i * 30) % HEIGHT
                size = 15 + int(10 * math.sin(menu_time * 0.005 + i))
                alpha = 80 + int(40 * math.sin(menu_time * 0.01 + i))
                draw_panther_paw(canvas, int(px), int(py), size, (255, 215, 0), alpha)
            
            # Main glass panel
            panel = pygame.Surface((580, 460), pygame.SRCALPHA)
            panel.fill((0, 0, 0, 180))
            pygame.draw.rect(panel, (255, 215, 0), (0, 0, 580, 460), 4, border_radius=25)
            canvas.blit(panel, (WIDTH//2 - 290, HEIGHT//2 - 230))
            
            # Decorative corner elements
            for corner in [(WIDTH//2 - 280, HEIGHT//2 - 220), (WIDTH//2 + 260, HEIGHT//2 - 220), 
                          (WIDTH//2 - 280, HEIGHT//2 + 200), (WIDTH//2 + 260, HEIGHT//2 + 200)]:
                draw_panther_paw(canvas, corner[0], corner[1], 20, (255, 215, 0), 150)
            
            # Title with shadow effect
            title_text = "GSU RUN"
            title_shadow = title_font.render(title_text, True, (0, 0, 0))
            title_surf = title_font.render(title_text, True, (255, 215, 0))
            
            # Animated title bounce
            title_offset = int(math.sin(menu_time * 0.005) * 5)
            canvas.blit(title_shadow, (WIDTH//2 - title_surf.get_width()//2 + 4, HEIGHT//2 - 178 + title_offset + 4))
            canvas.blit(title_surf, (WIDTH//2 - title_surf.get_width()//2, HEIGHT//2 - 178 + title_offset))
            
            # Subtitle with gradient effect
            subtitle = "GEORGIA STATE UNIVERSITY"
            sub_surf = sub_font.render(subtitle, True, (180, 210, 255))
            canvas.blit(sub_surf, (WIDTH//2 - sub_surf.get_width()//2, HEIGHT//2 - 118))
            
            # Decorative line
            line_y = HEIGHT//2 - 85
            line_width = 300 + int(20 * math.sin(menu_time * 0.008))
            pygame.draw.line(canvas, (255, 215, 0), (WIDTH//2 - line_width//2, line_y), 
                           (WIDTH//2 + line_width//2, line_y), 3)
            
            # High score display with medal
            hs_surf = hud_font.render(f"HIGH SCORE", True, (200, 200, 200))
            hs_val = hud_font.render(f"{highscore:,}", True, (255, 215, 0))
            canvas.blit(hs_surf, (WIDTH//2 - hs_surf.get_width()//2, HEIGHT//2 - 55))
            canvas.blit(hs_val, (WIDTH//2 - hs_val.get_width()//2, HEIGHT//2 - 30))
            
            # Feature badges
            features = [
                ("🏃", "Run & Dodge"),
                ("💰", "Collect Coins"),
                ("⭐", "Multiply Score"),
                ("🦅", "Panther Power")
            ]
            start_x = WIDTH//2 - 200
            for i, (icon, text) in enumerate(features):
                badge_x = start_x + i * 100
                badge_y = HEIGHT//2 + 15
                badge_surf = pygame.Surface((90, 35), pygame.SRCALPHA)
                badge_surf.fill((255, 215, 0, 50))
                pygame.draw.rect(badge_surf, (255, 215, 0), (0, 0, 90, 35), 1, border_radius=8)
                canvas.blit(badge_surf, (badge_x, badge_y))
                icon_s = tiny_font.render(icon, True, (255, 215, 0))
                txt_s = tiny_font.render(text, True, (200, 200, 200))
                canvas.blit(icon_s, (badge_x + 8, badge_y + 8))
                canvas.blit(txt_s, (badge_x + 32, badge_y + 9))
            
            # Start button with pulse animation
            pulse = 0.5 + 0.5 * math.sin(menu_time * 0.01)
            start_color = (int(0 + 100 * pulse), int(100 + 50 * pulse), int(210 - 50 * pulse))
            draw_rounded_rect(canvas, start_color, start_btn, 20, (255, 215, 0), 3)
            ss = hud_font.render("START RUNNING", True, (255, 255, 255))
            canvas.blit(ss, (start_btn.centerx - ss.get_width()//2, start_btn.centery - ss.get_height()//2))
            
            # Instruction hint with animated arrow
            arrow = "▼" if int(menu_time * 0.01) % 2 == 0 else "▲"
            hint = tiny_font.render(f"{arrow}  or press SPACE  {arrow}", True, (160, 160, 160))
            canvas.blit(hint, (WIDTH//2 - hint.get_width()//2, start_btn.bottom + 12))
            
            # Panther mascot silhouette
            panther_y = HEIGHT//2 - 150
            panther_x = WIDTH//2 - 250
            draw_panther_silhouette(canvas, panther_x, panther_y, 60, (255, 215, 0, 100))
            draw_panther_silhouette(canvas, WIDTH - panther_x - 100, panther_y, 60, (255, 215, 0, 100))

        elif game_state == "GAMEOVER":
            world.draw_background(canvas, bg_img)

            ov = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            ov.fill((60, 0, 0, 170))
            canvas.blit(ov, (0, 0))

            panel = pygame.Surface((520, 380), pygame.SRCALPHA)
            panel.fill((30, 0, 0, 220))
            pygame.draw.rect(panel, (200, 50, 50), (0, 0, 520, 380), 4, border_radius=25)
            canvas.blit(panel, (WIDTH//2 - 260, HEIGHT//2 - 210))

            over_s = title_font.render("GAME OVER", True, (255, 60, 60))
            sh_o   = title_font.render("GAME OVER", True, (80, 0, 0))
            canvas.blit(sh_o,  (WIDTH//2 - over_s.get_width()//2 + 3, HEIGHT//2 - 195 + 3))
            canvas.blit(over_s,(WIDTH//2 - over_s.get_width()//2,     HEIGHT//2 - 195))

            sc_s = hud_font.render(f"Score: {int(score):,}", True, (255, 255, 255))
            canvas.blit(sc_s, (WIDTH//2 - sc_s.get_width()//2, HEIGHT//2 - 125))

            hs_s = hud_font.render(f"Best:  {highscore:,}", True, (255, 215, 0))
            canvas.blit(hs_s, (WIDTH//2 - hs_s.get_width()//2, HEIGHT//2 - 88))

            if int(score) >= highscore and highscore > 0:
                nr = small_font.render("🏆 New Record! 🏆", True, (255, 215, 0))
                canvas.blit(nr, (WIDTH//2 - nr.get_width()//2, HEIGHT//2 - 55))

            draw_rounded_rect(canvas, (200, 50, 50), restart_btn, 20, (255, 200, 200), 3)
            rs = hud_font.render("PLAY AGAIN", True, (255, 255, 255))
            canvas.blit(rs, (restart_btn.centerx - rs.get_width()//2, restart_btn.centery - rs.get_height()//2))

            hint = tiny_font.render("or press SPACE", True, (160, 100, 100))
            canvas.blit(hint, (WIDTH//2 - hint.get_width()//2, restart_btn.bottom + 12))

        screen.fill((0, 0, 0))
        screen.blit(canvas, (ox, oy))
        pygame.display.flip()

    pygame.quit()


if __name__ == "__main__":
    main()