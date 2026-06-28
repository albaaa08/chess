import time
from copy import deepcopy
from game.piece import King, Queen, Rook, Bishop, Knight, Pawn
from game.utilities import BLACK, WHITE, ROWS, COLS
from game.board import Board

class Minimax:
    def __init__(self, minimax_player: str, depth: int = 1):
        self.depth = depth
        self.minimax_player = minimax_player
        self.non_minimax_player = BLACK if minimax_player == WHITE else WHITE
        self.piece_values = {
            King: 1000,
            Queen: 9,
            Rook: 5,
            Bishop: 3,
            Knight: 3,
            Pawn: 1,
        }
        self.cache = {}  # Cache pour les positions déjà évaluées

    def heuristic(self, board: Board):
        """Heuristique simple : évalue le matériel sur l'échiquier."""
        score = 0
        for row in board.board:
            for piece in row:
                if piece is not None:
                    value = self.piece_values[type(piece)]
                    score += value if piece.color == self.minimax_player else -value
        # Pénalité extrême si échec et mat
        if board.is_checkmate(self.minimax_player):
            score -= 100000
        return score

    def minimax_with_timeout(self, board: Board, depth: int, alpha: float, beta: float, maximizing_player: bool, start_time: float, timeout: float):
        """
        Algorithme Minimax avec élagage alpha-bêta et timeout.
        Args:
            board: L'échiquier actuel.
            depth: Profondeur de recherche.
            alpha: Meilleure valeur pour le joueur maximisant.
            beta: Meilleure valeur pour le joueur minimisant.
            maximizing_player: True si c'est le tour du joueur maximisant.
            start_time: Temps de départ pour le timeout.
            timeout: Temps maximum autorisé (en secondes).
        Returns:
            (score, best_move): Le score et le meilleur coup trouvé.
        """
        # Vérifie le timeout
        if time.time() - start_time > timeout:
            return 0, None

        # Utilise le cache pour éviter de recalculer les mêmes positions
        board_key = str(board.board) + str(depth) + str(maximizing_player)
        if board_key in self.cache:
            return self.cache[board_key]

        # Condition d'arrêt : profondeur = 0 ou fin de partie
        if depth == 0 or board.is_game_over():
            score = self.heuristic(board)
            self.cache[board_key] = (score, None)
            return score, None

        # Détermine la couleur du joueur actuel
        color = self.minimax_player if maximizing_player else self.non_minimax_player

        # Récupère tous les coups valides (filtrés pour éviter les échecs)
        all_moves = board.get_all_available_moves(color)

        # Si aucun coup n'est disponible
        if not all_moves:
            if board.is_in_check(color):
                # Échec et mat : retourne une valeur extrême
                return -100000 if maximizing_player else 100000, None
            else:
                # Pat : retourne 0
                return 0, None

        if maximizing_player:
            max_eval = float("-inf")
            best_move = None
            for piece_pos, moves in all_moves.items():
                for move in moves:
                    # Vérifie le timeout
                    if time.time() - start_time > timeout:
                        return max_eval, best_move

                    # Crée une copie de l'échiquier
                    board_copy = Board(deepcopy(board.board), board.turn)

                    # Simule le coup
                    board_copy.select(piece_pos[0], piece_pos[1])
                    board_copy.select(move[0], move[1])

                    # Évalue le coup
                    eval_score, _ = self.minimax_with_timeout(
                        board_copy, depth - 1, alpha, beta, False, start_time, timeout
                    )

                    if eval_score > max_eval:
                        max_eval = eval_score
                        best_move = (piece_pos, move)

                    # Élagage alpha-bêta
                    alpha = max(alpha, eval_score)
                    if beta <= alpha:
                        break

            # Stocke le résultat dans le cache
            result = (max_eval, best_move)
            self.cache[board_key] = result
            return result

        else:
            min_eval = float("inf")
            best_move = None
            for piece_pos, moves in all_moves.items():
                for move in moves:
                    # Vérifie le timeout
                    if time.time() - start_time > timeout:
                        return min_eval, best_move

                    # Crée une copie de l'échiquier
                    board_copy = Board(deepcopy(board.board), board.turn)

                    # Simule le coup
                    board_copy.select(piece_pos[0], piece_pos[1])
                    board_copy.select(move[0], move[1])

                    # Évalue le coup
                    eval_score, _ = self.minimax_with_timeout(
                        board_copy, depth - 1, alpha, beta, True, start_time, timeout
                    )

                    if eval_score < min_eval:
                        min_eval = eval_score
                        best_move = (piece_pos, move)

                    # Élagage alpha-bêta
                    beta = min(beta, eval_score)
                    if beta <= alpha:
                        break

            # Stocke le résultat dans le cache
            result = (min_eval, best_move)
            self.cache[board_key] = result
            return result