import pygame

class Checkpoint(pygame.Rect):

    def __init__(self, x, y, size, image):
        pygame.Rect.__init__(self, x, y, size, size)

        self.image = image
        self.activated = False

class CheckpointManager:
    def __init__(self, start_x, start_y):
        self.x = start_x
        self.y = start_y

        self.dead_bots = set()
        self.collected_items = set()

        self.message_visible = False
        self.message_start = 0
        self.message_delay = 2000

    def activate(self, checkpoint, player_height, all_bots, all_items):
        if checkpoint.activated:
            return False

        checkpoint.activated = True

        self.x = checkpoint.x
        self.y = checkpoint.y - player_height

        self.dead_bots = {bot.spawn_id for bot in all_bots if bot.health <= 0}

        self.collected_items = {item.spawn_id for item in all_items if item.collected}

        self.message_visible = True
        self.message_start = pygame.time.get_ticks()

        return True

    def update(self):

        if self.message_visible:
            current_time = pygame.time.get_ticks()

            if current_time - self.message_start >= self.message_delay:
                self.message_visible = False

    def reset_for_new_level(self, start_x, start_y):

        self.x = start_x
        self.y = start_y

        self.dead_bots = set()
        self.collected_items = set()

        self.message_visible = False

    def restore_state(self, bots, items):
        bots[:] = [bot for bot in bots if bot.spawn_id not in self.dead_bots]

        items[:] = [item for item in items if item.spawn_id not in self.collected_items]
                          
        
        
