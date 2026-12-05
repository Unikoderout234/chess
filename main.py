import pygame

pygame.init()

WINDOW_SIZE = 640
CELL_SIZE = WINDOW_SIZE // 8

LIGHT_COLOR = (240, 210, 180)
DARK_COLOR = (180, 130, 100)

screen = pygame.display.set_mode((WINDOW_SIZE, WINDOW_SIZE))
pygame.display.set_caption("Шахматы")
clock = pygame.time.Clock()
font = pygame.font.Font(None, 24)

running = True

while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    for row in range(8):
        for column in range(8):
            if (row + column) % 2 == 0:
                color = LIGHT_COLOR
            else:
                color = DARK_COLOR

            pygame.draw.rect(screen,color, (
                column * CELL_SIZE,
                row * CELL_SIZE,
                CELL_SIZE,
                CELL_SIZE
            ))
    for column in range(8):
        if (7 + column) % 2 == 0:
            text_color = DARK_COLOR
        else:
            text_color = LIGHT_COLOR

        letter = font.render("abcdefgh"[column], True, text_color)
        letter_rect = letter.get_rect(
            bottomright=(
                (column + 1) * CELL_SIZE - 4,
                WINDOW_SIZE - 4
        )
        )
        screen.blit(letter,letter_rect)

    for row in range(8):
        if row % 2 == 0:
            text_color = DARK_COLOR
        else:
            text_color = LIGHT_COLOR

        number = font.render(str(8 - row), True, text_color)
        screen.blit(number, (4, row * CELL_SIZE + 4))
    pygame.display.flip()
    clock.tick(60)

pygame.quit()