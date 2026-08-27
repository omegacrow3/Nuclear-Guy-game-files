import pygame
from sys import exit
import os
import sys
import random
from checkpoint import Checkpoint, CheckpointManager

from level1 import GAME_MAP as LEVEL1_MAP
from level2 import GAME_MAP as LEVEL2_MAP

LEVELS = [LEVEL1_MAP, LEVEL2_MAP]

current_level = 0
GAME_MAP = LEVELS[current_level]

TILE_SIZE = 32
ROW_COUNT = 16
COLUMN_COUNT = ROW_COUNT
GAME_WIDTH = TILE_SIZE*COLUMN_COUNT
GAME_HEIGHT = TILE_SIZE*ROW_COUNT
game_surface = pygame.Surface((GAME_WIDTH, GAME_HEIGHT))
window = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)

LEVEL_WIDTH = len(GAME_MAP[0]) * TILE_SIZE

camera_x = 0

CAMERA_LEFT = GAME_WIDTH * 0.40
CAMERA_RIGHT = GAME_WIDTH * 0.50

PLAYER_X = GAME_WIDTH/2
PLAYER_Y = GAME_HEIGHT/2

checkpoint_manager = CheckpointManager(PLAYER_X, PLAYER_Y)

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
BOT_VELOCITY_X = 2
BOT_DETECTION_RANGE = TILE_SIZE*5
BOT_STOP_DISTANCE = TILE_SIZE*2

#item variables
HEALTH_CAPSULE_HEAL = 5

FULL_HEAL_AOE_RADIUS = TILE_SIZE*40
FULL_HEAL_AOE_DAMAGE = 50

# item drop chances
HEALTH_DROP_CHANCE = 30       # 30%
FULL_HEAL_DROP_CHANCE = 5     # 5%

#images
def resource_path(relative_path):
    try:
        base_path = sys._MEIPASS
    except AttributeError:
        base_path = os.path.abspath(".")

    return os.path.join(base_path, relative_path)

def load_image(path, size=None):
    image = pygame.image.load(resource_path(path))

    if size is not None:
        image = pygame.transform.scale(image, size)

    return image

background_image = load_image("images/citybg1.png")
player_image_right = load_image("images/NuclearGuyRight1.png", (PLAYER_WIDTH, PLAYER_HEIGHT))
player_image_left = load_image("images/NuclearGuyLeft.png", (PLAYER_WIDTH, PLAYER_HEIGHT))
player_image_jump_right = load_image("images/nuclearguyjump-right.png", (PLAYER_JUMP_WIDTH, PLAYER_JUMP_HEIGHT))
player_image_jump_left = load_image("images/nuclearguyjump-left.png", (PLAYER_JUMP_WIDTH, PLAYER_JUMP_HEIGHT))
player_image_shoot_right = load_image("images/ngshootright.png", (PLAYER_SHOOT_WIDTH, PLAYER_HEIGHT))
player_image_shoot_left = load_image("images/ngshootleft.png", (PLAYER_SHOOT_WIDTH, PLAYER_HEIGHT))
player_image_bullet = load_image("images/ngbullet.png", (PLAYER_BULLET_WIDTH, PLAYER_BULLET_HEIGHT))
player_image_jump_shoot_right = load_image("images/ngjumpshootright.png", (PLAYER_JUMP_WIDTH, PLAYER_JUMP_HEIGHT))
player_image_jump_shoot_left = load_image("images/ngjumpshootleft.png", (PLAYER_JUMP_WIDTH, PLAYER_JUMP_HEIGHT))
player_image_electrocute = load_image("images/ngelectrocute.png", (56, 60))
player_image_dead = load_image("images/ngdead.png", (46, 40))

health_capsule_image = load_image("images/healthcapsule.png", (TILE_SIZE, TILE_SIZE))
full_heal_image = load_image("images/fullheal.png", (TILE_SIZE, TILE_SIZE))

