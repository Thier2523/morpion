"""Tests de l'interface texte : le clavier est simulé."""

import re

import pytest

from morpion import interface
from morpion.regles import creer_plateau

VICTOIRE_X = ["1", "4", "2", "5", "3"]
VICTOIRE_O = ["1", "4", "2", "5", "9", "6"]
MATCH_NUL = ["1", "2", "3", "5", "4", "6", "8", "7", "9"]


def sans_couleur(texte):
    """Retire les codes ANSI pour ne garder que le texte visible."""
    return re.sub(r"\033\[[0-9;]*[A-Za-z]", "", texte)


@pytest.fixture
def clavier(monkeypatch):
    """Prépare les réponses données, dans l'ordre, par input()."""

    def preparer(*saisies):
        reponses = iter(saisies)

        def faux_input(_message=""):
            try:
                reponse = next(reponses)
            except StopIteration:
                raise AssertionError("Saisie inattendue") from None
            if isinstance(reponse, type):
                raise reponse
            return reponse

        monkeypatch.setattr("builtins.input", faux_input)

    return preparer


# --- Affichage du plateau ---


def test_plateau_vide_affiche_les_numeros():
    dessin = sans_couleur(interface.formater_plateau(creer_plateau()))
    assert re.findall(r"\d", dessin) == list("123456789")


def test_plateau_affiche_les_symboles_a_leur_place():
    plateau = creer_plateau()
    plateau[0] = "X"
    plateau[8] = "O"
    dessin = sans_couleur(interface.formater_plateau(plateau))
    assert re.findall(r"[XO\d]", dessin) == list("X2345678O")


def test_seules_les_cases_gagnantes_sont_surlignees():
    plateau = ["X", "X", "X",
               "O", "O", " ",
               " ", " ", " "]
    assert interface.cases_gagnantes(plateau) == {0, 1, 2}
    assert interface.formater_plateau(plateau).count(interface.SURLIGNE) == 3


def test_aucune_case_gagnante_sans_victoire():
    assert interface.cases_gagnantes(creer_plateau()) == set()


# --- Saisie d'un coup ---


def test_coup_valide_joue_la_case_demandee(clavier):
    plateau = creer_plateau()
    clavier("5")
    interface.demander_coup(plateau, "X")
    assert plateau[4] == "X"


@pytest.mark.parametrize(
    "saisie, message",
    [
        ("abc", "Entre un nombre"),
        ("", "Entre un nombre"),
        ("0", "hors plateau"),
        ("10", "hors plateau"),
        ("1", "occupée"),
    ],
)
def test_saisie_invalide_redemande_un_coup(clavier, capsys, saisie, message):
    plateau = creer_plateau()
    plateau[0] = "X"
    clavier(saisie, "2")
    interface.demander_coup(plateau, "O")
    assert message in capsys.readouterr().out
    assert plateau == ["X", "O"] + [" "] * 7


# --- Partie complète ---


@pytest.mark.parametrize(
    "coups, message, scores_attendus",
    [
        pytest.param(VICTOIRE_X, "joueur X a gagné", {"X": 1, "O": 0}, id="X"),
        pytest.param(VICTOIRE_O, "joueur O a gagné", {"X": 0, "O": 1}, id="O"),
        pytest.param(MATCH_NUL, "Match nul", {"X": 0, "O": 0}, id="nul"),
    ],
)
def test_fin_de_partie(clavier, capsys, coups, message, scores_attendus):
    scores = {"X": 0, "O": 0}
    clavier(*coups)
    interface.jouer_partie(scores, "X")
    assert message in sans_couleur(capsys.readouterr().out)
    assert scores == scores_attendus


# --- Enchaînement des parties ---


def test_rejouer_change_le_premier_joueur_et_garde_les_scores(clavier, capsys):
    # Mêmes cases deux fois : X gagne, puis O, qui commence la seconde partie.
    clavier(*VICTOIRE_X, "o", *VICTOIRE_X, "n")
    interface.main()
    sortie = sans_couleur(capsys.readouterr().out)
    assert "joueur X a gagné" in sortie
    assert "joueur O a gagné" in sortie
    assert "X : 1   |   O : 1" in sortie
    assert "À bientôt" in sortie


@pytest.mark.parametrize("interruption", [KeyboardInterrupt, EOFError])
def test_interruption_quitte_proprement(clavier, capsys, interruption):
    clavier("1", interruption)
    interface.main()
    assert "À bientôt" in capsys.readouterr().out
