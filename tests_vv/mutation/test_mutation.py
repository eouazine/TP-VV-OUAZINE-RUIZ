import pytest
from tinydb.middlewares import CachingMiddleware
from tinydb.storages import MemoryStorage


def test_taille_du_cache():
    assert CachingMiddleware.WRITE_CACHE_SIZE == 1000


# On vérifie qu'on ne peut plus lire dans le cache une fois fermé
def test_lire_apres_fermeture():
    cache = CachingMiddleware(MemoryStorage)()
    cache.close()
    with pytest.raises(ValueError):
        cache.read()

# On s'assure que lorsque l'on enregistre 2 fois, c'est la dernière valeur
# qui reste
def test_enregistrer_deux_fois():
    cache = CachingMiddleware(MemoryStorage)()
    cache.write({'age': 20})
    cache.flush()
    cache.write({'age': 21})
    cache.flush()
    assert cache.memory == {'age': 21}

# On vérifie que le cache ne réenregistre rien si rien n'a changé
def test_enregistrer_sans_changement():
    cache = CachingMiddleware(MemoryStorage)()
    cache.write({'age': 20})
    cache.flush()
    cache.storage.memory = None
    cache.flush()
    assert cache.memory is None
