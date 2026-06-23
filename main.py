import pygame
from sys import exit
import os

from pygame import Rect

pygame.init()

#Resolução
TILE_SIZE = 32
GAME_WIDTH = 1536
GAME_HEIGHT = 1024




#personagem
PLAYER_WIDTH =  60
PLAYER_HEIGHT = 88
PLAYER_X = 0
PLAYER_Y = 860 - PLAYER_HEIGHT
PLAYER_DISTANCE = 8
ATTACK_SIZE = 120
ENEMY_WIDTH = 120
ENEMY_HEIGHT = 88
FIREBALL_SIZE = 100
#pulo
GRAVITY = 0.6
PLAYER_VELOCITY_X = 8
FRICTION = 0.7
PLAYER_VELOCITY_Y= -15
FIREBALL_VELOCITY_X = 12




FIRST_PLATFORM_Y = 850
SECOND_PLATFORM_Y = PLAYER_Y + 11 - TILE_SIZE * 5
ladders = []
window = pygame.display.set_mode((GAME_WIDTH, GAME_HEIGHT)) #seta o tamanho da tela
pygame.display.set_caption("DR Hamel's Must Die ") #set_caption muda o nome da tela
clock = pygame.time.Clock() #fps
pygame.font.init()
game_font = pygame.font.SysFont("Arial", 24)
game_over = False
game_end = False





INVINCIBLE_END = pygame.USEREVENT + 0
SHOOTING_END = pygame.USEREVENT + 0
SHOT_COOLDOWN_END = pygame.USEREVENT + 1

#imagens

def load_im_scaled(image_name, width=None, height=None):
    image = pygame.image.load(os.path.join("images", image_name))

    original_width = image.get_width()
    original_height = image.get_height()

    if width is not None and height is None:
        ratio = width / original_width
        height = int(original_height * ratio)

    elif height is not None and width is None:
        ratio = height / original_height
        width = int(original_width * ratio)

    if width is not None and height is not None:
        image = pygame.transform.scale(image, (width, height))

    return image

background_image = load_im_scaled("Meu personagem.png")
player_image_left = load_im_scaled("left_side.PNG", PLAYER_WIDTH, PLAYER_HEIGHT)
player_image_front = load_im_scaled( "front_side.PNG", PLAYER_WIDTH, PLAYER_HEIGHT)
player_image_right = load_im_scaled("olhando_para_direita.PNG",PLAYER_WIDTH, PLAYER_HEIGHT)
player_image_back = load_im_scaled("back_side.PNG",PLAYER_WIDTH, PLAYER_HEIGHT)
player_image_jump_right = load_im_scaled("jump_right.PNG",PLAYER_WIDTH, PLAYER_HEIGHT )
player_image_jump_left = load_im_scaled("jump_left.PNG",PLAYER_WIDTH, PLAYER_HEIGHT )
player_image_attack_right = load_im_scaled("attack.PNG", ATTACK_SIZE, ATTACK_SIZE)
player_image_attack_left = load_im_scaled("attack_left.PNG", ATTACK_SIZE, ATTACK_SIZE)
player_image_fire_ball_right = load_im_scaled("fire_ball.PNG", FIREBALL_SIZE, FIREBALL_SIZE)
player_image_fire_ball_left = load_im_scaled("left_fire_ball.PNG", FIREBALL_SIZE, FIREBALL_SIZE)


floor_tile_image = load_im_scaled("Floor.png", TILE_SIZE,TILE_SIZE)
enemy_image_left = load_im_scaled("enemy.png",ENEMY_WIDTH, ENEMY_HEIGHT)
enemy_image_right = load_im_scaled("enemy_right.png",ENEMY_WIDTH , ENEMY_HEIGHT )



