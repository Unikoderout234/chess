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