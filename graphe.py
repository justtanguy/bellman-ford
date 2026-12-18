"""Lecture et validation d'un graphe orienté pondéré depuis un fichier texte.

Format attendu, une arête par ligne :

    noeud_depart noeud_arrivee poids

- les champs sont séparés par des espaces ou des tabulations ;
- les noeuds peuvent être des entiers ou des chaînes (ils sont gardés comme texte) ;
- le poids est un entier ou un décimal, éventuellement négatif ;
- les lignes vides et les lignes commençant par # sont ignorées ;
- une ligne avec un seul mot déclare un noeud isolé (sans arête).
"""

from decimal import Decimal, InvalidOperation


class ErreurGraphe(Exception):
    """Fichier absent, illisible ou mal formé."""


class Graphe:
    """Graphe orienté pondéré : liste de noeuds (ordre d'apparition) et liste d'arêtes."""

    def __init__(self):
        self.noeuds = []          # ordre d'apparition dans le fichier
        self.aretes = []          # tuples (depart, arrivee, poids)
        self._connus = set()

    def ajouter_noeud(self, noeud):
        if noeud not in self._connus:
            self._connus.add(noeud)
            self.noeuds.append(noeud)

    def ajouter_arete(self, depart, arrivee, poids):
        self.ajouter_noeud(depart)
        self.ajouter_noeud(arrivee)
        self.aretes.append((depart, arrivee, poids))

    def contient(self, noeud):
        return noeud in self._connus

    def est_vide(self):
        return not self.noeuds


def lire_poids(texte, numero_ligne):
    """Convertit un poids en Decimal (exact : pas d'erreur d'arrondi sur 0.1 + 0.2)."""
    try:
        poids = Decimal(texte)
    except InvalidOperation:
        raise ErreurGraphe("ligne %d : le poids '%s' n'est pas un nombre" % (numero_ligne, texte))
    if not poids.is_finite():
        raise ErreurGraphe("ligne %d : le poids '%s' doit être un nombre fini" % (numero_ligne, texte))
    return poids


def lire_graphe_depuis_lignes(lignes):
    """Construit un Graphe à partir d'un itérable de lignes de texte."""
    graphe = Graphe()
    for numero, ligne in enumerate(lignes, start=1):
        ligne = ligne.strip()
        if not ligne or ligne.startswith("#"):
            continue
        champs = ligne.split()                      # sépare sur espaces ET tabulations
        if len(champs) == 1:
            graphe.ajouter_noeud(champs[0])         # noeud isolé
        elif len(champs) == 3:
            graphe.ajouter_arete(champs[0], champs[1], lire_poids(champs[2], numero))
        else:
            raise ErreurGraphe(
                "ligne %d : 3 champs attendus (depart arrivee poids), %d trouvé(s) : '%s'"
                % (numero, len(champs), ligne))
    return graphe


def lire_graphe(chemin):
    """Lit un fichier de graphe. Lève ErreurGraphe si le fichier est inutilisable."""
    try:
        with open(chemin, encoding="utf-8-sig") as fichier:   # utf-8-sig : tolère le BOM de Windows
            return lire_graphe_depuis_lignes(fichier)
    except FileNotFoundError:
        raise ErreurGraphe("fichier introuvable : %s" % chemin)
    except IsADirectoryError:
        raise ErreurGraphe("%s est un dossier, pas un fichier" % chemin)
    except PermissionError:
        raise ErreurGraphe("accès refusé au fichier : %s" % chemin)
    except UnicodeDecodeError:
        raise ErreurGraphe("le fichier %s n'est pas un texte UTF-8 valide" % chemin)
    except OSError as erreur:
        raise ErreurGraphe("impossible de lire %s : %s" % (chemin, erreur))
