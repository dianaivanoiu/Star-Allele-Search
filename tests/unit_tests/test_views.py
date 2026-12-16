#####################################################################################
# AI Declaration
# Tool: Claude Sonnet 5.5 (Anthropic)
# Use: Helped write the the initial fake cache, fetch_hgnc and home test. I
#      wrote the remaining tests myself using what I learnt from those examples.
#      Claude also helped debug failing tests and error messages.
#      Reviewed and adapted by Mariam (Liyamu).
# Date: 8 December 2026
#####################################################################################

import requests
from star_allele_search.views import *
from star_allele_search import views

#####################################################################################
# Pretend cache files to be used in the tests below
#####################################################################################
class EmptyCacheFile:
    """
    A pretend cache that does not save anything.
    """
    def get(self, key):
        return None

    def set(self, key, value, timeout):
        pass

class NotEmptyCacheFileHGNC:
    """
    A pretend cache that has something saved
    """
    def get(self, key):
        return "HGNC:2621"

    def set(self, key, value, timeout):
        pass

class NotEmptyCacheFilePharmVar:
    """
    A pretend cache that has something saved
    """
    def get(self, key):
        return {"geneSymbol": "CYP2C19"}

    def set(self, key, value, timeout):
        pass

class NotEmptyCacheFileMANE:
    """
    A pretend cache that has something saved
    """
    def get(self, key):
        return ["NM_000769.4:c.681G>A"]

    def set(self, key, value, timeout):
        pass

class NotEmptyCacheFileDrug:
    """
    A pretend cache that has something saved
    """
    def get(self, key):
        return {"drugs": "sulfonamides, urea derivatives"}

    def set(self, key, value, timeout):
        pass

#####################################################################################
# Tests for home(request)
#####################################################################################

def test_home_no_search(client):
    response = client.get("/")

    assert response.status_code == 200
    assert response.context["query"] is None
    assert response.context["valid"] is None
    assert response.context["info"] is None
    assert response.context["hgnc_id"] is None
    assert response.context["transcripts"] is None
    assert response.context["drug_groups"] is None
    assert response.context["errors"] == {}

def test_home_valid_search(client, monkeypatch):

    test_data_pharmvar = [{"geneSymbol": "CYP2C19"}]
    test_data_clinpgx = {"drugs": "sulfonamides, urea derivatives"}

    monkeypatch.setattr(views, "fetch_pharmvar", lambda star_allele, errors: test_data_pharmvar)
    monkeypatch.setattr(views, "fetch_hgnc", lambda star_allele, errors: "HGNC:2621")
    monkeypatch.setattr(views, "fetch_mane_select", lambda star_allele, allele_info, errors: "NM_000769.4:c.681G>A")
    monkeypatch.setattr(views, "fetch_clinpgx", lambda star_allele, errors: test_data_clinpgx)

    response = client.get("/", {"search": "cyp2c19*2"})

    assert response.status_code == 200
    assert response.context["query"] == "cyp2c19*2"
    assert response.context["valid"] == "CYP2C19*2"
    assert response.context["info"] == test_data_pharmvar
    assert response.context["hgnc_id"] == "HGNC:2621"
    assert response.context["transcripts"] == "NM_000769.4:c.681G>A"
    assert response.context["drug_groups"] == test_data_clinpgx
    assert response.context["errors"] == {}


def test_home_invalid_search(client, monkeypatch):

    test_data_pharmvar = [{"geneSymbol": "CYP2C19"}]
    test_data_clinpgx = {"drugs": "sulfonamides, urea derivatives"}

    monkeypatch.setattr(views, "fetch_pharmvar", lambda star_allele, errors: test_data_pharmvar)
    monkeypatch.setattr(views, "fetch_hgnc", lambda star_allele, errors: "HGNC:2621")
    monkeypatch.setattr(views, "fetch_mane_select", lambda star_allele, allele_info, errors: "NM_000769.4:c.681G>A")
    monkeypatch.setattr(views, "fetch_clinpgx", lambda star_allele, errors: test_data_clinpgx)

    response = client.get("/", {"search": "cyp2c19*2.001"})

    assert response.status_code == 200
    assert response.context["query"] == "cyp2c19*2.001"
    assert response.context["valid"] is None
    assert response.context["info"] is None
    assert response.context["hgnc_id"] is None
    assert response.context["transcripts"] is None
    assert response.context["drug_groups"] is None
    assert response.context["errors"] == {}
    assert "cyp2c19*2.001 is not a valid allele name." in response.content.decode()