floor_tile_image = load_image("images/maincitytiles.png", (TILE_SIZE, TILE_SIZE)) 
build_tile_image = load_image("images/tilescityfg.png", (TILE_SIZE, TILE_SIZE))
elec_transformer_image = load_image("images/electransformer.png", (TILE_SIZE, TILE_SIZE))

bot_image_left = load_image("images/scumbot left.png", (BOT_WIDTH, BOT_HEIGHT))
bot_image_right = load_image("images/scumbot right.png", (BOT_WIDTH, BOT_HEIGHT))
bot_image_bullet = load_image("images/botbullet.png", (PLAYER_BULLET_WIDTH, PLAYER_BULLET_HEIGHT))

checkpoint_image = load_image("images/checkpoint.png",(TILE_SIZE, TILE_SIZE))

pygame.init()
GAME_WIDTH = TILE_SIZE*COLUMN_COUNT
GAME_HEIGHT = TILE_SIZE*ROW_COUNT
game_surface = pygame.Surface((GAME_WIDTH, GAME_HEIGHT))
window = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
pygame.display.set_caption("Nuclear Guy")
pygame.display.set_icon(player_image_right)
clock = pygame.time.Clock()
pygame.font.init()
#game_font = pygame.font.SysFont("Arial", 24)
game_font = pygame.font.Font("./edit-undo.brk.ttf", 30)
game_over = False
level_complete = False
level_complete_start = 0
LEVEL_COMPLETE_DELAY = 2000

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
        self.electrocuted = False
        self.dead = False
        self.max_health = 30
        self.health = self.max_health
        self.shooting = False
        self.bullets = []
        #self.score = 0

    def update_image(self):
        if self.dead:
            self.image = player_image_dead
            
        elif self.electrocuted:
            self.image = player_image_electrocute
            
        elif self.shooting and self.jumping:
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

    def die(self):
        if not self.dead:
            self.dead = True
        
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
        self.spawn_id = (x, y)
        self.image = bot_image_left
        self.velocity_x = 0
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
        self.spawn_id = (x, y, item_type)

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

def append_tiles(map_code, tile):
    if map_code < 0:
        background_tiles.append(tile)
    else:
        tiles.append(tile)
        
def create_map():
    global bots, items, tiles, background_tiles
    global hazards, checkpoints
    global all_bots, all_items
    for column in range(len(GAME_MAP[0])):
        for row in range(len(GAME_MAP)):
            map_code = GAME_MAP[row][column]
            x = column * TILE_SIZE
            y = row * TILE_SIZE
            if map_code == 0:
                continue
            elif abs(map_code) == 1:
                append_tiles(map_code, Tile(x, y, floor_tile_image))
            elif abs(map_code) == 2:
                append_tiles(map_code, Tile(x, y, build_tile_image))
            elif map_code == 3:
                hazards.append(Tile(x, y, elec_transformer_image))
            elif map_code == 4:
                bot = Bot(x, y)
                bots.append(bot)
                all_bots.append(bot)
            elif map_code == 5:
                item = Item(x, y, "health")
                items.append(item)
                all_items.append(item)
            elif map_code == 6:
                items = Item(x, y, "full_heal")
                items.append(item)
                all_items.append(item)
            elif map_code == 7:
                checkpoints.append(Checkpoint(x, y, TILE_SIZE, checkpoint_image))
                
def reset_game():
    global player, bots, bot_bullets, tiles, background_tiles,\
         items, hazards, game_over, camera_x, all_bots, all_items

    camera_x = 0
    #bot = Bot(player.x + TILE_SIZE*3, TILE_SIZE*6)
    bots = []
    bot_bullets = []
    tiles = []
    background_tiles = []
    items = []
    hazards = []
    checkpoints = []
    all_bots = []
    all_items = []
    create_map()
    checkpoint_manager.restore_state(bots, items)
    player = Player()
    player.x = checkpoint_manager.x
    player.y = checkpoint_manager.y
    game_over = False

