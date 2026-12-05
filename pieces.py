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

def can_move_pawn(board, start, end):
    start_row, start_column = start
    end_row, end_column = end
    piece = board[start_row][start_column]

    direction = -1 if piece.startswith("white_") else 1

    return (
        end_column == start_column
        and end_row == start_row + direction
        and board[end_row][end_column] is None
    )
