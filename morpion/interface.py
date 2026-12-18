"""Interface texte du morpion : affichage et saisie au clavier.

Lancement depuis la racine du projet : python -m morpion.interface
"""

from morpion.regles import (
    ALIGNEMENTS,
    CASE_VIDE,
    JOUEUR_O,
    JOUEUR_X,
    creer_plateau,
    jouer_coup,
    joueur_suivant,
    partie_terminee,
    trouver_gagnant,
)

# Codes ANSI interprétés par le terminal
NORMAL = "\033[0m"
GRAS = "\033[1m"
GRIS = "\033[90m"
ROUGE = "\033[91m"
VERT = "\033[92m"
JAUNE = "\033[93m"
BLEU = "\033[94m"
SURLIGNE = "\033[7m"
EFFACER_ECRAN = "\033[2J\033[H"

COULEURS = {JOUEUR_X: ROUGE, JOUEUR_O: BLEU}
MARGE = "      "


def colorer(texte, *styles):
    """Entoure le texte des styles donnés."""
    return "".join(styles) + texte + NORMAL


def cases_gagnantes(plateau):
    """Renvoie les indices des cases alignées par le gagnant."""
    gagnant = trouver_gagnant(plateau)
    if gagnant is None:
        return set()
    return {
        case
        for alignement in ALIGNEMENTS
        if all(plateau[i] == gagnant for i in alignement)
        for case in alignement
    }


def formater_case(plateau, indice, gagnantes):
    """Renvoie une case : son symbole, ou son numéro si elle est vide."""
    symbole = plateau[indice]
    if symbole == CASE_VIDE:
        return colorer(f" {indice + 1} ", GRIS)
    styles = [GRAS, COULEURS[symbole]]
    if indice in gagnantes:
        styles.append(SURLIGNE)
    return colorer(f" {symbole} ", *styles)


def formater_plateau(plateau):
    """Renvoie le dessin complet du plateau."""
    gagnantes = cases_gagnantes(plateau)
    lignes = []
    for debut in (0, 3, 6):
        cases = [
            formater_case(plateau, indice, gagnantes)
            for indice in range(debut, debut + 3)
        ]
        lignes.append(f"{MARGE}║{'│'.join(cases)}║")
    separation = f"\n{MARGE}╟───┼───┼───╢\n"
    return (
        f"{MARGE}╔═══╤═══╤═══╗\n"
        + separation.join(lignes)
        + f"\n{MARGE}╚═══╧═══╧═══╝"
    )


def afficher_ecran(plateau, scores):
    """Efface l'écran puis affiche le titre, les scores et le plateau."""
    print(EFFACER_ECRAN + colorer("     ★  MORPION  ★", GRAS, JAUNE))
    score_x = colorer(f"X : {scores[JOUEUR_X]}", ROUGE)
    score_o = colorer(f"O : {scores[JOUEUR_O]}", BLEU)
    print(f"\n     {score_x}   |   {score_o}\n")
    print(formater_plateau(plateau) + "\n")


def demander_coup(plateau, joueur):
    """Demande une case jusqu'à ce que le coup soit valide, puis le joue."""
    nom = colorer(joueur, GRAS, COULEURS[joueur])
    while True:
        saisie = input(f"  Joueur {nom}, choisis une case (1-9) : ")
        try:
            numero = int(saisie)
        except ValueError:
            print(colorer("  ✗ Entre un nombre entre 1 et 9.", JAUNE))
            continue
        try:
            jouer_coup(plateau, numero - 1, joueur)
            return
        except ValueError as erreur:
            print(colorer(f"  ✗ {erreur}.", JAUNE))


def jouer_partie(scores, premier_joueur):
    """Joue une partie complète et met à jour les scores."""
    plateau = creer_plateau()
    joueur = premier_joueur
    while not partie_terminee(plateau):
        afficher_ecran(plateau, scores)
        demander_coup(plateau, joueur)
        joueur = joueur_suivant(joueur)

    gagnant = trouver_gagnant(plateau)
    if gagnant is not None:
        scores[gagnant] += 1
    afficher_ecran(plateau, scores)
    if gagnant is None:
        print(colorer("  Match nul !", GRAS, JAUNE))
    else:
        print(colorer(f"  Bravo, le joueur {gagnant} a gagné !", GRAS, VERT))


def main():
    """Enchaîne les parties ; le joueur qui commence change à chaque fois."""
    scores = {JOUEUR_X: 0, JOUEUR_O: 0}
    premier_joueur = JOUEUR_X
    try:
        while True:
            jouer_partie(scores, premier_joueur)
            reponse = input("\n  Rejouer ? (o/n) : ").strip().lower()
            if reponse not in ("o", "oui"):
                break
            premier_joueur = joueur_suivant(premier_joueur)
    except (KeyboardInterrupt, EOFError):
        print()
    print("  À bientôt !")


if __name__ == "__main__":
    main()
