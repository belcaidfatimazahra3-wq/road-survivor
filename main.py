import pygame
import random
import sys

# --- 1. INITIALISATION ---
pygame.init()
WIDTH, HEIGHT = 450, 700 
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Road Survivor")
clock = pygame.time.Clock()

# --- 2. COULEURS ET THÈMES ---
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
DARK_BG = (10, 10, 15)
RED_ENEMY = (255, 50, 50)

THEMES = {
    "CYAN": (0, 255, 255), 
    "PINK": (255, 0, 150), 
    "GOLD": (255, 215, 0), 
    "LIME": (50, 255, 50), 
    "PURPLE": (180, 0, 255)
}
theme_keys = list(THEMES.keys())
current_theme_idx = 0

# --- 3. POLICES ---
try:
    font_s = pygame.font.SysFont("Verdana", 16, bold=True)
    font_m = pygame.font.SysFont("Verdana", 24, bold=True)
    font_l = pygame.font.SysFont("Verdana", 45, bold=True)
except:
    font_s = pygame.font.SysFont("Arial", 16, bold=True)
    font_m = pygame.font.SysFont("Arial", 24, bold=True)
    font_l = pygame.font.SysFont("Arial", 45, bold=True)

# --- 4. VARIABLES DE JEU ---
score = 0
game_state = "PLAYING" # PLAYING, PAUSED, GAMEOVER
turbo_mode = False

