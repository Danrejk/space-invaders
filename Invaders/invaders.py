import pygame
import random
import math

from configparser import ConfigParser
config = ConfigParser()
config.read('config.ini')

pygame.init()

szerokosc_ekran = 1000
wysokosc_ekran = 750
screen = pygame.display.set_mode((szerokosc_ekran, wysokosc_ekran))
pygame.display.set_caption("Kosmiczni Najeźdźcy - Gra")

difficulty = config.get('settings', 'difficulty')
debug_mode = config.getboolean('settings', 'debug_mode')
slide_mode = config.getboolean('settings', 'slide_mode')

background_Image = pygame.image.load('art/space.png')
background = pygame.transform.scale(background_Image, (szerokosc_ekran, wysokosc_ekran))

leave_sound = pygame.mixer.Sound('sounds/leave.wav')
button_sound = pygame.mixer.Sound('sounds/button.mp3')


class Button:
    def __init__(self, text, x_pos, y_pos, length, wysokoscekran, enabled):
        self.text = text
        self.x_pos = x_pos
        self.y_pos = y_pos
        self.length = length
        self.wysokosc_ekran = wysokoscekran
        self.enabled = enabled
        self.font_size = 21
        self.font = pygame.font.Font('font/dogicapixelbold.ttf', self.font_size)
        self.draw()

    # funkcja rysowania przycisku
    def draw(self):
        # zmienne potrzebne do narysowania przycisku
        button_text = self.font.render(self.text, True, 'white')
        button_rect = pygame.rect.Rect((self.x_pos, self.y_pos), (self.length, self.wysokosc_ekran))

        # obliczanie długości i wysokosci przycisku, aby potem wycentrowac tekst
        text_length = self.x_pos + self.length / 2 - (button_text.get_size()[0] / 2)
        text_wysokosc_ekran = self.wysokosc_ekran / 2 + self.y_pos - self.font_size / 2

        # Wygląd przycisku, jeżeli JEST wciskany
        if self.enabled:
            # Jeśli przycisk jest naciśnięty zmienia kolor
            if self.check_pressing():
                pygame.draw.rect(screen, 'white', button_rect, 0, 0)
                button_text = self.font.render(self.text, True, 'black')
            else:
                pygame.draw.rect(screen, 'black', button_rect, 0, 0)
        # Wygląd przycisku, jeżeli NIE JEST wciskany
        else:
            pygame.draw.rect(screen, 'black', button_rect, 0, 0)

        # rysuje przycisk
        pygame.draw.rect(screen, 'white', button_rect, 2, 0)
        screen.blit(button_text, (text_length, text_wysokosc_ekran))

    # sprawdza czy przyciks jest nacisniety
    def check_click(self, event):
        mouse_pos = pygame.mouse.get_pos()
        button_rect = pygame.rect.Rect((self.x_pos, self.y_pos), (self.length, self.wysokosc_ekran))
        if event.type == pygame.MOUSEBUTTONUP and button_rect.collidepoint(mouse_pos) and self.enabled:
            return True
        else:
            return False

    def check_pressing(self):
        mouse_pos = pygame.mouse.get_pos()
        left_click = pygame.mouse.get_pressed()[0]
        button_rect = pygame.rect.Rect((self.x_pos, self.y_pos), (self.length, self.wysokosc_ekran))
        if left_click and button_rect.collidepoint(mouse_pos) and self.enabled:
            return True
        else:
            return False

boss_fight = False
spawn_off = False
def spawned_clear():
    global enemy_ilosc_spawned, dropper_ilosc_spawned
    if spawn_off and not boss_fight:
        for enemy in enemies:
            if enemy.y < 0 - enemy.size/2:
                enemy.death()
            enemy.vel_y -= 0.02
        for dropper in droppers:
            if dropper.y < 0 - dropper.size/2:
                dropper.death()
            dropper.vel_y -= 0.02
        for bomber in bombers:
            if bomber.y < 0 - bomber.size/2:
                bomber.death()
            bomber.vel_y -= 0.02

