"""Tests des règles du morpion."""

import pytest

from morpion.regles import (
    creer_plateau,
    est_match_nul,
    jouer_coup,
    joueur_suivant,
    partie_terminee,
    trouver_gagnant,
)


@pytest.fixture
def plateau():
    """Plateau vide, recréé pour chaque test."""
    return creer_plateau()


# --- Plateau de départ ---


def test_plateau_initial_contient_neuf_cases_vides(plateau):
    assert plateau == [" "] * 9


def test_partie_non_terminee_au_depart(plateau):
    assert trouver_gagnant(plateau) is None
    assert not est_match_nul(plateau)
    assert not partie_terminee(plateau)


# --- Coups valides et coups refusés ---


@pytest.mark.parametrize("indice", [0, 4, 8])
def test_coup_valide_modifie_seulement_la_case_choisie(plateau, indice):
    jouer_coup(plateau, indice, "X")
    assert plateau[indice] == "X"
    assert plateau.count(" ") == 8


def test_case_occupee_refusee(plateau):
    jouer_coup(plateau, 0, "X")
    with pytest.raises(ValueError, match="occupée"):
        jouer_coup(plateau, 0, "O")
    assert plateau[0] == "X"


@pytest.mark.parametrize("indice", [-1, 9])
def test_indice_hors_plateau_refuse(plateau, indice):
    with pytest.raises(ValueError, match="hors plateau"):
        jouer_coup(plateau, indice, "X")
    assert plateau == [" "] * 9


def test_joueur_inconnu_refuse(plateau):
    with pytest.raises(ValueError, match="inconnu"):
        jouer_coup(plateau, 0, "Z")
    assert plateau == [" "] * 9


def test_coup_refuse_apres_une_victoire():
    plateau = ["X", "X", "X",
               "O", "O", " ",
               " ", " ", " "]
    with pytest.raises(ValueError, match="terminée"):
        jouer_coup(plateau, 5, "O")
    assert plateau[5] == " "


# --- Alternance des joueurs ---


def test_alternance_des_joueurs():
    assert joueur_suivant("X") == "O"
    assert joueur_suivant("O") == "X"


# --- Victoires ---


@pytest.mark.parametrize("joueur", ["X", "O"])
@pytest.mark.parametrize(
    "cases",
    [
        pytest.param((0, 1, 2), id="ligne-haut"),
        pytest.param((3, 4, 5), id="ligne-milieu"),
        pytest.param((6, 7, 8), id="ligne-bas"),
        pytest.param((0, 3, 6), id="colonne-gauche"),
        pytest.param((1, 4, 7), id="colonne-milieu"),
        pytest.param((2, 5, 8), id="colonne-droite"),
        pytest.param((0, 4, 8), id="diagonale-descendante"),
        pytest.param((2, 4, 6), id="diagonale-montante"),
    ],
)
def test_alignement_gagnant(plateau, cases, joueur):
    for case in cases:
        jouer_coup(plateau, case, joueur)
    assert trouver_gagnant(plateau) == joueur
    assert partie_terminee(plateau)


def test_alignement_de_symboles_differents_ne_gagne_pas():
    plateau = ["X", "X", "O",
               " ", " ", " ",
               " ", " ", " "]
    assert trouver_gagnant(plateau) is None
    assert not partie_terminee(plateau)


# --- Match nul ---


def test_match_nul():
    plateau = ["X", "O", "X",
               "X", "O", "O",
               "O", "X", "X"]
    assert trouver_gagnant(plateau) is None
    assert est_match_nul(plateau)
    assert partie_terminee(plateau)


def test_plateau_plein_avec_gagnant_n_est_pas_un_match_nul():
    plateau = ["X", "X", "X",
               "O", "O", "X",
               "O", "X", "O"]
    assert trouver_gagnant(plateau) == "X"
    assert not est_match_nul(plateau)
