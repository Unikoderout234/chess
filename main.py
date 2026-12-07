from pathlib import Path
import pygame
from math import ceil
from pieces import (
    can_move_bishop,
    can_move_king,
    can_move_knight,
    can_move_pawn,
    can_move_queen,
    can_move_rook,
    is_in_check,
    can_castle,
)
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
menu_font = pygame.font.SysFont("arial", 40)
play_button = pygame.Rect(0, 0, 220, 65)
play_button.center = screen.get_rect().center
input_font = pygame.font.SysFont("arial", 22)
settings_title_font = pygame.font.SysFont("arial", 32)
white_name = "White"
black_name = "Black"
custom_names = False
names_checkbox = pygame.Rect(160, 130, 20, 20)

white_input = pygame.Rect(160, 205, 185, 40)
black_input = pygame.Rect(365, 205, 185, 40)
active_input = None
time_options = [1, 3, 5, 10, 15]
time_index = 2
time_button = pygame.Rect(200, 380, 310, 45)
start_button = pygame.Rect(200, 680, 310, 55)
increment_options = [0, 1, 2, 3, 5, 10]
increment_index = 0
increment_minutes_input = pygame.Rect(200, 480, 145, 45)
increment_button = pygame.Rect(365, 480, 145, 45)
board_themes = [
    ("Классика", (240, 210, 180), (180, 130, 100)),
    ("Зелёная", (238, 238, 210), (118, 150, 86)),
    ("Синяя", (222, 227, 230), (100, 135, 165)),
    ("Серая", (225, 225, 225), (125, 125, 125)),
    ("Фиолетовая", (235, 220, 240), (145, 110, 165)),
]
theme_index = 0
theme_button = pygame.Rect(200, 570, 310, 45)
image_folder = Path(__file__).parent / "image"
piece_images = {}

for color in ("white", "black"):
    for name in ("pawn", "rook", "knight", "bishop", "queen", "king"):
        image_path = image_folder / f"{color}_{name}.png"
        image = pygame.image.load(str(image_path)).convert_alpha()
        image = image.subsurface(image.get_bounding_rect(min_alpha=128)).copy()
        max_size = CELL_SIZE - 18
        scale = min(
            max_size / image.get_width(),
            max_size / image.get_height()
        )
        size = (
            max(1, round(image.get_width() * scale)),
            max(1, round(image.get_height() * scale))
        )
        piece_images[f"{color}_{name}"] = pygame.transform.smoothscale(
            image, size
        )

back_row = [
    "rook", "knight", "bishop", "queen",
    "king", "bishop", "knight", "rook",
]

board = [[None for column in range(8)] for row in range(8)]

for column in range(8):
    board[0][column] = f"black_{back_row[column]}"
    board[1][column] = "black_pawn"
    board[6][column] = "white_pawn"
    board[7][column] = f"white_{back_row[column]}"

selected_square = None
turn = "white"
running = True
selected_square = None
turn = "white"
en_passant_target = None


def can_move_piece(board, start, end, en_passant_target):
    piece = board[start[0]][start[1]]

    if piece is None:
        return False

    if piece.endswith("_pawn"):
        return can_move_pawn(board, start, end, en_passant_target)

    if piece.endswith("_knight"):
        return can_move_knight(board, start, end)
    if piece.endswith("_queen"):
        return can_move_queen(board, start, end)

    if piece.endswith("_king"):
        return can_move_king(board, start, end)
    if piece.endswith("_bishop"):
        return can_move_bishop(board, start, end)

    if piece.endswith("_rook"):
        return can_move_rook(board, start, end)
    return False