# ENTITY DEFINITION ----------------------------------------------------------------------------------------------------
# Player
player_blink = 0
player_blink_count = 0
class Player:
    def __init__(self, game, x, y):
        self.tookDamage = False
        self.ImageOG = pygame.image.load('art/player.png')
        self.size = 100
        self.Image = pygame.transform.scale(self.ImageOG, (self.size, self.size))
        self.x = x
        self.game = game
        self.y = y
        self.speed = 7.5
        if slide_mode:
            self.speed = 2
        self.vel = 0

    def draw(self):
        global player_blink, player_blink_count
        if not self.tookDamage:
            screen.blit(self.Image, (self.x - (self.size/2), self.y))
        elif life <= 0:  # To dla efektu przy umieraniu
            screen.blit(self.Image, (self.x - (self.size/2), self.y))
            self.tookDamage = False
        else:
            player_blink += 1
            if player_blink < 20:
                screen.blit(self.Image, (self.x - (self.size / 2), self.y))
            elif player_blink > 20*2:
                player_blink = 0
                player_blink_count += 1
        if player_blink_count > 3:
            self.tookDamage = False
            player_blink_count = 0

    def damage(self, damager):
        global life
        if damager.y >= self.y - 50:
            if not self.tookDamage or life <= 0:
                self.tookDamage = True
                if damager in bombers:
                    life -= 2
                else:
                    life -= 1
                explosions.append(Explosion())
                explosions[-1].sound_play()
                explosions[-1].position = damager.x - ((explosions[-1].size * 0.8) / 2), damager.y
            damager.death()

# Bullet
bullets = []
class Bullet:
    def __init__(self, game, x, y):
        self.ImageOG = pygame.image.load('art/bullet.png')
        self.size = 5
        self.Image = pygame.transform.scale(self.ImageOG, (self.size, self.size*3))
        self.x = x
        self.y = y
        self.game = game
        self.speed = 10

    def draw(self):
        screen.blit(self.Image, (self.x - (self.size/2), self.y - (self.size/2)))
        self.y -= self.speed

# Enemy Normal
enemies = []
enemy_ilosc = 5  # base = 5 (potem daj na 10)
enemy_ilosc_spawned = 0
class Enemy:
    def __init__(self):
        self.ImageRotated = None
        self.Image_rect = None
        self.Image = pygame.image.load('art/enemy.png')
        self.size = 75
        self.Image = pygame.transform.scale(self.Image, (self.size, self.size))
        self.rotation_goal = 18/2
        self.rotation = self.rotation_goal
        self.rotating_right = False
        self.rotating_left = False
        self.x = random.randrange(0 + math.ceil((self.size/2)),
                                  szerokosc_ekran - math.ceil((self.size/2)),
                                  self.size + 25)
        self.spawn_topY = -500
        self.y = random.randrange(self.spawn_topY,
                                  -100,
                                  self.size + 25)  # initial spawn y
        self.vel_x = 2.5
        self.vel_y = 0.8

    def draw(self):
        self.ImageRotated = pygame.transform.rotate(self.Image, -self.rotation)
        self.Image_rect = self.ImageRotated.get_rect(center=(self.x, self.y))
        self.x += self.vel_x
        self.y += self.vel_y
        screen.blit(self.ImageRotated, self.Image_rect)

        if self.rotating_right:
            if self.rotation > -self.rotation_goal:
                self.rotation -= 2
            else:
                self.rotating_right = False
        if self.rotating_left:
            if self.rotation < self.rotation_goal:
                self.rotation += 2
            else:
                self.rotating_left = False

    def death(self):
        global enemy_ilosc_spawned
        if self in enemies:
            enemies.remove(self)
            enemy_ilosc_spawned -= 1

    def combine(self, self2):
        if self.x == self2.x and self.y == self2.y and self.vel_x == self2.vel_x:
            bombers.append(Bomber(self.x, self.y, self.vel_x, self.vel_y))
            enemies.remove(self)
            enemies.remove(self2)

