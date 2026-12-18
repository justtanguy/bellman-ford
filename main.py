"""Interface en ligne de commande : plus courts chemins avec Bellman-Ford.

Usage :
    python main.py graphe.txt                 # source = premier noeud du fichier
    python main.py graphe.txt --source C      # source choisie

Codes de sortie : 0 = calcul terminé (même si un cycle négatif est signalé),
                  1 = erreur d'entrée (fichier absent, format invalide, source inconnue).
"""

import argparse
import sys

from bellman_ford import bellman_ford
from graphe import ErreurGraphe, lire_graphe


def formater_nombre(valeur):
    """Affiche 4 au lieu de 4.0 et 2.5 tel quel, sans notation scientifique."""
    texte = format(valeur.normalize(), "f") if hasattr(valeur, "normalize") else str(valeur)
    return "0" if texte in ("-0", "") else texte


def formater_chemin(chemin):
    return " → ".join(chemin)


def construire_rapport(graphe, resultat):
    """Renvoie la liste des lignes à afficher."""
    lignes = ["Plus courts chemins depuis le nœud %s :" % resultat.source]

    if resultat.cycle_negatif:
        lignes.insert(0, "ALERTE : cycle de poids négatif détecté : %s (poids total = %s)"
                      % (formater_chemin(resultat.cycle_negatif), formater_nombre(resultat.poids_cycle)))
        lignes.insert(1, "Les distances des nœuds atteignables depuis ce cycle ne sont pas définies (-∞).")
        lignes.insert(2, "")

    for noeud in graphe.noeuds:
        if noeud == resultat.source:
            continue
        if noeud in resultat.affectes:
            lignes.append("Vers %s : distance = -∞ (cycle négatif sur le chemin)" % noeud)
        elif noeud not in resultat.distances:
            lignes.append("Vers %s : inatteignable" % noeud)
        else:
            lignes.append("Vers %s : distance = %s, chemin : %s" % (
                noeud, formater_nombre(resultat.distances[noeud]),
                formater_chemin(resultat.chemin_vers(noeud))))
    return lignes


def main(argv=None):
    for flux in (sys.stdout, sys.stderr):
        if hasattr(flux, "reconfigure"):
            flux.reconfigure(encoding="utf-8")

    parseur = argparse.ArgumentParser(description="Plus courts chemins (Bellman-Ford) dans un graphe orienté pondéré.")
    parseur.add_argument("fichier", help="fichier texte : une arête par ligne « depart arrivee poids »")
    parseur.add_argument("-s", "--source", help="nœud de départ (par défaut : premier nœud du fichier)")
    arguments = parseur.parse_args(argv)

    try:
        graphe = lire_graphe(arguments.fichier)
    except ErreurGraphe as erreur:
        print("Erreur : %s" % erreur, file=sys.stderr)
        return 1

    if graphe.est_vide():
        print("Le graphe est vide : il n'y a aucun chemin à calculer.")
        return 0

    source = arguments.source if arguments.source is not None else graphe.noeuds[0]
    if not graphe.contient(source):
        print("Erreur : le nœud source '%s' n'existe pas dans le graphe. Nœuds disponibles : %s"
              % (source, ", ".join(graphe.noeuds)), file=sys.stderr)
        return 1

    resultat = bellman_ford(graphe, source)
    print("\n".join(construire_rapport(graphe, resultat)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