def is_legal_move(board, start, end, en_passant_target):
    piece = board[start[0]][start[1]]

    if (
        piece is not None
        and piece.endswith("_king")
        and start[0] == end[0]
        and abs(end[1] - start[1]) == 2
    ):
        return can_castle(board, start, end, castling_rights)
    if not can_move_piece(board, start, end, en_passant_target):
        return False

    start_row, start_column = start
    end_row, end_column = end
    piece = board[start_row][start_column]
    color = piece.split("_")[0]

    test_board = [row.copy() for row in board]

    if (
        piece.endswith("_pawn")
        and end == en_passant_target
        and test_board[end_row][end_column] is None
        and end_column != start_column
    ):
        test_board[start_row][end_column] = None

    test_board[end_row][end_column] = piece
    test_board[start_row][start_column] = None

    return not is_in_check(test_board, color)


def get_game_result(board, turn, en_passant_target):
    for row in range(8):
        for column in range(8):
            piece = board[row][column]

            if piece is None or not piece.startswith(turn + "_"):
                continue

            for end_row in range(8):
                for end_column in range(8):
                    if is_legal_move(
                        board,
                        (row, column),
                        (end_row, end_column),
                        en_passant_target
                    ):
                        return None

    if is_in_check(board, turn):
        winner = "Чёрные" if turn == "white" else "Белые"
        return f"Мат! {winner} победили"

    return "Пат! Ничья"


promotion_square = None
promotion_options = ["queen", "rook", "bishop", "knight"]
running = True
promotion_buttons = []

for index in range(4):
    button = pygame.Rect(0, 0, CELL_SIZE, CELL_SIZE)
    button.topleft = (
        screen.get_width() // 2 - CELL_SIZE * 2 + index * CELL_SIZE,
        screen.get_height() // 2 - CELL_SIZE // 2
    )
    promotion_buttons.append(button)
game_result = None
menu_images = {}

for color in ("white", "black"):
    for name in ("king", "queen"):
        image_path = image_folder / f"{color}_{name}.png"
        image = pygame.image.load(str(image_path)).convert_alpha()
        image = image.subsurface(
            image.get_bounding_rect(min_alpha=128)
        ).copy()

        scale = min(85 / image.get_width(), 150 / image.get_height())
        size = (
            max(1, round(image.get_width() * scale)),
            max(1, round(image.get_height() * scale))
        )
        menu_images[f"{color}_{name}"] = pygame.transform.smoothscale(
            image, size
        )
menu_background = pygame.Surface(screen.get_size())
top_color = (65, 75, 90)
bottom_color = (38, 45, 56)

for y in range(screen.get_height()):
    ratio = y / (screen.get_height() - 1)
    color = tuple(
        round(top + (bottom - top) * ratio)
        for top, bottom in zip(top_color, bottom_color)
    )
    pygame.draw.line(
        menu_background,
        color,
        (0, y),
        (screen.get_width() - 1, y)
    )
custom_time = False
time_checkbox = pygame.Rect(180, 280, 20, 20)

hours_input = pygame.Rect(200, 350, 90, 40)
minutes_input = pygame.Rect(310, 350, 90, 40)
seconds_input = pygame.Rect(420, 350, 90, 40)
hours_text = "0"
minutes_text = "5"
seconds_text = "0"

starting_seconds = 5 * 60
settings_error = ""
castling_rights = {
    "white": {"kingside": True, "queenside": True},
    "black": {"kingside": True, "queenside": True},
}
increment_text_value = "0"
increment_minutes_text = "0"
increment_seconds = 0
custom_increment = False
increment_checkbox = pygame.Rect(170, 425, 20, 20)
custom_theme = False
theme_checkbox = pygame.Rect(170, 535, 20, 20)
theme_buttons = [
    pygame.Rect(160 + index * 80, 575, 70, 50)
    for index in range(5)
]
remaining_time = {"white": 0.0, "black": 0.0}
last_tick = pygame.time.get_ticks()


def format_time(seconds):
    total = max(0, ceil(seconds))
    minutes, seconds = divmod(total, 60)
    hours, minutes = divmod(minutes, 60)

    if hours:
        return f"{hours:02d}:{minutes:02d}:{seconds:02d}"

    return f"{minutes:02d}:{seconds:02d}"