def load_next_level():
    global current_level, GAME_MAP, LEVEL_WIDTH, camera_x
    global player, bots, bot_bullets, tiles, background_tiles
    global items, hazards, game_over, level_complete, all_bots, all_items, checkpoints

    current_level += 1

    if current_level >= len(LEVELS):
        current_level = 0

    GAME_MAP = LEVELS[current_level]

    LEVEL_WIDTH = len(GAME_MAP[0])*TILE_SIZE

    camera_x = 0

    checkpoint_manager.reset_for_new_level(PLAYER_X, PLAYER_Y)

    bots = []
    bot_bullets = []
    tiles = []
    background_tiles = []
    items = []
    hazards = []
    checkpoints = []
    all_bots = []
    all_items = []
    create_map()
    player = Player()
    game_over = False
    level_complete = False

def check_tile_collision(character):
    for tile in tiles:
        if character.colliderect(tile):
            return tile
        elif tile.x - character.x > GAME_WIDTH:
            return None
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
            character.y = tile.y - character.height
            character.jumping = False
        character.velocity_y = 0

def bot_drop_item(bot):
    roll = random.randint(1, 100)

    if roll <= FULL_HEAL_DROP_CHANCE:
        items.append(Item(bot.x, bot.y, "full_heal"))

    elif roll <= FULL_HEAL_DROP_CHANCE + HEALTH_DROP_CHANCE:
        items.append(Item(bot.x, bot.y, "health"))

def complete_level():
    global level_complete, level_complete_start

    if not level_complete:
        level_complete = True
        level_complete_start = pygame.time.get_ticks()
        
def move_player_x(velocity_x):
    # Save movement direction for collision detection
    player.velocity_x = velocity_x
    # Move Nuclear Guy in WORLD coordinates
    player.x += player.velocity_x
    # Check horizontal collision with platforms
    check_tile_collision_x(player)
    # Keep player inside the level
    if player.x < 0:
        player.x = 0
    elif player.x + player.width >= LEVEL_WIDTH:
        complete_level()

    # Stop horizontal movement after this frame
    player.velocity_x = 0

def update_camera():
    global camera_x

    # Player's horizontal position on the screen
    player_screen_x = player.centerx - camera_x
    # Move camera right
    if player_screen_x > CAMERA_RIGHT:
        camera_x = player.centerx - CAMERA_RIGHT
    # Move camera left
    elif player_screen_x < CAMERA_LEFT:
        camera_x = player.centerx - CAMERA_LEFT
    # Don't show space before the start of the level
    if camera_x < 0:
        camera_x = 0
    # Don't scroll past the end of the level
    max_camera_x = max(0, LEVEL_WIDTH - GAME_WIDTH)
    if camera_x > max_camera_x:
        camera_x = max_camera_x
        
#def move_map_x(velocity_x):
    #for tile in background_tiles:
        #tile.x += velocity_x
        
    #for tile in tiles:
        #tile.x += velocity_x

    #for hazard in hazards:
        #hazard.x += velocity_x

    #for bot in  bots:
        #bot.x += velocity_x
        #for bullet in bot.bullets:
            #bullet.x += velocity_x
            
    #for bullet in bot_bullets:
        #bullet.x += velocity_x
            
    #for item in items:
        #item.x += velocity_x

