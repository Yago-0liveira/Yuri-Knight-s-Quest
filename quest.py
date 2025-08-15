import pgzrun
import sys
from random import randint
from pygame import Rect

# --- Constantes do Jogo ---
GRAVITY = 0.8
JUMP_STRENGTH = -15
MOVE_SPEED = 5

# --- Classe do Jogador ---
class Player:
    def __init__(self, pos):
        self.idle_images = ['player/idle/idle_1', 'player/idle/idle_2']
        self.run_right_images = ['player/run/run_1', 'player/run/run_2']
        self.run_left_images = ['player/run/run_left_1', 'player/run/run_left_2']
        self.actor = Actor(self.idle_images[0], anchor=('center', 'bottom'), pos=pos)
        self.velocity_y = 0
        self.is_on_ground = True
        self.direction = 'right'
        self.current_frame = 0
        self.animation_timer = 0.15
        self.time_since_last_frame = 0
        self.current_animation = self.idle_images
    def draw(self):
        self.actor.draw()
    def update_animation(self, dt):
        self.time_since_last_frame += dt
        if self.time_since_last_frame > self.animation_timer:
            self.time_since_last_frame = 0
            self.current_frame = (self.current_frame + 1) % len(self.current_animation)
            self.actor.image = self.current_animation[self.current_frame]
    def update(self, dt, platforms):
        is_moving = False
        move_x = 0
        if keyboard.left:
            move_x = -MOVE_SPEED
            self.direction = 'left'
            self.current_animation = self.run_left_images
            is_moving = True
        elif keyboard.right:
            move_x = MOVE_SPEED
            self.direction = 'right'
            self.current_animation = self.run_right_images
            is_moving = True
        self.actor.x += move_x
        for index, plat in enumerate(platforms):
            if self.actor.colliderect(plat):
                if index != 2:
                    if move_x > 0: self.actor.right = plat.left
                    elif move_x < 0: self.actor.left = plat.right
        if keyboard.up and self.is_on_ground:
            self.velocity_y = JUMP_STRENGTH
            self.is_on_ground = False
            sounds.jump.play()
        self.velocity_y += GRAVITY
        self.actor.y += self.velocity_y
        self.is_on_ground = False
        for index, plat in enumerate(platforms):
            if self.actor.colliderect(plat):
                if self.velocity_y > 0:
                    if self.actor.bottom - self.velocity_y <= plat.top + 1:
                        self.actor.bottom = plat.top
                        self.velocity_y = 0
                        self.is_on_ground = True
                elif self.velocity_y < 0:
                    if index != 2:
                        self.actor.top = plat.bottom
                        self.velocity_y = 0
        if not is_moving:
            self.current_animation = self.idle_images
        self.update_animation(dt)
        if self.actor.top > HEIGHT:
            return 'dead'

# --- Classe do Inimigo ---
class Enemy:
    def __init__(self, pos, patrol_end_x):
        self.run_right_images = ['enemy/run/run_1', 'enemy/run/run_2']
        self.run_left_images = ['enemy/run/run_left_1', 'enemy/run/run_left_2']
        self.actor = Actor(self.run_right_images[0], anchor=('center', 'bottom'), pos=pos)
        self.start_x = pos[0]
        self.end_x = patrol_end_x
        self.speed = 2
        self.direction = 1
        self.current_frame = 0
        self.animation_timer = 0.15
        self.time_since_last_frame = 0
        self.current_animation = self.run_right_images
    def draw(self):
        self.actor.draw()
    def update_animation(self, dt):
        self.time_since_last_frame += dt
        if self.time_since_last_frame > self.animation_timer:
            self.time_since_last_frame = 0
            self.current_frame = (self.current_frame + 1) % len(self.current_animation)
            self.actor.image = self.current_animation[self.current_frame]
    def update(self, dt):
        self.actor.x += self.speed * self.direction
        if self.actor.right > self.end_x:
            self.direction = -1
            self.current_animation = self.run_left_images
        elif self.actor.left < self.start_x:
            self.direction = 1
            self.current_animation = self.run_right_images
        self.update_animation(dt)

# --- Configurações da Janela ---
TITLE = "Yuri Knight's Quest"
WIDTH = 900
HEIGHT = 500


# --- Estados do Jogo ---
game_state = { 'current': 'main_menu' }

# --- Plataformas ---
platforms = [
    Rect(0, 320, 320, 40), Rect(430, 265, 60, 240), Rect(115, 135, 260, 65),
    Rect(488, 45, 260, 65), Rect(732, 192, 168, 320)
]

# --- Inimigos e Itens ---
enemies = []
goal_coin = Actor('coin', pos=(-100, -100))
player = Player(pos=(WIDTH / 5, 320))

def reset_game():
    global enemies, goal_coin
    player.actor.pos = (WIDTH / 5, 320)
    player.velocity_y = 0
    player.is_on_ground = True
    enemies.clear()
    enemies.append(Enemy(pos=(150, 135), patrol_end_x=350))
    enemies.append(Enemy(pos=(500, 45), patrol_end_x=720))
    goal_coin.pos = (845, 180)