# Enemy Dropper
droppers = []
dropper_ilosc = 5  # base = 5 (potem daj 10)
dropper_ilosc_spawned = 0
class Dropper:
    def __init__(self):
        self.ImageOG = pygame.image.load('art/dropper.png')
        self.size = 75
        self.Image = pygame.transform.scale(self.ImageOG, (self.size, self.size))
        self.x = random.randint(0 + math.ceil((self.size/2)),
                                szerokosc_ekran - math.ceil((self.size/2)))  # initial spawn x
        self.spawn_topY = -20000
        self.y = random.randint(self.spawn_topY, -100)  # initial spawn y
        self.vel_x = 0
        self.vel_y = 3.5
        self.Image_rect = self.Image.get_rect(center=(self.x, self.y))

    def draw(self):
        screen.blit(self.Image, self.Image_rect)
        self.y += self.vel_y
        self.Image_rect = self.Image.get_rect(center=(self.x, self.y))

    def death(self):
        global dropper_ilosc_spawned
        droppers.remove(self)
        dropper_ilosc_spawned -= 1

# Enemy Bomber
bombers = []
class Bomber:
    def __init__(self, x, y, vel_x, vel_y):
        self.ImageOG = pygame.image.load('art/bomber.png')
        self.size = 75
        self.Image = pygame.transform.scale(self.ImageOG, (self.size, self.size))
        self.x = x
        self.y = y
        self.vel_x = vel_x/2
        self.vel_y = vel_y*1.5

    def draw(self):
        screen.blit(self.Image, (self.x - (self.size/2), self.y - (self.size/2)))
        self.x += self.vel_x
        self.y += self.vel_y

    def death(self):
        global enemy_ilosc_spawned
        bombers.remove(self)
        enemies.append(Enemy())
        enemies[-1].x = self.x
        enemies[-1].y = self.y
        enemies[-1].vel_x = 2.5
        enemies[-1].vel_y = 0.8
        enemies.append(Enemy())
        enemies[-1].x = self.x
        enemies[-1].y = self.y
        enemies[-1].vel_x = -2.5
        enemies[-1].vel_y = 0.8
        enemies[-1].rotation = -enemies[-1].rotation


# Boss
bosses = []
ding_sound = pygame.mixer.Sound('sounds/ding.mp3')
summon_sound = pygame.mixer.Sound('sounds/summon.mp3')
class Boss:
    def __init__(self):
        self.Image_rect = None
        self.ImageProt_rect = None
        global boss_fight, spawn_off
        self.size = 250
        self.Image = pygame.transform.scale(pygame.image.load('art/boss.png'), (self.size*1.7, self.size))
        self.ImageProt = pygame.transform.scale(pygame.image.load('art/bossprotect.png'), (self.size*1.7, self.size))
        self.x = szerokosc_ekran / 2
        self.y = 0
        self.vel_x = 0
        self.vel_y = 0.75
        self.hp = 500  # 500 default
        boss_stone_sound.play(1)
        self.prot = True
        self.timer = 0
        self.ding_sound = False
        self.turn = "right"
        self.initialturn = True

    def draw(self):
        global boss_fight, spawn_off
        if self.prot:
            self.ImageProt_rect = self.ImageProt.get_rect(center=(self.x, self.y-self.size/2))
            screen.blit(self.ImageProt, self.ImageProt_rect)

            if boss_fight:
                if not szerokosc_ekran/2-5 <= self.x <= szerokosc_ekran/2+5:
                    if self.x > szerokosc_ekran/2:
                        self.vel_x -= 0.1
                    else:
                        self.vel_x += 0.1
                else:
                    self.vel_x = 0
                    self.x = szerokosc_ekran/2

                if self.y >= -10:
                    self.vel_y -= 0.05
                else:
                    self.vel_y = 0

                if len(enemies) <= 0 and len(droppers) <= 0 and len(bombers) <= 0:
                    self.prot = False
                    self.ding_sound = False
                    self.initialturn = True
            else:
                if self.size + 50 < self.y:
                    self.prot = False
                    boss_fight = True
                    self.vel_y = 0
                    boss_appear_sound.play()
                    boss_stone_sound.stop()

        else:
            self.vel_y = 5
            if self.size + 50 < self.y:
                self.vel_y = 0
                if self.initialturn:
                    if self.x < szerokosc_ekran/4*2.5:
                        self.vel_x += 0.03
                    else:
                        self.initialturn = False
                else:
                    if self.x < szerokosc_ekran/2:
                        self.vel_x += 0.03
                    else:
                        self.vel_x -= 0.03

            self.Image_rect = self.Image.get_rect(center=(self.x, self.y - self.size / 2))
            screen.blit(self.Image, self.Image_rect)

    def attacks(self):
        global boss_fight, spawn_off, enemy_ilosc_spawned, dropper_ilosc_spawned
        if len(enemies) <= 0 and len(droppers) <= 0 and len(bombers) <= 0:
            self.timer += 1
            if self.timer >= 1000:
                self.timer = 0
                attack = random.randint(1, 4)
                if 2 >= attack >= 1:
                    summon_sound.play()
                    for x in range(0, 30):
                        enemies.append(Enemy())
                        enemy_ilosc_spawned += 1
                    for enemy in enemies:
                        enemy.y = random.randrange((-enemy.size - 25)*5, 0,
                                                   enemy.size + 25)
                if attack == 3:
                    summon_sound.play()
                    for x in range(0, 10):
                        droppers.append(Dropper())
                        dropper_ilosc_spawned += 1
                    for dropper in droppers:
                        dropper.y = random.randrange((-dropper.size - 25)*20, 0,
                                                     dropper.size + 25)
                if attack == 4:
                    summon_sound.play()
                    for x in range(0, 10):
                        bombers.append(Bomber((random.randrange(0 + math.ceil((75/2)),
                                                                szerokosc_ekran - math.ceil((75/2)),
                                                                75 + 25)),
                                              random.randrange((-75 - 25)*10,
                                                               0,
                                                               75 + 25),
                                              0, 0.8))
                        enemy_ilosc_spawned += 2
        else:
            self.prot = True
            if not self.ding_sound:
                ding_sound.play()
                self.ding_sound = True

    def death(self):
        global boss_fight, spawn_off, score
        self.hp -= 1
        if self.hp <= 0:
            explosions.append(Explosion())
            explosions[-1].size *= 3
            explosions[-1].big_sound.play()
            explosions[-1].position = self.x - ((explosions[-1].size * 0.8) / 2), self.y - self.size/2
            bosses.remove(self)
            boss_fight = False
            spawn_off = False
            score += 50


