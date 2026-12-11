import os
import pytest
from unittest.mock import Mock, patch
import requests

from star_allele_search.module.pharmvar_json import (
    get_pharmvar_json,
    HEADERS,
    PARAMS,
)

###############################################################################
#                           AI use declaration                                #
# Copilot model GPT-5.6 and ChatGPT model GPT-6.1 Sol were used               #
# to assist with the development of some of the test functions below          #
###############################################################################


@patch("star_allele_search.module.pharmvar_json.requests.get")
def test_get_pharmvar_json(mock_get, monkeypatch):
    """
    Test that get_pharmvar_json() returns the JSON data
    provided by the API response.
    """

    get_pharmvar_json.cache_clear()

    monkeypatch.setitem(HEADERS, "Api-Key", "test-key")

    expected_json = [
        {
            "geneSymbol": "CYP2C19",
            "alleleName": "CYP2C19*2",
            "references": ["PMID12345"],
            "variants": [{"hgvs": "c.681G>A"}],
        }
    ]

    mock_response = Mock()
    mock_response.json.return_value = expected_json
    mock_response.raise_for_status.return_value = None

    mock_get.return_value = mock_response

    result = get_pharmvar_json("CYP2C19*2")

    assert result == expected_json


@patch("star_allele_search.module.pharmvar_json.requests.get")
def test_get_pharmvar_json_missing_api_key(mock_get, monkeypatch, caplog):
    """
    Test that a missing PharmVar API key raises RuntimeError,
    logs an error, and prevents an API request.
    """

    get_pharmvar_json.cache_clear()

    monkeypatch.setitem(HEADERS, "Api-Key", None)

    with pytest.raises(RuntimeError):
        get_pharmvar_json("CYP2C19*2")

    mock_get.assert_not_called()

    assert "PharmVar API key is missing" in caplog.messages


@patch("star_allele_search.module.pharmvar_json.requests.get")
def test_get_pharmvar_json_uses_correct_url(mock_get, monkeypatch):
    """
    Test that the correct PharmVar URL is constructed.
    """

    get_pharmvar_json.cache_clear()

    expected_json = [
        {
            "geneSymbol": "CYP2C19",
            "alleleName": "CYP2C19*2",
        }
    ]

    monkeypatch.setitem(HEADERS, "Api-Key", "test-key")
    mock_response = Mock()
    mock_response.json.return_value = expected_json
    mock_response.raise_for_status.return_value = None

    mock_get.return_value = mock_response

    get_pharmvar_json("CYP2C19*2")

    mock_get.assert_called_once()

    args, kwargs = mock_get.call_args

    assert (
        args[0]
        == "https://www.pharmvar.org/api-service/alleles/CYP2C19*2"
    )


@patch("star_allele_search.module.pharmvar_json.requests.get")
def test_get_pharmvar_json_called_with_correct_parameters(mock_get,monkeypatch):
    """
    Test that the correct URL, headers, params and timeout
    are sent to requests.get().
    """

    get_pharmvar_json.cache_clear()

    monkeypatch.setitem(HEADERS, "Api-Key", "test-key")
    mock_response = Mock()
    mock_response.json.return_value = []
    mock_response.raise_for_status.return_value = None

    mock_get.return_value = mock_response

    get_pharmvar_json("CYP2C19*2")

    mock_get.assert_called_once_with(
        "https://www.pharmvar.org/api-service/alleles/CYP2C19*2",
        headers=HEADERS,
        params=PARAMS,
        timeout=30,
    )

@patch("star_allele_search.module.pharmvar_json.requests.get")
def test_get_pharmvar_json_timeout(mock_get, monkeypatch,caplog):
    """
    Test that a PharmVar request timeout is logged
    and the Timeout exception is re-raised.
    """

    get_pharmvar_json.cache_clear()

    monkeypatch.setitem(HEADERS, "Api-Key", "test-key")
    mock_get.side_effect = requests.exceptions.Timeout("Request timed out")

    allele = "CYP2C19*2"

    with pytest.raises(requests.exceptions.Timeout):
        get_pharmvar_json(allele)

    mock_get.assert_called_once()

    assert f"PharmVar API request for {allele} timed out" in caplog.messages


