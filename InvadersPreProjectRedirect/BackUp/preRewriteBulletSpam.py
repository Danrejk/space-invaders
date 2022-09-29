import pygame
import random
pygame.init()

szerokosc_ekran = 1000
wysokosc_ekran = 750
screen = pygame.display.set_mode((szerokosc_ekran, wysokosc_ekran))
pygame.display.set_caption("Kosmiczni Najeźdzcy")

# ENTITY DEFINITION ----------------------------------------------------------------------------------------------------
# Player
playerImage = pygame.image.load('art/player.png')
player_X = 370
player_Y = wysokosc_ekran-100
player_ruch = 0
def player(x, y):
	screen.blit(playerImage, (x - 16, y + 10))

# Bullet
bulletImage = pygame.image.load('art/bullet.png')
bullet_X = 0
bullet_Y = 500
bullet_Xchange = 0
bullet_Ychange = 3
bullet_state = "rest"
def bullet(x, y):
	global bullet_state
	screen.blit(bulletImage, (x, y))
	bullet_state = "ruch"
def bullet_hit(points):
	global bullet_state
	bullet_state = "rest"
	global bullet_Y
	bullet_Y = wysokosc_ekran
	global score
	score += points


# Enemy Normal
enemyImage = []
enemy_X = []
enemy_Y = []
enemy_ruchX = []
enemy_ruchY = []
ilosc_enemy = 8
spawn_y_dist = -150
def enemy(x, y, i):
	screen.blit(enemyImage[i], (x, y))
for i in range(ilosc_enemy):  # Enemy Spawn i Ruch
	enemyImage.append(pygame.image.load('art/enemy.png'))
	enemy_X.append(random.randint(0, szerokosc_ekran-100))  # initial spawn x
	enemy_Y.append(random.randint(spawn_y_dist, -100))  # initial spawn y
	enemy_ruchX.append(0.3)  # ruch
	enemy_ruchY.append(100)   # ruch

# Enemy DROPPER
DROPPER_Image = []
DROPPER_X = []
DROPPER_Y = []
DROPPER_ruchY = []
ilosc_DROPPER = 8
spawn_y_distDROPPER = -50000
def DROPPER(x, y, i):
	screen.blit(DROPPER_Image[i], (x, y))
for i in range(ilosc_DROPPER):  # Enemy Spawn i Ruch DROPPER
	DROPPER_Image.append(pygame.image.load('art/dropper.png'))
	DROPPER_X.append(random.randint(0, szerokosc_ekran-100))  # initial spawn x
	DROPPER_Y.append(random.randint(spawn_y_distDROPPER, -100))  # initial spawn y
	DROPPER_ruchY.append(0.3)   # ruch
# ----------------------------------------------------------------------------------------------------------------------
# DISPLAY TEXT ON SCREEN -----------------------------------------------------------------------------------------------
# Game Over
game_over_font = pygame.font.Font('font/dogicapixelbold.ttf', 70)
def game_over():
	if life <= 0:
		game_over_text = game_over_font.render("GAME OVER", True, (255, 255, 255))
		game_over_centermode = game_over_text.get_rect(center=(szerokosc_ekran/2, wysokosc_ekran/2))
		screen.blit(game_over_text, game_over_centermode)
		for j in range(ilosc_enemy):
			enemy_Y[j] = -213700
		for j in range(ilosc_DROPPER):
			DROPPER_Y[j] = -213700

# Wynik
score = 0
score_font = pygame.font.Font('font/dogicapixelbold.ttf', 20)
def show_score():
	score_text = score_font.render("SCORE: " + str(score), True, (255, 255, 150))
	score_centermode = score_text.get_rect(center=(szerokosc_ekran/2, 25))
	screen.blit(score_text, score_centermode)

# Życie
life = 3
life_font = pygame.font.Font('font/dogicapixelbold.ttf', 20)
def show_life():
	life_text = score_font.render("LIVES: " + str(life), True, (255, 100, 100))
	screen.blit(life_text, (15, 16))
# ----------------------------------------------------------------------------------------------------------------------
# Koncept Kolizji Kolizja
def isCollision(x1, x2, y1, y2):
	distance = abs(x1 - x2-50) + abs(y1 - y2-50)
	if distance <= 50:
		return True
	else:
		return False


