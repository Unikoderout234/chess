import pygame

pygame.init()

WINDOW_SIZE = 640
SIDE_MARGIN = 35
PANEL_WIDTH = 70
CELL_SIZE = WINDOW_SIZE // 8

LIGHT_COLOR = (240, 210, 180)
DARK_COLOR = (180, 130, 100)

screen = pygame.display.set_mode((
    WINDOW_SIZE + SIDE_MARGIN * 2,
    WINDOW_SIZE + PANEL_WIDTH * 2
))
pygame.display.set_caption("Шахматы")
clock = pygame.time.Clock()
font = pygame.font.Font(None, 24)
current_screen = "menu"

running = True

while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    screen.fill((0, 0, 0))
    if current_screen == "game":
        for row in range(8):
            for column in range(8):
                if (row + column) % 2 == 0:
                    color = LIGHT_COLOR
                else:
                    color = DARK_COLOR

                pygame.draw.rect(screen,color, (
                    column * CELL_SIZE + SIDE_MARGIN,
                    row * CELL_SIZE + PANEL_WIDTH,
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
                    (column + 1) * CELL_SIZE + SIDE_MARGIN - 4,
                    WINDOW_SIZE + PANEL_WIDTH - 4
            )
            )
            screen.blit(letter,letter_rect)

    if current_screen == "game":
        for row in range(8):
            if row % 2 == 0:
                text_color = DARK_COLOR
            else:
                text_color = LIGHT_COLOR

            number = font.render(str(8 - row), True, text_color)
            screen.blit(number, (SIDE_MARGIN + 4,
                        row * CELL_SIZE + PANEL_WIDTH + 4))
        labels = [
            ("--:--", 25),
            ("--:--", WINDOW_SIZE + PANEL_WIDTH + 25),
        ]

        for text, y in labels:
            label = font.render(text, True, LIGHT_COLOR)
            label_rect = label.get_rect(
                topright=(SIDE_MARGIN + WINDOW_SIZE - 15, y)
            )
            screen.blit(label, label_rect)
    pygame.display.flip()
    clock.tick(60)

pygame.quit()