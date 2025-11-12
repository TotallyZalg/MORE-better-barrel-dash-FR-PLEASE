import pygame
import layout, random
from pygame.locals import *

board = layout.Board()

class PowerUp(pygame.sprite.Sprite):

    def __init__(self, name, startx, starty, image, image_width, image_height):
        pygame.sprite.Sprite.__init__(self)

        self.name = name
        self.posx = startx
        self.posy = starty

        self.image = pygame.image.load(image).convert_alpha()
        self.image = pygame.transform.scale(self.image, (image_width, image_height))

        self.rect = self.image.get_rect()
        self.rect.x = startx
        self.rect.y = starty


class drawPowerUps(object):

    def __init__(self):
        # Generate fewer powerups than coins
        for i in range(5):  # only 5 per level
            x1 = board.border_width + 4 * board.border_width
            x2 = board.screen_width - 100
            y1 = board.gap - 20 + i * 100
            y2 = board.gap + 20 + i * 100

            # random placement
            powerup = PowerUp(
                "PowerUp",
                random.uniform(x1, x2),
                random.uniform(y1, y2),
                board.powerup_image,
                25, 25
            )
            board.allPowerUps.add(powerup)
