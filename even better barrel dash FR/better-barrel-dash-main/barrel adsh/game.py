import pygame, sys, random, os
from pygame.locals import *

#modules
import level
import coin, fireball, person
from layout import *
from board import *

level.init()

LEADERBOARD_FILE = "leaderboard.txt"

# --- Helper functions for leaderboard ---
def load_leaderboard():
    if not os.path.exists(LEADERBOARD_FILE):
        return []
    with open(LEADERBOARD_FILE, "r") as f:
        lines = [line.strip().split(",") for line in f.readlines() if line.strip()]
    try:
        return sorted([(name, int(score)) for name, score in lines], key=lambda x: x[1], reverse=True)
    except:
        return []

def save_score(name, score):
    lb = load_leaderboard()
    lb.append((name, score))
    lb = sorted(lb, key=lambda x: x[1], reverse=True)[:10]  # keep top 10
    with open(LEADERBOARD_FILE, "w") as f:
        for n, s in lb:
            f.write(f"{n},{s}\n")

def show_leaderboard(screen, font):
    lb = load_leaderboard()
    title = font.render("🏆 LEADERBOARD 🏆", True, (153,87,35))
    screen.blit(title, (150, 80))

    if not lb:
        msg = font.render("No scores yet!", True, (53,40,31))
        screen.blit(msg, (220, 140))
        return

    start_y = 140
    for i, (name, score) in enumerate(lb[:10]):
        color = (255,0,0) if i < 3 else (53,40,31)
        text = font.render(f"{i+1}. {name} - {score}", True, color)
        screen.blit(text, (160, start_y + i * 32))

# --- Name input screen ---
def get_player_name(screen, font):
    name = ""
    typing = True
    while typing:
        for event in pygame.event.get():
            if event.type == QUIT:
                pygame.quit()
                sys.exit()
            if event.type == KEYDOWN:
                if event.key == K_RETURN and len(name) == 3:
                    typing = False
                elif event.key == K_BACKSPACE:
                    name = name[:-1]
                elif len(name) < 3 and event.unicode.isalpha():
                    name += event.unicode.upper()

        screen.fill((255,253,208))
        prompt = font.render("ENTER 3-LETTER NAME:", True, (153,87,35))
        screen.blit(prompt, (150, 250))
        text = font.render(name, True, (255,0,0))
        screen.blit(text, (280, 300))
        pygame.display.update()
    return name


