from __future__ import annotations
from copy import deepcopy
import pygame
from game.piece import Pawn, Rook, Knight, Bishop, Queen, King, Piece
from game.utilities import WHITE, BLACK, ROWS, COLS, SQUARE_SIZE, WHITE_COLOR, BLACK_COLOR

class Board:
    def __init__(self, board=None, turn=WHITE):
        if board is not None:
            # Copie légère de la structure, mais copie profonde des pièces
            self.board = [[None] * COLS for _ in range(ROWS)]
            for row in range(ROWS):
                for col in range(COLS):
                    piece = board[row][col]
                    if piece is not None:
                        if isinstance(piece, Pawn):
                            self.board[row][col] = Pawn(piece.color, row, col)
                        elif isinstance(piece, Rook):
                            self.board[row][col] = Rook(piece.color, row, col)
                        elif isinstance(piece, Knight):
                            self.board[row][col] = Knight(piece.color, row, col)
                        elif isinstance(piece, Bishop):
                            self.board[row][col] = Bishop(piece.color, row, col)
                        elif isinstance(piece, Queen):
                            self.board[row][col] = Queen(piece.color, row, col)
                        elif isinstance(piece, King):
                            self.board[row][col] = King(piece.color, row, col)
                            # Copie has_moved
                            if hasattr(piece, 'has_moved'):
                                self.board[row][col].has_moved = piece.has_moved
        else:
            self.board = self.create_board()
        self.selected_piece = None
        self.turn = turn
        self.valid_moves = []
        self.move_count = 0
        self.repetition_history = []
        self.winner = None
        self.warning = ""
        self.move_history = []

    def create_board(self):
        """
        Crée un nouvel échiquier avec les pièces en position initiale.
        Returns:
            Une liste 2D représentant l'échiquier.
        """
        board = [[None] * COLS for _ in range(ROWS)]

        # Place les pions
        for col in range(COLS):
            board[1][col] = Pawn(BLACK, 1, col)
            board[6][col] = Pawn(WHITE, 6, col)

        # Place les pièces spéciales (tours, cavaliers, fous, dame, roi)
        for col in [0, 7]:
            board[0][col] = Rook(BLACK, 0, col)
            board[7][col] = Rook(WHITE, 7, col)

        for col in [1, 6]:
            board[0][col] = Knight(BLACK, 0, col)
            board[7][col] = Knight(WHITE, 7, col)

        for col in [2, 5]:
            board[0][col] = Bishop(BLACK, 0, col)
            board[7][col] = Bishop(WHITE, 7, col)

        board[0][3] = Queen(BLACK, 0, 3)
        board[7][3] = Queen(WHITE, 7, 3)

        board[0][4] = King(BLACK, 0, 4)
        board[7][4] = King(WHITE, 7, 4)

        return board

        board = [[None] * COLS for _ in range(ROWS)]
        for row in range(ROWS):
            for col in range(COLS):
                if row == 1:
                    board[row][col] = Pawn(BLACK, row, col)
                elif row == 6:
                    board[row][col] = Pawn(WHITE, row, col)

        for row in [0, 7]:
            for col in range(COLS):
                if col in (0, 7):
                    board[row][col] = Rook(BLACK if row == 0 else WHITE, row, col)
                elif col in (1, 6):
                    board[row][col] = Knight(BLACK if row == 0 else WHITE, row, col)
                elif col in (2, 5):
                    board[row][col] = Bishop(BLACK if row == 0 else WHITE, row, col)
                elif col == 3:
                    board[row][col] = Queen(BLACK if row == 0 else WHITE, row, col)
                else:
                    board[row][col] = King(BLACK if row == 0 else WHITE, row, col)
        return board

    def change_turn(self):
        self.turn = BLACK if self.turn == WHITE else WHITE
        self.move_count += 1
        self.valid_moves = []
        print(f"Changement de tour : {self.turn}")  # Debug

    def select(self, row: int, col: int) -> None:
        if not (0 <= row < ROWS and 0 <= col < COLS):
            return

        piece = self.board[row][col]

        if self.selected_piece is not None:
            # Si le roi est sélectionné et qu'on clique sur une tour (roque)
            if isinstance(self.selected_piece, King) and isinstance(piece, Rook) and piece.color == self.selected_piece.color:
                side = "kingside" if col > self.selected_piece.col else "queenside"
                if self.can_castle(self.turn, side):
                    self.exchange_rook_and_king(side)
                    self.change_turn()
                    self.selected_piece = None
                    self.valid_moves = []
                    self.warning = ""  # Réinitialise le message d'échec
                    return

            # Si le deuxième clic est une case valide
            if (row, col) in self.valid_moves:
                self.move_piece(self.selected_piece, row, col)
                self.change_turn()
                self.selected_piece = None
                self.valid_moves = []
                self.warning = ""  # Réinitialise le message d'échec
                return

            # Réinitialise la sélection
            self.selected_piece = None
            self.valid_moves = []

        if piece is not None and hasattr(piece, 'color') and piece.color == self.turn:
            self.selected_piece = piece
            self.valid_moves = piece.get_valid_moves(self.board)
            if self.is_in_check(self.turn):
                self.warning = f"Échec pour les {self.turn} !"
                # Filtre les coups qui laissent le roi en échec
                self.valid_moves = self.filter_moves(self.valid_moves, piece)
                if not self.valid_moves:
                    self.warning = "Échec et mat !"

    def filter_moves(self, moves: list, piece: Piece) -> list:
        """
        Filtre les coups qui laissent le roi en échec.
        Args:
            moves: Liste des coups potentiels.
            piece: La pièce dont on filtre les coups.
        Returns:
            Liste des coups valides (qui ne laissent pas le roi en échec).
        """
        filtered_moves = []
        for move in moves:
            # Sauvegarde l'état actuel
            old_row, old_col = piece.row, piece.col
            old_piece = self.board[move[0]][move[1]]

            # Simule le coup
            self.board[piece.row][piece.col] = None
            self.board[move[0]][move[1]] = piece
            piece.row, piece.col = move[0], move[1]

            # Vérifie si le roi est en échec après le coup
            in_check = self.is_in_check(piece.color)

            # Annule la simulation
            self.board[move[0]][move[1]] = old_piece
            self.board[old_row][old_col] = piece
            piece.row, piece.col = old_row, old_col

            if not in_check:
                filtered_moves.append(move)
        return filtered_moves

    def move_piece(self, piece: Piece, row: int, col: int):
        if piece is None or not (0 <= row < ROWS and 0 <= col < COLS):
            return

        # Sauvegarde l'état avant le mouvement (pour undo)
        old_row, old_col = piece.row, piece.col
        old_piece = self.board[row][col]
        old_has_moved = piece.has_moved if hasattr(piece, 'has_moved') else None
        old_first_move = piece.first_move if hasattr(piece, 'first_move') else None

        # Promotion du pion
        if isinstance(piece, Pawn):
            if (piece.color == WHITE and row == 0) or (piece.color == BLACK and row == 7):
                piece = piece.promote()

        # Déplace la pièce
        self.board[piece.row][piece.col] = None
        self.board[row][col] = piece
        piece.move(row, col)

        # Met à jour has_moved pour le roi et la tour
        if isinstance(piece, (King, Rook)) and hasattr(piece, 'has_moved'):
            piece.has_moved = True

        # Sauvegarde le coup dans l'historique
        self.move_history.append({
            'piece': piece,
            'old_row': old_row,
            'old_col': old_col,
            'new_row': row,
            'new_col': col,
            'old_piece': old_piece,
            'old_has_moved': old_has_moved,  # Sauvegarde has_moved
            'old_first_move': old_first_move,  # Sauvegarde first_move
            'turn': self.turn  # Sauvegarde le tour avant le changement
        })

    def undo_move(self):
        """Annule le dernier coup joué."""
        if not self.move_history:
            print("Aucun coup à annuler !")
            return False

        last_move = self.move_history.pop()
        piece = last_move['piece']
        old_row, old_col = last_move['old_row'], last_move['old_col']
        new_row, new_col = last_move['new_row'], last_move['new_col']
        old_piece = last_move['old_piece']

        # Rétablit la pièce à sa position d'origine
        self.board[new_row][new_col] = old_piece
        self.board[old_row][old_col] = piece
        piece.row, piece.col = old_row, old_col

        # Rétablit les attributs de la pièce (INCLUANT has_moved et first_move)
        if hasattr(piece, 'has_moved') and 'old_has_moved' in last_move:
            piece.has_moved = last_move['old_has_moved']
        if hasattr(piece, 'first_move') and 'old_first_move' in last_move:
            piece.first_move = last_move['old_first_move']

        # Rétablit le tour
        self.turn = last_move['turn']

        # Réinitialise la sélection
        self.selected_piece = None
        self.valid_moves = []

        print(f"Coup annulé : {piece} de ({new_row}, {new_col}) à ({old_row}, {old_col})")
        return True

    def is_game_over(self):
        """Vérifie si la partie est terminée et met à jour le message."""
        if self.is_checkmate(WHITE):
            self.winner = "Échec et mat ! Les noirs gagnent !"
            return self.winner
        if self.is_checkmate(BLACK):
            self.winner = "Échec et mat ! Les blancs gagnent !"
            return self.winner
        if self.is_in_check(WHITE):
            self.warning = "Échec pour les blancs !"
        elif self.is_in_check(BLACK):
            self.warning = "Échec pour les noirs !"
        if self.is_stalemate(WHITE) or self.is_stalemate(BLACK):
            self.winner = "Match nul (pat) !"
            return self.winner
        if self.is_50_move_rule():
            self.winner = "Match nul (règle des 50 coups) !"
            return self.winner
        if self.is_3_fold_repetition():
            self.winner = "Match nul (répétition triple) !"
            return self.winner
        return False


    def is_in_check_after_move(self, piece: Piece, new_pos: tuple, temp_board: list):
        """Vérifie si un joueur est en échec après un mouvement."""
        new_board = deepcopy(temp_board)
        # Simule le mouvement
        new_board[piece.row][piece.col] = None
        new_board[new_pos[0]][new_pos[1]] = piece
        # Vérifie si le roi est en échec
        return self.is_in_check(piece.color, new_board)

    def is_stalemate(self, color: str):
        if self.is_in_check(color):
            return False
        for row in self.board:
            for piece in row:
                if piece is not None and piece.color == color:
                    if piece.get_valid_moves(self.board):
                        return False
        return True

    def is_checkmate(self, color: str):
        """Vérifie si le joueur est en échec et mat."""
        if not self.is_in_check(color):
            return False
        # Vérifie si le joueur a des coups valides
        for row in self.board:
            for piece in row:
                if piece is not None and hasattr(piece, 'color') and piece.color == color:
                    if piece.get_valid_moves(self.board):
                        return False
        return True

    def is_in_check(self, color: str, temp_board: list = None):
        """Vérifie si le ROI est en échec."""
        if temp_board is None:
            temp_board = self.board

        # Trouve le roi
        king = self.find_king(color, temp_board)
        if king is None:
            return True  # Si le roi n'existe pas, c'est un problème

        # Vérifie si une pièce adverse peut capturer le roi
        opponent_color = BLACK if color == WHITE else WHITE
        for row in temp_board:
            for piece in row:
                if piece is not None and hasattr(piece, 'color') and piece.color == opponent_color:
                    if (king.row, king.col) in piece.get_valid_moves(temp_board):
                        return True
        return False

    def find_king(self, color: str, board: list = None):
        board = board or self.board
        for row in range(ROWS):
            for col in range(COLS):
                piece = board[row][col]
                if isinstance(piece, King) and hasattr(piece, 'color') and piece.color == color:
                    return piece
        return None

    def can_castle(self, color: str, side: str):
        """Vérifie si le roque est autorisé."""
        king = self.find_king(color)
        if king is None:
            return False
        rook_col = 7 if side == "kingside" else 0
        rook = self.board[king.row][rook_col]
        if rook is None or not isinstance(rook, Rook):
            return False
        if king.has_moved or rook.has_moved:
            return False
        start, end = (king.col, rook_col) if side == "kingside" else (rook_col, king.col)
        for c in range(min(start, end) + 1, max(start, end)):
            if self.board[king.row][c] is not None:
                return False
        if self.is_in_check(color):
            return False
        return True

    def exchange_rook_and_king(self, side: str):
        """Effectue le roque en échangeant le roi et la tour."""
        king = self.find_king(self.turn)
        if king is None:
            return
        rook_col = 7 if side == "kingside" else 0
        new_king_col = 6 if side == "kingside" else 2
        new_rook_col = 5 if side == "kingside" else 3

        # Déplace le roi
        self.board[king.row][king.col] = None
        self.board[king.row][new_king_col] = king
        king.col = new_king_col
        king.has_moved = True  # Met à jour has_moved

        # Déplace la tour
        rook = self.board[king.row][rook_col]
        if rook is not None:
            self.board[king.row][rook_col] = None
            self.board[king.row][new_rook_col] = rook
            rook.col = new_rook_col
            rook.has_moved = True  # Met à jour has_moved

    def board_to_string(self):
        return "".join(str(piece) if piece is not None else "None" for row in self.board for piece in row)

    def is_50_move_rule(self):
        return self.move_count >= 50

    def is_3_fold_repetition(self):
        position = self.board_to_string()
        self.repetition_history.append(position)
        return self.repetition_history.count(position) >= 3

    def get_all_valid_moves(self, color: str):
        moves = []
        for row in self.board:
            for piece in row:
                if piece is not None and hasattr(piece, 'color') and piece.color == color:
                    potential_moves = piece.get_valid_moves(self.board)
                    if self.is_in_check(color):
                        potential_moves = self.filter_moves(potential_moves, piece)
                    moves.extend(potential_moves)
        return moves

    def draw(self, win: pygame.Surface):
        """Dessine l'échiquier et les pièces."""
        win.fill(WHITE_COLOR)  # Fond (inutile ici, mais on le garde)
        for row in range(ROWS):
            for col in range(COLS):
                # Alterne entre les deux couleurs violettes
                color = WHITE_COLOR if (row + col) % 2 == 0 else BLACK_COLOR
                pygame.draw.rect(
                    win,
                    color,
                    (col * SQUARE_SIZE, row * SQUARE_SIZE, SQUARE_SIZE, SQUARE_SIZE),
                )
                piece = self.board[row][col]
                if piece is not None and hasattr(piece, 'draw'):
                    piece.draw(win)

    def get_all_available_moves(self, color: str) -> dict:
        """Retourne tous les coups valides pour une couleur, en filtrant ceux qui laissent le roi en échec."""
        moves = {}
        for row in range(ROWS):
            for col in range(COLS):
                piece = self.board[row][col]
                if piece is not None and hasattr(piece, 'color') and piece.color == color:
                    moves[(row, col)] = []
                    potential_moves = piece.get_valid_moves(self.board)
                    # Filtre les coups qui laissent le roi en échec
                    for move in potential_moves:
                        # Sauvegarde l'état actuel
                        old_row, old_col = piece.row, piece.col
                        old_piece = self.board[move[0]][move[1]]

                        # Simule le coup
                        self.board[piece.row][piece.col] = None
                        self.board[move[0]][move[1]] = piece
                        piece.row, piece.col = move[0], move[1]

                        # Vérifie si le roi est en échec après le coup
                        in_check = self.is_in_check(color)

                        # Annule la simulation
                        self.board[move[0]][move[1]] = old_piece
                        self.board[old_row][old_col] = piece
                        piece.row, piece.col = old_row, old_col

                        if not in_check:
                            moves[(row, col)].append(move)
        return moves