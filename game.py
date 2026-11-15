import pygame
import sys
import random
import cv2
import time
import HandTrackingModule as htm

# Initialize hand detector
detector = htm.handDetector(detectionCon=0.7, maxHands=1)
cap = cv2.VideoCapture(0)

# Variables to detect hand open/close state
prev_distance = 0
jump_triggered = False

# Game setup
pygame.init()
screen = pygame.display.set_mode((432, 768))
clock = pygame.time.Clock()
game_font = pygame.font.Font('04B_19.TTF', 40)

# Game variables
gravity = 0.2
bird_movement = 0
game_active = True
score = 0
high_score = 0
flor_x_pos = 0
pipe_list = []
pipe_height = [200, 250, 270, 300, 350, 400]
score_sound_countdown = 100

# Load assets
bg = pygame.transform.scale2x(pygame.image.load('backgroud/background-night.png').convert())
flor = pygame.transform.scale2x(pygame.image.load('backgroud/floor.png').convert())
bird = pygame.transform.scale2x(pygame.image.load('backgroud/yellowbird-midflap.png').convert_alpha())
bird_rect = bird.get_rect(center=(100, 384))
pipe_surface = pygame.transform.scale2x(pygame.image.load('backgroud/pipe-green.png').convert())
game_over = pygame.transform.scale2x(pygame.image.load('backgroud/message.png').convert_alpha())
game_over_rect = game_over.get_rect(center=(216, 384))
hit_sound = pygame.mixer.Sound('sound/sfx_hit.wav')
flap_sound = pygame.mixer.Sound('sound/sfx_wing.wav')
score_sound = pygame.mixer.Sound('sound/sfx_point.wav')

spawnpipe = pygame.USEREVENT
pygame.time.set_timer(spawnpipe, 1000)

def draw_floor():
    screen.blit(flor, (flor_x_pos, 650))
    screen.blit(flor, (flor_x_pos + 432, 650))

def create_pipe():
    random_pipe_pos = random.choice(pipe_height)
    bottom_pipe = pipe_surface.get_rect(midtop=(500, random_pipe_pos))
    top_pipe = pipe_surface.get_rect(midtop=(500, random_pipe_pos - 850))  # tăng khoảng cách lên từ 750 -> 850
    return bottom_pipe, top_pipe

def move_pipe(pipes):
    for pipe in pipes:
        pipe.centerx -= 3  # Giữ nguyên tốc độ
    return pipes

def draw_pipe(pipes):
    for pipe in pipes:
        if pipe.bottom >= 600:
            screen.blit(pipe_surface, pipe)
        else:
            flip_pipe = pygame.transform.flip(pipe_surface, False, True)
            screen.blit(flip_pipe, pipe)

def check_collision(pipes):
    for pipe in pipes:
        if bird_rect.colliderect(pipe):
            hit_sound.play()
            return False
    if bird_rect.top <= -75 or bird_rect.bottom >= 700:
        return False
    return True

def rotate_bird(bird1):
    return pygame.transform.rotozoom(bird1, -bird_movement * 3, 1)

def score_display(game_state):
    if game_state == 'main game':
        score_surface = game_font.render(f'Score: {int(score)}', True, (255, 255, 255))
        score_rect = score_surface.get_rect(center=(216, 100))
        screen.blit(score_surface, score_rect)
    if game_state == 'game over':
        high_score_surface = game_font.render(f'High Score: {int(high_score)}', True, (255, 255, 255))
        high_score_rect = high_score_surface.get_rect(center=(216, 610))
        screen.blit(high_score_surface, high_score_rect)

def update_score(score, high_score):
    if score > high_score:
        return score
    return high_score

while True:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_SPACE:
                bird_movement = 0
                bird_movement -= 7
                flap_sound.play()
            if event.key == pygame.K_SPACE and not game_active:
                game_active = True
                pipe_list.clear()
                bird_rect.center = (100, 384)
                bird_movement = 0
                score = 0
        if event.type == spawnpipe:
            pipe_list.extend(create_pipe())

    success, img = cap.read()
    img = cv2.flip(img, 1)
    img = detector.findHands(img)
    lmList, _ = detector.findPosition(img, draw=False)

    if lmList:
        length, _, _ = detector.findDistance(4, 8, img, draw=False)
        if length < 40 and not jump_triggered:
            jump_triggered = True
        if length > 80 and jump_triggered:
            bird_movement = 0
            bird_movement -= 7
            flap_sound.play()
            jump_triggered = False

    screen.blit(bg, (0, 0))
    if game_active:
        bird_movement += gravity
        rotated_bird = rotate_bird(bird)
        bird_rect.centery += bird_movement
        screen.blit(rotated_bird, bird_rect)
        game_active = check_collision(pipe_list)
        pipe_list = move_pipe(pipe_list)
        draw_pipe(pipe_list)
        score += 0.01
        score_display('main game')
        score_sound_countdown -= 1
        if score_sound_countdown <= 0:
            score_sound.play()
            score_sound_countdown = 100
    else:
        screen.blit(game_over, game_over_rect)
        high_score = update_score(score, high_score)
        score_display('game over')

    flor_x_pos -= 1
    draw_floor()
    if flor_x_pos <= -432:
        flor_x_pos = 0

    pygame.display.update()
    clock.tick(120)
