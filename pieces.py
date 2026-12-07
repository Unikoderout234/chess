class Piece:
    def __init__(self, color, row, column):
        self.color = color
        self.row = row
        self.column = column
        self.has_moved = False

    def get_position(self):
        return self.row, self.column


class Pawn(Piece):
    def __init__(self, color, row, column):
        super().__init__(color, row, column)
        self.symbol = "P"

    def can_move(self, board, end, en_passant_target=None):
        end_row, end_column = end
        target = board[end_row][end_column]

        direction = -1 if self.color == "white" else 1
        starting_row = 6 if self.color == "white" else 1
        enemy_color = "black" if self.color == "white" else "white"

        row_difference = end_row - self.row
        column_difference = end_column - self.column

        if column_difference == 0 and target is None:
            if row_difference == direction:
                return True

            if (
                self.row == starting_row
                and row_difference == 2 * direction
            ):
                return board[self.row + direction][self.column] is None

        if abs(column_difference) == 1 and row_difference == direction:
            if target is not None:
                return (
                    target.startswith(enemy_color + "_")
                    and not target.endswith("_king")
                )

            if end == en_passant_target:
                return board[self.row][end_column] == f"{enemy_color}_pawn"

        return False


class Knight(Piece):
    def can_move(self, board, end):
        end_row, end_column = end
        target = board[end_row][end_column]

        row_distance = abs(end_row - self.row)
        column_distance = abs(end_column - self.column)

        if (row_distance, column_distance) not in ((1, 2), (2, 1)):
            return False

        if target is not None:
            if (
                target.startswith(self.color + "_")
                or target.endswith("_king")
            ):
                return False

        return True


class Bishop(Piece):
    def can_move(self, board, end):
        return can_move_line(
            board, self.get_position(), end, diagonal=True
        )


class Rook(Piece):
    def can_move(self, board, end):
        return can_move_line(board, self.get_position(), end)


class Queen(Piece):
    def can_move(self, board, end):
        start = self.get_position()
        return (
            can_move_line(board, start, end)
            or can_move_line(board, start, end, diagonal=True)
        )


class King(Piece):
    def can_move(self, board, end):
        end_row, end_column = end
        target = board[end_row][end_column]

        row_distance = abs(end_row - self.row)
        column_distance = abs(end_column - self.column)

        if max(row_distance, column_distance) != 1:
            return False

        if target is not None:
            if (
                target.startswith(self.color + "_")
                or target.endswith("_king")
            ):
                return False

        return True


def can_move_pawn(board, start, end, en_passant_target=None):
    row, column = start
    piece = board[row][column]

    if piece not in ("white_pawn", "black_pawn"):
        return False

    color = piece.split("_")[0]
    pawn = Pawn(color, row, column)
    return pawn.can_move(board, end, en_passant_target)


def can_move_knight(board, start, end):
    row, column = start
    color = board[row][column].split("_")[0]
    knight = Knight(color, row, column)
    return knight.can_move(board, end)


def can_move_line(board, start, end, diagonal=False):
    start_row, start_column = start
    end_row, end_column = end
    piece = board[start_row][start_column]
    target = board[end_row][end_column]

    row_difference = end_row - start_row
    column_difference = end_column - start_column

    if start == end:
        return False

    if diagonal:
        if abs(row_difference) != abs(column_difference):
            return False
    elif row_difference != 0 and column_difference != 0:
        return False

    if target is not None:
        color = piece.split("_")[0]
        if target.startswith(color + "_") or target.endswith("_king"):
            return False

    row_step = (row_difference > 0) - (row_difference < 0)
    column_step = (column_difference > 0) - (column_difference < 0)

    row = start_row + row_step
    column = start_column + column_step

    while (row, column) != end:
        if board[row][column] is not None:
            return False
        row += row_step
        column += column_step

    return True


def can_move_bishop(board, start, end):
    row, column = start
    color = board[row][column].split("_")[0]
    bishop = Bishop(color, row, column)
    return bishop.can_move(board, end)


def can_move_rook(board, start, end):
    row, column = start
    color = board[row][column].split("_")[0]
    rook = Rook(color, row, column)
    return rook.can_move(board, end)


def can_move_queen(board, start, end):
    row, column = start
    color = board[row][column].split("_")[0]
    queen = Queen(color, row, column)
    return queen.can_move(board, end)


def can_move_king(board, start, end):
    row, column = start
    color = board[row][column].split("_")[0]
    king = King(color, row, column)
    return king.can_move(board, end)


def is_square_attacked(board, square, attacking_color):
    target_row, target_column = square

    for row in range(8):
        for column in range(8):
            piece = board[row][column]

            if piece is None or not piece.startswith(attacking_color + "_"):
                continue

            name = piece.split("_")[1]
            row_distance = abs(target_row - row)
            column_distance = abs(target_column - column)

            if name == "pawn":
                direction = -1 if attacking_color == "white" else 1
                if (
                    target_row - row == direction
                    and column_distance == 1
                ):
                    return True

            elif name == "knight":
                if (row_distance, column_distance) in ((1, 2), (2, 1)):
                    return True

            elif name == "king":
                if max(row_distance, column_distance) == 1:
                    return True

            else:
                diagonal = row_distance == column_distance
                straight = row == target_row or column == target_column

                if name == "bishop":
                    matches = diagonal
                elif name == "rook":
                    matches = straight
                elif name == "queen":
                    matches = diagonal or straight
                else:
                    continue

                if not matches or (row, column) == square:
                    continue

                row_step = (target_row > row) - (target_row < row)
                column_step = (
                    (target_column > column) - (target_column < column)
                )
                check_row = row + row_step
                check_column = column + column_step

                while (check_row, check_column) != square:
                    if board[check_row][check_column] is not None:
                        break
                    check_row += row_step
                    check_column += column_step
                else:
                    return True

    return False


def is_in_check(board, color):
    enemy_color = "black" if color == "white" else "white"

    for row in range(8):
        for column in range(8):
            if board[row][column] == f"{color}_king":
                return is_square_attacked(
                    board, (row, column), enemy_color
                )

    raise ValueError(f"На доске отсутствует король: {color}")


def can_castle(board, start, end, castling_rights):
    row, column = start
    end_row, end_column = end
    piece = board[row][column]

    if piece not in ("white_king", "black_king"):
        return False

    color = piece.split("_")[0]
    home_row = 7 if color == "white" else 0
    enemy_color = "black" if color == "white" else "white"

    if start != (home_row, 4):
        return False

    if end_row != home_row or end_column not in (2, 6):
        return False

    kingside = end_column == 6
    side = "kingside" if kingside else "queenside"
    rook_column = 7 if kingside else 0

    if not castling_rights[color][side]:
        return False

    if board[row][rook_column] != f"{color}_rook":
        return False

    empty_columns = (5, 6) if kingside else (1, 2, 3)

    if any(board[row][col] is not None for col in empty_columns):
        return False

    if is_in_check(board, color):
        return False

    step = 1 if kingside else -1

    for king_column in (4 + step, end_column):
        test_board = [rank.copy() for rank in board]
        test_board[row][4] = None
        test_board[row][king_column] = piece

        if king_column == end_column:
            test_board[row][rook_column] = None
            test_board[row][end_column - step] = f"{color}_rook"

        if is_square_attacked(
            test_board, (row, king_column), enemy_color
        ):
            return False

    return True
