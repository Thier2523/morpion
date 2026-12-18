"""Règles du morpion, sans saisie ni affichage.

Le plateau est une liste de neuf cases, numérotées de 0 à 8 :

    0 | 1 | 2
    3 | 4 | 5
    6 | 7 | 8
"""

JOUEUR_X = "X"
JOUEUR_O = "O"
CASE_VIDE = " "
NB_CASES = 9

ALIGNEMENTS = (
    (0, 1, 2), (3, 4, 5), (6, 7, 8),  # lignes
    (0, 3, 6), (1, 4, 7), (2, 5, 8),  # colonnes
    (0, 4, 8), (2, 4, 6),             # diagonales
)


def creer_plateau():
    """Renvoie un nouveau plateau vide."""
    return [CASE_VIDE] * NB_CASES


def jouer_coup(plateau, indice, joueur):
    """Place le symbole du joueur sur le plateau.

    Lève une ValueError, sans modifier le plateau, si le joueur est inconnu,
    si l'indice est hors plateau, si la partie est terminée ou si la case
    est occupée.
    """
    if joueur not in (JOUEUR_X, JOUEUR_O):
        raise ValueError("Joueur inconnu")
    if not 0 <= indice < NB_CASES:
        raise ValueError("Indice hors plateau")
    if partie_terminee(plateau):
        raise ValueError("La partie est terminée")
    if plateau[indice] != CASE_VIDE:
        raise ValueError("Case déjà occupée")
    plateau[indice] = joueur


def joueur_suivant(joueur):
    """Renvoie le joueur qui joue après celui donné."""
    if joueur == JOUEUR_X:
        return JOUEUR_O
    return JOUEUR_X


def trouver_gagnant(plateau):
    """Renvoie le symbole du gagnant, ou None s'il n'y en a pas."""
    for a, b, c in ALIGNEMENTS:
        if plateau[a] != CASE_VIDE and plateau[a] == plateau[b] == plateau[c]:
            return plateau[a]
    return None


def est_match_nul(plateau):
    """Indique si le plateau est plein sans gagnant."""
    return CASE_VIDE not in plateau and trouver_gagnant(plateau) is None


def partie_terminee(plateau):
    """Indique si la partie est gagnée ou nulle."""
    return trouver_gagnant(plateau) is not None or est_match_nul(plateau)