gra = True
while gra:
	screen.fill((0, 0, 0))
	for event in pygame.event.get():
		if event.type == pygame.QUIT:
			gra = False
# KONTROLKI ------------------------------------------------------------------------------------------------------------
		# Prawo/Lewo
		if event.type == pygame.KEYDOWN:
			if event.key == pygame.K_LEFT:
				player_ruch += -1
			if event.key == pygame.K_RIGHT:
				player_ruch += 1
		# Strzal
			if event.key == pygame.K_SPACE or event.key == pygame.K_UP:
				if bullet_state == "rest":
					if life > 0:
						bullet_X = player_X+35
						bullet(bullet_X, bullet_Y)
		# Odklik Movement
		if event.type == pygame.KEYUP:
			if event.key == pygame.K_LEFT:
				player_ruch -= -1
			if event.key == pygame.K_RIGHT:
				player_ruch -= 1
		# exit
		if event.type == pygame.KEYDOWN:
			if event.key == pygame.K_ESCAPE:
				event.type = pygame.QUIT
		# DEBUG - Kill button
		if event.type == pygame.KEYDOWN:
			if event.key == pygame.K_n:
				life = -69
		# DEBUG - God button
		if event.type == pygame.KEYDOWN:
			if event.key == pygame.K_g:
				life = 2137
# ----------------------------------------------------------------------------------------------------------------------
# PLAYER ---------------------------------------------------------------------------------------------------------------
	player_X += player_ruch
	# ograniczenie ruchu gracza
	if player_X < 0:
		player_X = 0
	elif player_X > szerokosc_ekran - 100:
		player_X = szerokosc_ekran - 100
# ----------------------------------------------------------------------------------------------------------------------
# BULLET ---------------------------------------------------------------------------------------------------------------
	if bullet_Y <= -50:
		bullet_Y = wysokosc_ekran
		bullet_state = "rest"
	if bullet_state == "ruch":
		bullet(bullet_X, bullet_Y)
		bullet_Y -= bullet_Ychange
# ----------------------------------------------------------------------------------------------------------------------
# NORMAL ENEMY ---------------------------------------------------------------------------------------------------------
	for i in range(ilosc_enemy):
		enemy_X[i] += enemy_ruchX[i]
	# Śmierć i Respawn NORMAL
		if enemy_Y[i] >= player_Y-50:
			life -= 1
			enemy_X[i] = random.randint(0, szerokosc_ekran - 100)
			enemy_Y[i] = random.randint(spawn_y_dist, 0)
	# Odbijanie się od ściań NORMAL
		if enemy_X[i] >= szerokosc_ekran - 100 or enemy_X[i] <= 0:
			enemy_ruchX[i] *= -1
			enemy_Y[i] += enemy_ruchY[i]
	# Kolizja enemy NORMAL
		collision = isCollision(bullet_X, enemy_X[i], bullet_Y, enemy_Y[i])
		if collision:
			bullet_hit(1)
			enemy_X[i] = random.randint(0, szerokosc_ekran - 100)
			enemy_Y[i] = random.randint(spawn_y_dist, 0)
			enemy_ruchX[i] *= -1
		enemy(enemy_X[i], enemy_Y[i], i)
# ----------------------------------------------------------------------------------------------------------------------
# DROPPER ENEMY --------------------------------------------------------------------------------------------------------
	for i in range(ilosc_DROPPER):
		DROPPER_Y[i] += DROPPER_ruchY[i]
		# Śmierć i Respawn DROPPER
		if DROPPER_Y[i] >= player_Y-50:
			life -= 1
			DROPPER_X[i] = random.randint(0, szerokosc_ekran - 100)
			DROPPER_Y[i] = random.randint(-2000, -100)
	# Kolizja enemy DROPPER
		collision = isCollision(bullet_X, DROPPER_X[i], bullet_Y, DROPPER_Y[i])
		if collision:
			bullet_hit(5)
			DROPPER_X[i] = random.randint(0, szerokosc_ekran-100)
			DROPPER_Y[i] = random.randint(-2000, -100)
		DROPPER(DROPPER_X[i], DROPPER_Y[i], i)
# ----------------------------------------------------------------------------------------------------------------------

	player(player_X, player_Y)
	show_score()
	show_life()
	game_over()
	pygame.display.update()