import pygame

pygame.init()

WINDOW_SIZE = 640
CELL_SIZE = WINDOW_SIZE // 8

LIGHT_COLOR = (240, 217, 181)
DARK_COLOR = (181, 136, 99)

screen = pygame.display.set_mode((WINDOW_SIZE, WINDOW_SIZE))
pygame.display.set_caption("Шахматы")
clock = pygame.time.Clock()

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

    pygame.display.flip()
    clock.tick(60)

pygame.quit()