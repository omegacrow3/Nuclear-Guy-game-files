import pygame
from sys import exit
import os
import random

TILE_SIZE = 32
GAME_WIDTH = 512
GAME_HEIGHT = 512

PLAYER_X = GAME_WIDTH/2
PLAYER_Y = GAME_HEIGHT/2
PLAYER_WIDTH = 42
PLAYER_HEIGHT = 48
PLAYER_JUMP_WIDTH = 56
PLAYER_JUMP_HEIGHT = 60
PLAYER_SHOOT_WIDTH = 42
PLAYER_DISTANCE = 5

GRAVITY = 0.5
FRICTION = 0.4
PLAYER_VELOCITY_X = 5
PLAYER_VELOCITY_Y = -11

PLAYER_BULLET_WIDTH = 16
PLAYER_BULLET_HEIGHT = 12
PLAYER_BULLET_VELOCITY_X = 8

#enemy variables
BOT_WIDTH = 42
BOT_HEIGHT = 48

BOT_BULLET_WIDTH = 16
BOT_BULLET_HEIGHT = 12
BOT_BULLET_VELOCITY_X = 2
BOT_BULLET_VELOCITY_Y = BOT_BULLET_VELOCITY_X

#item variables
HEALTH_CAPSULE_HEAL = 5

FULL_HEAL_AOE_RADIUS = 150
FULL_HEAL_AOE_DAMAGE = 50

# item drop chances
HEALTH_DROP_CHANCE = 30       # 30%
FULL_HEAL_DROP_CHANCE = 5     # 5%

#images
def load_image(image_name, scale=None):
    image = pygame.image.load(os.path.join("images", image_name))
    if scale is not None:
        image = pygame.transform.scale(image, scale)
    return image

background_image = load_image("citybg1.png")
player_image_right = load_image("NuclearGuyRight1.png", (PLAYER_WIDTH, PLAYER_HEIGHT))
player_image_left = load_image("NuclearGuyLeft.png", (PLAYER_WIDTH, PLAYER_HEIGHT))
player_image_jump_right = load_image("nuclearguyjump-right.png", (PLAYER_JUMP_WIDTH, PLAYER_JUMP_HEIGHT))
player_image_jump_left = load_image("nuclearguyjump-left.png", (PLAYER_JUMP_WIDTH, PLAYER_JUMP_HEIGHT))
player_image_shoot_right = load_image("ngshootright.png", (PLAYER_SHOOT_WIDTH, PLAYER_HEIGHT))
player_image_shoot_left = load_image("ngshootleft.png", (PLAYER_SHOOT_WIDTH, PLAYER_HEIGHT))
player_image_bullet = load_image("ngbullet.png", (PLAYER_BULLET_WIDTH, PLAYER_BULLET_HEIGHT))
player_image_jump_shoot_right = load_image("ngjumpshootright.png", (PLAYER_JUMP_WIDTH, PLAYER_JUMP_HEIGHT))
player_image_jump_shoot_left = load_image("ngjumpshootleft.png", (PLAYER_JUMP_WIDTH, PLAYER_JUMP_HEIGHT))
player_image_dead = load_image("ngdead.png", (PLAYER_HEIGHT, PLAYER_WIDTH))

health_capsule_image = load_image("healthcapsule.png", (TILE_SIZE, TILE_SIZE))
full_heal_image = load_image("fullheal.png", (TILE_SIZE, TILE_SIZE))

floor_tile_image = load_image("maincitytiles.png", (TILE_SIZE, TILE_SIZE))
build_tile_image = load_image("tilescityfg.png", (TILE_SIZE, TILE_SIZE))
elec_transformer_image = load_image("electransformer.png", (TILE_SIZE, TILE_SIZE))

bot_image_left = load_image("scumbot left.png", (BOT_WIDTH, BOT_HEIGHT))
bot_image_right = load_image("scumbot right.png", (BOT_WIDTH, BOT_HEIGHT))
bot_image_bullet = load_image("botbullet.png", (PLAYER_BULLET_WIDTH, PLAYER_BULLET_HEIGHT))

pygame.init()
window = pygame.display.set_mode((GAME_WIDTH,GAME_HEIGHT))
pygame.display.set_caption("Nuclear Guy")
pygame.display.set_icon(player_image_right)
clock = pygame.time.Clock()

#Custom event
INVINCIBLE_END = pygame.USEREVENT + 0
SHOOTING_END = pygame.USEREVENT + 1

