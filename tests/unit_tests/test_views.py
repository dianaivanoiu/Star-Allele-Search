import pytest
from star_allele_search.views import *

class FakeCache:
    """
    A pretend cache that does not save anything.
    """
    def get(self, key):
        return None

    def set(self, key, value, timeout):
        pass

#testing home request




def test_valid_star_allele():
    valid_query = "cyp 2c19 * 2"
    invalid_query_1 = "CYP2C19*2.001"
    invalid_query_2 = "CYP2C19"
    invalid_query_3 = "CYP2C19-2"
    assert valid_star_allele(valid_query) == "CYP2C19*2"
    assert valid_star_allele(invalid_query_1) == None
    assert valid_star_allele(invalid_query_2) == None
    assert valid_star_allele(invalid_query_3) == None

#testing pharmvar
# def test_fetch_pharmvar():
#     star_allele = "CYP2C19*2"
    

#testing hgnc
# def test_fetch_hgnc():


#testing vv

#testing clinpgx

