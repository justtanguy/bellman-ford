"""Tests automatiques. Lancer depuis la racine du projet :

    python -m unittest discover -s tests -v
"""

import itertools
import os
import random
import sys
import tempfile
import unittest
from decimal import Decimal

RACINE = os.path.join(os.path.dirname(__file__), "..")
sys.path.insert(0, RACINE)

import main as programme
from bellman_ford import bellman_ford
from graphe import ErreurGraphe, lire_graphe, lire_graphe_depuis_lignes

EXEMPLES = os.path.join(RACINE, "exemples")


def graphe(texte):
    return lire_graphe_depuis_lignes(texte.strip("\n").split("\n"))


def d(x):
    return Decimal(str(x))


class TestLecture(unittest.TestCase):
    def test_espaces_et_tabulations(self):
        g = graphe("A B 4\nB\tC\t-2.5\nC   A   1")
        self.assertEqual(g.noeuds, ["A", "B", "C"])
        self.assertEqual(g.aretes[1], ("B", "C", d("-2.5")))

    def test_noeuds_entiers_gardes_comme_texte(self):
        g = graphe("1 2 5")
        self.assertEqual(g.noeuds, ["1", "2"])

    def test_commentaires_et_lignes_vides(self):
        g = graphe("# commentaire\n\nA B 1\n   \n")
        self.assertEqual(len(g.aretes), 1)

    def test_noeud_isole(self):
        g = graphe("A B 1\nC")
        self.assertEqual(g.noeuds, ["A", "B", "C"])

    def test_graphe_vide(self):
        self.assertTrue(graphe("").est_vide())

    def test_mauvais_nombre_de_champs(self):
        with self.assertRaises(ErreurGraphe) as contexte:
            graphe("A B 1\nA B")
        self.assertIn("ligne 2", str(contexte.exception))

    def test_poids_invalides(self):
        for mauvais in ("abc", "NaN", "inf", "1,5"):
            with self.assertRaises(ErreurGraphe, msg=mauvais):
                graphe("A B %s" % mauvais)

    def test_fichier_introuvable(self):
        with self.assertRaises(ErreurGraphe):
            lire_graphe("n_existe_pas.txt")

    def test_dossier_au_lieu_de_fichier(self):
        with self.assertRaises(ErreurGraphe):
            lire_graphe(EXEMPLES)


class TestAlgorithme(unittest.TestCase):
    def test_exemple_de_l_enonce(self):
        r = bellman_ford(graphe("A B 4\nA C 2\nB C -3\nB D 2\nC D 3\nD B 1"), "A")
        self.assertEqual(r.distances, {"A": 0, "B": 4, "C": 1, "D": 4})
        self.assertEqual(r.chemin_vers("D"), ["A", "B", "C", "D"])
        self.assertIsNone(r.cycle_negatif)

    def test_poids_negatifs_sans_cycle(self):
        r = bellman_ford(lire_graphe(os.path.join(EXEMPLES, "poids_negatifs.txt")), "S")
        self.assertEqual(r.distances["D"], -2)
        self.assertEqual(r.chemin_vers("D"), ["S", "B", "C", "A", "D"])
        self.assertIsNone(r.cycle_negatif)

    def test_cycle_negatif(self):
        r = bellman_ford(lire_graphe(os.path.join(EXEMPLES, "cycle_negatif.txt")), "A")
        self.assertIsNotNone(r.cycle_negatif)
        self.assertEqual(r.cycle_negatif[0], r.cycle_negatif[-1])
        self.assertEqual(set(r.cycle_negatif), {"B", "C", "D"})
        self.assertEqual(r.poids_cycle, d("-1.5"))
        self.assertEqual(r.affectes, {"B", "C", "D", "F"})
        self.assertEqual(r.distances["E"], 3)          # E n'est pas touché par le cycle
        self.assertNotIn("G", r.distances)

    def test_cycle_negatif_non_atteignable_est_ignore(self):
        r = bellman_ford(graphe("A B 1\nX Y -5\nY X 1"), "A")
        self.assertIsNone(r.cycle_negatif)
        self.assertEqual(r.distances, {"A": 0, "B": 1})

    def test_boucle_negative(self):
        r = bellman_ford(graphe("A A -1\nA B 2"), "A")
        self.assertEqual(r.cycle_negatif, ["A", "A"])

    def test_boucle_positive_ignoree(self):
        r = bellman_ford(graphe("A A 3\nA B 2"), "A")
        self.assertIsNone(r.cycle_negatif)
        self.assertEqual(r.distances["B"], 2)

    def test_inatteignables_et_isoles(self):
        r = bellman_ford(graphe("A B 1\nC D 1\nE"), "A")
        self.assertEqual(set(r.distances), {"A", "B"})
        self.assertIsNone(r.chemin_vers("E"))

    def test_source_seule(self):
        r = bellman_ford(graphe("A"), "A")
        self.assertEqual(r.distances, {"A": 0})

    def test_source_inconnue(self):
        with self.assertRaises(KeyError):
            bellman_ford(graphe("A B 1"), "Z")

    def test_aretes_paralleles_prend_la_moins_chere(self):
        r = bellman_ford(graphe("A B 5\nA B 2"), "A")
        self.assertEqual(r.distances["B"], 2)

    def test_decimaux_exacts(self):
        r = bellman_ford(graphe("A B 0.1\nB C 0.2"), "A")
        self.assertEqual(r.distances["C"], d("0.3"))

    def test_contre_force_brute_sur_graphes_aleatoires(self):
        """Comparaison avec un calcul de référence (Floyd-Warshall) sur des graphes sans cycle négatif."""
        hasard = random.Random(2026)
        for _ in range(200):
            n = hasard.randint(1, 7)
            noms = [str(i) for i in range(n)]
            lignes = []
            for u, v in itertools.permutations(range(n), 2):
                if hasard.random() < 0.4:
                    lignes.append("%d %d %d" % (u, v, hasard.randint(-2, 9)))
            g = lire_graphe_depuis_lignes(noms[:1] + lignes + noms)
            reference = floyd_warshall(g)
            r = bellman_ford(g, noms[0])
            if reference is None:                           # cycle négatif quelque part
                continue
            if r.cycle_negatif is not None:
                self.fail("faux cycle négatif : %s" % lignes)
            for noeud in g.noeuds:
                attendu = reference[(noms[0], noeud)]
                if attendu is None:
                    self.assertNotIn(noeud, r.distances)
                else:
                    self.assertEqual(r.distances[noeud], attendu, lignes)
                    chemin = r.chemin_vers(noeud)
                    self.assertEqual(chemin[0], noms[0])
                    self.assertEqual(chemin[-1], noeud)


