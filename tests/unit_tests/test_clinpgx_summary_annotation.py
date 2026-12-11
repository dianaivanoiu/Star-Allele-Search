import pytest
from unittest.mock import Mock, patch
import requests

from star_allele_search.module.clinpgx_summary_annotation import (
    get_clinpgx_annotation_json,
    get_filtered_annotations,
    HEADERS,
    )

###############################################################################
#                           AI use declaration                                #
# ChatGPT model GPT-6.1 Sol was used to assist with the development           #
#  of some of the test functions below                                        #
###############################################################################

@patch("star_allele_search.module.clinpgx_summary_annotation.requests.get")
def test_get_clinpgx_annotation_json(mock_get):
    """
    Test that get_clinpgx_annotation_json() returns the JSON data
    provided by the ClinPGx summary annotation API response.
    """

    expected_json = {
        "data": [
            {
                "id": 1451905420,
                "allelePhenotypes": [
                    {"allele": "*1"},
                    {"allele": "*2"},
                ],
                "conflictingVariantAnnotationIds": [],
                "relatedChemicals": [
                    {
                        "objCls": "Chemical",
                        "id": "PA10390",
                        "name": "sulfonamides, urea derivatives",
                    }
                ],
            }
        ]
    }

    mock_response = Mock()
    mock_response.json.return_value = expected_json
    mock_response.raise_for_status.return_value = None

    mock_get.return_value = mock_response

    result = get_clinpgx_annotation_json("CYP2C19*2")

    assert result == expected_json


@patch("star_allele_search.module.clinpgx_summary_annotation.requests.get")
def test_get_clinpgx_annotation_json_called_with_correct_parameters(mock_get):
    """
    Test that the correct URL, headers, parameters,
    and timeout are sent to requests.get().
    """

    mock_response = Mock()
    mock_response.json.return_value = {"data": []}
    mock_response.raise_for_status.return_value = None

    mock_get.return_value = mock_response

    get_clinpgx_annotation_json(" cyp2c19*2")

    mock_get.assert_called_once_with(
        "https://api.clinpgx.org/v1/data/summaryAnnotation",
        headers=HEADERS,
        params={"location.genes.symbol": "CYP2C19"},
        timeout=30,
    )


@patch("star_allele_search.module.clinpgx_summary_annotation.requests.get")
def test_get_clinpgx_annotation_json_timeout(mock_get, caplog):
    """
    Test that a ClinPGx summary annotation request timeout
    is logged and the Timeout exception is re-raised.
    """

    mock_get.side_effect = requests.exceptions.Timeout("Request timed out")

    allele = "CYP2C19*2"
    gene_symbol = "CYP2C19"

    with pytest.raises(requests.exceptions.Timeout):
        get_clinpgx_annotation_json(allele)

    mock_get.assert_called_once()

    assert f"ClinPGx summary annotation API request for {gene_symbol} timed out" in caplog.messages


@patch("star_allele_search.module.clinpgx_summary_annotation.requests.get")
def test_get_clinpgx_annotation_json_connection_error(mock_get, caplog):
    """
    Test that a ClinPGx connection failure is logged
    and the ConnectionError exception is re-raised
    """

    mock_get.side_effect = requests.exceptions.ConnectionError("Connection failed")

    with pytest.raises(requests.exceptions.ConnectionError):
        get_clinpgx_annotation_json("CYP2C19*2")

    mock_get.assert_called_once()

    assert "Connection to ClinPGx summary annotation API failed" in caplog.messages


@patch("star_allele_search.module.clinpgx_summary_annotation.requests.get")
def test_get_clinpgx_annotation_json_http_error(mock_get, caplog):
    """
    Test that a ClinPGx HTTP error is logged and re-raised
    """

    mock_response = Mock()
    mock_response.status_code = 500
    mock_response.raise_for_status.side_effect = requests.exceptions.HTTPError("Server error")
    mock_get.return_value = mock_response

    allele = "CYP2C19*2"
    gene_symbol = "CYP2C19"

    with pytest.raises(requests.exceptions.HTTPError):
        get_clinpgx_annotation_json(allele)

    mock_get.assert_called_once()

    assert f"Lookup for {gene_symbol} failed with status {mock_response.status_code}" in caplog.messages

@patch("star_allele_search.module.clinpgx_summary_annotation.requests.get")
def test_get_clinpgx_annotation_json_invalid_json(mock_get, caplog):
    """
    Test that an invalid JSON response is logged and
    JSONDecodeError is re-raised
    """

    mock_response = Mock()
    mock_response.raise_for_status.return_value = None
    mock_get.return_value = mock_response

    mock_response.json.side_effect = requests.exceptions.JSONDecodeError("Invalid JSON", "not JSON", 0)

    allele = "CYP2C19*2"
    gene_symbol = "CYP2C19"

    with pytest.raises(requests.exceptions.JSONDecodeError):
        get_clinpgx_annotation_json(allele)

    mock_get.assert_called_once()

    assert f"ClinPGx summary annotation API request for {gene_symbol} returns invalid JSON" in caplog.messages


