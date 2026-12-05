class Piece:
    def __init__(self, color, row, column):
        self.color = color
        self.row = row
        self.column = column
        self.has_moved = False

    def get_position(self):
        return self.row,self.column

    
class Pawn(Piece):
    def __init__(self, color, row, column):
        super().__init__(color, row, column)
        self.symbol = "P"

def can_move_pawn(board, start, end, en_passant_target=None):
    start_row, start_column = start
    end_row, end_column = end
    piece = board[start_row][start_column]

    if piece not in ("white_pawn", "black_pawn"):
        return False

    color = piece.split("_")[0]
    direction = -1 if color == "white" else 1
    starting_row = 6 if color == "white" else 1

    row_difference = end_row - start_row
    column_difference = end_column - start_column
    target = board[end_row][end_column]

    if column_difference == 0 and target is None:
        if row_difference == direction:
            return True

        if start_row == starting_row and row_difference == 2 * direction:
            middle_row = start_row + direction
            return board[middle_row][start_column] is None

    if abs(column_difference) == 1 and row_difference == direction:
        if target is not None:
            enemy_color = "black" if color == "white" else "white"
            return (
                target.startswith(enemy_color + "_")
                and not target.endswith("_king")
            )
    if (
        end == en_passant_target
        and target is None
        and abs(column_difference) == 1
        and row_difference == direction
    ):
        enemy_color = "black" if color == "white" else "white"
        return board[start_row][end_column] == f"{enemy_color}_pawn"
    return False
