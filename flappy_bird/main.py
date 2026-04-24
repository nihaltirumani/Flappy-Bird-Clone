import pygame, random, math
from sys import exit

def reset():
    global scrolling_speed, game_state, points, high_points, pipes, bird

    scrolling_speed = 4
    game_state = 0 # 0 = menu; 1 = waiting; 2 = playing; 3 = game over
    points = 0
    pipes.clear()
    bird.rect.centery = HEIGHT // 2

def update_pipes():
    global game_state, pipes, points
    for index, pipe in enumerate(pipes.copy()):
        if pipe.rect.colliderect(bird.rect):
            game_state = 3
            bird.collision()
        if pipe.rect.centerx <= bird.rect.centerx and not pipe.passed and index % 2 == 1:
            points += 1
            pipe.passed = True

        pipe.rect.x -= scrolling_speed
        screen.blit(pipe.pipe, pipe.rect)
        if pipe.rect.x < -75:
            pipes.remove(pipe)

def update_grounds():
    global ground_xs, ground_rect
    for index in range(len(ground_xs)):
        ground_xs[index] -= scrolling_speed
        ground_rect.x = ground_xs[index]
        screen.blit(ground, ground_rect)
        # pygame.draw.rect(screen, "black", ground_rect, 1)

        if ground_xs[index] < -(WIDTH // 2 - scrolling_speed):
            ground_xs[index] = WIDTH
    
class Player:
    def __init__(self, x, y, size):
        self.fixed_y = y
        self.y_vel = 0
        self.dir = 0
        self.size = size
        self.gravity_vel = 0.4
        self.bird = pygame.image.load("assets/images/bird.png").convert_alpha()
        self.bird = pygame.transform.scale_by(self.bird, self.size / 12)
        self.rect = self.bird.get_rect(topleft = (x, y))
        self.gravity_toggle = False
        self.allow_control = False
        self.old_input = False

    def update(self, keys):
        self.controls(keys)
        self.gravity()
        self.direction()
        self.collision()
        self.draw()
        
    def direction(self):
        self.dir = -self.y_vel * 3
        self.dir %= 360
        self.dir = max(-50, min(50, -self.y_vel * 3))

    def draw(self):
        screen.blit(pygame.transform.rotozoom(self.bird, self.dir, 1) if self.gravity_toggle else self.bird, self.rect)
        
    def gravity(self):
        if self.gravity_toggle:
            self.y_vel += self.gravity_vel
            self.rect.y += self.y_vel

    def collision(self):
        global scrolling_speed, game_state
        if self.rect.y + self.size > ground_height_ypos :
            game_state = 3
            self.y_vel = 0
            self.rect.y -= (self.rect.y - ground_height_ypos) + self.size
            self.allow_control = False
            self.gravity_toggle = False
            self.draw()

        if self.rect.y < -self.size * 2:
            self.rect.y = -self.size * 2   
            self.y_vel = 0

    def controls(self, user_input):
        if self.allow_control:
            if user_input and not self.old_input:
                self.y_vel = -jump_height
            self.old_input = user_input

class Pipe:
    def __init__(self, x, y, flipy):
        self.x = x
        self.y = y
        self.passed = False
        self.pipe = pygame.transform.scale_by(pygame.transform.flip(pygame.image.load("assets/images/pipe.png").convert_alpha(), False, flipy), 1.5)
        self.rect = self.pipe.get_rect(topleft=(self.x, self.y))

pygame.init()

WIDTH = 800
HEIGHT = 450
screen = pygame.display.set_mode((WIDTH, HEIGHT))

pygame.display.set_caption("Flappy Bird Clone")
pygame.display.set_icon(pygame.image.load("assets/images/flappy_bird_logo.png").convert())

clock = pygame.time.Clock()

font1 = pygame.font.Font("assets/font/flappy-font.ttf", 50)
font2 = pygame.font.Font("assets/font/flappy-font.ttf", 30)

# Loading Previous score
with open("high_score.txt", "r") as file:
    high_points = int(file.read())

# Loading images

title = pygame.transform.scale_by(pygame.image.load("assets/images/title.png"), 4)
title_rect = title.get_rect(center = (WIDTH / 2, 100))

start_button = pygame.transform.scale_by(pygame.image.load("assets/images/start.png"), 4)
start_button_rect = start_button.get_rect(center = (WIDTH / 2, HEIGHT / 4 * 3))

press_space = pygame.transform.scale_by(pygame.image.load("assets/images/press_space.png"), 2.5)
press_space_rect = press_space.get_rect(topleft=(WIDTH / 4 + 100, HEIGHT / 2 - 75))

game_over_title = pygame.transform.scale_by(pygame.image.load("assets/images/game_over_title.png"), 1.75)
game_over_title_rect = game_over_title.get_rect(center=(WIDTH / 2, 75))

scoreboard = pygame.transform.scale_by(pygame.image.load("assets/images/scoreboard.png"), 3)
scoreboard_rect = scoreboard.get_rect(center=(WIDTH / 2, HEIGHT / 2))

menu_button = pygame.transform.scale_by(pygame.image.load("assets/images/menu.png"), 4)
menu_button_rect = menu_button.get_rect(center = (WIDTH / 2, HEIGHT - 80))

BG = pygame.image.load("assets/images/sky.png").convert_alpha()
BG_rect = BG.get_rect(topleft=(0, 0 - 30))

# GROUND
ground_height_ypos = (HEIGHT - (HEIGHT * 0.12))
ground = pygame.transform.scale_by(pygame.image.load("assets/images/ground.png").convert_alpha(), 0.5)
ground_rect = ground.get_rect(topleft=(0, ground_height_ypos))
ground_xs = [0, 400, 800]

# BIRD
bird_size = 30
bird = Player(WIDTH / 4 - bird_size, HEIGHT / 2 - bird_size, bird_size)
jump_height = 8

# PIPES
pipes = []
reset()
pipe_height = 210 * 1.5
pipe_timer = pygame.USEREVENT + 1
pygame.time.set_timer(pipe_timer, int((50 + 50 / scrolling_speed) * 16.66)) # 1 frame = 16.66 ms | 1 frame = 4px or scrolling_speed | 16.66 ms = 4px

# Previous inputs
old_space = False
old_mouse = False

while True:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            with open("high_score.txt", "w") as file:
                file.write(str(high_points))
            pygame.quit()
            exit()
        if event.type == pipe_timer and game_state == 2:
            min_gap = 150
            y_level = random.randint(bird_size + min_gap + 30, pipe_height)
            pipes.append(Pipe(WIDTH, 0 - y_level, False))
            pipes.append(Pipe(WIDTH, pipe_height + bird_size + min_gap - y_level, True))

    mouse = pygame.mouse.get_pressed()

    if game_state == 0: 
        screen.blit(BG, BG_rect)

        update_grounds()

        title_rect.centery = math.degrees(math.sin(pygame.time.get_ticks() / 250)) / 4 + 88

        mouse_pos = pygame.mouse.get_pos()

        if start_button_rect.collidepoint(mouse_pos) and not mouse[0] and old_mouse:
            game_state = 1
        if start_button_rect.collidepoint(mouse_pos) and mouse[0]:
            start_button_rect.centery = HEIGHT / 4 * 3 + 2
        else:
            start_button_rect.centery = HEIGHT / 4 * 3

        screen.blit(title, title_rect)
        screen.blit(start_button, start_button_rect)
    elif game_state > 0:
        keys = pygame.key.get_pressed()

        if game_state == 3:
            scrolling_speed = 0
            bird.allow_control = 0
        if ((keys[pygame.K_SPACE] and not old_space) or (mouse[0] and not old_mouse)) and game_state == 1:
            bird.gravity_toggle = True
            bird.allow_control = True
            game_state = 2
            old_space = False
        if not bird.allow_control:
            old_space = keys[pygame.K_SPACE]            

        # screen.fill("deepskyblue")
        screen.blit(BG, BG_rect)
        
        if game_state >= 2:
            update_pipes()

        update_grounds()
    
        # pygame.draw.rect(screen, "red", bird.rect)
        bird.update(mouse[0] or keys[pygame.K_SPACE])

        if game_state == 1:
            screen.blit(press_space, press_space_rect)

        if game_state == 3:
            screen.blit(game_over_title, game_over_title_rect)
            screen.blit(scoreboard, scoreboard_rect)
            screen.blit(menu_button, menu_button_rect)

            if points >= 40:
                medal_type = "platinum"
            elif points >= 30:
                medal_type = "gold"
            elif points >= 20:
                medal_type = "silver"
            elif points >= 10:
                medal_type = "bronze"
            else:
                medal_type = None 
            
            if medal_type != None:
                medal = pygame.transform.scale_by(pygame.image.load(f"assets/images/{medal_type}_medal.png"), 3)
                medal_rect = medal.get_rect(topleft=(scoreboard_rect.topleft[0] + 13 * 3, scoreboard_rect.topleft[1] + 21 * 3))
                screen.blit(medal, medal_rect)

            if points > high_points: high_points = points

            score = font2.render(str(points), False, "white")
            score_rect = score.get_rect(topright = (scoreboard_rect.topleft[0] + 102 * 3, scoreboard_rect.topleft[1] + 17 * 3))
            screen.blit(score, score_rect)

            high_score = font2.render(str(high_points), False, "white")
            high_score_rect = high_score.get_rect(topright = (scoreboard_rect.topleft[0] + 102 * 3, scoreboard_rect.topleft[1] + 38 * 3))
            screen.blit(high_score, high_score_rect)

            mouse_pos = pygame.mouse.get_pos()

            if menu_button_rect.collidepoint(mouse_pos) and not mouse[0] and old_mouse:
                reset()
            if menu_button_rect.collidepoint(mouse_pos) and mouse[0]:
                menu_button_rect.centery = HEIGHT - 80 + 2
            else:
                menu_button_rect.centery = HEIGHT - 80

        if game_state != 3:
            score = font1.render(str(points), False, "white")
            score_rect = score.get_rect(center = (WIDTH / 2, 40))
            screen.blit(score, score_rect)
    old_mouse = mouse[0]

    pygame.display.update()
    clock.tick(60)