road_x, road_w = 40, WIDTH - 80
car_w, car_h = 45, 85
player_rect = pygame.Rect(WIDTH//2 - car_w//2, HEIGHT - 220, car_w, car_h)
enemies = []

# --- 5. RECTANGLES DES BOUTONS (INTERFACE) ---
pause_btn_rect = pygame.Rect(WIDTH - 60, 20, 45, 45)
left_arrow_rect = pygame.Rect(40, HEIGHT - 110, 110, 80)
right_arrow_rect = pygame.Rect(WIDTH - 150, HEIGHT - 110, 110, 80)

# Options du menu Pause
menu_options = [pygame.Rect(75, 220 + (i * 65), 300, 50) for i in range(5)]
labels = ["CHANGE COLOR", "SPEED: NORMAL", "STYLE: ROUND", "FX: ON", "RESTART GAME"]

def reset_game():
    global score, enemies, game_state
    score = 0
    enemies = []
    game_state = "PLAYING"
    player_rect.centerx = WIDTH // 2

# --- 6. BOUCLE PRINCIPALE ---
while True:
    main_color = THEMES[theme_keys[current_theme_idx]]
    screen.fill(DARK_BG) 
    
    # Dessin de la Route
    pygame.draw.rect(screen, (30, 30, 40), (road_x, 0, road_w, HEIGHT))
    pygame.draw.line(screen, main_color, (road_x, 0), (road_x, HEIGHT), 3)
    pygame.draw.line(screen, main_color, (road_x + road_w, 0), (road_x + road_w, HEIGHT), 3)

    # --- GESTION DES ÉVÉNEMENTS ---
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()
        
        if event.type == pygame.MOUSEBUTTONDOWN:
            # Clic sur PAUSE
            if pause_btn_rect.collidepoint(event.pos) and game_state == "PLAYING":
                game_state = "PAUSED"
            
            # Clic sur les FLÈCHES (pendant le jeu)
            elif game_state == "PLAYING":
                if left_arrow_rect.collidepoint(event.pos):
                    player_rect.x -= road_w // 3
                elif right_arrow_rect.collidepoint(event.pos):
                    player_rect.x += road_w // 3
            
            # Clic dans le MENU PAUSE
            elif game_state == "PAUSED":
                option_clicked = False
                for i, rect in enumerate(menu_options):
                    if rect.collidepoint(event.pos):
                        option_clicked = True
                        if i == 0: # Changer couleur
                            current_theme_idx = (current_theme_idx + 1) % len(theme_keys)
                        elif i == 1: # Vitesse
                            turbo_mode = not turbo_mode
                            labels[1] = "SPEED: TURBO" if turbo_mode else "SPEED: NORMAL"
                        elif i == 4: # Restart
                            reset_game()
                
                # Si on clique hors des boutons, on reprend
                if not option_clicked:
                    game_state = "PLAYING"
            
            # Clic pour rejouer après CRASH
            elif game_state == "GAMEOVER":
                reset_game()

    # --- LOGIQUE DU JEU ---
    if game_state == "PLAYING":
        # Empêcher de sortir de la route
        if player_rect.left < road_x: player_rect.left = road_x + 5
        if player_rect.right > road_x + road_w: player_rect.right = road_x + road_w - 5

        # Apparition des ennemis
        spawn_rate = 18 if turbo_mode else 28
        if random.randint(1, spawn_rate) == 1:
            lane = random.randint(0, 2)
            ex = road_x + (lane * (road_w // 3)) + (road_w // 6 - car_w // 2)
            enemies.append(pygame.Rect(ex, -car_h, car_w, car_h))

        # Mouvement des ennemis
        speed = 12 if turbo_mode else 7
        for en in enemies[:]:
            en.y += speed + (score // 15)
            if en.colliderect(player_rect):
                game_state = "GAMEOVER"
            if en.y > HEIGHT:
                enemies.remove(en)
                score += 1

    # --- AFFICHAGE GRAPHIQUE ---
    # Dessin des voitures (Joueur & Ennemis)
    pygame.draw.rect(screen, main_color, player_rect, 0, 12)
    pygame.draw.rect(screen, WHITE, player_rect, 2, 12)
    for en in enemies:
        pygame.draw.rect(screen, RED_ENEMY, en, 0, 12)
        pygame.draw.rect(screen, WHITE, en, 1, 12)

    # Dessin des Flèches de contrôle
    for rect, label in [(left_arrow_rect, "<"), (right_arrow_rect, ">")]:
        pygame.draw.rect(screen, (40, 40, 55), rect, 0, 15)
        pygame.draw.rect(screen, main_color, rect, 2, 15)
        arr_txt = font_l.render(label, True, WHITE)
        screen.blit(arr_txt, (rect.centerx - arr_txt.get_width()//2, rect.centery - arr_txt.get_height()//2))

    # UI Score & Pause
    screen.blit(font_m.render(str(score), True, main_color), (25, 25))
    pygame.draw.rect(screen, (40, 40, 55), pause_btn_rect, 0, 10)
    pygame.draw.rect(screen, WHITE, (WIDTH-48, 30, 4, 25), 0, 2)
    pygame.draw.rect(screen, WHITE, (WIDTH-38, 30, 4, 25), 0, 2)

    # Overlay PAUSE
    if game_state == "PAUSED":
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 200))
        screen.blit(overlay, (0, 0))
        
        pause_title = font_l.render("PAUSE MENU", True, main_color)
        screen.blit(pause_title, (WIDTH//2 - pause_title.get_width()//2, 120))

        for i, rect in enumerate(menu_options):
            pygame.draw.rect(screen, (30, 30, 45), rect, 0, 12)
            pygame.draw.rect(screen, main_color, rect, 2, 12)
            txt = font_s.render(labels[i], True, WHITE)
            screen.blit(txt, (rect.centerx - txt.get_width()//2, rect.centery - txt.get_height()//2))

    # Overlay GAMEOVER
    elif game_state == "GAMEOVER":
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((20, 0, 0, 220))
        screen.blit(overlay, (0, 0))
        msg = font_l.render("CRASHED", True, RED_ENEMY)
        res = font_s.render(f"SCORE: {score} - TAP TO RESTART", True, WHITE)
        screen.blit(msg, (WIDTH//2 - msg.get_width()//2, HEIGHT//3))
        screen.blit(res, (WIDTH//2 - res.get_width()//2, HEIGHT//2))

    pygame.display.flip()
    clock.tick(60)