# Heart
hearts = []
heart_ilosc_spawned = 0
class Heart:
    def __init__(self):
        self.sound = pygame.mixer.Sound('sounds/heal.mp3')
        self.ImageOG = pygame.image.load('art/heart.png')
        self.size = 25
        self.Image = pygame.transform.scale(self.ImageOG, (self.size, self.size))
        self.x = random.randint(0 + math.ceil((self.size / 2)),
                                szerokosc_ekran - math.ceil((self.size / 2)))  # initial spawn x
        self.spawn_topY = - 10000
        self.y = random.randint(self.spawn_topY, 0 - self.size)  # initial spawn y
        self.vel_x = 0
        self.vel_y = 2.5

    def draw(self):
        screen.blit(self.Image, (self.x - (self.size / 2), self.y - (self.size / 2)))
        self.y += self.vel_y


# ----------------------------------------------------------------------------------------------------------------------
# DISPLAY TEXT ON SCREEN -----------------------------------------------------------------------------------------------
# Game Over
game_over_font_size = 70
game_over_font = pygame.font.Font('font/dogicapixelbold.ttf', game_over_font_size)
game_over_blink = 0
game_over_blink_count = 0
hi_score = config.getint('stats', 'hi_score')

def game_over():
    global game_over_blink, score_y, game_over_blink_count, hi_score
    if life <= 0:
        score_y = wysokosc_ekran / 2 + game_over_font_size
        for enemy in enemies:
            enemies.remove(enemy)
        for dropper in droppers:
            droppers.remove(dropper)
        for bomber in bombers:
            bombers.remove(bomber)
        game_over_text = game_over_font.render("GAME OVER", True, 'white')
        game_over_centermode = game_over_text.get_rect(center=(szerokosc_ekran/2,
                                                               wysokosc_ekran/2 - game_over_font_size/2))
        if game_over_blink_count < 5:
            game_over_blink += 1
            if game_over_blink < 30:
                screen.blit(game_over_text, game_over_centermode)
            elif game_over_blink > 30*2:
                game_over_blink = 0
                game_over_blink_count += 1
        else:
            screen.blit(game_over_text, game_over_centermode)
    else:
        score_y = 25


# Wynik
score = 0
score_font = pygame.font.Font('font/dogicapixelbold.ttf', 20)
score_y = 25
def show_score():
    score_text = score_font.render("SCORE: " + str(score), True, 'yellow')
    score_centermode = score_text.get_rect(center=(szerokosc_ekran/2, score_y))
    screen.blit(score_text, score_centermode)


