from game.utilities import load_piece_image, SQUARE_SIZE, WHITE, BLACK, ROWS, COLS

class Piece:
    def __init__(self, color: str, row: int, col: int):
        self.color = color
        self.row = row
        self.col = col
        self.image = None

    def draw(self, win):
        if self.image:
            win.blit(self.image, (self.col * SQUARE_SIZE, self.row * SQUARE_SIZE))

    def move(self, row: int, col: int):
        self.row = row
        self.col = col

    def get_valid_moves(self, board: list) -> list:
        raise NotImplementedError("This method should be overridden by specific pieces")

    def copy(self):
        return self.__class__(self.color, self.row, self.col)



class Pawn(Piece):
    def __init__(self, color: str, row: int, col: int):
        super().__init__(color, row, col)
        self.image = load_piece_image(f"{color}Pawn")
        self.first_move = True

    def __str__(self):
        return f"P{self.color} at {self.row},{self.col}"
    
    # Ajoute cette méthode à la classe Pawn
    def promote(self):
        """Promouvoir le pion en Dame (ou autre pièce)."""
        return Queen(self.color, self.row, self.col)

    def get_valid_moves(self, board: list) -> list:
        moves = []
        direction = -1 if self.color == WHITE else 1
        start_row = 6 if self.color == WHITE else 1

        # Mouvement vers l'avant
        new_row = self.row + direction
        if 0 <= new_row < ROWS and board[new_row][self.col] is None:
            moves.append((new_row, self.col))
            # Double mouvement depuis la position de départ
            if self.row == start_row:
                new_row = self.row + 2 * direction
                if 0 <= new_row < ROWS and board[new_row][self.col] is None:
                    moves.append((new_row, self.col))

        # Captures diagonales
        for dc in [-1, 1]:
            new_row = self.row + direction
            new_col = self.col + dc
            if 0 <= new_row < ROWS and 0 <= new_col < COLS:
                target = board[new_row][new_col]
                if target is not None and hasattr(target, 'color') and target.color != self.color:
                    moves.append((new_row, new_col))
        return moves



class Rook(Piece):
    def __init__(self, color: str, row: int, col: int):
        super().__init__(color, row, col)
        self.image = load_piece_image(f"{color}Rook")
        self.has_moved = False

    def __str__(self):
        return f"R{self.color} at {self.row},{self.col}"

    def get_valid_moves(self, board: list) -> list:
        moves = []
        directions = [(1, 0), (-1, 0), (0, 1), (0, -1)]
        for dr, dc in directions:
            for i in range(1, 8):
                new_row, new_col = self.row + dr * i, self.col + dc * i
                if 0 <= new_row < ROWS and 0 <= new_col < COLS:
                    target = board[new_row][new_col]
                    if target is None:
                        moves.append((new_row, new_col))
                    else:
                        if hasattr(target, 'color') and target.color != self.color:
                            moves.append((new_row, new_col))
                        break
                else:
                    break
        return moves



class Knight(Piece):
    def __init__(self, color: str, row: int, col: int):
        super().__init__(color, row, col)
        self.image = load_piece_image(f"{color}Knight")
        self.possible_moves = [
            (2, 1), (2, -1), (-2, 1), (-2, -1),
            (1, 2), (1, -2), (-1, 2), (-1, -2)
        ]

    def __str__(self):
        return f"Kn{self.color} at {self.row},{self.col}"

    def get_valid_moves(self, board: list) -> list:
        moves = []
        for dr, dc in self.possible_moves:
            new_row, new_col = self.row + dr, self.col + dc
            if 0 <= new_row < ROWS and 0 <= new_col < COLS:
                target = board[new_row][new_col]
                if target is None or (hasattr(target, 'color') and target.color != self.color):
                    moves.append((new_row, new_col))
        return moves



class Bishop(Piece):
    def __init__(self, color: str, row: int, col: int):
        super().__init__(color, row, col)
        self.image = load_piece_image(f"{color}Bishop")

    def __str__(self):
        return f"B{self.color} at {self.row},{self.col}"

    def get_valid_moves(self, board: list) -> list:
        moves = []
        directions = [(1, 1), (1, -1), (-1, 1), (-1, -1)]
        for dr, dc in directions:
            for i in range(1, 8):
                new_row, new_col = self.row + dr * i, self.col + dc * i
                if 0 <= new_row < ROWS and 0 <= new_col < COLS:
                    target = board[new_row][new_col]
                    if target is None:
                        moves.append((new_row, new_col))
                    else:
                        if hasattr(target, 'color') and target.color != self.color:
                            moves.append((new_row, new_col))
                        break
                else:
                    break
        return moves


class Queen(Piece):
    def __init__(self, color: str, row: int, col: int):
        super().__init__(color, row, col)
        self.image = load_piece_image(f"{color}Queen")

    def __str__(self):
        return f"Q{self.color} at {self.row},{self.col}"

    def get_valid_moves(self, board: list) -> list:
        moves = []
        # Combinaison des mouvements de la Tour et du Fou
        directions = [(1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1)]
        for dr, dc in directions:
            for i in range(1, 8):
                new_row, new_col = self.row + dr * i, self.col + dc * i
                if 0 <= new_row < ROWS and 0 <= new_col < COLS:
                    target = board[new_row][new_col]
                    if target is None:
                        moves.append((new_row, new_col))
                    else:
                        if hasattr(target, 'color') and target.color != self.color:
                            moves.append((new_row, new_col))
                        break
                else:
                    break
        return moves


class King(Piece):
    def __init__(self, color: str, row: int, col: int):
        super().__init__(color, row, col)
        self.image = load_piece_image(f"{color}King")
        self.has_moved = False

    def __str__(self):
        return f"K{self.color} at {self.row},{self.col}"

    def get_valid_moves(self, board: list) -> list:
        moves = []
        for dr in [-1, 0, 1]:
            for dc in [-1, 0, 1]:
                if dr == 0 and dc == 0:
                    continue
                new_row, new_col = self.row + dr, self.col + dc
                if 0 <= new_row < ROWS and 0 <= new_col < COLS:
                    target = board[new_row][new_col]
                    if target is None or (hasattr(target, 'color') and target.color != self.color):
                        moves.append((new_row, new_col))
        return moves