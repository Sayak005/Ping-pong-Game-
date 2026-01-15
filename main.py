import pygame
from pygame import gfxdraw
import sys
import random

pygame.init()
pygame.mixer.init()

pygame.display.set_caption("Advanced Pong")

MENU = "menu"
OPTIONS = "options"
NAME_INPUT = "name_input"
COUNTDOWN = "countdown" 
PLAYING = "playing"
PAUSED = "paused"
WINNER = "winner"


screen = pygame.display.set_mode((1280, 720), pygame.FULLSCREEN)
screen_width, screen_height = screen.get_size()
clock = pygame.time.Clock()


bg_color = pygame.Color("#001219")
prop_color = pygame.Color("#fefae0")
btn_color = pygame.Color("#005f73")
btn_hover = pygame.Color("#0a9396")


font_big = pygame.font.SysFont("Consolas", 60)
font_mid = pygame.font.SysFont("Consolas", 40)
font_small = pygame.font.SysFont("Consolas", 30)


bg_image = pygame.image.load("assets/main_menu.png").convert()
bg_image = pygame.transform.scale(bg_image, (screen_width, screen_height))


menu_music = "audio/silly cat.mp4"
pygame.mixer.music.load(menu_music)
pygame.mixer.music.set_volume(0.5)
pygame.mixer.music.play(-1)

music_on = True

hit_sound = pygame.mixer.Sound("audio/hit.mp3")
point_sound = pygame.mixer.Sound("audio/point gain.wav")
wall_sound = pygame.mixer.Sound("audio/wall_hit.wav")
wall_sound.set_volume(0.2)


class Button:
    def __init__(self, text, x, y, w, h):
        self.rect = pygame.Rect(x, y, w, h)
        self.text = text

    def draw(self):
        color = btn_hover if self.rect.collidepoint(pygame.mouse.get_pos()) else btn_color
        pygame.draw.rect(screen, color, self.rect, border_radius=12)
        txt = font_mid.render(self.text, True, prop_color)
        screen.blit(txt, txt.get_rect(center=self.rect.center))

    def clicked(self, event):
        return event.type == pygame.MOUSEBUTTONDOWN and event.button == 1 and self.rect.collidepoint(event.pos)


game_state = MENU

player1_name = ""
player2_name = ""
active_input = 1

max_score = 5
winner_name = ""

ball_radius = 15
paddle_w, paddle_h = 10, 150
player_speed = 10
ball_speed_x = 8
ball_speed_y = 8

