import pygame
import os
import random
from sys import exit

print("setup started")
pygame.init()
window = pygame.display.set_mode((576, 324))
print("setup end")

WIN_WIDTH = 576
WIN_HEIGHT = 324

game_state = "MENU"

pygame.mixer.init()


class ScoreManager:
    def __init__(self):
        self.filepath = "highscore.txt"
        self.high_score = self.load_score()

    def load_score(self):
        if os.path.exists(self.filepath):
            with open(self.filepath, "r") as file:
                try:
                    return int(file.read())
                except ValueError:
                    return 0
        return 0

    def save_score(self, score):
        if score > self.high_score:
            self.high_score = score
            with open(self.filepath, "w") as file:
                file.write(str(self.high_score))


score_manager = ScoreManager()


class Star:
    def __init__(self):
        self.x = random.randint(0, WIN_WIDTH)
        self.y = random.randint(0, WIN_HEIGHT)
        self.size = random.randint(1, 3)
        self.speed = random.randint(1, 3)
        self.brightness = random.randint(100, 255)

    def move(self):
        self.x -= self.speed
        if self.x < 0:
            self.x = WIN_WIDTH
            self.y = random.randint(0, WIN_HEIGHT)

    def draw(self, window):
        pygame.draw.circle(window, (self.brightness, self.brightness, self.brightness), (self.x, self.y), self.size)


class StarField:
    def __init__(self, num_stars=100):
        self.stars = [Star() for _ in range(num_stars)]

    def update(self):
        for star in self.stars:
            star.move()

    def draw(self, window):
        for star in self.stars:
            star.draw(window)


class Menu:
    def __init__(self, window):
        self.window = window
        try:
            self.surf = pygame.image.load('./asset/MenuBg.png')
        except:
            self.surf = pygame.Surface((WIN_WIDTH, WIN_HEIGHT))
            self.surf.fill((20, 20, 30))
        self.rect = self.surf.get_rect(left=0, top=0)
        self.options = ["Novo Jogo", "Pontuação", "Sair"]
        self.selected_index = 0

        # música do menu
        try:
            pygame.mixer.music.load('./asset/cave_rave.mp3')
            pygame.mixer.music.set_volume(0.5)
        except:
            print("Arquivo de música não encontrado: cave_rave.mp3")

    def menu_text(self, text_size, text, text_color, text_center_pos):
        text_font = pygame.font.SysFont("Lucida Sans Typewriter", text_size)
        text_surf = text_font.render(text, True, text_color).convert_alpha()
        text_rect = text_surf.get_rect(center=text_center_pos)
        self.window.blit(text_surf, text_rect)

    def play_music(self):
        try:
            pygame.mixer.music.play(-1)
        except:
            pass

    def stop_music(self):
        pygame.mixer.music.stop()

    def run(self):
        self.window.blit(self.surf, self.rect)
        self.menu_text(45, "Tensei Impact Space", (255, 128, 0), (WIN_WIDTH / 2, 70))

        for i, option in enumerate(self.options):
            if i == self.selected_index:
                color = (255, 128, 0)
            else:
                color = (255, 255, 255)
            self.menu_text(40, option, color, (WIN_WIDTH / 2, 140 + i * 50))

        # Instruções de controle
        control_font = pygame.font.SysFont("Lucida Sans Typewriter", 14)
        controls = [
            "MOVIMENTAÇÃO: SETAS ↑↓ ou W/S",
            "ATIRAR: ENTER",
            "PAUSAR: ESC"
        ]
        for i, text in enumerate(controls):
            txt_surf = control_font.render(text, True, (200, 200, 200))
            txt_rect = txt_surf.get_rect(center=(WIN_WIDTH / 2, 280 + i * 20))
            self.window.blit(txt_surf, txt_rect)


class Player:
    def __init__(self, window):
        self.window = window
        try:
            self.surf = pygame.image.load('./asset/my.png').convert_alpha()
            self.surf = pygame.transform.scale(self.surf, (50, 50))
            self.surf = pygame.transform.rotate(self.surf, -90)
        except:
            self.surf = pygame.Surface((40, 30), pygame.SRCALPHA)
            pygame.draw.polygon(self.surf, (0, 128, 255), [(0, 0), (40, 15), (0, 30)])

        self.rect = self.surf.get_rect()
        self.rect.left = 10
        self.rect.centery = WIN_HEIGHT // 2
        self.speed = 4
        self.score = 0
        self.last_shot_time = 0
        self.shoot_delay = 300
        self.power_up_active = False

    def move(self, direction):
        if direction == "up" and self.rect.top > 0:
            self.rect.y -= self.speed
        if direction == "down" and self.rect.bottom < WIN_HEIGHT:
            self.rect.y += self.speed

    def can_shoot(self, current_time):
        if self.power_up_active:
            return True
        if current_time - self.last_shot_time > self.shoot_delay:
            self.last_shot_time = current_time
            return True
        return False

    def draw(self):
        self.window.blit(self.surf, self.rect)


