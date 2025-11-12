import pygame, sys, random
from pygame.locals import *

#modules
import level
import coin, fireball, person
import powerup
from layout import *

class Game(object):

    def __init__(self):
        self.board = Board()
        self.living_beings = person.livingBeings()
        self.coins = coin.drawCoins()
        try:
            self.powerups = powerup.drawPowerUps()
        except:
            self.powerups = None

        self.stairs = Stairs()
        self.borders = Borders()
        self.bstairs = BrokenStairs()
        self.platforms = Platforms()

        for stair in self.board.allbStairs:
            pygame.sprite.spritecollide(stair, self.board.allCoins, True)

    def drawStartScreen(self):
        title = self.board.myFont.render("WELCOME TO BARREL DASH", 1, self.board.font_color)
        self.board.screen.blit(title, (self.board.startFontx - 80, self.board.startFonty - 120))

        controls = [
            "'A' TO MOVE LEFT",
            "'D' TO MOVE RIGHT",
            "'W' TO MOVE UP",
            "'S' TO MOVE DOWN",
            "'SPACE' TO JUMP",
            "'F' TO USE HAMMER",
            "'L' TO VIEW LEADERBOARD",
            "'Q' TO QUIT"
        ]
        c = 0
        for text in controls:
            control_text = self.board.myFont.render(text, 1, self.board.font_color)
            self.board.screen.blit(control_text, (self.board.startFontx, self.board.startFonty + 3 * c * self.board.border_width))
            c += 1

        startText = self.board.myFont.render("PRESS 'E' TO START", 1, self.board.dark_brown)
        self.board.screen.blit(startText, (self.board.startFontx, self.board.startFonty + 400))

    def drawGameOverScreen(self, playerScore):
        over = self.board.myFont.render("GAME OVER", 1, self.board.font_color)
        score = self.board.myFont.render(f"SCORE : {playerScore}", 1, self.board.red)
        restart = self.board.myFont.render("PRESS 'R' TO RESTART", 1, self.board.dark_brown)
        self.board.screen.blit(over, (self.board.startFontx + 50, self.board.startFonty))
        self.board.screen.blit(score, (self.board.startFontx, self.board.startFonty + 6 * self.board.border_width))
        self.board.screen.blit(restart, (self.board.startFontx, self.board.startFonty + 400))

    def emptyTheSprites(self):
        self.board.allSprites.empty()
        self.board.allbStairs.empty()
        self.board.allBlocks.empty()
        self.board.allbBlocks.empty()
        self.board.allBorders.empty()
        self.board.allStairs.empty()
        self.board.allCoins.empty()
        self.board.allPowerUps.empty()
        self.board.allFireballs.empty()
        self.board.princessSprite.empty()

    def makeFire(self):
        if random.randint(0, 999) % 150 == 0:
            fb = fireball.drawFireball(
                self.living_beings.donkey.getPosition()[0],
                self.living_beings.donkey.getPosition()[1],
                self.living_beings.donkey.rect.height)
            self.board.allFireballs.add(fb)
            self.board.allSprites.add(fb)

            if level.level > 1:
                fb = fireball.drawFireball(
                    self.living_beings.donkey1.getPosition()[0],
                    self.living_beings.donkey1.getPosition()[1],
                    self.living_beings.donkey1.rect.height)
                self.board.allFireballs.add(fb)
                self.board.allSprites.add(fb)