class Player(pygame.Rect):
    class Bullet(pygame.Rect):
        def __init__(self):
            if player.direction == "left":
                pygame.Rect.__init__(self, player.x - 3, player.y, FIREBALL_SIZE, FIREBALL_SIZE)
                self.velocity_x = -FIREBALL_VELOCITY_X
                self.image = player_image_fire_ball_left
            if player.direction == "right":
                pygame.Rect.__init__(self, player.x + 3, player.y, FIREBALL_SIZE, FIREBALL_SIZE)
                self.velocity_x = FIREBALL_VELOCITY_X
                self.image = player_image_fire_ball_right
            self.used = False

    def __init__(self):
        pygame.Rect.__init__(self, PLAYER_X, PLAYER_Y, PLAYER_WIDTH, PLAYER_HEIGHT)
        self.image = player_image_right
        self.velocity_x = 0
        self.velocity_y = 0
        self.direction = "right"
        self.jumping = False
        self.invincible = False
        self.max_health = 100
        self.health = self.max_health
        self.shooting = False
        self.last_shot = 0
        self.shot_cooldown = 2000  #millisegundos
        self.bullets = []
        self.score = 1000


    def update_image(self):
        if self.shooting:
            if self.direction == "right":
                self.image = player_image_attack_right
            if self.direction == "left":
                self.image = player_image_attack_left

        elif self.jumping:

            if self.direction == "right":
                self.image = player_image_jump_right
            if self.direction == "left":
                self.image = player_image_jump_left
        else:
            if self.direction == "right":
                self.image = player_image_right
            elif self.direction == "front":
                self.image = player_image_front
            elif self.direction == "left":
                self.image = player_image_left
            elif self.direction == "back":
                self.image = player_image_back

    def set_invincible(self, milliseconds=1000):
        self.invincible = True
        pygame.time.set_timer(INVINCIBLE_END, milliseconds, 1)

    def set_shooting(self, milliseconds=500):
        if not self.shooting:
            self.shooting = True
            pygame.time.set_timer(SHOOTING_END, milliseconds,1)
            self.bullets.append(Player.Bullet())

    def can_shoot(self):
        current_time = pygame.time.get_ticks()
        return current_time - self.last_shot >= self.shot_cooldown

class Enemy(pygame.Rect):
    def __init__(self, x,y):
        pygame.Rect.__init__(self, x, y, ENEMY_WIDTH, ENEMY_HEIGHT)
        self.image = enemy_image_left
        self.velocity_y = 0
        self.direction = "left"
        self.jumping = False
        self.velocity_x = 0
        self.health = 1

    def update_image(self):
        if self.direction == "left":
            self.image = enemy_image_left
        else:
            self.image = enemy_image_right

class Tile(pygame.Rect):
    def __init__(self, x, y, image):
        pygame.Rect.__init__(self,x, y, TILE_SIZE, TILE_SIZE)
        self.image = image

def create_ladder():
    ladder_height = FIRST_PLATFORM_Y - SECOND_PLATFORM_Y
    ladder_x = GAME_WIDTH - TILE_SIZE - 80
    ladder_rect = pygame.Rect(ladder_x, SECOND_PLATFORM_Y, TILE_SIZE, ladder_height)
    ladders.append(ladder_rect)


def on_ladder():
    for ladder in ladders:
        if player.colliderect(ladder):
            return True
    return False


def create_map():
    for i in range(60):
        tile = Tile(
                i * TILE_SIZE,
                FIRST_PLATFORM_Y,
                floor_tile_image
            )
        tiles.append(tile)
    for i in range(35):
        tile = Tile(
                274+player.x + i * TILE_SIZE,
                SECOND_PLATFORM_Y,
                floor_tile_image
            )
        tiles.append(tile)
    for i in range(3):
        enemy = Enemy(player.x + 550 + i * 300, player.y)
        enemies.append(enemy)

    for i in range(3):
        enemy = Enemy(player.x + 400 + i * 300, SECOND_PLATFORM_Y - 80)
        enemies.append(enemy)

    for i in range (20):
        tile = Tile(400+ i * TILE_SIZE,
                player.y -380,
                floor_tile_image)
        tiles.append(tile)


    for i in range(5):
        tile = Tile(1100 + i*TILE_SIZE, player.y - 300 - 20*i, floor_tile_image)
        tiles.append(tile)
        
    create_ladder()