class Laser:
    def __init__(self, x, y):
        self.rect = pygame.Rect(x, y - 6, 12, 12)
        self.speed = 7
        self.frame = 0
        self.animation_speed = 0.2

        try:
            self.sprites = [
                pygame.image.load(f'./asset/Engine_exhaust{i}_.png').convert_alpha()
                for i in range(1, 4)
            ]
            for i in range(len(self.sprites)):
                self.sprites[i] = pygame.transform.scale(self.sprites[i], (15, 15))
                self.sprites[i] = pygame.transform.rotate(self.sprites[i], -90)
            self.current_sprite = self.sprites[0]
        except:
            self.sprites = []
            self.current_sprite = None

    def move(self):
        self.rect.x += self.speed
        self.frame += self.animation_speed
        if self.sprites and int(self.frame) >= len(self.sprites):
            self.frame = 0
        if self.sprites:
            self.current_sprite = self.sprites[int(self.frame)]

    def draw(self, window):
        if self.current_sprite:
            window.blit(self.current_sprite, self.rect)
        else:
            pygame.draw.ellipse(window, (255, 100, 0), self.rect)


class Enemy:
    def __init__(self, is_intense_wave=False):
        try:
            self.surf = pygame.image.load('./asset/Inim.png').convert_alpha()
            self.surf = pygame.transform.scale(self.surf, (45, 40))
            self.surf = pygame.transform.rotate(self.surf, 90)
        except:
            size = (25, 20) if is_intense_wave else (35, 30)
            self.surf = pygame.Surface(size, pygame.SRCALPHA)
            pygame.draw.rect(self.surf, (255, 50, 50), (0, 0, size[0], size[1]))

        self.rect = self.surf.get_rect()
        self.rect.x = WIN_WIDTH + random.randint(10, 100)
        self.rect.y = random.randint(10, WIN_HEIGHT - 40)
        self.speed = random.randint(4, 6) if is_intense_wave else random.randint(2, 4)

    def move(self):
        self.rect.x -= self.speed

    def draw(self, window):
        window.blit(self.surf, self.rect)


class Boss:
    def __init__(self):
        try:
            self.surf = pygame.image.load('./asset/Chef.png').convert_alpha()
            self.surf = pygame.transform.scale(self.surf, (100, 100))
            self.surf = pygame.transform.rotate(self.surf, 90)
        except:
            self.surf = pygame.Surface((80, 80), pygame.SRCALPHA)
            self.surf.fill((128, 0, 128))

        self.rect = self.surf.get_rect()
        self.rect.x = WIN_WIDTH + 20
        self.rect.centery = WIN_HEIGHT // 2
        self.speed_x = 0.6
        self.speed_y = 1.5
        self.hp = 10
        self.direction_y = 1

    def move(self):
        self.rect.x -= self.speed_x

        self.rect.y += self.direction_y * self.speed_y
        if self.rect.top <= 10 or self.rect.bottom >= WIN_HEIGHT - 10:
            self.direction_y *= -1

    def draw(self, window):
        window.blit(self.surf, self.rect)


def reset_game():
    global player, lasers, enemies, boss, start_time, enemy_spawn_cooldown, boss_spawned, intense_wave_active, intense_wave_start, penalty_wave_active, penalty_wave_start, boss_passed, star_field
    player = Player(window)
    lasers = []
    enemies = []
    boss = None
    start_time = pygame.time.get_ticks()
    enemy_spawn_cooldown = 1500
    boss_spawned = False
    intense_wave_active = False
    intense_wave_start = 0
    penalty_wave_active = False
    penalty_wave_start = 0
    boss_passed = False
    star_field = StarField(80)


def play_combat_music():
    try:
        pygame.mixer.music.load('./asset/comb.ogg')
        pygame.mixer.music.set_volume(0.5)
        pygame.mixer.music.play(-1)
    except:
        print("Arquivo de música de combate não encontrado: comb.ogg")


clock = pygame.time.Clock()
menu = Menu(window)
reset_game()

last_spawn_time = 0

menu.play_music()