# Życie life
if difficulty == "easy":
    life_ilosc = 5
elif difficulty == "normal":
    life_ilosc = 3
elif difficulty == "hard":
    life_ilosc = 1

life = life_ilosc
life_image_size = 25
life_image = pygame.transform.scale(pygame.image.load('art/heart.png'), (life_image_size, life_image_size))
def show_life():
    if life >= 1:
        screen.blit(life_image, (10, 10))
    if life >= 2:
        screen.blit(life_image, (life_image_size+10*2, 10))
    if life >= 3:
        screen.blit(life_image, (life_image_size*2+10*3, 10))
    if life >= 4:
        screen.blit(life_image, (life_image_size*3+10*4, 10))
    if life >= 5:
        screen.blit(life_image, (life_image_size*4+10*5, 10))


# DEBUG - enemy count
debug_font = pygame.font.SysFont('arial', 20)
def enemy_count():
    e_text = debug_font.render("Enemies Spawned: " + str(enemy_ilosc_spawned), True, 'white')
    e_text_rect = e_text.get_rect(topright=(0, 5))
    e_text_rect.right = szerokosc_ekran-10
    screen.blit(e_text, e_text_rect)

    d_text = debug_font.render("Droppers Spawned: " + str(dropper_ilosc_spawned), True, 'white')
    d_text_rect = d_text.get_rect(topright=(0, 30))
    d_text_rect.right = szerokosc_ekran-10
    screen.blit(d_text, d_text_rect)

    b_text = debug_font.render("Bombers Spawned: " + str(len(bombers)), True, 'white')
    b_text_rect = b_text.get_rect(topright=(0, 55))
    b_text_rect.right = szerokosc_ekran-10
    screen.blit(b_text, b_text_rect)

    boss_text = debug_font.render("Bosses Spawned: " + str(len(bosses)), True, 'white')
    boss_text_rect = boss_text.get_rect(topright=(0, 80))
    boss_text_rect.right = szerokosc_ekran-10
    screen.blit(boss_text, boss_text_rect)

    for boss in bosses:
        bossx_text = debug_font.render("Boss X: " + str(math.floor(boss.x)), True, 'white')
        bossx_text_rect = bossx_text.get_rect(topright=(0, 95))
        bossx_text_rect.right = szerokosc_ekran-10
        screen.blit(bossx_text, bossx_text_rect)

        bossxa_text = debug_font.render("Boss VEL_X: " + str(round(boss.vel_x, 2)), True, 'white')
        bossxa_text_rect = bossxa_text.get_rect(topright=(0, 110))
        bossxa_text_rect.right = szerokosc_ekran-10
        screen.blit(bossxa_text, bossxa_text_rect)
# ----------------------------------------------------------------------------------------------------------------------
# PROGRESJA ------------------------------------------------------------------------------------------------------------
progression_point = 0
boss_spawn_sound = pygame.mixer.Sound('sounds/boss_appear.wav')
boss_appear_sound = pygame.mixer.Sound('sounds/appear.mp3')
boss_stone_sound = pygame.mixer.Sound('sounds/stone.mp3')
boss_stone_sound.set_volume(0.25)
spawning_boss = False
n_boss = 1
def progresja():
    global enemy_ilosc, dropper_ilosc, progression_point, spawn_off, spawning_boss, enemy_ilosc_spawned, n_boss
    if spawning_boss:
        if enemy_ilosc_spawned <= 0 and dropper_ilosc_spawned <= 0 and len(droppers) <= 0:
            bosses.append(Boss())
            # boss_appear_sound.play()
            spawning_boss = False

    if score >= 35 and progression_point < 1:
        progression_point += 1
        enemy_ilosc += 5
    if score >= 100 and progression_point < 2:
        progression_point += 1
        enemy_ilosc += 5
    if score >= 150 and progression_point < 3:
        progression_point += 1
        dropper_ilosc += 5
    if score >= 200 and progression_point < 4:
        progression_point += 1
        for x in range(0, 5):
            bombers.append(Bomber(random.randrange(0 + math.ceil((75/2)), szerokosc_ekran - math.ceil((75/2))),
                                  random.randrange(-500, -100), 2.5, 0.8))
            enemy_ilosc_spawned += 2
    if score >= 300*n_boss:
        n_boss += 1
        progression_point += 1
        boss_spawn_sound.play()
        spawn_off = True
        spawning_boss = True