@patch(
    "star_allele_search.module.clinpgx_summary_annotation."
    "get_clinpgx_annotation_json"
)
def test_get_filtered_annotations_non_dictionary(mock_fetch, caplog):
    """
    Test that a non-dictionary ClinPGx summary annotation API
    response raises ValueError and logs an error.
    """

    mock_fetch.return_value = []

    with pytest.raises(ValueError, match="Unexpected ClinPGx response structure"):
        get_filtered_annotations("CYP2C19*2")

    assert "ClinPGx summary annotation response is not a dictionary" in caplog.messages


@patch(
    "star_allele_search.module.clinpgx_summary_annotation."
    "get_clinpgx_annotation_json"
)
def test_get_filtered_annotations_invalid_data_list(mock_fetch, caplog):
    """
    Test that a ClinPGx summary annotation API response whose
    data value is not a list raises ValueError and logs an error.
    """

    mock_fetch.return_value = {"data": None}

    with pytest.raises(ValueError, match="ClinPGx response must contain a data list"):
        get_filtered_annotations("CYP2C19*2")

    assert "ClinPGx summary annotation dictionary does not have a valid data list" in caplog.messages


@patch(
    "star_allele_search.module.clinpgx_summary_annotation."
    "get_clinpgx_annotation_json"
)
def test_get_filtered_annotations_missing_data_key(mock_fetch, caplog):
    """
    Test that a ClinPGx summary annotation API response that
    is missing the data key raises ValueError and logs an error.
    """

    mock_fetch.return_value = {}

    with pytest.raises(ValueError, match="ClinPGx response must contain a data list"):
        get_filtered_annotations("CYP2C19*2")

    assert "ClinPGx summary annotation dictionary does not have a valid data list" in caplog.messages


@patch(
    "star_allele_search.module.clinpgx_summary_annotation."
    "get_clinpgx_annotation_json"
)
def test_get_filtered_annotations_keeps_matches(mock_fetch):
    """
    Test that only records matching the star allele are kept.
    """

    matching_record = {
        "id": 1451905420,
        "allele": "CYP2C19*2"
    }

    non_matching_record = {
        "id": 1451905420,
        "allele": "CYP2C19*3"
    }

    mock_fetch.return_value = {
        "data": [matching_record, non_matching_record]
    }

    result = get_filtered_annotations("CYP2C19*2")

    assert result == {"data": [matching_record]}

    mock_fetch.assert_called_once_with("CYP2C19*2")


@patch(
    "star_allele_search.module.clinpgx_summary_annotation."
    "get_clinpgx_annotation_json"
)
def test_get_filtered_annotations_correct_pattern_matching(mock_fetch):
    """
    Test that searching for one allele excludes records
    with additional numbers or letters after its name.
    """

    matching_record = {
        "id": 1451905420,
        "allele": "CYP2C19*2"
    }

    similar_number_record = {
        "id": 1451905420,
        "allele": "CYP2C19*23"
    }

    similar_letter_record = {
        "id": 1451905420,
        "allele": "CYP2C19*2A"
    }

    mock_fetch.return_value = {
        "data": [matching_record, similar_number_record, similar_letter_record]
    }

    result = get_filtered_annotations("CYP2C19*2")

    assert result == {"data": [matching_record]}

    mock_fetch.assert_called_once_with("CYP2C19*2")


@patch(
    "star_allele_search.module.clinpgx_summary_annotation."
    "get_clinpgx_annotation_json"
)
def test_get_filtered_annotations_no_matches(mock_fetch):
    """
    Test that a dictionary containing an empty data list is returned
    when no records match the requested allele.
    """

    non_matching_record = {
        "id": 1451905420,
        "allele": "CYP2C19*3"
    }

    mock_fetch.return_value = {
        "data": [non_matching_record]
    }

    result = get_filtered_annotations("CYP2C19*2")

    assert result == {"data": []}


@patch(
    "star_allele_search.module.clinpgx_summary_annotation."
    "get_clinpgx_annotation_json"
)
def test_get_filtered_annotations_empty_data(mock_fetch):
    """
    Test that an empty data list in the ClinPGx summary annotation
    API response returns a dictionary containing an empty data list.
    """

    mock_fetch.return_value = {"data": []}

    result = get_filtered_annotations("CYP2C19*2")

    assert result == {"data": []}


@patch(
    "star_allele_search.module.clinpgx_summary_annotation."
    "get_clinpgx_annotation_json"
)
def test_get_filtered_annotations_normalises_input(mock_fetch):
    """
    Test that a lowercase input with surrounding whitespace
    still returns matching annotations.
    """

    matching_record = {
        "id": 1451905420,
        "allele": "CYP2C19*2"
    }

    mock_fetch.return_value = {
        "data": [matching_record]
    }

    result = get_filtered_annotations(" cyp2c19*2 ")

    assert result == {
        "data": [matching_record]
    }









