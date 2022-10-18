import pygame
import sys
import importlib
import time

pygame.init()
szerokosc_ekran = 1000
wysokosc_ekran = 750
screen = pygame.display.set_mode([szerokosc_ekran, wysokosc_ekran])
fps = 60
timer = pygame.time.Clock()
font_size = 21
font = pygame.font.Font('font/dogicapixelbold.ttf', font_size)
pygame.display.set_caption('despair')
# new_press = True
game_sound = pygame.mixer.Sound('sounds/savepoint.mp3')
button_sound = pygame.mixer.Sound('sounds/button.mp3')
select_sound = pygame.mixer.Sound('sounds/select.mp3')

# klasa z przyciskiem
class Button:
    def __init__(self, text, x_pos, y_pos, length, wysokoscekran, enabled):
        self.text = text
        self.x_pos = x_pos
        self.y_pos = y_pos
        self.length = length
        self.wysokosc_ekran = wysokoscekran
        self.enabled = enabled
        self.draw()

    # funkcja rysowania przycisku
    def draw(self):
        # zmienne potrzebne do narysowania przycisku
        button_text = font.render(self.text, True, 'white')
        button_rect = pygame.rect.Rect((self.x_pos, self.y_pos), (self.length, self.wysokosc_ekran))

        # obliczanie dlugosci i wysokosci przycisku aby potem wycentrowac tekst
        text_length = self.x_pos + self.length / 2 - (button_text.get_size()[0] / 2)
        text_wysokosc_ekran = self.wysokosc_ekran / 2 + self.y_pos - font_size / 2

        # Wygląd przycisku jeżeli JEST wciskany
        if self.enabled:
            # jesli przycisk jest nacisniety zmienia kolor
            if self.check_pressing():
                pygame.draw.rect(screen, 'white', button_rect, 0, 0)
                button_text = font.render(self.text, True, 'black')
            else:
                pygame.draw.rect(screen, 'black', button_rect, 0, 0)
        # Wygląd przycisku jeżeli NIE JEST wciskany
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

# ekran menu glownego
def main_menu():
    run = True
    while run:
        screen.fill('black')
        timer.tick(fps)
        title_image = pygame.image.load('art/title.png')
        title_size = 750
        title = pygame.transform.scale(title_image, (title_size, title_size))
        screen.blit(title, ((szerokosc_ekran/2-title_size/2), -220))
        # przyciski
        graj = Button('GRAJ', ((szerokosc_ekran - 312) / 2), 325, 312, 65, True)
        skiny = Button('SKINY!!!', ((szerokosc_ekran - 250) / 2), 325+90, 250, 50, True)
        opcje = Button('OPCJE', ((szerokosc_ekran - 250) / 2), 325+90+75, 250, 50, True)
        wyjdz = Button('WYJDZ', ((szerokosc_ekran - 250) / 2), 325+90+(75*2), 250, 50, True)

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
                button_sound.play()
                skins()

            if opcje.check_click(event):
                button_sound.play()

            if wyjdz.check_click(event):
                button_sound.play()
                time.sleep(0.1)
                quit()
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
        Button('Skiny', ((szerokosc_ekran - 400) / 2), 20, 400, 100, False)
        Button('Skin1', ((szerokosc_ekran - 400) / 4), 200, 100, 100, True)
        Button('Skin2', ((szerokosc_ekran - 400) / 4) * 2, 200, 100, 100, True)
        Button('Skin3', ((szerokosc_ekran - 400) / 4) * 3, 200, 100, 100, True)
        Button('Skin4', ((szerokosc_ekran - 400) / 4) * 4, 200, 100, 100, True)
        Button('Skin5', ((szerokosc_ekran - 400) / 4) * 5, 200, 100, 100, True)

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

        # pygame.display.flip()
        pygame.display.update()

    pygame.quit()

# wyjscie z gry
def quit():
    running = True
    while running:
        pygame.quit()
        sys.exit()
main_menu()
