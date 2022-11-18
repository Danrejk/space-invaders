import pygame
import sys
import importlib
import time

from configparser import ConfigParser
config = ConfigParser()
config.read('config.ini')

pygame.init()

szerokosc_ekran = 1000
wysokosc_ekran = 750
screen = pygame.display.set_mode([szerokosc_ekran, wysokosc_ekran])
fps = 60
timer = pygame.time.Clock()
pygame.display.set_caption('Kosmiczni Najeźdzcy - Main Menu')

game_sound = pygame.mixer.Sound('sounds/savepoint.mp3')
button_sound = pygame.mixer.Sound('sounds/button.mp3')
select_sound = pygame.mixer.Sound('sounds/select.mp3')
select_sound.set_volume(0.5)
cantselect_sound = pygame.mixer.Sound('sounds/cantselect.wav')
cantselect_sound.set_volume(0.5)

difficulty = config.get('settings', 'difficulty')
if difficulty == "easy":
    easy = True; normal = False; hard = False
elif difficulty == "normal":
    easy = False; normal = True; hard = False
elif difficulty == "hard":
    easy = False; normal = False; hard = True

debug_mode = config.getboolean('settings', 'debug_mode')
slide_mode = config.getboolean('settings', 'slide_mode')

# klasa z przyciskiem
class Button:
    def __init__(self, text, x_pos, y_pos, length, wysokoscekran, enabled, switched):
        self.text = text
        self.x_pos = x_pos
        self.y_pos = y_pos
        self.length = length
        self.wysokosc_ekran = wysokoscekran
        self.enabled = enabled
        self.switched = switched
        self.maincolor = 'white'
        self.altcolor = 'black'
        self.font_size = 21
        if text == 'WYJDZ':
            self.maincolor = 'red'
        if text == 'GRAJ':
            self.maincolor = 'yellow'
            self.font_size = 30
        if text == 'SKINY!!!':
            self.maincolor = (100, 100, 100)
        self.font = pygame.font.Font('font/dogicapixelbold.ttf', self.font_size)
        self.draw()

    # funkcja rysowania przycisku
    def draw(self):
        # zmienne potrzebne do narysowania przycisku
        button_text = self.font.render(self.text, True, self.maincolor)
        button_rect = pygame.rect.Rect((self.x_pos, self.y_pos), (self.length, self.wysokosc_ekran))

        # obliczanie dlugosci i wysokosci przycisku aby potem wycentrowac tekst
        text_length = self.x_pos + self.length / 2 - (button_text.get_size()[0] / 2)
        text_wysokosc_ekran = self.wysokosc_ekran / 2 + self.y_pos - self.font_size / 2

        # Wygląd przycisku jeżeli JEST wciskany
        if self.enabled:
            # jesli przycisk jest nacisniety zmienia kolor
            if self.check_pressing():
                pygame.draw.rect(screen, self.maincolor, button_rect, 0, 0)
                button_text = self.font.render(self.text, True, self.altcolor)
            else:
                pygame.draw.rect(screen, self.altcolor, button_rect, 0, 0)
            if self.switched:
                pygame.draw.rect(screen, self.maincolor, button_rect, 0, 0)
                button_text = self.font.render(self.text, True, self.altcolor)
        # Wygląd przycisku jeżeli NIE JEST wciskany
        else:
            pygame.draw.rect(screen, self.altcolor, button_rect, 0, 0)

        # rysuje przycisk
        pygame.draw.rect(screen, self.maincolor, button_rect, 2, 0)
        screen.blit(button_text, (text_length, text_wysokosc_ekran))

    # sprawdza czy przyciks jest nacisniety
    def check_click(self, event):
        mouse_pos = pygame.mouse.get_pos()
        button_rect = pygame.rect.Rect((self.x_pos, self.y_pos), (self.length, self.wysokosc_ekran))
        if event.type == pygame.MOUSEBUTTONUP and button_rect.collidepoint(mouse_pos) and self.enabled:
            pygame.event.clear()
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

# hi-score
def high_score():
    hi_score = config.get('stats', 'hi_score')
    hi_score_font = pygame.font.Font('font/dogicapixelbold.ttf', 15)
    hi_score_text = hi_score_font.render("HI-SCORE: " + str(hi_score), True, 'yellow')
    hi_score_centermode = hi_score_text.get_rect(center=(szerokosc_ekran / 2, 400))
    screen.blit(hi_score_text, hi_score_centermode)

# ekran menu glownego
def main_menu():
    run = True
    while run:
        screen.fill('black')
        timer.tick(fps)
        title_image = pygame.image.load('art/title.png')
        title_size = 750
        title = pygame.transform.scale(title_image, (title_size, title_size))
        screen.blit(title, ((szerokosc_ekran/2-title_size/2), -200))
        # przyciski
        graj = Button('GRAJ', ((szerokosc_ekran - 312) / 2), 325, 312, 65, True, False)
        high_score()
        skiny = Button('SKINY!!!', ((szerokosc_ekran - 250) / 2), 445, 250, 50, True, False)
        opcje = Button('OPCJE', ((szerokosc_ekran - 250) / 2), 450+55, 250, 50, True, False)
        wyjdz = Button('WYJDZ', ((szerokosc_ekran - 250) / 2), 325+90+(75*2), 250, 50, True, False)

        # wciskanie przyciskow
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                button_sound.play()
                time.sleep(0.1)
                run = False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    button_sound.play()
                    time.sleep(0.1)
                    run = False
            if event.type == pygame.KEYDOWN:  # DEBUG
                if event.key == pygame.K_SPACE:
                    game_sound.play()
                    time.sleep(0.5)
                    import invaders
                    importlib.reload(invaders)

            if graj.check_click(event):
                game_sound.play()
                time.sleep(0.5)
                import invaders
                importlib.reload(invaders)

            if skiny.check_click(event):
                cantselect_sound.play()

            if opcje.check_click(event):
                button_sound.play()
                settings()

            if wyjdz.check_click(event):
                button_sound.play()
                time.sleep(0.1)
                exitgame()
        pygame.display.flip()
    pygame.quit()