def move():
    global bots, items, bot_bullets, game_over
    #x movement
    #if player.direction == "left" and player.velocity_x < 0:
        #player.velocity_x += FRICTION
    #elif player.direction == "right" and player.velocity_x > 0:
        #player.velocity_x -= FRICTION
    #else:
        #player.velocity_x = 0

    #player.x += player.velocity_x
    #if player.x < 0:
        #player.x = 0
    #elif player.x + player.width > GAME_WIDTH:
        #player.x = GAME_WIDTH - player.width

    #check_tile_collision_x(player)

    #y movement
    player.velocity_y += GRAVITY
    player.y += player.velocity_y
    check_tile_collision_y(player)

    for hazard in hazards:
        if player.colliderect(hazard):
            player.electrocuted = True
            player.health = 0
            game_over = True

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
                #player.score += 500

    player.bullets = [bullet for bullet in player.bullets if not bullet.used \
                      and bullet.x + bullet.width > 0 and bullet.x < LEVEL_WIDTH]

    #check for dead bots and drop items
    for bot in bots:
        if bot.health <= 0:
            bot_drop_item(bot)
            bot_bullets.extend(bot.bullets)

    bots = [bot for bot in bots if bot.health > 0]

    #enemy y movement
    for bot in bots:
        distance = abs(player.centerx - bot.centerx)
        if distance > BOT_DETECTION_RANGE:
            bot.velocity_x = 0
        elif distance > BOT_STOP_DISTANCE:
            if player.centerx < bot.centerx:
                bot.direction = "left"
                bot.velocity_x = -BOT_VELOCITY_X
            elif player.centerx > bot.centerx:
                bot.direction = "right"
                bot.velocity_x = BOT_VELOCITY_X
        else:
            bot.velocity_x = 0

        bot.x += bot.velocity_x

        check_tile_collision_x(bot)
            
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
                if player.health <= 0:
                    player.die()
                    game_over = True

        bot.bullets = [bullet for bullet in bot.bullets if not bullet.used \
                       and bullet.x + bullet.width > 0 and bullet.x < LEVEL_WIDTH]

    for bullet in bot_bullets:            
        bullet.x += bullet.velocity_x
        bullet.y += bullet.velocity_y
        if not player.invincible and player.colliderect(bullet):
            player.health -= 3
            bullet.used = True
            player.set_invincible()
            if player.health <= 0:
                player.die()
                game_over = True

    bot_bullets = [bullet for bullet in bot_bullets if not bullet.used \
                   and bullet.x + bullet.width > 0 and bullet.x < LEVEL_WIDTH]

    for checkpoint in checkpoints:
        if player.colliderect(checkpoint):
            checkpoint_manager.activate(checkpoint, PLAYER_HEIGHT, all_bots, all_items)

    if player.y > GAME_HEIGHT:
        game_over = True
        
def draw_scaled():
    window_width, window_height = window.get_size()

    scale = min(window_width / GAME_WIDTH, window_height / GAME_HEIGHT)
    scaled_width = int(GAME_WIDTH * scale)
    scaled_height = int(GAME_HEIGHT * scale)
    scaled_game = pygame.transform.scale(game_surface, (scaled_width, scaled_height))
    x = (window_width - scaled_width) // 2
    y = (window_height - scaled_height) // 2
    window.fill("black")
    window.blit(scaled_game, (x, y))
    
