# TP Vérification & Validation : TinyDB - Ouazine Elias & François Ruiz

Ce dépôt est une copie de [TinyDB](https://github.com/msiemens/tinydb) 4.9.0, une petite base de données orientée documents écrite en Python pur. Nous l'utilisons comme logiciel cible pour un TP de Vérification & Validation.

Le code source de TinyDB (`tinydb/`) et ses tests d'origine (`tests/`) ne sont **pas modifiés**. Notre travail se trouve dans le dossier `tests_vv/`, qui contient trois approches de test :

1. **Tests par propriétés**, avec [Hypothesis](https://hypothesis.readthedocs.io/)
2. **Tests de performance**, avec [pytest-benchmark](https://pytest-benchmark.readthedocs.io/)
3. **Tests de mutation**, avec [Cosmic Ray](https://cosmic-ray.readthedocs.io/)

Pour la présentation de TinyDB elle-même, voir le [README d'origine](README.rst).

---

## Structure du projet

```
TP-VV-OUAZINE-RUIZ-master/
├── tinydb/                      # Code source de TinyDB (non modifié)
├── tests/                       # Tests d'origine de TinyDB
├── tests_vv/                    # Nos tests pour le TP
│   ├── property_testing/
│   │   └── test_properties.py   # Tests par propriétés (Hypothesis)
│   ├── performance/
│   │   └── test_performance.py  # Benchmarks (pytest-benchmark)
│   └── mutation/
│       ├── cosmic-ray.toml      # Configuration de Cosmic Ray
│       └── test_mutation.py     # Tests écrits pour tuer des mutants
├── pyproject.toml               # Ajoute nos dépendances de test
└── uv.lock
```

Par rapport au TinyDB d'origine, nous n'avons changé que deux choses :

- l'ajout du dossier `tests_vv/` ;
- l'ajout de trois dépendances de développement dans `pyproject.toml` : `pytest-benchmark`, `hypothesis` et `cosmic-ray`.

---

## Installation

Il faut Python 3.11 ou plus récent.

**Avec [uv](https://docs.astral.sh/uv/)** (recommandé, le projet fournit un `uv.lock`) :

```bash
uv sync
```

Ensuite, préfixez les commandes ci-dessous par `uv run` (par exemple `uv run pytest ...`).

**Avec pip :**

```bash
pip install -e .
pip install pytest pytest-cov pytest-benchmark hypothesis cosmic-ray
```

> Le fichier `pytest.ini` active la couverture de code par défaut (`--cov tinydb`). Ajoutez `--no-cov` pour la désactiver.

---

## 1. Tests par propriétés (Hypothesis)

Fichier : [`tests_vv/property_testing/test_properties.py`](tests_vv/property_testing/test_properties.py)

Au lieu de tester quelques exemples écrits à la main, Hypothesis génère des valeurs aléatoires (100 par test par défaut) et vérifie qu'une propriété reste vraie pour chacune. Toutes les bases utilisent `MemoryStorage`.

| Test | Valeurs générées | Propriété vérifiée |
|---|---|---|
| `test_creer` | entier ou texte | Après un `insert`, `all()` renvoie exactement le document inséré. |
| `test_chercher` | entier ou texte | Après un `insert`, `search(where('valeur') == v)` retrouve ce document. |
| `test_modifier` | entier | Si un `update(increment('age'))` échoue (`KeyError` sur un document sans champ `age`), la base reste inchangée. |
| `test_supprimer` | entier ou texte | Après `insert` puis `remove`, la base est vide. |

Lancement :

```bash
pytest tests_vv/property_testing --no-cov
```

### Résultat notable : `test_modifier`

Ce test **échoue**, et cet échec révèle un vrai comportement de TinyDB : **une mise à jour n'est pas atomique**.

Quand `update` parcourt les documents, il modifie le premier (`age` passe de `n` à `n + 1`) avant de lever le `KeyError` sur le second (`{'nom': 'Elias'}`). Avec `MemoryStorage`, `_update_table` travaille directement sur les objets document stockés en mémoire. La modification partielle n'est donc pas annulée.

```python
>>> base.insert_multiple([{'age': 5}, {'nom': 'Elias'}])
>>> base.update(increment('age'))   # lève KeyError
>>> base.all()
[{'age': 6}, {'nom': 'Elias'}]      # le premier document a quand même été modifié
```

---

## 2. Tests de performance (pytest-benchmark)

Fichier : [`tests_vv/performance/test_performance.py`](tests_vv/performance/test_performance.py)

Ces tests mesurent comment le temps d'exécution évolue avec la taille de la base. Une fixture paramétrée crée une base `JSONStorage` (fichier sur disque) remplie de **100, 1 000, 10 000, 100 000 puis 1 000 000** documents `{'nombre': i}`.

| Test | Opération mesurée | Détails |
|---|---|---|
| `test_ajouter` | `db.insert({'nombre': 0})` | 20 mesures par taille de base |
| `test_chercher` | `db.search(where('nombre') == 50)` | 20 mesures. Le cache de requêtes est vidé avant chaque mesure (`setup=db.clear_cache`) pour forcer une vraie recherche. |

Lancement :

```bash
pytest tests_vv/performance --no-cov
```

Pour comparer les tailles sur la médiane :

```bash
pytest tests_vv/performance --no-cov --benchmark-sort=name --benchmark-columns=median,mean,stddev
```

> **Durée :** `JSONStorage` relit et réécrit **tout** le fichier JSON à chaque opération. Le coût d'un `insert` est donc proportionnel à la taille de la base (O(n)). Avec 1 000 000 de documents, les tests sont très longs. Pour un essai rapide, retirez les grandes tailles de la liste `params` de la fixture `db`, par exemple `params=[100, 1000, 10000]`.

---

## 3. Tests de mutation (Cosmic Ray)

Fichiers : [`tests_vv/mutation/cosmic-ray.toml`](tests_vv/mutation/cosmic-ray.toml) et [`tests_vv/mutation/test_mutation.py`](tests_vv/mutation/test_mutation.py)

Cosmic Ray introduit de petites modifications (des « mutants ») dans le code de `tinydb/`, par exemple en remplaçant `>=` par `>` ou `1000` par `1001`. Il relance ensuite les tests. Si les tests échouent, le mutant est **tué**. Sinon, il **survit**, ce qui signale une faiblesse de la suite de tests.

Configuration (`cosmic-ray.toml`) :

- module muté : `tinydb`
- commande de test : `pytest -x -q --no-cov tests tests_vv/mutation`
- délai maximal par mutant : 30 s
- exécution locale

Nous avons écrit `test_mutation.py` pour tuer les mutants qui survivaient dans `CachingMiddleware` :

| Test | Mutants visés |
|---|---|
| `test_taille_du_cache` | Changement de la constante `WRITE_CACHE_SIZE = 1000` |
| `test_lire_apres_fermeture` | Suppression ou inversion de la vérification `if self._closed` dans `read()` |
| `test_enregistrer_deux_fois` | Mutations dans `flush()` / `write()` qui empêcheraient la dernière valeur d'être écrite |
| `test_enregistrer_sans_changement` | Mutation de la condition `_cache_modified_count > 0` dans `flush()` (par exemple `>=`), qui provoquerait une écriture inutile |

Lancement, **depuis la racine du projet** :

```bash
# 1. Créer la session (liste de tous les mutants)
cosmic-ray init tests_vv/mutation/cosmic-ray.toml session.sqlite

# 2. (optionnel) Vérifier que les tests passent sans mutation
cosmic-ray baseline tests_vv/mutation/cosmic-ray.toml

# 3. Exécuter tous les mutants
cosmic-ray exec tests_vv/mutation/cosmic-ray.toml session.sqlite

# 4. Afficher le rapport
cr-report session.sqlite
cr-html session.sqlite > rapport_mutation.html
```

Les tests de mutation seuls se lancent aussi directement :

```bash
pytest tests_vv/mutation --no-cov
```

---

## Lancer tous les tests

```bash
# Tests d'origine de TinyDB + nos tests (sans les benchmarks, qui sont longs)
pytest tests tests_vv/property_testing tests_vv/mutation
```

---

## Licence

TinyDB est distribué sous licence MIT. Voir [LICENSE](LICENSE). Le code d'origine est Markus Siemens.