# ----------------------------------------------------------------------------------------------------------------------
# EFEKTY ---------------------------------------------------------------------------------------------------------------
# eksplozja
explosions = []
class Explosion:
    def __init__(self):
        self.sound = pygame.mixer.Sound('sounds/explosion.mp3')
        self.sound.set_volume(0.5)
        self.big_sound = pygame.mixer.Sound('sounds/big_explosion.wav')
        self.frames = [pygame.image.load("art/explosion/explosion-0.png"),
                       pygame.image.load("art/explosion/explosion-1.png"),
                       pygame.image.load("art/explosion/explosion-2.png"),
                       pygame.image.load("art/explosion/explosion-3.png"),
                       pygame.image.load("art/explosion/explosion-4.png"),
                       pygame.image.load("art/explosion/explosion-5.png"),
                       pygame.image.load("art/explosion/explosion-6.png"),
                       pygame.image.load("art/explosion/explosion-7.png"),
                       pygame.image.load("art/explosion/explosion-8.png"),
                       pygame.image.load("art/explosion/explosion-9.png"),
                       pygame.image.load("art/explosion/explosion-10.png"),
                       pygame.image.load("art/explosion/explosion-11.png"),
                       pygame.image.load("art/explosion/explosion-12.png"),
                       pygame.image.load("art/explosion/explosion-13.png"),
                       pygame.image.load("art/explosion/explosion-14.png"),
                       pygame.image.load("art/explosion/explosion-15.png"),
                       pygame.image.load("art/explosion/explosion-16.png")]
        self.position = 0, 0
        self.frame = 0
        self.size = 150
        self.frames_scaled = None

    def animation(self):
        if life <= 0:
            self.size = 350
            self.position = tuple(map(lambda i, j: i - j, self.position, [0, 3]))
            self.frame -= 0.2
        else:
            self.position = tuple(map(lambda i, j: i - j, self.position, [0, 2]))
        self.frames_scaled = pygame.transform.scale(self.frames[math.floor(self.frame)],
                                                    (self.size * 0.8, self.size))
        screen.blit(self.frames_scaled, self.position)
        if math.ceil(self.frame) >= len(self.frames):
            explosions.remove(self)
        self.frame += 0.3

    def sound_play(self):
        if life == 0:
            self.big_sound.play()
        else:
            self.sound.play()
# strzelanie
kill_enemy_sound = pygame.mixer.Sound('sounds/snd_swing_ch1.wav')
kill_enemy_sound.set_volume(0.5)
hurt_boss_sound = pygame.mixer.Sound('sounds/snd_damage.wav')
hurt_boss_sound.set_volume(0.5)
canthurt_boss_sound = pygame.mixer.Sound('sounds/cantdamage.wav')
shoot_sound = pygame.mixer.Sound('sounds/snd_heartshot_dr_b.wav')
shoot_sound.set_volume(0.5)
# ----------------------------------------------------------------------------------------------------------------------
# Kolizje --------------------------------------------------------------------------------------------------------------
def checkCollision(hitwhat):
    global score
    for bullet in bullets:
        if hitwhat not in bosses:
            if (abs(bullet.x - hitwhat.x) + abs(bullet.y - hitwhat.y)) < (hitwhat.size / 2):
                bullets.remove(bullet)
                kill_enemy_sound.play()
                if hitwhat in enemies:
                    score += 1
                if hitwhat in droppers:
                    score += 5
                if hitwhat in bombers:
                    score += 2
                hitwhat.death()
        else:
            if abs(bullet.x - hitwhat.x) < hitwhat.size and abs(bullet.y - hitwhat.y) <= 5:
                bullets.remove(bullet)
                if hitwhat.prot:
                    canthurt_boss_sound.play()
                else:
                    hurt_boss_sound.play()
                    hitwhat.death()


# Odbijanie się od ściań

