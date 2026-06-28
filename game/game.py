import asyncio
import time
import pygame
import sys
from game.board import Board
from game.utilities import BLACK, WHITE, WIDTH, HEIGHT, SQUARE_SIZE, GREEN_COLOR, BLUE_COLOR, RED_COLOR
from AI.minimax import Minimax

pygame.mixer.quit()
pygame.font.init()

class Game:
    def __init__(self, minimax_player: str = BLACK, depth: int = 1, ai_enabled: bool = True):
        pygame.init()
        pygame.mixer.quit()
        self.win = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption("Chess")
        self.board = Board()
        self.clock = pygame.time.Clock()
        self.minimax_player = minimax_player
        self.minimax_depth = depth
        self.minimax = Minimax(minimax_player, depth)
        self.ai_enabled = ai_enabled

    async def handle_click(self, x: int, y: int):
        """Gère un clic de la souris."""
        row, col = y // SQUARE_SIZE, x // SQUARE_SIZE
        if 0 <= row < 8 and 0 <= col < 8:
            print(f"Clic humain en ({row}, {col})")  # Debug
            self.board.select(row, col)
            if self.ai_enabled and self.board.turn == self.minimax_player and not self.board.winner:
                print(f"Tour de l'IA ({self.minimax_player})")  # Debug
                await self.minimax_move()
            else:
                print(f"Tour du joueur ({self.board.turn})")  # Debug

    async def minimax_move(self):
        """L'IA joue un coup, même en échec."""
        start_time = time.time()
        timeout = 1.0  # Timeout de 1 seconde

        try:
            print(f"L'IA ({self.minimax_player}) réfléchit...")
            _, best_move = self.minimax.minimax_with_timeout(
                self.board,
                self.minimax_depth,
                float("-inf"),
                float("inf"),
                True,
                start_time,
                timeout
            )
            if best_move:
                piece_pos, move_pos = best_move
                print(f"IA joue : {piece_pos} -> {move_pos} en {time.time() - start_time:.2f}s")
                self.board.select(piece_pos[0], piece_pos[1])
                self.board.select(move_pos[0], move_pos[1])
            else:
                print(f"Aucun coup trouvé pour l'IA ({self.minimax_player}) ! Passe son tour.")
                self.board.change_turn()
        except Exception as e:
            print(f"Erreur dans minimax_move : {e}")
            self.board.change_turn()
        await asyncio.sleep(0)

    async def run(self):
        running = True
        while running:
            self.clock.tick(60)
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.MOUSEBUTTONDOWN:
                    x, y = pygame.mouse.get_pos()
                    if event.button == 1:  # Clic gauche
                        await self.handle_click(x, y)
                    elif event.button == 3:  # Clic droit
                        if self.board.undo_move():
                            print("Dernier coup annulé !")
                        else:
                            print("Aucun coup à annuler !")
                elif event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
                    self.board = Board()
                    self.board.move_history = []
            self.board.draw(self.win)
            self.draw_valid_moves()
            self.draw_warnings()
            pygame.display.update()
            await asyncio.sleep(0)  # essentiel pour pygbag, ne freeze pas le navigateur
        pygame.quit()
        # pas de sys.exit() ici, voir remarque ci-dessous


    def draw_valid_moves(self):
        """Dessine les mouvements valides avec des pastilles noires et rouges."""
        if self.board.selected_piece and self.board.valid_moves:
            for row, col in self.board.valid_moves:
                # Vérifie si le coup est une capture (case non vide)
                target_piece = self.board.board[row][col]
                if target_piece is not None:
                    color = BLUE_COLOR  # Rouge pour les captures (BLUE_COLOR = rouge dans utilities.py)
                else:
                    color = GREEN_COLOR  # Noir pour les coups normaux (GREEN_COLOR = noir dans utilities.py)

                pygame.draw.circle(
                    self.win,
                    color,
                    (col * SQUARE_SIZE + SQUARE_SIZE // 2, row * SQUARE_SIZE + SQUARE_SIZE // 2),
                    15,  # Taille de la pastille (ajuste si nécessaire)
                )

    def draw_warnings(self):
        """Affiche les messages d'avertissement."""
        if self.board.warning:
            font = pygame.font.SysFont("comicsans", 50)
            text = font.render(self.board.warning, 1, RED_COLOR)
            self.win.blit(text, (WIDTH // 2 - text.get_width() // 2, HEIGHT // 2 - text.get_height() // 2))
        if self.board.winner:
            font = pygame.font.SysFont("comicsans", 50)
            text = font.render(self.board.winner, 1, (255, 255, 255))
            self.win.blit(text, (WIDTH // 2 - text.get_width() // 2, HEIGHT // 2 - text.get_height() // 2))