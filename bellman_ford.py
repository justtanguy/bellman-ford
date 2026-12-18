"""Algorithme de Bellman-Ford (implémentation native, sans bibliothèque de graphes).

Idée : un plus court chemin sans cycle passe par au plus V-1 arêtes. On « relâche »
donc toutes les arêtes V-1 fois : relâcher (u, v, w) = si dist[u] + w < dist[v],
alors dist[v] = dist[u] + w et pred[v] = u. Si une V-ième passe améliore encore
une distance, c'est qu'un cycle de poids négatif est atteignable depuis la source.

Complexité : O(V × E) en temps (V passes sur E arêtes), O(V + E) en mémoire.
"""

from collections import deque


class Resultat:
    """Résultat d'un calcul de plus courts chemins depuis une source."""

    def __init__(self, source):
        self.source = source
        self.distances = {}            # noeud -> distance (absent = inatteignable)
        self.predecesseurs = {}        # noeud -> noeud précédent sur le chemin
        self.cycle_negatif = None      # liste de noeuds du cycle (premier == dernier) ou None
        self.poids_cycle = None
        self.affectes = set()          # noeuds dont la distance vaut -infini

    def chemin_vers(self, noeud):
        """Chemin source -> noeud sous forme de liste, ou None si inatteignable / -infini."""
        if noeud not in self.distances or noeud in self.affectes:
            return None
        chemin = [noeud]
        while chemin[-1] != self.source:
            chemin.append(self.predecesseurs[chemin[-1]])
        chemin.reverse()
        return chemin


def relacher(aretes, distances, predecesseurs):
    """Une passe sur toutes les arêtes. Renvoie la liste des noeuds améliorés."""
    ameliores = []
    for depart, arrivee, poids in aretes:
        if depart not in distances:                  # départ inatteignable : rien à propager
            continue
        candidate = distances[depart] + poids
        if arrivee not in distances or candidate < distances[arrivee]:
            distances[arrivee] = candidate
            predecesseurs[arrivee] = depart
            ameliores.append(arrivee)
    return ameliores


def extraire_cycle(depart, predecesseurs, nb_noeuds):
    """Retrouve un cycle en remontant les prédécesseurs depuis un noeud amélioré."""
    courant = depart
    for _ in range(nb_noeuds):                       # V pas en arrière : on est sûr d'être DANS le cycle
        courant = predecesseurs[courant]
    cycle = [courant]
    suivant = predecesseurs[courant]
    while suivant != courant:
        cycle.append(suivant)
        suivant = predecesseurs[suivant]
    cycle.append(courant)
    cycle.reverse()                                  # on remonte les prédécesseurs : on remet dans le bon sens
    return cycle


def noeuds_atteignables(depart, aretes_sortantes):
    """Parcours en largeur : tous les noeuds accessibles depuis `depart` (lui compris)."""
    vus = set(depart)
    file = deque(depart)
    while file:
        courant = file.popleft()
        for voisin in aretes_sortantes.get(courant, ()):
            if voisin not in vus:
                vus.add(voisin)
                file.append(voisin)
    return vus


def bellman_ford(graphe, source):
    """Calcule les plus courts chemins depuis `source`. Voir la classe Resultat."""
    if not graphe.contient(source):
        raise KeyError(source)

    resultat = Resultat(source)
    distances = resultat.distances
    predecesseurs = resultat.predecesseurs
    distances[source] = 0

    nb_noeuds = len(graphe.noeuds)
    for _ in range(nb_noeuds - 1):                   # V-1 passes
        if not relacher(graphe.aretes, distances, predecesseurs):
            break                                    # plus rien ne change : on peut s'arrêter

    # V-ième passe : si une distance baisse encore, il y a un cycle négatif atteignable.
    ameliores = relacher(graphe.aretes, distances, predecesseurs)
    if ameliores:
        resultat.cycle_negatif = extraire_cycle(ameliores[0], predecesseurs, nb_noeuds)
        cycle = resultat.cycle_negatif
        poids_arete = {}
        for depart, arrivee, poids in graphe.aretes:
            if (depart, arrivee) not in poids_arete or poids < poids_arete[(depart, arrivee)]:
                poids_arete[(depart, arrivee)] = poids
        resultat.poids_cycle = sum(poids_arete[(cycle[i], cycle[i + 1])] for i in range(len(cycle) - 1))

        # Tout noeud accessible depuis une amélioration a une distance de -infini.
        sortantes = {}
        for depart, arrivee, _ in graphe.aretes:
            sortantes.setdefault(depart, []).append(arrivee)
        resultat.affectes = noeuds_atteignables(set(ameliores) | set(cycle), sortantes)

    return resultat
