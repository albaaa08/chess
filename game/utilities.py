

import os
import pygame

WHITE = "White"
BLACK = "Black"

# Couleurs de l'échiquier
WHITE_COLOR = (148, 103, 189)  # Violet clair (pour les cases "blanches")
BLACK_COLOR = (65, 15, 100)    # Violet très foncé (pour les cases "noires")

# Couleurs des pastilles (coups possibles)
GREEN_COLOR = (0, 0, 0)        # Noir pour les coups possibles
BLUE_COLOR = (255, 0, 0)       # Rouge pour les coups de capture
RED_COLOR = (255, 0, 0)        # Rouge (déjà défini, mais on le garde pour les messages)

# Autres constantes (à garder)
ROWS = 8
COLS = 8
SQUARE_SIZE = 75  # Taille des cases (ajuste si nécessaire)
WIDTH = COLS * SQUARE_SIZE
HEIGHT = ROWS * SQUARE_SIZE


# Chemin vers le dossier des images (à adapter si nécessaire)
ASSETS_DIR = os.path.join(os.path.dirname(__file__), "..", "Assets")

def load_piece_image(piece_name: str):
    """
    Charge une image de pièce depuis le dossier 'assets'.
    Args:
        piece_name: Nom de la pièce (ex: "whitePawn", "blackRook").
    Returns:
        Surface Pygame de l'image, ou une surface vide si l'image n'est pas trouvée.
    """
    try:
        # Construit le chemin complet (ex: "assets/whitePawn.png")
        image_path = os.path.join(ASSETS_DIR, f"{piece_name}.png")
        image = pygame.image.load(image_path).convert_alpha()
        # Redimensionne l'image si nécessaire (optionnel)
        if SQUARE_SIZE != 80:  # Si SQUARE_SIZE est différent de 80
            image = pygame.transform.scale(image, (SQUARE_SIZE, SQUARE_SIZE))
        return image
    except FileNotFoundError:
        print(f"⚠️ Image non trouvée : {image_path}")
        # Retourne une surface transparente si l'image n'est pas trouvée
        surface = pygame.Surface((SQUARE_SIZE, SQUARE_SIZE), pygame.SRCALPHA)
        return surface
    except Exception as e:
        print(f"❌ Erreur lors du chargement de {piece_name}: {e}")
        surface = pygame.Surface((SQUARE_SIZE, SQUARE_SIZE), pygame.SRCALPHA)
        return surface