def OdbijanieSciany(odbijany):
    if odbijany.x > szerokosc_ekran - (odbijany.size / 2) or odbijany.x < 0 + (odbijany.size / 2):
        odbijany.vel_x *= -1
        if odbijany in enemies:
            if odbijany.rotation >= odbijany.rotation_goal:
                odbijany.rotating_right = True
            elif odbijany.rotation <= -odbijany.rotation_goal:
                odbijany.rotating_left = True

pause = False
pause_font_size = 70
pause_font = pygame.font.Font('font/dogicapixelbold.ttf', game_over_font_size)
def paused(gra):
    global pause
    if life > 0:
        while pause:
            pause_text = pause_font.render("PAUSED", True, (255, 255, 255))
            pause_centermode = pause_text.get_rect(center=(szerokosc_ekran / 2,
                                                           wysokosc_ekran / 2 - pause_font_size*2))
            screen.blit(pause_text, pause_centermode)
            wznow = Button('WZNOW', ((szerokosc_ekran - 250) / 2), 350, 250, 50, True)
            menu = Button('MENU', ((szerokosc_ekran - 250) / 2), 450, 250, 50, True)

            for event in pygame.event.get():
                if wznow.check_click(event):
                    button_sound.play()
                    pause = False
                if menu.check_click(event):
                    button_sound.play()
                    gra.exit = True
                    # pygame.event.post(pygame.event.Event(pygame.MOUSEBUTTONUP))
                    pause = False

                if event.type == pygame.QUIT:
                    gra.exit = True
                    pause = False
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_SPACE:
                        pause = False
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        gra.exit = True
                        pause = False
            pygame.display.update()
    # ----------------------------------------------------------------------------------------------------------------------
class Game:
    def __init__(self):
        gra = True
        self.exit = False
        global life, bullets, enemies, droppers, explosions, hearts, heart_ilosc_spawned, \
            enemy_ilosc_spawned, dropper_ilosc_spawned, pause, hi_score, score
        background_iter = 0
        player = Player(self, szerokosc_ekran / 2, wysokosc_ekran - 75)
        while gra:
            if self.exit:
                leave_sound.play()
                if score > hi_score:
                    config.set('stats', 'hi_score', str(score))
                    config.write(open('config.ini', 'w'))
                    hi_score = score
                gra = False
                pygame.event.clear()
                import main

            if life > 0:
                screen.blit(background, (0, background_iter))
                screen.blit(background, (0, -wysokosc_ekran+background_iter))
                if background_iter >= wysokosc_ekran:
                    screen.blit(background, (0, -wysokosc_ekran + background_iter))
                    background_iter = 0
                background_iter += 0.8
            progresja()
            spawned_clear()
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.exit = True
# KONTROLKI ------------------------------------------------------------------------------------------------------------
            # Prawo/Lewo
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_LEFT or event.key == pygame.K_a:
                        player.vel += -player.speed
                    if event.key == pygame.K_RIGHT or event.key == pygame.K_d:
                        player.vel += player.speed
            # Strzal
                if event.type == pygame.KEYDOWN:
                    if life > 0:
                        if event.key == event.key == pygame.K_UP or event.key == pygame.K_w:
                            bullets.append(Bullet(self, player.x, player.y))
                            shoot_sound.play()

            # Odklik Movement
                if not slide_mode:
                    if event.type == pygame.KEYUP:
                        if event.key == pygame.K_LEFT or event.key == pygame.K_a:
                            player.vel -= -player.speed
                        if event.key == pygame.K_RIGHT or event.key == pygame.K_d:
                            player.vel -= player.speed
            # Pause
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        if life > 0:
                            pause = True
                        else:
                            self.exit = True

                # DEBUG - Kill button
                if debug_mode:
                    if event.type == pygame.KEYDOWN:
                        if event.key == pygame.K_n:
                            life = -69
                # DEBUG - God button
                    if event.type == pygame.KEYDOWN:
                        if event.key == pygame.K_g:
                            life = 2137
                # DEBUG - 1 HP
                    if event.type == pygame.KEYDOWN:
                        if event.key == pygame.K_1:
                            life = 1
                # DEBUG - Player tookDamage
                    if event.type == pygame.KEYDOWN:
                        if event.key == pygame.K_k:
                            player.tookDamage = True
                # DEBUG - Set Score
                    if event.type == pygame.KEYDOWN:
                        if event.key == pygame.K_h:
                            score = 275
                # DEBUG - Set Score
                    if event.type == pygame.KEYDOWN:
                        if event.key == pygame.K_b:
                            score += 300
