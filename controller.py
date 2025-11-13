# controller.py
# Handles input, state transitions, and the main game loop (Controller)
import pygame
import math
from enum import Enum, auto
from model import WIDTH, HEIGHT, Progress, make_level_spec, spawn_objects, HOLE_START_RADIUS, TOTAL_LEVELS, Hole
from view import draw_text, button, icon_lock

class Screen(Enum):
    HOME = auto()
    LEVEL_SELECT = auto()
    PLAYING = auto()
    PAUSED = auto()
    POST = auto()

class Game:
    def __init__(self):
        pygame.init()
        pygame.display.set_caption("All-In-Hole — Python Replica")
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        self.clock = pygame.time.Clock()
        self.running = True
        self.progress = Progress(TOTAL_LEVELS)
        self.state = Screen.HOME
        self.current_level = None
        self.objects = []
        self.hole = None
        self.time_left = 0.0
        self.win = False


    # --------------- Screens ---------------
    def draw_top_bar(self):
        import model
        pygame.draw.rect(self.screen, model.UI_BG, pygame.Rect(0, 0, model.WIDTH, 56))
        draw_text(self.screen, "ALL•IN•HOLE", 24, (16, 14))
        draw_text(self.screen, "Starter Replica", 16, (16, 32), color=(170, 170, 185))

    def screen_home(self):
        import model
        self.screen.fill(model.BG_COLOR)
        self.draw_top_bar()
        title_rect = draw_text(self.screen, "All-In-Hole", 56, (model.WIDTH // 2, model.HEIGHT // 2 - 80), center=True, bold=True)
        subtitle = "Swallow everything.S"
        draw_text(self.screen, subtitle, 22, (model.WIDTH // 2, title_rect.bottom + 20), center=True)

        # Animated Play button
        btn_rect = pygame.Rect(model.WIDTH // 2 - 90, model.HEIGHT // 2 + 40, 180, 52)
        mouse = pygame.mouse.get_pos()
        hovered = btn_rect.collidepoint(mouse)
        # Animation: pulse scale and color when hovered
        t = pygame.time.get_ticks() / 1000.0
        scale = 1.08 + 0.04 * math.sin(t * 6) if hovered else 1.0
        color = (120, 210, 255) if hovered else (90, 180, 250)
        anim_rect = btn_rect.inflate(int(btn_rect.width * (scale - 1)), int(btn_rect.height * (scale - 1)))
        pygame.draw.rect(self.screen, color, anim_rect, border_radius=12)
        draw_text(self.screen, "Play", 28 if hovered else 24, anim_rect.center, center=True, bold=True)
        clicked = pygame.mouse.get_pressed()[0]
        if hovered and clicked:
            self.state = Screen.LEVEL_SELECT

    def screen_level_select(self):
        import model
        self.screen.fill(model.BG_COLOR)
        self.draw_top_bar()
        draw_text(self.screen, "Select Level", 32, (model.WIDTH // 2, 90), center=True, bold=True)
        draw_text(self.screen, f"Unlocked up to: {self.progress.unlocked_upto}", 18, (model.WIDTH // 2, 120), center=True, color=(180, 180, 200))
        cols, rows = 10, 10
        grid_w, grid_h = model.WIDTH - 160, model.HEIGHT - 220
        cell_w, cell_h = grid_w // cols, grid_h // rows
        ox, oy = (model.WIDTH - grid_w) // 2, 150
        mouse = pygame.mouse.get_pos()
        clicked = pygame.mouse.get_pressed()[0]
        for idx in range(1, model.TOTAL_LEVELS + 1):
            c = (idx - 1) % cols
            r = (idx - 1) // cols
            x = ox + c * cell_w
            y = oy + r * cell_h
            rect = pygame.Rect(x + 6, y + 6, cell_w - 12, cell_h - 12)
            unlocked = idx <= self.progress.unlocked_upto
            base_col = (45, 45, 60)
            hover_col = (65, 65, 90)
            colr = hover_col if rect.collidepoint(mouse) else base_col
            pygame.draw.rect(self.screen, colr, rect, border_radius=8)
            draw_text(self.screen, str(idx), 20, rect.center, center=True)
            if not unlocked:
                icon_lock(self.screen, rect.center)
            if rect.collidepoint(mouse) and clicked and unlocked:
                self.start_level(idx)
                return
        back_clicked, _ = button(self.screen, "Back", pygame.Rect(20, model.HEIGHT - 68, 120, 44))
        if back_clicked:
            self.state = Screen.HOME

    def start_level(self, idx: int):
        import model
        self.current_level = make_level_spec(idx)
        self.objects = spawn_objects(self.current_level)
        rect = self.current_level.arena_rect
        self.hole = Hole(rect.centerx, rect.centery, model.HOLE_START_RADIUS)
        self.time_left = self.current_level.time_limit
        self.win = False
        self.state = Screen.PLAYING

    def update_play(self, dt: float):
        import model
        assert self.hole and self.current_level
        keys = pygame.key.get_pressed()
        dx = (keys[pygame.K_RIGHT] or keys[pygame.K_d]) - (keys[pygame.K_LEFT] or keys[pygame.K_a])
        dy = (keys[pygame.K_DOWN] or keys[pygame.K_s]) - (keys[pygame.K_UP] or keys[pygame.K_w])
        self.hole.move(dx, dy, dt, self.current_level.arena_rect)
        for obj in self.objects:
            if obj.swallowed:
                continue
            dist = math.hypot(obj.x - self.hole.x, obj.y - self.hole.y)
            if dist + obj.r <= self.hole.r:
                obj.swallowed = True
                self.hole.grow(model.HOLE_GROWTH_PER_OBJECT)
        self.time_left -= dt
        if all(o.swallowed for o in self.objects):
            self.win = True
            self.post_level()
        elif self.time_left <= 0:
            self.win = False
            self.post_level()

    def draw_play(self):
        import model
        assert self.hole and self.current_level
        self.screen.fill(model.BG_COLOR)
        self.draw_top_bar()
        pygame.draw.rect(self.screen, (30, 30, 42), self.current_level.arena_rect, border_radius=16)
        for obj in self.objects:
            if not obj.swallowed:
                pygame.draw.circle(self.screen, obj.color, (int(obj.x), int(obj.y)), obj.r)
        pygame.draw.circle(self.screen, (5, 5, 8), (int(self.hole.x), int(self.hole.y)), int(self.hole.r))
        pygame.draw.circle(self.screen, (0, 0, 0), (int(self.hole.x), int(self.hole.y)), int(self.hole.r * 0.86))
        level_txt = f"Level {self.current_level.index}"
        draw_text(self.screen, level_txt, 22, (20, 64))
        draw_text(self.screen, f"Time: {int(max(0, self.time_left))}s", 22, (20, 90))
        remaining = sum(1 for o in self.objects if not o.swallowed)
        draw_text(self.screen, f"Left: {remaining}", 22, (20, 116))
        pause_clicked, _ = button(self.screen, "Pause", pygame.Rect(model.WIDTH - 120 - 20, 64, 120, 40))
        if pause_clicked:
            self.state = Screen.PAUSED

    def screen_paused(self):
        import model
        assert self.current_level
        self.draw_play()
        overlay = pygame.Surface((model.WIDTH, model.HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 140))
        self.screen.blit(overlay, (0, 0))
        draw_text(self.screen, "Paused", 38, (model.WIDTH // 2, model.HEIGHT // 2 - 80), center=True, bold=True)
        resume, _ = button(self.screen, "Resume", pygame.Rect(model.WIDTH // 2 - 150, model.HEIGHT // 2 - 10, 300, 56))
        retry, _ = button(self.screen, "Restart", pygame.Rect(model.WIDTH // 2 - 150, model.HEIGHT // 2 + 56, 300, 56))
        quitls, _ = button(self.screen, "Level Select", pygame.Rect(model.WIDTH // 2 - 150, model.HEIGHT // 2 + 122, 300, 56))
        if resume:
            self.state = Screen.PLAYING
        elif retry:
            self.start_level(self.current_level.index)
        elif quitls:
            self.state = Screen.LEVEL_SELECT

    def post_level(self):
        assert self.current_level
        if self.win:
            self.progress.unlock_next(self.current_level.index)
        self.state = Screen.POST

    def screen_post(self):
        import model
        assert self.current_level
        self.draw_play()
        overlay = pygame.Surface((model.WIDTH, model.HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 160))
        self.screen.blit(overlay, (0, 0))
        msg = "Level Complete!" if self.win else "Time Up!"
        col = model.WIN_COLOR if self.win else model.LOSE_COLOR
        draw_text(self.screen, msg, 40, (model.WIDTH // 2, model.HEIGHT // 2 - 100), color=col, center=True, bold=True)
        nxt_label = "Next Level" if self.win and self.current_level.index < model.TOTAL_LEVELS else "Retry"
        primary, _ = button(self.screen, nxt_label, pygame.Rect(model.WIDTH // 2 - 160, model.HEIGHT // 2 - 20, 320, 58))
        levelsel, _ = button(self.screen, "Level Select", pygame.Rect(model.WIDTH // 2 - 160, model.HEIGHT // 2 + 52, 320, 58))
        if primary:
            if self.win and self.current_level.index < model.TOTAL_LEVELS:
                self.start_level(self.current_level.index + 1)
            else:
                self.start_level(self.current_level.index)
        elif levelsel:
            self.state = Screen.LEVEL_SELECT

    def run(self):
        import model
        while self.running:
            dt = self.clock.tick(model.FPS) / 1000.0
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        if self.state == Screen.PLAYING:
                            self.state = Screen.PAUSED
                        elif self.state in (Screen.PAUSED, Screen.POST):
                            self.state = Screen.LEVEL_SELECT
                        elif self.state == Screen.LEVEL_SELECT:
                            self.state = Screen.HOME
            if self.state == Screen.PLAYING:
                self.update_play(dt)
            if self.state == Screen.HOME:
                self.screen_home()
            elif self.state == Screen.LEVEL_SELECT:
                self.screen_level_select()
            elif self.state == Screen.PLAYING:
                self.draw_play()
            elif self.state == Screen.PAUSED:
                self.screen_paused()
            elif self.state == Screen.POST:
                self.screen_post()
            pygame.display.flip()
        pygame.quit()

if __name__ == "__main__":
    Game().run()