def reset_game():
    global player, enemies, tiles, game_over, game_end
    player = Player()
    enemies = []
    tiles = []
    create_map()
    game_over = False
    game_end = False




def check_collision_tales(character):
    for tile in tiles:
        if character.colliderect(tile):
            return tile
    return None

def check_collision_tales_x(character):
    tile = check_collision_tales(character)
    if tile is not None:
        if character.velocity_x < 0:
            character.x = tile.x + tile.width
        elif character.velocity_x > 0:
            character.x = tile.x - character.width
        character.velocity_x = 0

def check_collision_tales_y(character):
    tile = check_collision_tales(character)
    if tile is not None:
        if character.velocity_y < 0:
            character.y = tile.y + tile.height
        elif character.velocity_y > 0:
            character.y = tile.y - character.height
            character.jumping = False
            character.velocity_y = 0

def resolve_enemy_collision(enemies):
    for i, e1 in enumerate(enemies):
        for e2 in enemies[i + 1:]:

            if e1.colliderect(e2):

                dx = e1.centerx - e2.centerx
                dy = e1.centery - e2.centery

                if dx == 0:
                    dx = 1

                if abs(dx) > abs(dy):

                    overlap = (e1.width / 2 + e2.width / 2) - abs(dx)

                    if overlap > 0:
                        direction = 1 if dx > 0 else -1
                        e1.x += overlap / 2 * direction
                        e2.x -= overlap / 2 * direction
                else:
                    overlap = (e1.height / 2 + e2.height / 2) - abs(dy)
                    if overlap > 0:
                        direction = 1 if dy > 0 else -1
                        e1.y += overlap / 2 * direction
                        e2.y -= overlap / 2 * direction


def move():
    global game_over, enemies
    if player.direction == "left" and player.velocity_x < 0:
        player.velocity_x +=FRICTION
    elif player.direction == "right" and player.velocity_x > 0:
        player.velocity_x -= FRICTION
    else:
        player.velocity_x = 0
    player.x += player.velocity_x
    if player.x < 0:
        player.x = 0
    elif player.x + player.width > GAME_WIDTH:
        player.x = GAME_WIDTH - player.width
    check_collision_tales_x(player)

    #gravidade
    player.velocity_y += GRAVITY
    player.y += player.velocity_y

    check_collision_tales_y(player)

    for enemy in enemies:
        speed = 2
        vision = 500

        if abs(player.centerx - enemy.centerx) < vision:
            if player.centerx > enemy.centerx:
                enemy.x += speed
                enemy.direction = "right"
            else:
                enemy.x -= speed
                enemy.direction = "left"

        if not player.invincible and player.colliderect(enemy):
            player.health -= 50
            player.set_invincible()

        if player.health <= 0:
            game_over = True

        resolve_enemy_collision(enemies)

        enemy.velocity_y += GRAVITY
        enemy.y += enemy.velocity_y

        check_collision_tales_y(enemy)

    for bullet in player.bullets:
        bullet.x += bullet.velocity_x
        for enemy in enemies:
            if enemy.health > 0 and not bullet.used and bullet.colliderect(enemy):
                enemy.health -= 1
                bullet.used = True
                player.score -= 200

    player.bullets =[bullet for bullet in player.bullets if not bullet.used and bullet.x + bullet.width > 0 and bullet.x < GAME_WIDTH]
    enemies = [enemy for enemy in enemies if enemy.health > 0]


    if on_ladder():
        player.y = SECOND_PLATFORM_Y - player.height
        player.velocity_y = 0
        player.jumping = False

