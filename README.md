# Plus courts chemins avec l'algorithme de Bellman-Ford

Troisième livrable du cours de mathématiques appliquées à l'informatique. Le programme lit un graphe orienté pondéré dans un fichier texte et calcule, depuis un nœud source, la distance minimale et le chemin complet vers chaque autre nœud. Il accepte les poids négatifs et signale les cycles de poids négatif. L'énoncé se trouve dans [`docs/Enonce_Livrable_Bellman_Ford.pdf`](docs/Enonce_Livrable_Bellman_Ford.pdf).

L'algorithme est écrit à la main, avec la bibliothèque standard de Python uniquement (Python 3.8 ou plus, rien à installer).

## Utilisation

```bash
python main.py exemples/simple.txt
python main.py exemples/simple.txt --source B
```

Sans `--source`, le premier nœud du fichier sert de départ.

### Format du fichier

Une arête par ligne : `noeud_depart noeud_arrivee poids`.

- séparateur : espaces ou tabulations ;
- nœuds : entiers ou chaînes de caractères ;
- poids : entier ou décimal (`2`, `-3`, `1.25`), négatif autorisé ;
- les lignes vides et celles qui commencent par `#` sont ignorées ;
- une ligne avec un seul mot (`Isole`) déclare un nœud sans arête.

### Exemple

Fichier `exemples/simple.txt` :

```
A B 4
A C 2
B C -3
B D 2
C D 3
D B 1
```

```
$ python main.py exemples/simple.txt
Plus courts chemins depuis le nœud A :
Vers B : distance = 4, chemin : A → B
Vers C : distance = 1, chemin : A → B → C
Vers D : distance = 4, chemin : A → B → C → D
```

Les autres exemples, avec leurs sorties dans `exemples/sortie_*.txt` :

| Fichier | Ce qu'il montre |
|---|---|
| `poids_negatifs.txt` | poids négatifs sans cycle négatif |
| `cycle_negatif.txt` | cycle négatif : alerte, nœuds touchés (−∞), nœuds épargnés |
| `inatteignables.txt` | nœuds inatteignables, nœud isolé, poids décimaux |
| `noeuds_entiers.txt` | nœuds numériques |
| `vide.txt` | graphe vide |

Cas d'un cycle négatif :

```
$ python main.py exemples/cycle_negatif.txt
ALERTE : cycle de poids négatif détecté : D → B → C → D (poids total = -1.5)
Les distances des nœuds atteignables depuis ce cycle ne sont pas définies (-∞).

Plus courts chemins depuis le nœud A :
Vers B : distance = -∞ (cycle négatif sur le chemin)
...
Vers E : distance = 3, chemin : A → E
Vers G : inatteignable
```

Le nœud E n'est pas atteint par le cycle : sa distance reste valable.

### Erreurs gérées

| Situation | Réaction |
|---|---|
| fichier absent, dossier, illisible | message d'erreur, code de sortie 1 |
| ligne mal formée (≠ 3 champs) ou poids non numérique | message avec le numéro de ligne, code 1 |
| source absente du graphe | message avec la liste des nœuds, code 1 |
| graphe vide | message « le graphe est vide », code 0 |
| cycle négatif | alerte, code 0 (le calcul s'est bien terminé) |

## L'algorithme

Un plus court chemin sans cycle passe par au plus V − 1 arêtes (V = nombre de nœuds). On relâche donc V − 1 fois toutes les arêtes :

```
distance[source] = 0, les autres = inconnu
répéter V - 1 fois :
    pour chaque arête (u, v, w) :
        si distance[u] + w < distance[v] :
            distance[v] = distance[u] + w ;  predecesseur[v] = u
    (arrêt anticipé si rien n'a changé)
une V-ième passe : si une distance baisse encore -> cycle négatif atteignable
```

Les chemins se reconstruisent en suivant les prédécesseurs de la destination jusqu'à la source. Pour un cycle négatif, on remonte V fois les prédécesseurs depuis un nœud amélioré (on est alors forcément dans le cycle), puis on trace le cycle. Un parcours en largeur marque ensuite tous les nœuds atteignables depuis le cycle : leur distance vaut −∞.

Les poids sont lus avec `decimal.Decimal` pour éviter les erreurs d'arrondi (`0.1 + 0.2` donne bien `0.3`).

### Complexité

- **Temps : O(V × E)** : au plus V passes, chacune parcourt les E arêtes. Le parcours en largeur final coûte O(V + E), négligeable.
- **Mémoire : O(V + E)** : les arêtes, plus les distances et prédécesseurs par nœud.

## Tests

```bash
python -m unittest discover -s tests -v
```

28 tests : lecture et validation du fichier, exemple de l'énoncé, poids négatifs, cycles négatifs (atteignables ou non, boucles), nœuds inatteignables et isolés, arêtes parallèles, décimaux, ligne de commande, et comparaison avec Floyd-Warshall sur 200 graphes aléatoires.

## Organisation du code

```
main.py            Ligne de commande et affichage
graphe.py          Lecture et validation du fichier
bellman_ford.py    Algorithme (relâchement, cycle négatif, reconstruction des chemins)
tests/             Tests automatiques
exemples/          Graphes d'exemple et leurs sorties
docs/              Énoncé du livrable
```

## Transparence

Ce projet a été réalisé avec l'aide d'un assistant d'IA (Claude). Le code a été relu et testé, et sa logique est expliquée lors de la présentation.