@patch("star_allele_search.module.pharmvar_json.requests.get")
def test_get_pharmvar_json_connection_error(mock_get, monkeypatch,caplog):
    """
    Test that a PharmVar connection failure is logged
    and the ConnectionError exception is re-raised
    """

    get_pharmvar_json.cache_clear()

    monkeypatch.setitem(HEADERS, "Api-Key", "test-key")
    mock_get.side_effect = requests.exceptions.ConnectionError("Connection failed")

    with pytest.raises(requests.exceptions.ConnectionError):
        get_pharmvar_json("CYP2C19*2")

    mock_get.assert_called_once()

    assert "Connection to PharmVar API failed" in caplog.messages


@patch("star_allele_search.module.pharmvar_json.requests.get")
def test_get_pharmvar_json_http_error(mock_get, monkeypatch, caplog):
    """
    Test that a PharmVar HTTP error is logged and re-raised
    """

    get_pharmvar_json.cache_clear()

    monkeypatch.setitem(HEADERS, "Api-Key", "test-key")
    mock_response = Mock()
    mock_response.status_code = 500
    mock_response.raise_for_status.side_effect = requests.exceptions.HTTPError("Server error")
    mock_get.return_value = mock_response

    allele = "CYP2C19*2"

    with pytest.raises(requests.exceptions.HTTPError):
        get_pharmvar_json(allele)

    mock_get.assert_called_once()

    assert f"Lookup for {allele} failed with status {mock_response.status_code}" in caplog.messages


@patch("star_allele_search.module.pharmvar_json.requests.get")
def test_get_pharmvar_json_invalid_json(mock_get, monkeypatch, caplog):
    """
    Test that an invalid JSON response is logged and
    JSONDecodeError is re-raised
    """
    get_pharmvar_json.cache_clear()

    monkeypatch.setitem(HEADERS, "Api-Key", "test-key")
    mock_response = Mock()
    mock_response.raise_for_status.return_value = None
    mock_get.return_value = mock_response

    mock_response.json.side_effect = requests.exceptions.JSONDecodeError("Invalid JSON", "not JSON", 0)

    allele = "CYP2C19*2"

    with pytest.raises(requests.exceptions.JSONDecodeError):
        get_pharmvar_json(allele)

    mock_get.assert_called_once()

    assert f"PharmVar API request for {allele} returns invalid JSON" in caplog.messages


# def test_filter_pharmvar_json():
#     """
#     Test that extra fields are removed and only
#     required fields are kept.
#     """
#
#     input_json = [
#         {
#             "geneSymbol": "CYP2C19",
#             "alleleName": "CYP2C19*2",
#             "references": ["PMID12345"],
#             "variants": [{"hgvs": "c.681G>A"}],
#             "extraField": "remove me",
#         }
#     ]
#
#     expected = [
#         {
#             "geneSymbol": "CYP2C19",
#             "alleleName": "CYP2C19*2",
#             "references": ["PMID12345"],
#             "variants": [{"hgvs": "c.681G>A"}],
#         }
#     ]
#
#     assert filter_pharmvar_json(input_json) == expected
#
#
# def test_filter_pharmvar_json_empty_list():
#     """
#     Test that an empty input list returns
#     an empty output list.
#     """
#
#     assert filter_pharmvar_json([]) == []
#
#
# def test_filter_pharmvar_json_missing_fields():
#     """
#     Test behaviour when optional fields
#     are missing from the JSON.
#     """
#
#     input_json = [
#         {
#             "geneSymbol": "CYP2C19",
#         }
#     ]
#
#     expected = [
#         {
#             "geneSymbol": "CYP2C19",
#             "alleleName": None,
#             "references": None,
#             "variants": None,
#         }
#     ]
#
#     assert filter_pharmvar_json(input_json) == expected
#

###############################################################################
# Integration tests
###############################################################################

@pytest.mark.integration
def test_get_pharmvar_json_integration():
    """
    Integration test against the real PharmVar API.
    Skips if the API key is not configured.
    """

    if not os.getenv("PHARMVAR_API_KEY"):
        pytest.skip("PharmVar API key not configured")

    get_pharmvar_json.cache_clear()

    result = get_pharmvar_json("CYP2C19*2")

    assert isinstance(result, list)
    assert len(result) > 0

    assert result[0]["geneSymbol"] == "CYP2C19"
    assert result[0]["alleleName"] == "CYP2C19*2"