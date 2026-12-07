
import unittest

from pieces import (
    can_move_pawn,
    can_move_knight,
    can_move_bishop,
    can_move_rook,
    can_move_queen,
    can_move_king,
    is_in_check,
)


def create_board():
    return [[None for _ in range(8)] for _ in range(8)]


class TestPawn(unittest.TestCase):

    def test_single_and_double_step(self):
        board = create_board()
        board[6][4] = "white_pawn"

        self.assertTrue(can_move_pawn(board, (6, 4), (5, 4)))
        self.assertTrue(can_move_pawn(board, (6, 4), (4, 4)))

    def test_double_step_blocked(self):
        board = create_board()
        board[6][4] = "white_pawn"
        board[5][4] = "black_pawn"

        self.assertFalse(can_move_pawn(board, (6, 4), (4, 4)))

    def test_capture_enemy_piece(self):
        board = create_board()
        board[4][4] = "white_pawn"
        board[3][5] = "black_pawn"

        self.assertTrue(can_move_pawn(board, (4, 4), (3, 5)))


class TestKnight(unittest.TestCase):

    def test_valid_l_shaped_move(self):
        board = create_board()
        board[4][4] = "white_knight"

        self.assertTrue(can_move_knight(board, (4, 4), (2, 5)))

    def test_invalid_move(self):
        board = create_board()
        board[4][4] = "white_knight"

        self.assertFalse(can_move_knight(board, (4, 4), (2, 4)))

    def test_cannot_capture_own_piece(self):
        board = create_board()
        board[4][4] = "white_knight"
        board[2][5] = "white_pawn"

        self.assertFalse(can_move_knight(board, (4, 4), (2, 5)))


class TestBishop(unittest.TestCase):

    def test_valid_diagonal_move(self):
        board = create_board()
        board[4][4] = "white_bishop"

        self.assertTrue(can_move_bishop(board, (4, 4), (2, 2)))

    def test_cannot_jump_over_pieces(self):
        board = create_board()
        board[4][4] = "white_bishop"
        board[3][3] = "white_pawn"

        self.assertFalse(can_move_bishop(board, (4, 4), (2, 2)))


class TestRook(unittest.TestCase):

    def test_valid_straight_move(self):
        board = create_board()
        board[4][4] = "white_rook"

        self.assertTrue(can_move_rook(board, (4, 4), (4, 1)))

    def test_cannot_jump_over_pieces(self):
        board = create_board()
        board[4][4] = "white_rook"
        board[4][2] = "black_pawn"

        self.assertFalse(can_move_rook(board, (4, 4), (4, 1)))


class TestQueen(unittest.TestCase):

    def test_valid_diagonal_move(self):
        board = create_board()
        board[4][4] = "white_queen"

        self.assertTrue(can_move_queen(board, (4, 4), (2, 2)))

    def test_valid_straight_move(self):
        board = create_board()
        board[4][4] = "white_queen"

        self.assertTrue(can_move_queen(board, (4, 4), (4, 1)))


class TestKing(unittest.TestCase):

    def test_one_square_move(self):
        board = create_board()
        board[4][4] = "white_king"

        self.assertTrue(can_move_king(board, (4, 4), (3, 4)))

    def test_cannot_move_two_squares(self):
        board = create_board()
        board[4][4] = "white_king"

        self.assertFalse(can_move_king(board, (4, 4), (2, 4)))


class TestCheckDetection(unittest.TestCase):

    def test_king_in_check_from_rook(self):
        board = create_board()
        board[0][4] = "black_king"
        board[0][0] = "white_rook"

        self.assertTrue(is_in_check(board, "black"))

    def test_check_blocked_by_piece(self):
        board = create_board()
        board[0][4] = "black_king"
        board[0][0] = "white_rook"
        board[0][2] = "black_pawn"

        self.assertFalse(is_in_check(board, "black"))


if __name__ == "__main__":
    unittest.main()