class Player(pygame.Rect):
    class Bullet(pygame.Rect):
        def __init__(self):
            if player.direction == "left":
                pygame.Rect.__init__(self, player.x, player.y + TILE_SIZE/2, PLAYER_BULLET_WIDTH, PLAYER_BULLET_HEIGHT)
                self.velocity_x = -PLAYER_BULLET_VELOCITY_X
            elif player.direction == "right":
                pygame.Rect.__init__(self, player.x + player.width, player.y + TILE_SIZE/2, PLAYER_BULLET_WIDTH, PLAYER_BULLET_HEIGHT)
                self.velocity_x = PLAYER_BULLET_VELOCITY_X
            self.image = player_image_bullet
            self.used = False
            
    def __init__(self):
        pygame.Rect.__init__(self, PLAYER_X, PLAYER_Y, PLAYER_WIDTH, PLAYER_HEIGHT)
        self.image = player_image_right
        self.velocity_x = 0
        self.velocity_y = 0
        self.direction = "right"
        self.jumping = False
        self.invincible = False
        self.max_health = 30
        self.health = self.max_health
        self.shooting = False
        self.bullets = []

    def update_image(self):
        if self.shooting and self.jumping:
            if self.direction == "right":
                self.image = player_image_jump_shoot_right
            elif self.direction == "left":
                self.image = player_image_jump_shoot_left
        elif self.shooting:
            if self.direction == "right":
                self.image = player_image_shoot_right
            elif self.direction == "left":
                self.image = player_image_shoot_left
        elif self.jumping:
            if self.direction == "right":
                self.image = player_image_jump_right
            elif self.direction == "left":
                self.image = player_image_jump_left
        else:
            if self.direction == "right":
               self.image = player_image_right
            elif self.direction == "left":
               self.image = player_image_left

    def set_invincible(self, milliseconds=1000):
        self.invincible = True
        pygame.time.set_timer(INVINCIBLE_END, milliseconds, 1)

    def set_shooting(self):
        if not self.shooting:
            self.shooting = True
            self.bullets.append(Player.Bullet())
            pygame.time.set_timer(SHOOTING_END, 250, 1)
        
class Bot(pygame.Rect):
    class Bullet(pygame.Rect):
        def __init__(self, bot, velocity_y):
            if bot.direction == "left":
                pygame.Rect.__init__(self, bot.x, bot.y + TILE_SIZE/2,
                                     BOT_BULLET_WIDTH, BOT_BULLET_HEIGHT)
                self.velocity_x = -BOT_BULLET_VELOCITY_X
            elif bot.direction == "right":
                pygame.Rect.__init__(self, bot.x + bot.width, bot.y + TILE_SIZE/2,
                                     BOT_BULLET_WIDTH, BOT_BULLET_HEIGHT)
                self.velocity_x = BOT_BULLET_VELOCITY_X
            self.velocity_y = velocity_y
            self.image = bot_image_bullet
            self.used = False                
        
    def __init__(self, x, y):
        pygame.Rect.__init__(self, x, y, BOT_WIDTH, BOT_HEIGHT)
        self.image = bot_image_left
        self.velocity_y = 0
        self.direction = "left"
        self.jumping = False
        self.health = 3
        self.bullets = []
        self.last_fired = pygame.time.get_ticks()

    def update_image(self):
        if self.direction == "right":
            self.image = bot_image_right
        elif self.direction == "left":
            self.image = bot_image_left

    def set_shooting(self):
        if abs(self.x - player.x) <= TILE_SIZE*4:
            now = pygame.time.get_ticks()
            if now - self.last_fired > 1000:
                self.last_fired = now
                #self.bullets.append(Bot.Bullet(self, -BOT_BULLET_VELOCITY_Y))
                self.bullets.append(Bot.Bullet(self, 0))
                #self.bullets.append(Bot.Bullet(self, BOT_BULLET_VELOCITY_Y))

class Item(pygame.Rect):
    def __init__(self, x, y, item_type):
        pygame.Rect.__init__(self, x, y, TILE_SIZE, TILE_SIZE)

        self.item_type = item_type
        self.collected = False

        if self.item_type == "health":
            self.image = health_capsule_image

        elif self.item_type == "full_heal":
            self.image = full_heal_image

    def collect(self):
        if self.item_type == "health":
            player.health = min(player.health + HEALTH_CAPSULE_HEAL, player.max_health)

        elif self.item_type == "full_heal":
            player.health = player.max_health

            for bot in bots:
                distance_x = bot.centerx - player.centerx
                distance_y = bot.centery - player.centery

                distance = (distance_x**2 + distance_y**2) ** 0.5

                if distance <= FULL_HEAL_AOE_RADIUS:
                    bot.health -= FULL_HEAL_AOE_DAMAGE

        self.collected = True

class Tile(pygame.Rect):
    def __init__(self, x, y, image):
        pygame.Rect.__init__(self, x, y, TILE_SIZE, TILE_SIZE)
        self.image = image

def create_map():
    for i in range(4):
        tile = Tile(player.x + i*TILE_SIZE, player.y + TILE_SIZE*2, floor_tile_image)
        tiles.append(tile)

    for i in range(16):
        tile = Tile(i*TILE_SIZE, player.y + TILE_SIZE*5, floor_tile_image)
        tiles.append(tile)

    for i in range(3):
        tile = Tile(TILE_SIZE*3, (i+10)*TILE_SIZE, floor_tile_image)
        tiles.append(tile)

    for i in range(3):
        bot = Bot(player.x + TILE_SIZE*(3+i*1.5), TILE_SIZE*6)
        bots.append(bot)

    #items
    items.append(Item(player.x + TILE_SIZE * 5, TILE_SIZE * 4, "health"))
    items.append(Item(player.x + TILE_SIZE * 10, TILE_SIZE * 4, "full_heal"))