# ekran wyoboru skinow
def skins():
    run = True
    while run:
        # new_press = False
        screen.fill('black')
        timer.tick(fps)

        # przyciski
        Button('SKINY', ((szerokosc_ekran - 400) / 2), 20, 400, 100, False, False)
        Button('Skin1', ((szerokosc_ekran - 400) / 4), 200, 100, 100, True, False)
        Button('Skin2', ((szerokosc_ekran - 400) / 4) * 2, 200, 100, 100, True, False)
        Button('Skin3', ((szerokosc_ekran - 400) / 4) * 3, 200, 100, 100, True, False)
        Button('Skin4', ((szerokosc_ekran - 400) / 4) * 4, 200, 100, 100, True, False)
        Button('Skin5', ((szerokosc_ekran - 400) / 4) * 5, 200, 100, 100, True, False)
        wyjdz = Button('WYJDZ', ((szerokosc_ekran - 250) / 2), 325 + 90 + (75 * 2), 250, 50, True, False)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                button_sound.play()
                time.sleep(0.1)
                run = False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    button_sound.play()
                    main_menu()
                    run = False
            if wyjdz.check_click(event):
                button_sound.play()
                main_menu()
                run = False

        pygame.display.update()

# ustawienia
def settings():
    global debug_mode, slide_mode, easy, normal, hard
    run = True
    while run:
        # new_press = False
        screen.fill('black')
        timer.tick(fps)
        # przyciski
        Button('OPCJE', ((szerokosc_ekran - 400) / 2), 50, 400, 100, False, False)
        Button('POZIOM TRUDNOSCI:', szerokosc_ekran/2, 185, 0, 0, False, False)
        easy_butt = Button('Easy', ((szerokosc_ekran - 175) / 2-180), 200, 175, 50, True, easy)
        normal_butt = Button('Normal', ((szerokosc_ekran - 175) / 2), 200, 175, 50, True, normal)
        hard_butt = Button('Hard', ((szerokosc_ekran - 175) / 2+180), 200, 175, 50, True, hard)
        debug_mode_butt = Button('Debug Mode', ((szerokosc_ekran - 250) / 2), 300, 250, 50, True, debug_mode)
        slide_mode_butt = Button('Slide Mode', ((szerokosc_ekran - 250) / 2), 355, 250, 50, True, slide_mode)
        wyjdz = Button('WYJDZ', ((szerokosc_ekran - 250) / 2), 325 + 90 + (75 * 2), 250, 50, True, False)

        for event in pygame.event.get():
            if easy_butt.check_click(event):
                if not easy:
                    easy = True
                    normal = False
                    hard = False
                    config.set('settings', 'difficulty', 'easy')
                    config.write(open('config.ini', 'w'))
                    select_sound.play()
                else:
                    cantselect_sound.play()
            if normal_butt.check_click(event):
                if not normal:
                    easy = False
                    normal = True
                    hard = False
                    config.set('settings', 'difficulty', 'normal')
                    config.write(open('config.ini', 'w'))
                    select_sound.play()
                else:
                    cantselect_sound.play()
            if hard_butt.check_click(event):
                if not hard:
                    easy = False
                    normal = False
                    hard = True
                    config.set('settings', 'difficulty', 'hard')
                    config.write(open('config.ini', 'w'))
                    select_sound.play()
                else:
                    cantselect_sound.play()

            if debug_mode_butt.check_click(event):
                if not debug_mode:
                    debug_mode = True
                    config.set('settings', 'debug_mode', 'True')
                    config.write(open('config.ini', 'w'))
                    select_sound.play()
                else:
                    debug_mode = False
                    config.set('settings', 'debug_mode', 'False')
                    config.write(open('config.ini', 'w'))
                    select_sound.play()
            if slide_mode_butt.check_click(event):
                if not slide_mode:
                    slide_mode = True
                    config.set('settings', 'slide_mode', 'True')
                    config.write(open('config.ini', 'w'))
                    select_sound.play()
                else:
                    slide_mode = False
                    config.set('settings', 'slide_mode', 'False')
                    config.write(open('config.ini', 'w'))
                    select_sound.play()

            if wyjdz.check_click(event):
                button_sound.play()
                main_menu()
                run = False

            if event.type == pygame.QUIT:
                button_sound.play()
                time.sleep(0.1)
                run = False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    button_sound.play()
                    main_menu()
                    run = False

        pygame.display.update()

# wyjscie z gry
def exitgame():
    running = True
    while running:
        pygame.quit()
        sys.exit()
main_menu()