#####################################################################################
# Tests for valid_star_allele
#####################################################################################

def test_valid_star_allele():
    valid_query = "cyp 2c19 * 2"
    invalid_query_1 = "CYP2C19*2.001"
    invalid_query_2 = "CYP2C19"
    invalid_query_3 = "CYP2C19-2"
    assert valid_star_allele(valid_query) == "CYP2C19*2"
    assert valid_star_allele(invalid_query_1) == None
    assert valid_star_allele(invalid_query_2) == None
    assert valid_star_allele(invalid_query_3) == None

#####################################################################################
# Tests for fetch_pharmvar
#####################################################################################
def test_fetch_pharmvar_emptycache(monkeypatch):

    test_data = {"geneSymbol": "CYP2C19"}

    monkeypatch.setattr(views, "cache", EmptyCacheFile())
    monkeypatch.setattr(views, "get_pharmvar_json", lambda pharmvar: test_data)

    errors = {}
    result = fetch_pharmvar("CYP2C19*2", errors)

    assert result == {"geneSymbol": "CYP2C19"}
    assert errors == {}


def test_fetch_pharmvar_cached_file(monkeypatch):

    test_data = {"geneSymbol": "CYP2C19"}

    monkeypatch.setattr(views, "cache", NotEmptyCacheFilePharmVar())
    monkeypatch.setattr(views, "get_pharmvar_json", lambda pharmvar: test_data)

    errors = {}
    result = fetch_pharmvar("CYP2C19*2", errors)

    assert result == {"geneSymbol": "CYP2C19"}
    assert errors == {}

def test_fetch_pharmvar_requestexception(monkeypatch):

    def pretend_get_pharmvar_json(star_allele):
        raise requests.exceptions.RequestException

    monkeypatch.setattr(views, "cache", EmptyCacheFile())
    monkeypatch.setattr(views, "get_pharmvar_json", pretend_get_pharmvar_json)

    errors = {}
    result = fetch_pharmvar("CYP2C19*2", errors)

    assert result is None
    assert errors == {"pharmvar": "PharmVar data could not be loaded. Refresh to try again."}

#####################################################################################
# Tests for fetch_hgnc
#####################################################################################
def test_fetch_hgnc_empty_cache(monkeypatch):
    monkeypatch.setattr(views, "cache", EmptyCacheFile())
    monkeypatch.setattr(views, "main_hgnc", lambda hgnc_id: "HGNC:2621")

    errors = {}
    result = fetch_hgnc("CYP2C19*2", errors)

    assert result == "HGNC:2621"
    assert errors == {}


def test_fetch_hgnc_cached_file(monkeypatch):
    monkeypatch.setattr(views, "cache", NotEmptyCacheFileHGNC())
    monkeypatch.setattr(views, "main_hgnc", lambda hgnc_id: "HGNC:2621")

    key = f"HGNC:2621"
    hgnc_id = NotEmptyCacheFileHGNC
    errors = {}
    result = fetch_hgnc("CYP2C19*2", errors)

    assert result == "HGNC:2621"
    assert errors == {}


def test_fetch_hgnc_keyerror(monkeypatch):
    
    def pretend_main_hgnc(star_allele):
        raise KeyError
    
    monkeypatch.setattr(views, "cache", EmptyCacheFile())
    monkeypatch.setattr(views, "main_hgnc", pretend_main_hgnc)

    errors = {}
    result = fetch_hgnc("CYP2C19*2", errors)

    assert result is None
    assert errors == {"hgnc": "HGNC data could not be loaded. Refresh to try again."}


def test_fetch_hgnc_requestexception(monkeypatch):
    
    def pretend_main_hgnc(star_allele):
        raise requests.exceptions.RequestException()
    
    monkeypatch.setattr(views, "cache", EmptyCacheFile())
    monkeypatch.setattr(views, "main_hgnc", pretend_main_hgnc)

    errors = {}
    result = fetch_hgnc("CYP2C19*2", errors)

    assert result is None
    assert errors == {"hgnc": "HGNC data could not be loaded. Refresh to try again."}

#####################################################################################
# Tests for fetch_mane_select
#####################################################################################

