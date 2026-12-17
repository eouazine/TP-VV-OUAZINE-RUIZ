import pytest

from tinydb import TinyDB, where


# Prepare une base de données remplie pour chaque tailles
@pytest.fixture(params=[100, 1000, 10000, 100000, 1000000])
def db(request, tmp_path):
    with TinyDB(tmp_path / 'test.db') as db_:
        db_.insert_multiple({'nombre': i} for i in range(request.param))
        yield db_  # Donne la base a la fonction de test


# Mesurer le temps d'ajout en fonction de la taille de la base
def test_ajouter(db, benchmark):
    # Rounds = 20 permet de prendre la médiane sur 20 mesures
    benchmark.pedantic(db.insert, args=[{'nombre': 0}], rounds=20)


# Mesurer le temps de recherche en fonction de la taille de la base
def test_chercher(db, benchmark):
    # On vide le cache pour que TinyDB cherche vraiment et on prend 20 mesures
    benchmark.pedantic(db.search, args=[where('nombre') == 50],
                       setup=db.clear_cache, rounds=20)