def reset_game():
    global ball, player1, player2, ball_speed_x, ball_speed_y
    global p1_score, p2_score

    ball = pygame.Rect(screen_width//2 - 15, screen_height//2 - 15, 30, 30)
    player1 = pygame.Rect(20, screen_height//2 - paddle_h//2, paddle_w, paddle_h)
    player2 = pygame.Rect(screen_width - 30, screen_height//2 - paddle_h//2, paddle_w, paddle_h)

    ball_speed_x = random.choice([-8, 8])
    ball_speed_y = random.choice([-8, 8])

    p1_score = 0
    p2_score = 0

reset_game()
p1_delta = p2_delta = 0


def center_button(text, y):
    return Button(text, screen_width//2 - 150, y, 300, 80)

play_btn = center_button("Play", 300)
opt_btn = center_button("Options", 400)
exit_btn = center_button("Exit", 500)

music_btn = center_button("Music: ON", 450)
back_btn = center_button("Back", 550)

resume_btn = center_button("Resume", 250)
restart_btn = center_button("Restart", 340)
menu_btn = center_button("Main Menu", 430)
exit_game_btn = center_button("Exit Game", 520)


countdown_start = 0   


while True:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()

        if game_state == MENU:
            if play_btn.clicked(event):
                game_state = NAME_INPUT
            if opt_btn.clicked(event):
                game_state = OPTIONS
            if exit_btn.clicked(event):
                pygame.quit()
                sys.exit()

        elif game_state == OPTIONS:
            if music_btn.clicked(event):
                music_on = not music_on
                if music_on:
                    pygame.mixer.music.set_volume(0.5)
                    music_btn.text = "Music: ON"
                else:
                    pygame.mixer.music.set_volume(0)
                    music_btn.text = "Music: OFF"

            if back_btn.clicked(event):
                game_state = MENU

        elif game_state == NAME_INPUT:
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_BACKSPACE:
                    if active_input == 1:
                        player1_name = player1_name[:-1]
                    else:
                        player2_name = player2_name[:-1]

                elif event.key == pygame.K_RETURN:
                    if active_input == 1:
                        active_input = 2
                    else:
                        reset_game()
                        countdown_start = pygame.time.get_ticks()  
                        game_state = COUNTDOWN                    
                else:
                    if active_input == 1:
                        player1_name += event.unicode
                    else:
                        player2_name += event.unicode

                if event.key == pygame.K_LEFT:
                    max_score = max(1, max_score - 1)
                if event.key == pygame.K_RIGHT:
                    max_score = min(15, max_score + 1)

        elif game_state == PLAYING:
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    game_state = PAUSED
                if event.key == pygame.K_w:
                    p1_delta = -player_speed
                if event.key == pygame.K_s:
                    p1_delta = player_speed
                if event.key == pygame.K_UP:
                    p2_delta = -player_speed
                if event.key == pygame.K_DOWN:
                    p2_delta = player_speed

            if event.type == pygame.KEYUP:
                if event.key in (pygame.K_w, pygame.K_s):
                    p1_delta = 0
                if event.key in (pygame.K_UP, pygame.K_DOWN):
                    p2_delta = 0

        elif game_state == PAUSED:
            if resume_btn.clicked(event):
                game_state = PLAYING
            if restart_btn.clicked(event):
                reset_game()
                game_state = PLAYING
            if menu_btn.clicked(event):
                game_state = MENU
            if exit_game_btn.clicked(event):
                pygame.quit()
                sys.exit()

        elif game_state == WINNER:
            if restart_btn.clicked(event):
                reset_game()
                game_state = PLAYING
            if menu_btn.clicked(event):
                game_state = MENU
            if exit_game_btn.clicked(event):
                pygame.quit()
                sys.exit()


    if game_state == COUNTDOWN:   
        if (pygame.time.get_ticks() - countdown_start) // 1000 >= 4:
            game_state = PLAYING


    if game_state == PLAYING:
        ball.x += ball_speed_x
        ball.y += ball_speed_y

        player1.y += p1_delta
        player2.y += p2_delta

        player1.clamp_ip(screen.get_rect())
        player2.clamp_ip(screen.get_rect())

        if ball.top <= 0 or ball.bottom >= screen_height:
            ball_speed_y *= -1
            wall_sound.play()

        if ball.left <= 0:
            p2_score += 1
            point_sound.play()
            ball.center = (screen_width//2, screen_height//2)

        if ball.right >= screen_width:
            p1_score += 1
            point_sound.play()
            ball.center = (screen_width//2, screen_height//2)

        if ball.colliderect(player1) or ball.colliderect(player2):
            ball_speed_x *= -1
            hit_sound.play()

        if p1_score == max_score or p2_score == max_score:
            winner_name = player1_name if p1_score > p2_score else player2_name
            game_state = WINNER


    screen.fill(bg_color)

    if game_state == MENU:
        screen.blit(bg_image, (0, 0))
        play_btn.draw()
        opt_btn.draw()
        exit_btn.draw()

    elif game_state == OPTIONS:
        title = font_mid.render("OPTIONS", True, prop_color)
        screen.blit(title, title.get_rect(center=(screen_width//2, 150)))
        music_btn.draw()
        back_btn.draw()

    elif game_state == NAME_INPUT:
        title = font_mid.render("ENTER PLAYER NAMES", True, prop_color)
        screen.blit(title, title.get_rect(center=(screen_width//2, 120)))

        p1 = font_small.render(f"Player 1: {player1_name}", True, prop_color)
        p2 = font_small.render(f"Player 2: {player2_name}", True, prop_color)
        score = font_small.render(f"Max Score: {max_score} (← →)", True, prop_color)

        screen.blit(p1, (screen_width//2 - 300, 250))
        screen.blit(p2, (screen_width//2 - 300, 320))
        screen.blit(score, (screen_width//2 - 300, 390))

    elif game_state == COUNTDOWN:   # <-- ADDED DRAW
        elapsed = (pygame.time.get_ticks() - countdown_start) // 1000
        countdown_text = ["1", "2", "3", "READY!"]
        if elapsed < 4:
            text = font_big.render(countdown_text[elapsed], True, prop_color)
            screen.blit(text, text.get_rect(center=(screen_width//2, screen_height//2)))

    elif game_state == PLAYING:
        pygame.draw.rect(screen, prop_color, player1)
        pygame.draw.rect(screen, prop_color, player2)
        gfxdraw.filled_circle(screen, ball.centerx, ball.centery, ball_radius, prop_color)
        pygame.draw.aaline(screen, prop_color, (screen_width//2, 0), (screen_width//2, screen_height))
        gfxdraw.aacircle(screen, screen_width//2, screen_height//2, 100, prop_color)

        s1 = font_small.render(f"{player1_name}: {p1_score}", True, prop_color)
        s2 = font_small.render(f"{player2_name}: {p2_score}", True, prop_color)
        screen.blit(s1, (50, 30))
        screen.blit(s2, (screen_width - 250, 30))

    elif game_state == PAUSED:
        overlay = pygame.Surface((screen_width, screen_height))
        overlay.set_alpha(180)
        overlay.fill((0, 0, 0))
        screen.blit(overlay, (0, 0))

        resume_btn.draw()
        restart_btn.draw()
        menu_btn.draw()
        exit_game_btn.draw()

    elif game_state == WINNER:
        txt = font_big.render(f"{winner_name} WINS!", True, prop_color)
        screen.blit(txt, txt.get_rect(center=(screen_width//2, 200)))
        restart_btn.draw()
        menu_btn.draw()
        exit_game_btn.draw()

    pygame.display.update()
    clock.tick(60)