# --- Áudio ---
music.set_volume(0.3)
sounds.jump.set_volume(0.5) 
music_on = True
def toggle_music():
    global music_on
    music_on = not music_on
    if music_on: music.unpause()
    else: music.pause()

# --- Elementos de UI ---
start_button = Rect(WIDTH / 2 - 100, HEIGHT / 2 - 50, 200, 50)
music_button = Rect(WIDTH / 2 - 100, HEIGHT / 2 + 20, 200, 50)
exit_button = Rect(WIDTH / 2 - 100, HEIGHT / 2 + 90, 200, 50)
restart_button = Rect(WIDTH / 2 - 100, HEIGHT / 2 + 30, 200, 50)
restart_button_win = Rect(WIDTH / 2 - 120, HEIGHT / 2 + 30, 240, 50)
menu_button_win = Rect(WIDTH / 2 - 120, HEIGHT / 2 + 90, 240, 50)

# --- Funções de Desenho ---
def draw_game_over():
    screen.blit("dashboard", (0, 0))
    screen.draw.text("GAME OVER", center=(WIDTH / 2, HEIGHT / 2 - 50), fontsize=80, color="blue")
    screen.draw.filled_rect(restart_button, "darkgray")
    screen.draw.text("Reiniciar", center=restart_button.center, fontsize=35, color="white")
def draw_main_menu():
    screen.blit("dashboard", (0, 0))
    screen.draw.filled_rect(start_button, "darkgreen")
    screen.draw.text("Iniciar Jogo", center=start_button.center, fontsize=35, color="white")
    screen.draw.filled_rect(music_button, "darkorange")
    music_text = "Música: ON" if music_on else "Música: OFF"
    screen.draw.text(music_text, center=music_button.center, fontsize=35, color="white")
    screen.draw.filled_rect(exit_button, "darkred")
    screen.draw.text("Sair", center=exit_button.center, fontsize=35, color="white")
def draw_level_complete():
    screen.blit("dashboard", (0, 0))
    screen.draw.text("FASE COMPLETA!", center=(WIDTH / 2, HEIGHT / 2 - 50), fontsize=70, color="gold", ocolor="black", owidth=1.5)
    screen.draw.filled_rect(restart_button_win, "darkgreen")
    screen.draw.text("Reiniciar Fase", center=restart_button_win.center, fontsize=35, color="white")
    screen.draw.filled_rect(menu_button_win, "darkblue")
    screen.draw.text("Voltar ao Menu", center=menu_button_win.center, fontsize=35, color="white")
def draw_game_session():
    screen.blit('platform', (0, 0))
    player.draw()
    for enemy in enemies:
        enemy.draw()
    goal_coin.draw()
def draw():
    screen.clear()
    if game_state['current'] == 'main_menu': draw_main_menu()
    elif game_state['current'] == 'playing': draw_game_session()
    elif game_state['current'] == 'game_over': draw_game_over()
    elif game_state['current'] == 'level_complete': draw_level_complete()

# --- Funções de Eventos ---
def on_mouse_down(pos):
    if game_state['current'] == 'main_menu':
        if start_button.collidepoint(pos):
            game_state['current'] = 'playing'
            reset_game()
            if music_on: music.play('background_music')
        elif music_button.collidepoint(pos):
            toggle_music()
        elif exit_button.collidepoint(pos):
            sys.exit()
    elif game_state['current'] == 'game_over':
        if restart_button.collidepoint(pos):
            reset_game()
            game_state['current'] = 'playing'
            if music_on: music.play('background_music')
    elif game_state['current'] == 'level_complete':
        if restart_button_win.collidepoint(pos):
            reset_game()
            game_state['current'] = 'playing'
            if music_on: music.play('background_music')
        elif menu_button_win.collidepoint(pos):
            game_state['current'] = 'main_menu'

def update(dt):
    if game_state['current'] == 'playing':
        player_status = player.update(dt, platforms)
        if player_status == 'dead':
            game_state['current'] = 'game_over'
            music.stop()
            return
        enemies_to_remove = []
        for enemy in enemies:
            enemy.update(dt)
            if player.actor.colliderect(enemy.actor):
                was_above = player.actor.bottom - player.velocity_y <= enemy.actor.top
                is_falling = player.velocity_y > 0
                if is_falling and was_above:
                    enemies_to_remove.append(enemy)
                    player.velocity_y = JUMP_STRENGTH * 0.6
                else:
                    game_state['current'] = 'game_over'
                    music.stop()
        for enemy in enemies_to_remove:
            enemies.remove(enemy)
        if player.actor.colliderect(goal_coin):
            game_state['current'] = 'level_complete'
            music.stop()

# --- Inicia o Jogo ---
pgzrun.go()