def floyd_warshall(g):
    """Référence indépendante. Renvoie None s'il existe un cycle négatif."""
    inf = None
    dist = {(u, v): (Decimal(0) if u == v else inf) for u in g.noeuds for v in g.noeuds}
    for u, v, w in g.aretes:
        if dist[(u, v)] is inf or w < dist[(u, v)]:
            dist[(u, v)] = w
    for k in g.noeuds:
        for i in g.noeuds:
            for j in g.noeuds:
                if dist[(i, k)] is not inf and dist[(k, j)] is not inf:
                    somme = dist[(i, k)] + dist[(k, j)]
                    if dist[(i, j)] is inf or somme < dist[(i, j)]:
                        dist[(i, j)] = somme
    if any(dist[(u, u)] < 0 for u in g.noeuds):
        return None
    return dist


class TestLigneDeCommande(unittest.TestCase):
    def lancer(self, *arguments):
        import contextlib
        import io
        sortie, erreur = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(sortie), contextlib.redirect_stderr(erreur):
            try:
                code = programme.main(list(arguments))
            except SystemExit as e:
                code = e.code
        return code, sortie.getvalue(), erreur.getvalue()

    def test_sortie_de_l_enonce(self):
        code, sortie, _ = self.lancer(os.path.join(EXEMPLES, "simple.txt"))
        self.assertEqual(code, 0)
        self.assertEqual(sortie, (
            "Plus courts chemins depuis le nœud A :\n"
            "Vers B : distance = 4, chemin : A → B\n"
            "Vers C : distance = 1, chemin : A → B → C\n"
            "Vers D : distance = 4, chemin : A → B → C → D\n"))

    def test_source_choisie(self):
        code, sortie, _ = self.lancer(os.path.join(EXEMPLES, "simple.txt"), "--source", "B")
        self.assertEqual(code, 0)
        self.assertIn("depuis le nœud B", sortie)
        self.assertIn("Vers A : inatteignable", sortie)

    def test_source_inconnue(self):
        code, _, erreur = self.lancer(os.path.join(EXEMPLES, "simple.txt"), "-s", "Z")
        self.assertEqual(code, 1)
        self.assertIn("n'existe pas", erreur)

    def test_fichier_absent(self):
        code, _, erreur = self.lancer("absent.txt")
        self.assertEqual(code, 1)
        self.assertIn("introuvable", erreur)

    def test_alerte_cycle_negatif(self):
        code, sortie, _ = self.lancer(os.path.join(EXEMPLES, "cycle_negatif.txt"))
        self.assertEqual(code, 0)
        self.assertIn("ALERTE", sortie)

    def test_graphe_vide(self):
        code, sortie, _ = self.lancer(os.path.join(EXEMPLES, "vide.txt"))
        self.assertEqual(code, 0)
        self.assertIn("vide", sortie)

    def test_format_invalide(self):
        with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False, encoding="utf-8") as f:
            f.write("A B\n")
        try:
            code, _, erreur = self.lancer(f.name)
        finally:
            os.remove(f.name)
        self.assertEqual(code, 1)
        self.assertIn("ligne 1", erreur)


if __name__ == "__main__":
    unittest.main()
