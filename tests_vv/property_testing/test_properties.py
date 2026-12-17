import pytest
from hypothesis import given, strategies as st
from tinydb import TinyDB, where
from tinydb.operations import increment
from tinydb.storages import MemoryStorage


# Ajoute une valeur au hasard et vérifie qu'elle est bien dans la base
# On le répete avec 100 valeurs aléatoires
@given(st.integers() | st.text())
def test_creer(valeur):
    base = TinyDB(storage=MemoryStorage)
    base.insert({'valeur': valeur})
    assert base.all() == [{'valeur': valeur}]


# On ajoute une valeur au hasard et on vérifie qu'elle est bien dans la base
# On le répete avec 100 valeurs aléatoires, la différence avec test_creer est
# qu'on utilise search pour vérifier que la valeur est bien dans la base
@given(st.integers() | st.text())
def test_chercher(valeur):
    base = TinyDB(storage=MemoryStorage)
    base.insert({'valeur': valeur})
    assert base.search(where('valeur') == valeur) == [{'valeur': valeur}]


# On vérifie que si une modification échoue, elle ne change rien
@given(st.integers())
def test_modifier(age):
    base = TinyDB(storage=MemoryStorage)
    base.insert_multiple([{'age': age}, {'nom': 'Elias'}])
    with pytest.raises(KeyError):
        base.update(increment('age'))
    assert base.all() == [{'age': age}, {'nom': 'Elias'}]


# On ajoute une valeur aléatoire et on la supprime, puis on vérifie
# qu'elle n'est plus présente dans la base
@given(st.integers() | st.text())
def test_supprimer(valeur):
    base = TinyDB(storage=MemoryStorage)
    base.insert({'valeur': valeur})
    base.remove(where('valeur') == valeur)
    assert base.all() == []