# --- Main controller ---
def main():
    pygame.init()
    clock = pygame.time.Clock()
    start = False
    continue_screen = False
    show_leaderboard_screen = False

    secret_buffer = ""   # for invisible "heckermode" activation
    HECK_SECRET = "heckermode"

    game = Game()
    board = game.board
    coins = game.coins
    living_beings = game.living_beings
    player_score = 0

    while True:
        if not start and not continue_screen and not show_leaderboard_screen:
            # --- Start screen ---
            for event in pygame.event.get():
                if event.type == KEYDOWN and event.key == K_e:
                    start = True
                    board.game_over = False
                if event.type == KEYDOWN and event.key == K_l:
                    show_leaderboard_screen = True
                if event.type == QUIT or (event.type == KEYDOWN and event.key == K_q):
                    pygame.quit()
                    sys.exit()
                # capture secret letters invisibly
                if event.type == KEYDOWN and event.unicode:
                    secret_buffer += event.unicode.lower()
                    if HECK_SECRET in secret_buffer:
                        # enable heckermode for this player's instance
                        living_beings.player.heck_active = True
                        # reset buffer
                        secret_buffer = ""

            board.screen.fill(board.cream)
            game.drawStartScreen()
            pygame.display.update()

        elif show_leaderboard_screen:
            board.screen.fill(board.cream)
            show_leaderboard(board.screen, board.myFont)
            cont = board.myFont.render("PRESS 'E' TO GO BACK", True, board.dark_brown)
            board.screen.blit(cont, (120, 600))
            pygame.display.update()
            for event in pygame.event.get():
                if event.type == QUIT or (event.type == KEYDOWN and event.key == K_q):
                    pygame.quit()
                    sys.exit()
                if event.type == KEYDOWN and event.key == K_e:
                    show_leaderboard_screen = False
                if event.type == KEYDOWN and event.unicode:
                    secret_buffer += event.unicode.lower()
                    if HECK_SECRET in secret_buffer:
                        living_beings.player.heck_active = True
                        secret_buffer = ""

        elif continue_screen:
            # --- Continue screen after beating a level ---
            board.screen.fill(board.cream)
            continue_text = board.myFont.render("LEVEL COMPLETE!", True, board.font_color)
            board.screen.blit(continue_text, (200, 200))
            cont = board.myFont.render("PRESS 'E' TO CONTINUE", True, board.dark_brown)
            board.screen.blit(cont, (180, 260))
            lvl = board.myFont.render(f"Current Level: {level.level}", True, board.font_color)
            board.screen.blit(lvl, (240, 320))
            scr = board.myFont.render(f"Score: {living_beings.player.points}", True, board.red)
            board.screen.blit(scr, (240, 360))
            pygame.display.update()

            for event in pygame.event.get():
                if event.type == QUIT or (event.type == KEYDOWN and event.key == K_q):
                    pygame.quit()
                    sys.exit()
                if event.type == KEYDOWN and event.key == K_e:
                    # move to next level but keep score
                    continue_screen = False
                    start = True
                    game.emptyTheSprites()
                    game = Game()
                    board = game.board
                    coins = game.coins
                    living_beings = game.living_beings
                    living_beings.player.points = player_score
                if event.type == KEYDOWN and event.unicode:
                    secret_buffer += event.unicode.lower()
                    if HECK_SECRET in secret_buffer:
                        living_beings.player.heck_active = True
                        secret_buffer = ""

        elif board.game_over:
            # --- Game Over screen (only when lives exhausted) ---
            board.screen.fill(board.cream)
            over_text = board.myFont.render("GAME OVER", True, board.font_color)
            board.screen.blit(over_text, (220, 120))
            scr = board.myFont.render(f"FINAL SCORE: {living_beings.player.points}", True, board.red)
            board.screen.blit(scr, (200, 180))

            player_name = get_player_name(board.screen, board.myFont)
            save_score(player_name, living_beings.player.points)

            # show leaderboard in-game
            board.screen.fill(board.cream)
            show_leaderboard(board.screen, board.myFont)
            cont = board.myFont.render("PRESS 'R' TO RESTART OR 'Q' TO QUIT", True, board.dark_brown)
            board.screen.blit(cont, (80, 600))
            pygame.display.update()

            waiting = True
            while waiting:
                for event in pygame.event.get():
                    if event.type == QUIT or (event.type == KEYDOWN and event.key == K_q):
                        pygame.quit()
                        sys.exit()
                    if event.type == KEYDOWN and event.key == K_r:
                        waiting = False
                        game.emptyTheSprites()
                        board.game_over = False
                        start = False
                        level.level = 1
                        # reinitialize new game and preserve none of old state
                        game = Game()
                        board = game.board
                        coins = game.coins
                        living_beings = game.living_beings
                        player_score = 0
                        # reset heck flags
                        living_beings.player.heck_active = False
                        living_beings.player.heck_fly = False
                        living_beings.player.heck_god = False
                        continue_screen = False
                    if event.type == KEYDOWN and event.unicode:
                        secret_buffer += event.unicode.lower()
                        if HECK_SECRET in secret_buffer:
                            living_beings.player.heck_active = True
                            secret_buffer = ""

        else:
            # --- Actual gameplay ---
            game.makeFire()

            for event in pygame.event.get():
                if event.type == QUIT or (event.type == KEYDOWN and event.key == K_q):
                    pygame.quit()
                    sys.exit()

                elif event.type == pygame.KEYDOWN:
                    # movement keys
                    if event.key == pygame.K_a:
                        living_beings.player.changespeed(board.left)
                    elif event.key == pygame.K_d:
                        living_beings.player.changespeed(board.right)
                    elif event.key == pygame.K_w:
                        living_beings.player.changespeed(board.up)
                    elif event.key == pygame.K_s:
                        living_beings.player.changespeed(board.down)
                    elif event.key == pygame.K_SPACE:
                        # if heck_fly and is_flying, set upward velocity while key held
                        if living_beings.player.heck_fly and living_beings.player.is_flying:
                            living_beings.player.movey = -5
                            living_beings.player.flying_space_down = True
                        else:
                            living_beings.player.jump()

                    # hammer swing: F key
                    elif event.key == pygame.K_f:
                        living_beings.player.swing_hammer()

                    # secret heckermode toggles (only available after secret activated)
                    elif event.key == pygame.K_1 and living_beings.player.heck_active:
                        # toggle fly mode
                        living_beings.player.heck_fly = not living_beings.player.heck_fly
                        # if enabling flying, also set is_flying True
                        living_beings.player.is_flying = living_beings.player.heck_fly
                    elif event.key == pygame.K_2 and living_beings.player.heck_active:
                        # toggle god mode
                        living_beings.player.heck_god = not living_beings.player.heck_god
                        # set immune flag if god mode on
                        living_beings.player.immune = living_beings.player.heck_god
                        if living_beings.player.heck_god:
                            living_beings.player.immune_timer = 99999999
                    elif event.key == pygame.K_3 and living_beings.player.heck_active:
                        # spawn coin to the right of player
                        try:
                            # coin module used earlier; create one coin at player's right
                            nx = living_beings.player.rect.right + 20
                            ny = living_beings.player.rect.y
                            newcoin = coin.Coin("Coin", nx, ny, board.coin, 20, 20)
                            board.allCoins.add(newcoin)
                        except Exception as e:
                            pass

                    # view leaderboard quick during gameplay
                    elif event.key == pygame.K_l:
                        show_leaderboard_screen = True

                elif event.type == pygame.KEYUP:
                    # stop movement keys
                    if event.key == pygame.K_a:
                        living_beings.player.changespeed(board.lefti)
                    elif event.key == pygame.K_d:
                        living_beings.player.changespeed(board.righti)
                    elif event.key == pygame.K_w:
                        living_beings.player.movey = 0
                    elif event.key == pygame.K_s:
                        living_beings.player.movey = 0
                    elif event.key == pygame.K_SPACE:
                        # if flying, on release resume gravity behavior
                        if living_beings.player.heck_fly and living_beings.player.is_flying:
                            living_beings.player.flying_space_down = False
                            # small downward motion to simulate release
                            living_beings.player.movey = 1

                # capture secret letters invisibly (anywhere)
                if event.type == pygame.KEYDOWN and event.unicode:
                    secret_buffer += event.unicode.lower()
                    if HECK_SECRET in secret_buffer:
                        living_beings.player.heck_active = True
                        secret_buffer = ""

            # handle flying while key is held
            if living_beings.player.heck_fly and living_beings.player.is_flying and living_beings.player.flying_space_down:
                # keep upward velocity while space held
                living_beings.player.movey = -5

            board.screen.fill(board.cream)
            living_beings.player.handle_keys()
            living_beings.donkey.handle_keys()

            if living_beings.donkey1:
                living_beings.donkey1.handle_keys()

            for fireb in list(board.allFireballs):
                try:
                    fireb.handle_keys()
                except:
                    pass

            if not living_beings.player.lives:
                # only trigger game over when lives exhausted
                level.level = 1
                board.game_over = True

            if pygame.sprite.collide_rect(living_beings.player, living_beings.princess):
                # Level complete - do not reset player's points or lives
                player_score = living_beings.player.points
                level.level += 1
                continue_screen = True
                start = False

            living_beings.player.draw()

            # display heckermode status & controls if active
            if living_beings.player.heck_active:
                hm_text = board.myFont.render("HECKERMODE ACTIVE", True, (180,0,180))
                board.screen.blit(hm_text, (board.screen_width - 14*board.border_width, board.border_width))
                hm_controls = [
                    "1 - Toggle Fly (hold SPACE to ascend)",
                    "2 - Toggle God Mode",
                    "3 - Spawn coin to your right"
                ]
                for i, t in enumerate(hm_controls):
                    board.screen.blit(board.myFont.render(t, True, (153,87,35)), (board.screen_width - 14*board.border_width, board.border_width + (i+1)*20))

            # visual: if god mode, highlight player pink by overlay (done inside player.draw by immune/god)
            if living_beings.player.heck_god:
                # small indicator
                gm = board.myFont.render("GOD", True, (255,105,180))
                board.screen.blit(gm, (board.screen_width - 9*board.border_width, 40))

            board.allSprites.draw(board.screen)
            board.allbStairs.draw(board.screen)
            board.allCoins.draw(board.screen)
            board.allPowerUps.draw(board.screen)
            levelno = board.myFont.render(f"Level : {level.level}", True, board.font_color)
            board.screen.blit(levelno, (board.screen_width -9*board.border_width , board.screen_height - 2*board.border_width))

            # draw hammer cooldown is handled inside player.draw

            clock.tick(60)
            pygame.display.update()


if __name__ == "__main__":
    main()
