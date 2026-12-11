#####################################################################################
# Mariam (Liyamu Ma): AI only used for debugging unless stated otherwise
#####################################################################################

import pytest
from star_allele_search.module.hgnc_id import *
from star_allele_search.module import hgnc_id as hgnc_module

class FakeResponse():
    """
    A pretend answer from a website.
    """
    def raise_for_status(self):
        pass

    def json(self):
        return {"response": {"docs": [{"hgnc_id": "HGNC:2621"}]}}


def test_get_hgnc_id():
    gene_symbol = {"response": {"docs": [{"hgnc_id": "HGNC:2621"}]}}
    assert get_hgnc_id(gene_symbol) == "HGNC:2621"


# AI Declaration
# Tool: Claude Sonnet 5.5 (Anthropic)
# Use: Helped write and debug the pytest unit tests for get_hgnc_json. 
#      Reviewed and adapted by Mariam (Liyamu).
# Date: 5 December 2026


def test_get_hgnc_json(monkeypatch):
    address = []

    def pretend_get(url, headers, timeout):
        address.append(url)
        return FakeResponse()

    monkeypatch.setattr(requests, "get", pretend_get)

    result = get_hgnc_json(" cyp2c19*2 ")

    assert address == ["https://rest.genenames.org/fetch/symbol/CYP2C19"]
    assert result == {"response": {"docs": [{"hgnc_id": "HGNC:2621"}]}}

# End of AI Declaration

def test_main_hgnc(monkeypatch):

    def pretend_get_hgnc_json(gene_symbol):
        return "pretend jason"

    def pretend_get_hgnc_id(json_data):
        assert json_data == "pretend jason"
        return "HGNC:2621"

    monkeypatch.setattr(hgnc_module, "get_hgnc_json", pretend_get_hgnc_json)
    monkeypatch.setattr(hgnc_module, "get_hgnc_id", pretend_get_hgnc_id)

    query = "CYP2C19*2"
    result = hgnc_module.main_hgnc(query)
    assert result == "HGNC:2621"
    