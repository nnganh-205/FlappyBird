"""Flappy Bird gameplay, rendering, and resource management."""

import random
from dataclasses import dataclass
from pathlib import Path

import pygame

from hand_tracking import HandTracker

ASSET_DIR = Path(__file__).resolve().parent / "assets"
WIDTH, HEIGHT = 432, 768
FLOOR_Y = 650
FPS = 120
GRAVITY = 2880
FLAP_SPEED = -840
PIPE_SPEED = 360
PIPE_GAP = 344
PIPE_INTERVAL = 1.0


@dataclass
class PipePair:
    top: pygame.Rect
    bottom: pygame.Rect
    x: float

    def update(self, dt):
        self.x -= PIPE_SPEED * dt
        self.top.centerx = self.bottom.centerx = round(self.x)


class FlappyBirdGame:
    def __init__(self, camera_index=0, use_camera=True, use_sound=True):
        self.tracker = None
        self.sounds = {}
        try:
            pygame.display.init()
            pygame.font.init()
            self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
            pygame.display.set_caption("Flappy Bird - Hand Gesture Control")
            self.clock = pygame.time.Clock()
            self.font = pygame.font.Font(str(ASSET_DIR / "fonts" / "game_font.ttf"), 32)
            self.small_font = pygame.font.Font(
                str(ASSET_DIR / "fonts" / "game_font.ttf"), 18
            )
            self.background = self._image("background.png")
            self.floor = self._image("floor.png")
            self.birds = [
                self._image(name)
                for name in ("bird_up.png", "bird_mid.png", "bird_down.png")
            ]
            self.pipe_image = self._image("pipe.png")
            self.top_pipe_image = pygame.transform.flip(self.pipe_image, False, True)
            self.ready_image = self._image("ready.png")
            self.game_over_image = self._image("game_over.png")
            if use_sound:
                try:
                    pygame.mixer.init()
                except pygame.error:
                    pass  # A missing audio device must not prevent the game from opening.
                else:
                    self.sounds = {
                        name: pygame.mixer.Sound(
                            str(ASSET_DIR / "sounds" / f"{name}.wav")
                        )
                        for name in ("flap", "hit", "point")
                    }
            self.tracker = HandTracker(camera_index=camera_index, enabled=use_camera)
            self.high_score = 0.0
            self.floor_x = 0.0
            self.animation_time = 0.0
            self.reset()
            self.running = False
        except BaseException:
            self.close()
            raise

    @staticmethod
    def _image(name):
        image = pygame.image.load(str(ASSET_DIR / "images" / name)).convert_alpha()
        return pygame.transform.scale2x(image)

    def _play_sound(self, name):
        sound = self.sounds.get(name)
        if sound is not None:
            sound.play()

    def reset(self):
        self.state = "ready"
        self.bird_rect = self.birds[1].get_rect(center=(100, 384))
        self.bird_y = float(self.bird_rect.centery)
        self.velocity = 0.0
        self.pipes = []
        self.score = 0.0
        self.spawn_elapsed = 0.0
        self.sound_elapsed = 0.0

    def flap(self):
        if self.state != "playing":
            self.reset()
            self.state = "playing"
        self.velocity = FLAP_SPEED
        self._play_sound("flap")

    def _spawn_pipe(self):
        bottom = self.pipe_image.get_rect(
            midtop=(500, random.choice([200, 250, 270, 300, 350, 400]))
        )
        top = self.pipe_image.get_rect(midbottom=(500, bottom.top - PIPE_GAP))
        self.pipes.append(PipePair(top, bottom, 500.0))

    def _has_collision(self):
        if self.bird_rect.top <= 0 or self.bird_rect.bottom >= FLOOR_Y:
            return True
        return any(
            self.bird_rect.colliderect(pipe.top)
            or self.bird_rect.colliderect(pipe.bottom)
            for pipe in self.pipes
        )

    def update(self, dt):
        self.animation_time += dt
        self.floor_x = (self.floor_x - 120 * dt) % self.floor.get_width()
        if self.state != "playing":
            return

        self.velocity += GRAVITY * dt
        self.bird_y += self.velocity * dt
        self.bird_rect.centery = round(self.bird_y)
        self.spawn_elapsed += dt
        while self.spawn_elapsed >= PIPE_INTERVAL:
            self._spawn_pipe()
            self.spawn_elapsed -= PIPE_INTERVAL
        for pipe in self.pipes:
            pipe.update(dt)
        self.pipes = [pipe for pipe in self.pipes if pipe.bottom.right > 0]

        if self._has_collision():
            self.state = "game_over"
            self.high_score = max(self.high_score, self.score)
            self._play_sound("hit")
            return

        self.score += 1.2 * dt
        self.sound_elapsed += dt
        if self.sound_elapsed >= 1.0:
            self._play_sound("point")
            self.sound_elapsed %= 1.0

    def _text(self, text, y, small=False):
        font = self.small_font if small else self.font
        surface = font.render(text, True, (255, 255, 255))
        # A shadow keeps text readable over both the background and the floor.
        shadow = font.render(text, True, (20, 25, 35))
        rect = surface.get_rect(center=(WIDTH // 2, y))
        self.screen.blit(shadow, rect.move(2, 2))
        self.screen.blit(surface, rect)

    def draw(self):
        self.screen.blit(self.background, (0, 0))
        for pipe in self.pipes:
            self.screen.blit(self.top_pipe_image, pipe.top)
            self.screen.blit(self.pipe_image, pipe.bottom)
        if self.state != "ready":
            bird = self.birds[int(self.animation_time * 8) % len(self.birds)]
            bird = pygame.transform.rotozoom(
                bird, max(-90, min(30, -self.velocity / 40)), 1
            )
            self.screen.blit(bird, bird.get_rect(center=self.bird_rect.center))

        floor_width = self.floor.get_width()
        self.screen.blit(self.floor, (self.floor_x - floor_width, FLOOR_Y))
        self.screen.blit(self.floor, (self.floor_x, FLOOR_Y))
        pygame.draw.rect(self.screen, (20, 25, 35), (0, 0, WIDTH, 36))
        self._text(self.tracker.status, 18, small=True)

        if self.state == "ready":
            self.screen.blit(
                self.ready_image, self.ready_image.get_rect(center=(WIDTH // 2, 310))
            )
            self._text("Pinch + release or SPACE", 590, small=True)
        elif self.state == "playing":
            self._text(f"Score: {int(self.score)}", 100)
        else:
            self.screen.blit(
                self.game_over_image,
                self.game_over_image.get_rect(center=(WIDTH // 2, 220)),
            )
            self._text(f"Score: {int(self.score)}", 310)
            self._text(f"Best: {int(self.high_score)}", 360)
            self._text("Pinch + release or SPACE", 490, small=True)
            self._text("to restart", 520, small=True)
        self._text("ESC to quit", 725, small=True)
        pygame.display.flip()

    def run(self):
        self.running = True
        try:
            while self.running:
                dt = min(self.clock.tick(FPS) / 1000.0, 0.05)
                for event in pygame.event.get():
                    if event.type == pygame.QUIT:
                        self.running = False
                    elif event.type == pygame.KEYDOWN:
                        if event.key in (pygame.K_ESCAPE, pygame.K_q):
                            self.running = False
                        elif event.key == pygame.K_SPACE:
                            self.flap()
                if not self.running:
                    break
                if self.tracker.poll():
                    self.flap()
                self.update(dt)
                self.draw()
        finally:
            self.close()

    def close(self):
        if self.tracker is not None:
            self.tracker.close()
            self.tracker = None
        pygame.quit()