while True:
    clock.tick(60)
    current_time = pygame.time.get_ticks()

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            exit()

        if game_state == "MENU":
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_UP or event.key == pygame.K_w:
                    menu.selected_index = (menu.selected_index - 1) % len(menu.options)
                elif event.key == pygame.K_DOWN or event.key == pygame.K_s:
                    menu.selected_index = (menu.selected_index + 1) % len(menu.options)
                elif event.key == pygame.K_RETURN:
                    if menu.options[menu.selected_index] == "Novo Jogo":
                        reset_game()
                        game_state = "GAME"
                        menu.stop_music()
                        play_combat_music()
                    elif menu.options[menu.selected_index] == "Pontuação":
                        game_state = "SCORE"
                    elif menu.options[menu.selected_index] == "Sair":
                        pygame.quit()
                        exit()

        elif game_state == "GAME":
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    game_state = "PAUSE"
                if event.key == pygame.K_RETURN:
                    if player.can_shoot(current_time):
                        lasers.append(Laser(player.rect.right, player.rect.centery))

        elif game_state == "PAUSE":
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    game_state = "GAME"
                elif event.key == pygame.K_RETURN:
                    score_manager.save_score(player.score)
                    game_state = "MENU"
                    menu.play_music()

        elif game_state == "GAME_OVER":
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE or event.key == pygame.K_RETURN:
                    game_state = "MENU"
                    menu.play_music()

        elif game_state == "SCORE":
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE or event.key == pygame.K_RETURN:
                    game_state = "MENU"

    if game_state == "GAME":
        keys = pygame.key.get_pressed()
        if keys[pygame.K_UP] or keys[pygame.K_w]:
            player.move("up")
        if keys[pygame.K_DOWN] or keys[pygame.K_s]:
            player.move("down")

        play_duration = current_time - start_time

        star_field.update()

        if not penalty_wave_active:
            if intense_wave_active:
                enemy_spawn_cooldown = 300
                if current_time - intense_wave_start > 30000:
                    reset_game()
                    play_duration = 0
            else:
                if play_duration > 30000 and play_duration <= 40000:
                    player.power_up_active = True
                else:
                    player.power_up_active = False

                if play_duration > 30000 and play_duration < 60000:
                    enemy_spawn_cooldown = 800

                if play_duration >= 60000 and not boss_spawned and not boss_passed:
                    boss = Boss()
                    boss_spawned = True
                    enemies.clear()

        if boss is not None:
            boss.move()

            if player.rect.colliderect(boss.rect):
                boss_passed = True
                penalty_wave_active = True
                penalty_wave_start = pygame.time.get_ticks()
                boss = None
                enemies.clear()
                lasers.clear()

            if boss is not None and boss.rect.right < 0:
                boss_passed = True
                penalty_wave_active = True
                penalty_wave_start = pygame.time.get_ticks()
                boss = None
                enemies.clear()
                lasers.clear()

        if penalty_wave_active:
            if current_time - penalty_wave_start < 20000:
                enemy_spawn_cooldown = 200
                if current_time - last_spawn_time > enemy_spawn_cooldown:
                    num_enemies = random.randint(2, 4)
                    for _ in range(num_enemies):
                        enemies.append(Enemy(is_intense_wave=True))
                    last_spawn_time = current_time
            else:
                penalty_wave_active = False
                game_state = "GAME_OVER"

        elif boss is None and not penalty_wave_active:
            if current_time - last_spawn_time > enemy_spawn_cooldown:
                enemies.append(Enemy(is_intense_wave=intense_wave_active))
                last_spawn_time = current_time

        for laser in lasers[:]:
            laser.move()
            if laser.rect.left > WIN_WIDTH:
                lasers.remove(laser)

        for enemy in enemies[:]:
            enemy.move()

            if enemy.rect.right < 0:
                enemies.remove(enemy)
                continue

            if player.rect.colliderect(enemy.rect):
                score_manager.save_score(player.score)
                game_state = "GAME_OVER"

            for laser in lasers[:]:
                if laser.rect.colliderect(enemy.rect):
                    if laser in lasers:
                        lasers.remove(laser)
                    if enemy in enemies:
                        enemies.remove(enemy)
                    player.score += 1
                    break

        if boss is not None:
            for laser in lasers[:]:
                if laser.rect.colliderect(boss.rect):
                    lasers.remove(laser)
                    boss.hp -= 1
                    if boss.hp <= 0:
                        player.score += 10
                        boss = None
                        intense_wave_active = True
                        intense_wave_start = pygame.time.get_ticks()
                    break

    if game_state == "MENU":
        menu.run()

    elif game_state == "GAME":
        window.fill((0, 0, 0))

        star_field.draw(window)

        player.draw()

        for laser in lasers:
            laser.draw(window)
        for enemy in enemies:
            enemy.draw(window)

        if boss is not None:
            boss.draw(window)
            pygame.draw.rect(window, (100, 100, 100), (WIN_WIDTH // 2 - 100, 10, 200, 15))
            pygame.draw.rect(window, (255, 0, 0), (WIN_WIDTH // 2 - 100, 10, boss.hp * 20, 15))

        font_score = pygame.font.SysFont("Lucida Sans Typewriter", 20)
        txt_score = font_score.render(f"Pontos: {player.score}", True, (255, 255, 255))
        window.blit(txt_score, (10, 10))

        # Controles durante o jogo
        controls_font = pygame.font.SysFont("Lucida Sans Typewriter", 12)
        controls_text = "↑↓/W/S: Mover | ENTER: Atirar | ESC: Pausar"
        txt_controls = controls_font.render(controls_text, True, (200, 200, 200))
        window.blit(txt_controls, (WIN_WIDTH // 2 - txt_controls.get_width() // 2, WIN_HEIGHT - 20))

        if player.power_up_active:
            font_power = pygame.font.SysFont("Lucida Sans Typewriter", 20)
            txt_power = font_power.render("PODER EXTRA!", True, (0, 255, 255))
            window.blit(txt_power, (10, 35))

        if intense_wave_active:
            font_wave = pygame.font.SysFont("Lucida Sans Typewriter", 22)
            txt_wave = font_wave.render("ONDA INTENSA!", True, (255, 50, 50))
            window.blit(txt_wave, (WIN_WIDTH // 2 - 70, 30))

        if penalty_wave_active:
            font_penalty = pygame.font.SysFont("Lucida Sans Typewriter", 22)
            txt_penalty = font_penalty.render("PENALIDADE: ONDA INFERNAL!", True, (255, 0, 0))
            window.blit(txt_penalty, (WIN_WIDTH // 2 - 130, 55))

    elif game_state == "PAUSE":
        window.fill((50, 50, 50))
        font_pause = pygame.font.SysFont("Lucida Sans Typewriter", 40)
        txt_pause = font_pause.render("JOGO PAUSADO", True, (255, 255, 255))
        txt_sub = pygame.font.SysFont("Lucida Sans Typewriter", 20).render("ESC para Continuar | ENTER para Menu", True,
                                                                           (255, 128, 0))
        window.blit(txt_pause, txt_pause.get_rect(center=(WIN_WIDTH / 2, WIN_HEIGHT / 2 - 20)))
        window.blit(txt_sub, txt_sub.get_rect(center=(WIN_WIDTH / 2, WIN_HEIGHT / 2 + 30)))

    elif game_state == "GAME_OVER":
        window.fill((30, 0, 0))
        font_go = pygame.font.SysFont("Lucida Sans Typewriter", 50)
        txt_go = font_go.render("FIM DE JOGO", True, (255, 0, 0))
        txt_points = pygame.font.SysFont("Lucida Sans Typewriter", 25).render(f"Você fez {player.score} pontos!", True,
                                                                              (255, 255, 255))
        txt_back = pygame.font.SysFont("Lucida Sans Typewriter", 20).render("Pressione ENTER para voltar ao menu", True,
                                                                            (255, 128, 0))
        window.blit(txt_go, txt_go.get_rect(center=(WIN_WIDTH / 2, WIN_HEIGHT / 2 - 40)))
        window.blit(txt_points, txt_points.get_rect(center=(WIN_WIDTH / 2, WIN_HEIGHT / 2 + 15)))
        window.blit(txt_back, txt_back.get_rect(center=(WIN_WIDTH / 2, WIN_HEIGHT - 40)))

    elif game_state == "SCORE":
        window.fill((0, 0, 0))
        font = pygame.font.SysFont("Lucida Sans Typewriter", 50)
        score_text = font.render(f"High Score: {score_manager.high_score}", True, (255, 255, 255))
        window.blit(score_text, score_text.get_rect(center=(WIN_WIDTH / 2, WIN_HEIGHT / 2)))

        exit_font = pygame.font.SysFont("Lucida Sans Typewriter", 30)
        exit_text = exit_font.render("Pressione ENTER ou ESC para sair", True, (255, 128, 0))
        window.blit(exit_text, exit_text.get_rect(center=(WIN_WIDTH / 2, WIN_HEIGHT - 50)))

    pygame.display.flip()