board_flipped = False
flip_font = pygame.font.SysFont("arial", 18)
flip_button = pygame.Rect(0, 0, 130, 32)
flip_button.midtop = (screen.get_width() // 2, 18)
restart_button = pygame.Rect(0, 0, 220, 45)
restart_button.center = (
    screen.get_width() // 2,
    screen.get_height() // 2 + 85
)


def board_to_screen(row, column):
    if board_flipped:
        row = 7 - row
        column = 7 - column

    return (
        SIDE_MARGIN + column * CELL_SIZE,
        PANEL_WIDTH + row * CELL_SIZE
    )


while running:
    now = pygame.time.get_ticks()
    elapsed = (now - last_tick) / 1000
    last_tick = now

    if current_screen == "game" and game_result is None:
        remaining_time[turn] = max(0, remaining_time[turn] - elapsed)

        if remaining_time[turn] == 0:
            winner = "Чёрные" if turn == "white" else "Белые"
            game_result = f"Время вышло! {winner} победили"
            selected_square = None
            promotion_square = None
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        if current_screen == "game" and game_result is not None:
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if restart_button.collidepoint(event.pos):
                    board = [[None for _ in range(8)] for _ in range(8)]

                    for column in range(8):
                        board[0][column] = f"black_{back_row[column]}"
                        board[1][column] = "black_pawn"
                        board[6][column] = "white_pawn"
                        board[7][column] = f"white_{back_row[column]}"

                    turn = "white"
                    selected_square = None
                    en_passant_target = None
                    promotion_square = None
                    game_result = None
                    board_flipped = False

                    castling_rights = {
                        "white": {"kingside": True, "queenside": True},
                        "black": {"kingside": True, "queenside": True},
                    }

                    current_screen = "settings"
                    continue

        if current_screen == "game":
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if flip_button.collidepoint(event.pos):
                    board_flipped = not board_flipped
                    selected_square = None
                    continue
        if current_screen == "game":
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if flip_button.collidepoint(event.pos):
                    board_flipped = not board_flipped
                    selected_square = None
                    continue

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if current_screen == "menu":

                if play_button.collidepoint(event.pos):
                    current_screen = "settings"
        if current_screen == "settings":
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if names_checkbox.collidepoint(event.pos):
                    custom_names = not custom_names
                    active_input = None
                elif custom_names and white_input.collidepoint(event.pos):
                    active_input = "white"
                elif custom_names and black_input.collidepoint(event.pos):
                    active_input = "black"
                elif time_checkbox.collidepoint(event.pos):
                    custom_time = not custom_time
                    active_input = None
                elif custom_time and hours_input.collidepoint(event.pos):
                    active_input = "hours"
                elif custom_time and minutes_input.collidepoint(event.pos):
                    active_input = "minutes"
                elif custom_time and seconds_input.collidepoint(event.pos):
                    active_input = "seconds"
                elif increment_checkbox.collidepoint(event.pos):
                    custom_increment = not custom_increment
                    active_input = None
                elif (
                    custom_increment
                    and increment_minutes_input.collidepoint(event.pos)
                ):
                    active_input = "increment_minutes"
                elif custom_increment and increment_button.collidepoint(event.pos):
                    active_input = "increment"
                elif theme_checkbox.collidepoint(event.pos):
                    custom_theme = not custom_theme
                    active_input = None

                    if not custom_theme:
                        theme_index = 0
                        _, LIGHT_COLOR, DARK_COLOR = board_themes[0]

                elif custom_theme and any(
                    button.collidepoint(event.pos)
                    for button in theme_buttons
                ):
                    for index, button in enumerate(theme_buttons):
                        if button.collidepoint(event.pos):
                            theme_index = index
                            _, LIGHT_COLOR, DARK_COLOR = board_themes[index]
                            break

                    active_input = None
                elif start_button.collidepoint(event.pos):
                    active_input = None
                    settings_error = ""
                    increment_seconds = 0

                    if custom_increment:
                        values = [
                            increment_minutes_text,
                            increment_text_value,
                        ]

                        if not all(
                            value.isascii() and value.isdecimal()
                            for value in values
                        ):
                            settings_error = (
                                "Ошибка: добавление — целые числа от 0"
                            )
                            continue

                        minutes, seconds = map(int, values)
                        increment_seconds = minutes * 60 + seconds
                    starting_seconds = 5 * 60

                    if custom_time:
                        values = [hours_text, minutes_text, seconds_text]

                        if not all(
                            value.isascii() and value.isdecimal()
                            for value in values
                        ):
                            settings_error = "Ошибка: введи целые числа от 0"
                            continue

                        hours, minutes, seconds = map(int, values)
                        starting_seconds = hours * 3600 + minutes * 60 + seconds

                        if starting_seconds == 0:
                            settings_error = "Ошибка: время должно быть больше 0"
                            continue
                    if custom_names:
                        white_name = white_name.strip() or "white"
                        black_name = black_name.strip() or "black"
                    else:
                        white_name = "white"
                        black_name = "black"
                    remaining_time = {
                        "white": float(starting_seconds),
                        "black": float(starting_seconds),
                    }
                    last_tick = pygame.time.get_ticks()
                    current_screen = "game"
                else:
                    active_input = None

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_BACKSPACE:
                if active_input == "white":
                    white_name = white_name[:-1]
                elif active_input == "black":
                    black_name = black_name[:-1]
                elif active_input == "hours":
                    hours_text = hours_text[:-1]
                elif active_input == "minutes":
                    minutes_text = minutes_text[:-1]
                elif active_input == "seconds":
                    seconds_text = seconds_text[:-1]
                elif active_input == "increment":
                    increment_text_value = increment_text_value[:-1]
                elif active_input == "increment_minutes":
                    increment_minutes_text = increment_minutes_text[:-1]
        if event.type == pygame.TEXTINPUT:
            if active_input == "white":
                new_name = white_name + event.text
                if input_font.size(new_name)[0] <= white_input.width - 20:
                    white_name = new_name
            elif active_input == "black":
                new_name = black_name + event.text
                if input_font.size(new_name)[0] <= black_input.width - 20:
                    black_name = new_name
            elif active_input == "hours":
                if len(hours_text + event.text) <= 4:
                    hours_text += event.text
            elif active_input == "minutes":
                if len(minutes_text + event.text) <= 4:
                    minutes_text += event.text
            elif active_input == "seconds":
                if len(seconds_text + event.text) <= 4:
                    seconds_text += event.text
            elif active_input == "increment":
                if len(increment_text_value + event.text) <= 4:
                    increment_text_value += event.text
            elif active_input == "increment_minutes":
                if len(increment_minutes_text + event.text) <= 4:
                    increment_minutes_text += event.text
        if current_screen == "game" and promotion_square is not None:
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                for index, button in enumerate(promotion_buttons):
                    if button.collidepoint(event.pos):
                        row, column = promotion_square
                        color = board[row][column].split("_")[0]
                        choice = promotion_options[index]
                        board[row][column] = f"{color}_{choice}"

                        promotion_square = None
                        selected_square = None
                        turn = "black" if turn == "white" else "white"
                        game_result = get_game_result(
                            board, turn, en_passant_target
                        )
                        break

                continue
        if (
            current_screen == "game"
            and promotion_square is None
            and game_result is None
        ):
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                column = (event.pos[0] - SIDE_MARGIN) // CELL_SIZE
                row = (event.pos[1] - PANEL_WIDTH) // CELL_SIZE
                if board_flipped:
                    row = 7 - row
                    column = 7 - column

                if 0 <= row < 8 and 0 <= column < 8:
                    piece = board[row][column]

                    if piece is not None and piece.startswith(turn + "_"):
                        selected_square = (row, column)

                    elif selected_square is not None:
                        start_row, start_column = selected_square
                        moving_piece = board[start_row][start_column]

                        if is_legal_move(
                            board,
                            selected_square,
                            (row, column),
                            en_passant_target
                        ):
                            if (
                                moving_piece.endswith("_pawn")
                                and (row, column) == en_passant_target
                                and board[row][column] is None
                                and column != start_column
                            ):
                                board[start_row][column] = None

                            en_passant_target = None

                            if (
                                moving_piece.endswith("_pawn")
                                and abs(row - start_row) == 2
                            ):
                                en_passant_target = (
                                    (row + start_row) // 2,
                                    column
                                )

                            moving_color = moving_piece.split("_")[0]
                            captured_piece = board[row][column]

                            if (
                                moving_piece.endswith("_king")
                                and abs(column - start_column) == 2
                            ):
                                rook_column = 7 if column == 6 else 0
                                rook_destination = 5 if column == 6 else 3
                                board[row][rook_destination] = (
                                    board[row][rook_column]
                                )
                                board[row][rook_column] = None

                            if moving_piece.endswith("_king"):
                                castling_rights[moving_color]["kingside"] = False
                                castling_rights[moving_color]["queenside"] = False

                            for color, home_row in (("white", 7), ("black", 0)):
                                for rook_column, side in (
                                    (0, "queenside"),
                                    (7, "kingside"),
                                ):
                                    rook_square = (home_row, rook_column)

                                    if (
                                        moving_piece == f"{color}_rook"
                                        and selected_square == rook_square
                                    ):
                                        castling_rights[color][side] = False

                                    if (
                                        captured_piece == f"{color}_rook"
                                        and (row, column) == rook_square
                                    ):
                                        castling_rights[color][side] = False

                            board[row][column] = moving_piece
                            board[start_row][start_column] = None
                            if (
                                moving_piece.endswith("_pawn")
                                and row in (0, 7)
                            ):
                                promotion_square = (row, column)
                            else:
                                turn = "black" if turn == "white" else "white"
                                game_result = get_game_result(
                                    board, turn, en_passant_target
                                )

                        selected_square = None
                else:
                    selected_square = None
    screen.fill((38, 40, 44))
    if current_screen == "menu":
        screen.blit(menu_background, (0, 0))
        decorations = [
            ("white_king", 65),
            ("white_queen", 160),
            ("black_queen", screen.get_width() - 160),
            ("black_king", screen.get_width() - 65),
        ]

        for name, x in decorations:
            image = menu_images[name]
            rect = image.get_rect(
                midbottom=(x, play_button.centery + 75)
            )
            screen.blit(image, rect)
        pygame.draw.rect(
            screen, (80, 130, 70), play_button, border_radius=10
        )
        play_text = menu_font.render("Играть", True, (255, 255, 255))
        text_rect = play_text.get_rect(center=play_button.center)
        screen.blit(play_text, text_rect)
    if current_screen == "settings":
        title = settings_title_font.render(
            "Настройки партии", True, (255, 255, 255)
        )
        title_rect = title.get_rect(
            center=(screen.get_width() // 2, 80)
        )
        screen.blit(title, title_rect)
        pygame.draw.rect(
            screen, (170, 170, 170), names_checkbox, width=2
        )

        if custom_names:
            pygame.draw.lines(
                screen,
                (120, 200, 110),
                False,
                [
                    (names_checkbox.left + 5, names_checkbox.top + 12),
                    (names_checkbox.left + 10, names_checkbox.top + 18),
                    (names_checkbox.left + 20, names_checkbox.top + 5),
                ],
                width=3
            )

        names_caption = input_font.render(
            "Настроить имена игроков", True, (230, 230, 230)
        )
        names_caption_rect = names_caption.get_rect(
            midleft=(names_checkbox.right + 10, names_checkbox.centery)
        )
        screen.blit(names_caption, names_caption_rect)
        name_fields = [
            ("Белые", white_input, white_name),
            ("Чёрные", black_input, black_name),
        ]

        for caption, rect, name in name_fields:
            field_color = (60, 63, 69) if custom_names else (43, 46, 51)
            text_color = (240, 240, 240) if custom_names else (125, 130, 140)

            caption_image = input_font.render(caption, True, text_color)
            screen.blit(caption_image, (rect.x, rect.y - 30))

            pygame.draw.rect(
                screen, field_color, rect, border_radius=8
            )

            name_image = input_font.render(name, True, text_color)
            name_rect = name_image.get_rect(
                midleft=(rect.x + 10, rect.centery)
            )
            screen.blit(name_image, name_rect)
        pygame.draw.rect(
            screen, (170, 170, 170), time_checkbox, width=2
        )

        if custom_time:
            pygame.draw.lines(
                screen,
                (120, 200, 110),
                False,
                [
                    (time_checkbox.left + 4, time_checkbox.top + 10),
                    (time_checkbox.left + 8, time_checkbox.top + 15),
                    (time_checkbox.left + 16, time_checkbox.top + 4),
                ],
                width=3
            )

        time_caption = input_font.render(
            "Настроить время", True, (230, 230, 230)
        )
        caption_rect = time_caption.get_rect(
            midleft=(time_checkbox.right + 10, time_checkbox.centery)
        )
        screen.blit(time_caption, caption_rect)

        time_fields = [
            ("Часы", hours_input, hours_text),
            ("Минуты", minutes_input, minutes_text),
            ("Секунды", seconds_input, seconds_text),
        ]

        for caption, rect, value in time_fields:
            text_color = (
                (240, 240, 240) if custom_time else (125, 130, 140)
            )
            field_color = (
                (60, 63, 69) if custom_time else (43, 46, 51)
            )

            label = input_font.render(caption, True, text_color)
            screen.blit(label, (rect.x, rect.y - 28))

            pygame.draw.rect(
                screen, field_color, rect, border_radius=8
            )
            value_image = input_font.render(value, True, text_color)
            value_rect = value_image.get_rect(
                midleft=(rect.x + 10, rect.centery)
            )
            screen.blit(value_image, value_rect)
        pygame.draw.rect(
            screen, (170, 170, 170), increment_checkbox, width=2
        )

        if custom_increment:
            pygame.draw.lines(
                screen, (120, 200, 110), False,
                [
                    (increment_checkbox.left + 4, increment_checkbox.top + 10),
                    (increment_checkbox.left + 8, increment_checkbox.top + 15),
                    (increment_checkbox.left + 16, increment_checkbox.top + 4),
                ],
                width=3
            )

        increment_caption = input_font.render(
            "Добавление за каждый ход", True, (230, 230, 230)
        )
        caption_rect = increment_caption.get_rect(
            midleft=(
                increment_checkbox.right + 10,
                increment_checkbox.centery
            )
        )
        screen.blit(increment_caption, caption_rect)

        increment_fields = [
            ("Минуты", increment_minutes_input, increment_minutes_text),
            ("Секунды", increment_button, increment_text_value),
        ]

        for caption, rect, value in increment_fields:
            text_color = (
                (240, 240, 240) if custom_increment else (125, 130, 140)
            )
            field_color = (
                (60, 63, 69) if custom_increment else (43, 46, 51)
            )

            label = input_font.render(caption, True, text_color)
            screen.blit(label, (rect.x, rect.y - 27))

            pygame.draw.rect(
                screen, field_color, rect, border_radius=8
            )

            value_image = input_font.render(value, True, text_color)
            value_rect = value_image.get_rect(
                midleft=(rect.x + 10, rect.centery)
            )
            screen.blit(value_image, value_rect)

        pygame.draw.rect(
            screen, (170, 170, 170), theme_checkbox, width=2
        )

        if custom_theme:
            pygame.draw.lines(
                screen, (120, 200, 110), False,
                [
                    (theme_checkbox.left + 4, theme_checkbox.top + 10),
                    (theme_checkbox.left + 8, theme_checkbox.top + 15),
                    (theme_checkbox.left + 16, theme_checkbox.top + 4),
                ],
                width=3
            )

        theme_caption = input_font.render(
            "Настроить цвет доски", True, (230, 230, 230)
        )
        caption_rect = theme_caption.get_rect(
            midleft=(theme_checkbox.right + 10, theme_checkbox.centery)
        )
        screen.blit(theme_caption, caption_rect)

        for index, button in enumerate(theme_buttons):
            _, light, dark = board_themes[index]

            for sample_row in range(2):
                for sample_column in range(2):
                    color = (
                        light if (sample_row + sample_column) % 2 == 0
                        else dark
                    )
                    sample_rect = pygame.Rect(
                        button.x + sample_column * (button.width // 2),
                        button.y + sample_row * (button.height // 2),
                        button.width // 2,
                        button.height // 2
                    )
                    pygame.draw.rect(screen, color, sample_rect)

            if not custom_theme:
                shade = pygame.Surface(button.size, pygame.SRCALPHA)
                shade.fill((38, 40, 44, 160))
                screen.blit(shade, button.topleft)

            if index == theme_index:
                pygame.draw.rect(
                    screen, (120, 200, 110), button, width=3
                )

        theme_name = board_themes[theme_index][0]

        if theme_index == 0:
            theme_name += " (по умолчанию)"

        theme_text = input_font.render(
            theme_name, True,
            (240, 240, 240) if custom_theme else (125, 130, 140)
        )
        screen.blit(theme_text, (160, 635))
        pygame.draw.rect(
            screen, (80, 130, 70), start_button, border_radius=8
        )
        if settings_error:
            error_image = input_font.render(
                settings_error, True, (240, 80, 80)
            )
            error_rect = error_image.get_rect(
                midbottom=(start_button.centerx, start_button.top - 12)
            )
            screen.blit(error_image, error_rect)
        start_text = input_font.render(
            "Начать партию", True, (255, 255, 255)
        )
        start_rect = start_text.get_rect(center=start_button.center)
        screen.blit(start_text, start_rect)
    if current_screen == "game":
        for row in range(8):
            for column in range(8):
                if (row + column) % 2 == 0:
                    color = LIGHT_COLOR
                else:
                    color = DARK_COLOR

                pygame.draw.rect(screen, color, (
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

            letters = "hgfedcba" if board_flipped else "abcdefgh"
            letter = font.render(letters[column], True, text_color)
            letter_rect = letter.get_rect(
                bottomright=(
                    (column + 1) * CELL_SIZE + SIDE_MARGIN - 4,
                    WINDOW_SIZE + PANEL_WIDTH - 4
                )
            )
            screen.blit(letter, letter_rect)

    if current_screen == "game":
        for row in range(8):
            if row % 2 == 0:
                text_color = DARK_COLOR
            else:
                text_color = LIGHT_COLOR

            rank = row + 1 if board_flipped else 8 - row
            number = font.render(str(rank), True, text_color)
            screen.blit(number, (SIDE_MARGIN + 4,
                        row * CELL_SIZE + PANEL_WIDTH + 4))
        labels = [
            (format_time(remaining_time["black"]), 25),
            (
                format_time(remaining_time["white"]),
                WINDOW_SIZE + PANEL_WIDTH + 25
            ),
        ]

        for text, y in labels:
            label = font.render(text, True, LIGHT_COLOR)
            label_rect = label.get_rect(
                topright=(SIDE_MARGIN + WINDOW_SIZE - 15, y)
            )
            screen.blit(label, label_rect)
            player_names = [
                (black_name.strip() or "Чёрные", 25),
                (white_name.strip() or "Белые", WINDOW_SIZE + PANEL_WIDTH + 25),
            ]

        for name, y in player_names:
            name_image = input_font.render(
                name, True, (255, 255, 255)
            )
            screen.blit(name_image, (SIDE_MARGIN + 15, y))
    if current_screen == "game" and selected_square is not None:
        start_row, start_column = selected_square
        selected_piece = board[start_row][start_column]

    if current_screen == "game" and selected_square is not None:
        row, column = selected_square
        x, y = board_to_screen(row, column)
        highlight_rect = pygame.Rect(x, y, CELL_SIZE, CELL_SIZE)
        pygame.draw.rect(screen, (240, 200, 60), highlight_rect)
    if current_screen == "game":
        for color in ("white", "black"):
            if is_in_check(board, color):
                for row in range(8):
                    for column in range(8):
                        if board[row][column] == f"{color}_king":
                            x, y = board_to_screen(row, column)
                            check_rect = pygame.Rect(
                                x, y, CELL_SIZE, CELL_SIZE
                            )
                            pygame.draw.rect(
                                screen, (200, 55, 55), check_rect
                            )
    if current_screen == "game":
        for row in range(8):
            for column in range(8):
                piece = board[row][column]
                if piece is not None:
                    x, y = board_to_screen(row, column)
                    image = piece_images[piece]
                    rect = image.get_rect(
                        center=(x + CELL_SIZE // 2, y + CELL_SIZE // 2)
                    )
                    screen.blit(image, rect)
    if current_screen == "game" and selected_square is not None:
        for row in range(8):
            for column in range(8):
                if is_legal_move(
                    board,
                    selected_square,
                    (row, column),
                    en_passant_target
                ):
                    x, y = board_to_screen(row, column)
                    center = (
                        x + CELL_SIZE // 2,
                        y + CELL_SIZE // 2
                    )
                    selected_piece = board[
                        selected_square[0]
                    ][selected_square[1]]

                    is_capture = (
                        board[row][column] is not None
                        or (
                            selected_piece.endswith("_pawn")
                            and (row, column) == en_passant_target
                        )
                    )

                    if is_capture:
                        pygame.draw.circle(
                            screen,
                            (230, 65, 65),
                            center,
                            CELL_SIZE // 2 - 5,
                            width=4
                        )
                    else:
                        pygame.draw.circle(
                            screen, (130, 130, 130), center, 7
                        )
    if current_screen == "game" and promotion_square is not None:
        overlay = pygame.Surface(screen.get_size(), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 170))
        screen.blit(overlay, (0, 0))

        caption = input_font.render(
            "Выбери фигуру", True, (255, 255, 255)
        )
        caption_rect = caption.get_rect(
            center=(
                screen.get_width() // 2,
                promotion_buttons[0].top - 30
            )
        )
        screen.blit(caption, caption_rect)

        row, column = promotion_square
        color = board[row][column].split("_")[0]

        for index, button in enumerate(promotion_buttons):
            pygame.draw.rect(
                screen, (90, 90, 90), button, border_radius=6
            )
            image = piece_images[f"{color}_{promotion_options[index]}"]
            image_rect = image.get_rect(center=button.center)
            screen.blit(image, image_rect)
    if current_screen == "game" and game_result is not None:
        result_panel = pygame.Rect(
            0, 0, screen.get_width() - 40, 100
        )
        result_panel.center = screen.get_rect().center

        pygame.draw.rect(
            screen, (55, 57, 62), result_panel, border_radius=10
        )
        result_image = input_font.render(
            game_result, True, (255, 255, 255)
        )
        result_rect = result_image.get_rect(center=result_panel.center)
        screen.blit(result_image, result_rect)
        pygame.draw.rect(
            screen, (80, 130, 70), restart_button, border_radius=8
        )

        restart_text = input_font.render(
            "Играть снова", True, (255, 255, 255)
        )
        restart_rect = restart_text.get_rect(
            center=restart_button.center
        )
        screen.blit(restart_text, restart_rect)
    if current_screen == "game":
        pygame.draw.rect(
            screen, (65, 70, 80), flip_button, border_radius=6
        )
        flip_text = flip_font.render(
            "Перевернуть", True, (240, 240, 240)
        )
        flip_rect = flip_text.get_rect(center=flip_button.center)
        screen.blit(flip_text, flip_rect)
    pygame.display.flip()
    clock.tick(60)

pygame.quit()
