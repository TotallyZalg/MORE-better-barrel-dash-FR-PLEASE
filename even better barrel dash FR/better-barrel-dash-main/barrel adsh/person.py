import pygame
import level
import layout, sys, random
from pygame.locals import *

class Sprites():
    allSprites = pygame.sprite.Group()

board = layout.Board()

class Person(pygame.sprite.Sprite):

    def __init__(self, name, startx, starty, image, image_width, image_height, points):
        pygame.sprite.Sprite.__init__(self)
        self.name = name
        self.posx, self.posy = startx, starty
        self.movex = self.movey = 0

        self.image = pygame.image.load(image).convert_alpha()
        self.image = pygame.transform.scale(self.image, (image_width, image_height))

        # Keep a clean copy for overlays
        self.base_image = self.image.copy()

        self.rect = self.image.get_rect()
        self.rect.x, self.rect.y = startx, starty

        self.onstair = False
        self.points = points

    def checkCollisions(self, withWhom, disappear):
        return pygame.sprite.spritecollide(self, withWhom, disappear)

    def getPosition(self):
        return [self.rect.x, self.rect.y]


class Donkey(Person):
    def handle_keys(self):
        allHits = self.checkCollisions(board.allBlocks, False)
        if len(allHits) > 0:
            self.movex *= -1
        self.rect.x += self.movex
        if self.rect.x >= 460 - 2 * board.border_width:
            self.movex *= -1