def draw():
    window.fill((0,0,0)) # tupla com os valores rgbs
    window.blit(background_image, (0,0))

    for tile in tiles:
        window.blit(tile.image,tile)
    for ladder in ladders:
        pygame.draw.rect(window, "sienna", ladder)
        rung_count = 5
        rung_spacing = ladder.height // (rung_count + 1)
        for i in range(1, rung_count + 1):
            rung_y = ladder.y + i * rung_spacing
            pygame.draw.line(window, "black", (ladder.x + 2, rung_y), (ladder.x + ladder.width - 4, rung_y), 2)

    for enemy in enemies:
        enemy.update_image()
        window.blit(enemy.image, enemy)
    player.update_image()
    window.blit(player.image, player)

    text_score = str(player.score)
    text_surface = game_font.render(text_score, False, "white")
    window.blit(text_surface, (GAME_HEIGHT/2 , TILE_SIZE/2))



    pygame.draw.rect(window, "gray", (TILE_SIZE, TILE_SIZE + 50, 5 * player.max_health, 10))
    pygame.draw.rect(window, "red", (TILE_SIZE, TILE_SIZE + 50, 5 * player.health, 10))
    if player.colliderect(victory_area):
        text = game_font.render(
            "Pressione W para entrar no castelo",
            True,
            "green"
        )

        window.blit(
            text,
            (player.x - 50, player.y - 40)
        )

    for bullet in player.bullets:
        window.blit(bullet.image,bullet)


    if game_over:
        text_surface = game_font.render("VOCÊ MORREU", True, "red")
        text_rect = text_surface.get_rect(center=(GAME_WIDTH // 2, GAME_HEIGHT // 2 - 20))
        window.blit(text_surface, text_rect)
        pygame.draw.rect(window, "gray", (TILE_SIZE, TILE_SIZE + 50, 5 * player.max_health, 10))
        restart_surface = game_font.render("Aperte [ENTER] para reiniciar", True, "red")
        restart_rect = restart_surface.get_rect(center=(GAME_WIDTH // 2, GAME_HEIGHT // 2 + 20))
        window.blit(restart_surface, restart_rect)

    if game_end:
        text_surface = game_font.render("PARABENS VOCÊ VENCEU", True, "green")
        text_rect = text_surface.get_rect(center=(GAME_WIDTH // 2, GAME_HEIGHT // 2 - 20))
        window.blit(text_surface, text_rect)
        restart_surface = game_font.render(f"Sua pontuação foi {player.score}", True, "green")
        restart_rect = restart_surface.get_rect(center=(GAME_WIDTH // 2, GAME_HEIGHT // 2 + 20))
        window.blit(restart_surface, restart_rect)


#começo do joguinho
player = Player()
#enemy = enemy(player.x + 300, player.y)
enemies = []
tiles = []
create_map()

while True:

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            exit()
        if event.type == INVINCIBLE_END:
            player.invincible = False
        if event.type == SHOOTING_END:
            player.shooting = False
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_x and player.can_shoot() and player.direction not in ("front", "back") and not player.jumping == True :
                player.last_shot = pygame.time.get_ticks()

                player.set_shooting()

                player.health -= 18




    keys = pygame.key.get_pressed()

    victory_area = pygame.Rect(768 + TILE_SIZE ,380, 10, 10)

    if (keys[pygame.K_UP] or keys[pygame.K_w]) and player.colliderect(victory_area):
        player.direction = "front"
        game_end = True



        
    if keys[pygame.K_SPACE] and not player.jumping:
        player.velocity_y = PLAYER_VELOCITY_Y
        player.jumping = True
    if keys[pygame.K_LEFT] or keys[pygame.K_a]:
        player.velocity_x = -PLAYER_VELOCITY_X
        player.direction = "left"
    if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
        player.velocity_x = PLAYER_VELOCITY_X
        player.direction = "right"


    if (keys[pygame.K_RETURN] or keys[pygame.K_KP_ENTER]) and (game_over or game_end):
        reset_game()

    if not game_over:
        move()
        draw()


        pygame.display.update()
        clock.tick(60)