# ----------------------------------------------------------------------------------------------------------------------
# PLAYER ---------------------------------------------------------------------------------------------------------------
            if life > 0:
                player.draw()
            player.x += player.vel
            # ograniczenie ruchu gracza
            if player.x < 0 + player.size/2:
                player.x = 0 + player.size/2
                if slide_mode:
                    player.vel = 0
            elif player.x > szerokosc_ekran - player.size/2:
                player.x = szerokosc_ekran - player.size/2
                if slide_mode:
                    player.vel = 0
# ----------------------------------------------------------------------------------------------------------------------
# BULLET ---------------------------------------------------------------------------------------------------------------
            for bullet in bullets:
                if bullet.y <= 0:
                    bullets.remove(bullet)
            for bullet in bullets:
                bullet.draw()
# ----------------------------------------------------------------------------------------------------------------------
# NORMAL ENEMY ---------------------------------------------------------------------------------------------------------
            # Spawn ENEMY
            if enemy_ilosc_spawned < enemy_ilosc:
                if not spawn_off:
                    for x in range(enemy_ilosc):
                        if x >= enemy_ilosc_spawned:
                            enemies.append(Enemy())
                            enemy_ilosc_spawned += 1
            if life > 0:
                for enemy in enemies:
                    if not spawn_off:
                        enemy.combine(random.choice([x for x in enemies if x != enemy]))
                    enemy.draw()
                    player.damage(enemy)
                    OdbijanieSciany(enemy)
                    checkCollision(enemy)
# ----------------------------------------------------------------------------------------------------------------------
# DROPPER ENEMY --------------------------------------------------------------------------------------------------------
            if dropper_ilosc_spawned < dropper_ilosc:
                if not spawn_off:
                    for x in range(dropper_ilosc):
                        if x >= dropper_ilosc_spawned:
                            droppers.append(Dropper())
                            dropper_ilosc_spawned += 1
            if life > 0:
                for dropper in droppers:
                    dropper.draw()
                    player.damage(dropper)
                    checkCollision(dropper)
# ----------------------------------------------------------------------------------------------------------------------
# BOMBER ENEMY ---------------------------------------------------------------------------------------------------------
            if life > 0:
                for bomber in bombers:
                    bomber.draw()
                    player.damage(bomber)
                    OdbijanieSciany(bomber)
                    checkCollision(bomber)
# ----------------------------------------------------------------------------------------------------------------------
# BOSS --------------------------------------------------------------------------------------------------------
            if life > 0:
                for boss in bosses:
                    boss.draw()
                    boss.attacks()
                    checkCollision(boss)
                    boss.x += boss.vel_x
                    boss.y += boss.vel_y
# ----------------------------------------------------------------------------------------------------------------------
# HEART ----------------------------------------------------------------------------------------------------------------
            if life >= 0:
                if life_ilosc > life > 0:
                    for x in range(1):
                        if heart_ilosc_spawned <= 0:
                            hearts.append(Heart())
                            heart_ilosc_spawned += 1
            for heart in hearts:
                heart.draw()
            # Śmierć Heart
                if heart.y >= player.y and (player.x - (player.size/2)) < heart.x < (player.x + (player.size/2)):
                    life += 1
                    heart.sound.play()
                    hearts.remove(heart)
                    heart_ilosc_spawned -= 1
                elif heart.y >= wysokosc_ekran+heart.size:
                    hearts.remove(heart)
                    heart_ilosc_spawned -= 1
                if life <= 0:
                    hearts.remove(heart)
# ----------------------------------------------------------------------------------------------------------------------
            for explosion in explosions:
                explosion.animation()
            show_score()
            if life > 0:
                show_life()
            if debug_mode:
                enemy_count()
            game_over()
            pygame.display.update()
            self.clock = pygame.time.Clock()
            self.clock.tick(120)
            paused(self)
            screen.fill((0, 0, 0))
Game()

# coś zesrane jest ze spawnem bo czasem respo więcej niż powinno na chwile ale kto pytał
# Rób wiecej back upów idioto
# Dodaj Progresję
# dodaj Bossa