def draw():
    game_surface.fill("blue")
    game_surface.blit(background_image, (0, 0))
    for tile in background_tiles:
        screen_x = tile.x - camera_x
        if screen_x + tile.width < 0:
            continue
        if screen_x > GAME_WIDTH:
            continue
        game_surface.blit(tile.image,(screen_x, tile.y))

    for tile in tiles:
        screen_x = tile.x - camera_x
        if screen_x + tile.width < 0:
            continue
        if screen_x > GAME_WIDTH:
            continue
        game_surface.blit(tile.image,(screen_x, tile.y))

    for hazard in hazards:
        screen_x = hazard.x - camera_x
        if screen_x + hazard.width < 0:
            continue
        if screen_x > GAME_WIDTH:
            continue
        game_surface.blit(hazard.image,(screen_x, hazard.y))

    for item in items:
        if not item.collected:
            screen_x = item.x - camera_x
            if screen_x + item.width >= 0 and screen_x <= GAME_WIDTH:
                game_surface.blit(item.image,(screen_x, item.y))

    player.update_image()
    player_screen_x = player.x - camera_x
    game_surface.blit(player.image,(player_screen_x, player.y))

    for bullet in player.bullets:
        bullet_screen_x = bullet.x - camera_x
        if bullet_screen_x + bullet.width >= 0 and bullet_screen_x <= GAME_WIDTH:
            game_surface.blit(bullet.image,(bullet_screen_x, bullet.y))

    for bot in bots:
        bot_screen_x = bot.x - camera_x
        if bot_screen_x + bot.width < 0:
            continue
        if bot_screen_x > GAME_WIDTH:
            continue
        bot.update_image()
        game_surface.blit(bot.image,(bot_screen_x, bot.y))

        for bullet in bot.bullets:
            bullet_screen_x = bullet.x - camera_x
            if bullet_screen_x + bullet.width >= 0 and bullet_screen_x <= GAME_WIDTH:
                game_surface.blit(bullet.image,(bullet_screen_x, bullet.y))

    for bullet in bot_bullets:
        bullet_screen_x = bullet.x - camera_x
        if bullet_screen_x + bullet.width >= 0 and bullet_screen_x <= GAME_WIDTH:
            game_surface.blit(bullet.image,(bullet_screen_x, bullet.y))

    pygame.draw.rect(game_surface, "red", (TILE_SIZE, TILE_SIZE, 10 * player.max_health, 10))
    pygame.draw.rect(game_surface,"green", (TILE_SIZE, TILE_SIZE, 10 * player.health, 10))
    
    #text_score = str(player.score)
    #while len(text_score) < 7:
        #text_score = "0" + text_score 
    #text_surface = game_font.render(text_score, False, "white")
    #game_surface.blit(text_surface, (GAME_WIDTH/2, TILE_SIZE/2))

    if game_over:
        text_surface = game_font.render("GAME OVER", False, "white")
        game_surface.blit(text_surface, (GAME_WIDTH/4 + 64, GAME_HEIGHT/4))
        text_surface = game_font.render("Press [Enter] to Restart", False, "white")
        game_surface.blit(text_surface, (GAME_WIDTH/4 - 32, GAME_HEIGHT/4 + TILE_SIZE))

    if level_complete:
        level_number = current_level + 1

        text_surface = game_font.render(f"LEVEL {level_number} COMPLETE", False, "white")
        text_rect = text_surface.get_rect(center = (GAME_WIDTH // 2, GAME_HEIGHT // 2))
        game_surface.blit(text_surface, text_rect)

    if checkpoint_manager.message_visible:
        text_surface = game_font.render("CHECKPOINT REACHED", False, "white")
        text_rect = text_surface.get_rect(center = (GAME_WIDTH // 2, GAME_HEIGHT // 4))
        game_surface.blit(text_surface, text_rect)

    for checkpoint in checkpoints:
        screen_x = checkpoint.x - camera_x
        if screen_x + checkpoint.width >= 0 and screen_x <= GAME_WIDTH:
            game_surface.blit(checkpoint.image,(screen_x, checkpoint.y))

    scaled_game = pygame.transform.scale(game_surface, window.get_size())
    window.blit(scaled_game, (0, 0))
    draw_scaled()
    
#start game
player = Player()
#bot = Bot(player.x + TILE_SIZE*3, TILE_SIZE*6)
bots = []
bot_bullets = []
tiles = []
background_tiles = []
items = []
hazards = []
checkpoints = []
all_bots = []
all_items = []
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
    
    if (keys[pygame.K_RETURN] or keys[pygame.K_KP_ENTER]) and game_over:
        reset_game()

    if not level_complete and not game_over:
            
        if (keys[pygame.K_UP] or keys[pygame.K_w]) and not player.jumping:
            player.velocity_y = PLAYER_VELOCITY_Y
            player.jumping = True
            
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            move_player_x(-PLAYER_VELOCITY_X)
            player.direction = "left"

        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            move_player_x(PLAYER_VELOCITY_X)
            player.direction = "right"

        if keys[pygame.K_x] or keys[pygame.K_SPACE]: 
            player.set_shooting()

    if not game_over:
        if not level_complete:
            move()
            update_camera()

        else:
            current_time = pygame.time.get_ticks()

            if current_time - level_complete_start >= LEVEL_COMPLETE_DELAY:
                load_next_level()

        checkpoint_manager.update()
                
        draw()
        pygame.display.update()
        clock.tick(60)

    