def test_fetch_mane_select_empty_cache(monkeypatch):

    pretend_vv = [{"hgvs_transcript_variant": "NM_000769.4:c.681G>A"}]
    monkeypatch.setattr(views, "validate_pharmvar_result", lambda allele_info: pretend_vv)
    monkeypatch.setattr(views, "cache", EmptyCacheFile())

    test_data = [{"geneSymbol": "CYP2C19"}]
    errors = {}
    result = fetch_mane_select("CYP2C19*2", test_data, errors)

    assert result == ["NM_000769.4:c.681G>A"]
    assert errors == {}


def test_fetch_mane_select_cached_file(monkeypatch):
    monkeypatch.setattr(views, "cache", NotEmptyCacheFileMANE())
    monkeypatch.setattr(views, "validate_pharmvar_result", lambda hgnc_id: "NM_000769.4:c.681G>A")

    test_data = [{"geneSymbol": "CYP2C19"}]
    errors = {}
    result = fetch_mane_select("CYP2C19*2", test_data, errors)

    assert result == ["NM_000769.4:c.681G>A"]
    assert errors == {}


def test_fetch_mane_select_keyerror(monkeypatch):
    
    def pretend_validate_pharmvar_result(star_allele):
        raise KeyError

    test_data = [{"geneSymbol": "CYP2C19"}]
    
    monkeypatch.setattr(views, "cache", EmptyCacheFile())
    monkeypatch.setattr(views, "validate_pharmvar_result", pretend_validate_pharmvar_result)

    errors = {}
    result = fetch_mane_select("CYP2C19*2", test_data, errors)

    assert result is None
    assert errors == {"variantvalidator": "VariantValidator data could not be loaded. Refresh to try again."}


def test_fetch_mane_select_requestexception(monkeypatch):
    
    def pretend_validate_pharmvar_result(star_allele):
        raise requests.exceptions.RequestException()

    test_data = [{"geneSymbol": "CYP2C19"}]
    
    monkeypatch.setattr(views, "cache", EmptyCacheFile())
    monkeypatch.setattr(views, "validate_pharmvar_result", pretend_validate_pharmvar_result)

    errors = {}
    result = fetch_mane_select("CYP2C19*2", test_data, errors)

    assert result is None
    assert errors == {"variantvalidator": "VariantValidator data could not be loaded. Refresh to try again."}


#####################################################################################
# Tests for fetch_clinpgx
#####################################################################################

def test_fetch_clinpgx_empty_cache(monkeypatch):

    test_data = {"drugs": "sulfonamides, urea derivatives"}

    monkeypatch.setattr(views, "cache", EmptyCacheFile())
    monkeypatch.setattr(views, "group_clinpgx_results", lambda drugs: test_data)

    errors = {}
    result = fetch_clinpgx("CYP2C19*2", errors)

    assert result == {"drugs": "sulfonamides, urea derivatives"}
    assert errors == {}


def test_fetch_clinpgx_cached_file(monkeypatch):

    test_data = {"drugs": "sulfonamides, urea derivatives"}

    monkeypatch.setattr(views, "cache", NotEmptyCacheFileDrug())
    monkeypatch.setattr(views, "group_clinpgx_results", lambda drugs: test_data)

    errors = {}
    result = fetch_clinpgx("CYP2C19*2", errors)

    assert result == {"drugs": "sulfonamides, urea derivatives"}
    assert errors == {}


def test_fetch_clinpgx_keyerror(monkeypatch):
    
    def pretend_group_clinpgx_results(star_allele):
        raise KeyError
    
    monkeypatch.setattr(views, "cache", EmptyCacheFile())
    monkeypatch.setattr(views, "group_clinpgx_results", pretend_group_clinpgx_results)

    errors = {}
    result = fetch_clinpgx("CYP2C19*2", errors)

    assert result is None
    assert errors == {"clinpgx": "ClinPGx data could not be loaded. Refresh to try again."}


def test_fetch_hgnc_requestexception(monkeypatch):
    
    def pretend_group_clinpgx_results(star_allele):
        raise requests.exceptions.RequestException()
    
    monkeypatch.setattr(views, "cache", EmptyCacheFile())
    monkeypatch.setattr(views, "group_clinpgx_results", pretend_group_clinpgx_results)

    errors = {}
    result = fetch_clinpgx("CYP2C19*2", errors)

    assert result is None
    assert errors == {"clinpgx": "ClinPGx data could not be loaded. Refresh to try again."}