class Player(Person):
    # basic stats & timers
    lives = 3

    # powerup immunity
    immune = False
    immune_timer = 0
    IMMUNE_DURATION_FRAMES = int(60 * 2.5)  # 2.5s

    # respawn forcefield
    forcefield = False
    forcefield_timer = 0
    FORCEFIELD_DURATION_FRAMES = int(60 * 3)  # 3s

    # hammer tool
    hammer_cooldown_frames = 0
    HAMMER_COOLDOWN_FRAMES = 15 * 60
    hammer_swinging = False
    hammer_duration_frames = 8
    hammer_timer = 0

    # heckermode flags
    heck_fly = False
    heck_god = False
    heck_active = False
    flying_space_down = False
    is_flying = False

    def changespeed(self, coor):
        self.movex += coor[0]
        self.movey += coor[1]

    def handle_keys(self):
        # stairs
        if len(self.checkCollisions(board.allStairs, False)) > 0:
            if self.movey > board.change:
                self.movey = 0
            self.onstair = True
        else:
            self.onstair = False

        # gravity (unless on stair or flying)
        if not (self.onstair or (self.is_flying and self.heck_fly)):
            self.__stickBelow()

        # movement + collisions
        self.rect.x += self.movex
        self.__checkHor()
        self.rect.y += self.movey
        self.__checkVer()

        # pickups
        self.__collectCoins()
        self.__collectPowerUps()

        # timers
        if self.hammer_cooldown_frames > 0:
            self.hammer_cooldown_frames -= 1

        if self.hammer_timer > 0:
            self.hammer_timer -= 1
            if self.hammer_timer == 0:
                self.hammer_swinging = False

        if self.immune:
            self.immune_timer -= 1
            if self.immune_timer <= 0:
                self.immune = False

        if self.forcefield:
            self.forcefield_timer -= 1
            if self.forcefield_timer <= 0:
                self.forcefield = False

        # collisions with hazards (fireballs)
        self.__hitFireballs()

        # renderable text cached
        self.score = board.myFont.render(f"Score : {self.points}", 1, board.font_color)
        self.life = board.myFont.render(f"Life : {self.lives}", 1, board.font_color)

    def __checkHor(self):
        for hit in self.checkCollisions(board.allBlocks, False):
            if self.movex > 0:
                self.rect.right = hit.rect.left
            elif self.movex < 0:
                self.rect.left = hit.rect.right

    def __checkVer(self):
        for hit in self.checkCollisions(board.allBlocks, False):
            if self.movey > 0:
                self.rect.bottom = hit.rect.top
            elif self.movey < 0:
                self.rect.top = hit.rect.bottom
            self.movey = 0

    def jump(self):
        # when flying, jump is handled by space hold; here we prevent regular jump
        if self.heck_fly and self.is_flying:
            return
        if not self.onstair:
            self.rect.y += 3
            hits = self.checkCollisions(board.allBlocks, False)
            self.rect.y -= 3
            if len(hits) > 0 or self.rect.bottom >= board.screen_height - 3 * board.border_width:
                self.movey = -5

    def __stickBelow(self):
        if not self.onstair:
            if self.movey == 0:
                self.movey = 1
            else:
                self.movey += board.acc_val

    def __collectCoins(self):
        coinHits = self.checkCollisions(board.allCoins, True)
        for _ in coinHits:
            self.points += 5

    def __collectPowerUps(self):
        powerHits = self.checkCollisions(board.allPowerUps, True)
        for _ in powerHits:
            # grant immunity for IMMUNE_DURATION_FRAMES
            self.immune = True
            self.immune_timer = Player.IMMUNE_DURATION_FRAMES

    def __hitFireballs(self):
        # if any of protective states active, ignore hitting
        if self.heck_god or self.forcefield or self.immune:
            return

        fireHits = self.checkCollisions(board.allFireballs, True)
        if len(fireHits):
            # lose life and respawn with forcefield
            self.lives -= 1
            self.points = max(0, self.points - 25)
            self.rect.x = board.border_width + 1
            self.rect.y = board.screen_height - 8 * board.border_width
            # grant forcefield
            self.forcefield = True
            self.forcefield_timer = Player.FORCEFIELD_DURATION_FRAMES

    def swing_hammer(self):
        # start hammer swing if ready
        if self.hammer_cooldown_frames == 0 and not self.hammer_swinging:
            self.hammer_swinging = True
            self.hammer_timer = self.hammer_duration_frames
            self.hammer_cooldown_frames = self.HAMMER_COOLDOWN_FRAMES

            # destroy nearby fireballs in front
            for fb in list(board.allFireballs):
                # require fb to be to the right of player and roughly same vertical band
                if fb.rect.x >= self.rect.right and abs(fb.rect.y - self.rect.y) < self.rect.height:
                    try:
                        board.allFireballs.remove(fb)
                        board.allSprites.remove(fb)
                    except:
                        pass

    def draw_hammer(self, surface):
        if self.hammer_swinging:
            surf = pygame.Surface((48, 48), pygame.SRCALPHA)
            pygame.draw.rect(surf, (110, 60, 25), (6, 26, 26, 6))   # handle
            pygame.draw.rect(surf, (200, 200, 200), (28, 6, 18, 14))  # head
            sx = self.rect.right if self.movex >= 0 else self.rect.left - 48
            surface.blit(surf, (sx, self.rect.y + 8))

    def _draw_glow(self, surface, color_rgba):
        """
        Draw a soft glow (ellipse) slightly larger than the sprite behind it.
        color_rgba: (r,g,b,a)
        """
        w, h = self.image.get_size()
        glow_w = int(w * 1.4)
        glow_h = int(h * 1.4)
        glow = pygame.Surface((glow_w, glow_h), pygame.SRCALPHA)
        # draw an ellipse with the color and alpha
        pygame.draw.ellipse(glow, color_rgba, (0, 0, glow_w, glow_h))
        # position so it's centered behind the player (slightly offset up)
        gx = self.rect.x - (glow_w - w) // 2
        gy = self.rect.y - (glow_h - h) // 2 - 4
        surface.blit(glow, (gx, gy))

    def draw(self):
        """
        Draw player with clear, visible highlights:
         - Godmode: pink glow behind player
         - Immune: bright red glow + flicker near end
         - Forcefield: bright blue glow + stronger flicker near end
        Also draws hammer and cooldown text (moved left so not clipped).
        """
        try:
            # GODMODE (pink glow) - highest priority
            if self.heck_god:
                # draw a strong pink glow behind player
                self._draw_glow(board.screen, (255, 120, 200, 200))
                # draw player on top
                board.screen.blit(self.base_image, (self.rect.x, self.rect.y))

            # IMMUNE (bright red glow)
            elif self.immune:
                # flicker logic: when about to end, flicker faster
                if self.immune_timer < 20:
                    if (self.immune_timer // 2) % 2 == 0:
                        # temporary dim player to show flicker
                        board.screen.blit(self.base_image, (self.rect.x, self.rect.y))
                    else:
                        board.screen.blit(self.base_image, (self.rect.x, self.rect.y))
                # draw a bright red glow (thicker/stronger)
                self._draw_glow(board.screen, (255, 40, 40, 220))
                # overlay slightly tinted sprite so red effect reads well
                tinted = self.base_image.copy()
                tint_surface = pygame.Surface(tinted.get_size(), pygame.SRCALPHA)
                tint_surface.fill((255, 40, 40, 90))
                tinted.blit(tint_surface, (0, 0))
                board.screen.blit(tinted, (self.rect.x, self.rect.y))

            # FORCEFIELD (bright blue)
            elif self.forcefield:
                # near end flicker stronger
                if self.forcefield_timer < 20:
                    if (self.forcefield_timer // 2) % 2 == 0:
                        # flicker visible by alternation
                        self._draw_glow(board.screen, (30, 144, 255, 255))
                    else:
                        self._draw_glow(board.screen, (30, 144, 255, 180))
                else:
                    self._draw_glow(board.screen, (30, 144, 255, 200))
                # draw player with slight blue tint
                tinted = self.base_image.copy()
                tint_surface = pygame.Surface(tinted.get_size(), pygame.SRCALPHA)
                tint_surface.fill((50, 120, 255, 70))
                tinted.blit(tint_surface, (0, 0))
                board.screen.blit(tinted, (self.rect.x, self.rect.y))

            else:
                # normal draw with no extra effect
                board.screen.blit(self.base_image, (self.rect.x, self.rect.y))

        except Exception as e:
            # fail silently so drawing doesn't crash the game
            try:
                board.screen.blit(self.base_image, (self.rect.x, self.rect.y))
            except:
                pass

        # draw score and lives
        try:
            board.screen.blit(self.score, (4 * board.border_width, board.screen_height - 2 * board.border_width))
            board.screen.blit(self.life, (board.screen_width - 24 * board.border_width - 50, board.screen_height - 2 * board.border_width))
        except:
            pass

        # draw hammer (if swinging)
        self.draw_hammer(board.screen)

        # --- Hammer cooldown display (moved left and up a bit so it doesn't clip) ---
        # new x-position: more to the left so it fits on smaller screens; y-position slightly above bottom
        cd_x = board.screen_width - 16 * board.border_width
        cd_y = board.screen_height - 5 * board.border_width

        if self.hammer_cooldown_frames > 0:
            seconds_left = max(1, int(self.hammer_cooldown_frames / 60))
            text = board.myFont.render(f"Hammer Cooldown: {seconds_left}s", True, (153, 87, 35))
        else:
            text = board.myFont.render("Hammer Ready! (F)", True, (0, 150, 0))
        board.screen.blit(text, (cd_x, cd_y))


class livingBeings:
    def __init__(self):
        self.player = Player("UMESH", board.border_width + 1, board.screen_height - 8 * board.border_width,
                             board.mario, 3 * board.border_width - 10, 3 * board.border_width - 10, 0)
        self.donkey = Donkey("DONKEY", board.border_width + 1, board.gap,
                             board.donkey, 4 * board.border_width, 4 * board.border_width, 0)
        self.donkey.movex = 3
        self.donkey1 = None
        if level.level > 1:
            self.donkey1 = Donkey("DONKEY", 200, 2 * board.gap,
                                  board.donkey, 4 * board.border_width, 4 * board.border_width, 0)
            self.donkey1.movex = 3
            board.allSprites.add(self.donkey1)

        self.princess = Player("PRINCESS", 120, board.border_width,
                               board.princess, 2 * board.border_width, 4 * board.border_width, 0)

        board.princessSprite.add(self.princess)
        board.allSprites.add(self.donkey)
        board.allSprites.add(self.princess)
        board.allSprites.add(self.player)