def check_tile_collision(character):
    for tile in tiles:
        if character.colliderect(tile):
            return tile
    return None

def check_tile_collision_x(character):
    tile = check_tile_collision(character)
    if tile is not None:
        if character.velocity_x < 0:
            character.x = tile.x + tile.width
        elif character.velocity_x > 0:
            character.x = tile.x - character.width
        character.velocity_x = 0

def check_tile_collision_y(character):
    tile = check_tile_collision(character)
    if tile is not None:
        if character.velocity_y < 0:
            character.y = tile.y + tile.height
        elif character.velocity_y > 0:
            character.y = tile.y - player.height
            character.jumping = False
        character.velocity_y = 0

def bot_drop_item(bot):
    roll = random.randint(1, 100)

    if roll <= FULL_HEAL_DROP_CHANCE:
        items.append(Item(bot.x, bot.y, "full_heal"))

    elif roll <= FULL_HEAL_DROP_CHANCE + HEALTH_DROP_CHANCE:
        items.append(Item(bot.x, bot.y, "health"))

def move():
    global bots
    #x movement
    if player.direction == "left" and player.velocity_x < 0:
        player.velocity_x += FRICTION
    elif player.direction == "right" and player.velocity_x > 0:
        player.velocity_x -= FRICTION
    else:
        player.velocity_x = 0

    player.x += player.velocity_x
    if player.x < 0:
        player.x = 0
    elif player.x + player.width > GAME_WIDTH:
        player.x = GAME_WIDTH - player.width

    check_tile_collision_x(player)

    #y movement
    player.velocity_y += GRAVITY
    player.y += player.velocity_y

    check_tile_collision_y(player)

    #items
    for item in items[:]:
        if player.colliderect(item) and not item.collected:
            item.collect()
            
    #bullets
    for bullet in player.bullets:
        bullet.x += bullet.velocity_x
        
        for bot in bots:
            if bot.health > 0 and not bullet.used and bullet.colliderect(bot):
                bot.health -= 1
                bullet.used = True

    player.bullets = [bullet for bullet in player.bullets if not bullet.used \
                      and bullet.x + bullet.width > 0 and bullet.x < GAME_WIDTH]

    #check for dead bots and drop items
    for bot in bots:
        if bot.health <= 0:
            bot_drop_item(bot)

    bots = [bot for bot in bots if bot.health > 0]

    #enemy y movement
    for bot in bots:
        if player.x < bot.x:
            bot.direction = "left"
        else:
            bot.direction = "right"
            
        bot.velocity_y += GRAVITY
        bot.y += bot.velocity_y
        check_tile_collision_y(bot)

        if not player.invincible and player.colliderect(bot):
            #print("COLLISION WITH BOT")
            player.health -= 1
            player.set_invincible()

        #enemy bullets
        bot.set_shooting()
        for bullet in bot.bullets:            
            bullet.x += bullet.velocity_x
            bullet.y += bullet.velocity_y
            if not player.invincible and player.colliderect(bullet):
                player.health -= 3
                bullet.used = True
                player.set_invincible()

        bot.bullets = [bullet for bullet in bot.bullets if not bullet.used \
                       and bullet.x + bullet.width > 0 and bullet.x < GAME_WIDTH]
         
def draw():
    window.fill("blue")
    window.blit(background_image, (0, 0))

    for tile in tiles:
        window.blit(tile.image, tile)

    #items
    for item in items:
        if not item.collected:
            window.blit(item.image, item)
    
    player.update_image()
    window.blit(player.image, player)

    for bullet in player.bullets:
        window.blit(bullet.image, bullet)
    
    for bot in bots:
        bot.update_image()
        window.blit(bot.image, bot)
        for bullet in bot.bullets:
            window.blit(bullet.image, bullet)

    pygame.draw.rect(window, "red", (TILE_SIZE, TILE_SIZE, 10 * player.max_health, 10))
    pygame.draw.rect(window, "green", (TILE_SIZE, TILE_SIZE, 10 * player.health, 10))
   
#start game
player = Player()
#bot = Bot(player.x + TILE_SIZE*3, TILE_SIZE*6)
bots = []
tiles = []
items = []
create_map()
    
while True:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            exit()

        if event.type == INVINCIBLE_END:
            player.invincible = False
        elif event.type == SHOOTING_END:
            player.shooting = False
            
    keys = pygame.key.get_pressed()
    if (keys[pygame.K_UP] or keys[pygame.K_w]) and not player.jumping:
        player.velocity_y = PLAYER_VELOCITY_Y
        player.jumping = True
        
    if keys[pygame.K_LEFT] or keys[pygame.K_a]:
        player.velocity_x = -PLAYER_VELOCITY_X
        player.direction = "left"
        
    if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
        player.velocity_x = PLAYER_VELOCITY_X
        player.direction = "right"

    if keys[pygame.K_x] or keys[pygame.K_SPACE]:
        player.set_shooting()
    
    move()   
    draw()
    pygame.display.update()
    clock.tick(60)

    
