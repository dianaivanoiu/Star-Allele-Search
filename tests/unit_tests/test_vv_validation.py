import os
import pytest
import requests

from unittest.mock import Mock, patch

from star_allele_search.module.vv_validation import (
    validate_pharmvar_result,
)

###################################################################################################################################
# AI use declaration
# Copilot powered by GPT-5 was used to develop most of the functions and was amended manually. Amendments indicated using #"edit"
###################################################################################################################################

###############################################################################
# Unit tests
###############################################################################


@pytest.fixture
def mock_credentials(monkeypatch):
    """
    Set fake TerraCipher credentials for unit tests.
    """

    monkeypatch.setenv("TERRACIPHER_EMAIL", "test@example.com")
    monkeypatch.setenv("TERRACIPHER_PASSWORD", "test-password")


@pytest.fixture
def mock_session():
    """
    Mock TerraCipher authentication and VariantValidator requests.
    """

    with patch(
        "star_allele_search.module.vv_validation.requests.Session"
    ) as mock_session_class:

        session = Mock()

        auth_response = Mock()
        auth_response.headers = {
            "Authorization": "Bearer test-token"
        }
        auth_response.raise_for_status.return_value = None

        session.get.return_value = auth_response

        vv_response = Mock()
        vv_response.raise_for_status.return_value = None
        vv_response.json.return_value = {
            "NM_000769.4:c.681G>A": {
                "hgvs_transcript_variant": "NM_000769.4:c.681G>A"
            }
        }

        session.post.return_value = vv_response

        mock_session_class.return_value = session

        yield session


def test_validate_pharmvar_result(mock_credentials, mock_session):
    """
    Test that valid VariantValidator results are returned.
    """

    pharmvar_result = [
        {
            "variants": [
                {"hgvs": "NC_000010.11:g.94781859G>A"}
            ]
        }
    ]

    result = validate_pharmvar_result(pharmvar_result)

    assert isinstance(result, dict)

    assert len(result) > 0

    assert "NM_000769.4:c.681G>A" in result


def test_missing_credentials(monkeypatch, caplog):
    """
    Test that missing TerraCipher credentials raise ValueError.
    """

    monkeypatch.delenv("TERRACIPHER_EMAIL", raising=False)
    monkeypatch.delenv("TERRACIPHER_PASSWORD", raising=False)

    with pytest.raises(ValueError):
        validate_pharmvar_result([])

    assert "TerraCipher login credentials are missing" in caplog.text


def test_authentication_request(mock_credentials, mock_session):
    """
    Test that TerraCipher authentication uses the correct
    URL, credentials and timeout.
    """

    validate_pharmvar_result([])

    mock_session.get.assert_called_once_with(
        "https://shaipup.com/market/token",
        auth=("test@example.com", "test-password"),
        timeout=60,
    )


def test_missing_authorization_header(
    mock_credentials, mock_session, caplog
):
    """
    Test that a missing Authorization header raises ValueError.
    """

    mock_session.get.return_value.headers = {}

    with pytest.raises(ValueError):
        validate_pharmvar_result([])

    assert "No Authorization header returned by TerraCipher" in caplog.text

    mock_session.post.assert_not_called()


def test_authentication_timeout(
    mock_credentials, mock_session, caplog
):
    """
    Test that an authentication timeout is logged and re-raised.
    """

    mock_session.get.side_effect = requests.exceptions.Timeout(
        "Request timed out"
    )

    with pytest.raises(requests.exceptions.Timeout):
        validate_pharmvar_result([])

    assert "TerraCipher authentication request timed out" in caplog.text


def test_authentication_connection_error(
    mock_credentials, mock_session, caplog
):
    """
    Test that an authentication connection failure is logged.
    """

    mock_session.get.side_effect = requests.exceptions.ConnectionError(
        "Connection failed"
    )

    with pytest.raises(requests.exceptions.ConnectionError):
        validate_pharmvar_result([])

    assert "Connection to TerraCipher authentication API failed" in caplog.text


def test_authentication_http_error(
    mock_credentials, mock_session, caplog
):
    """
    Test that authentication HTTP errors are logged and re-raised.
    """

    mock_session.get.return_value.status_code = 401

    mock_session.get.return_value.raise_for_status.side_effect = (
        requests.exceptions.HTTPError("Unauthorized")
    )

    with pytest.raises(requests.exceptions.HTTPError):
        validate_pharmvar_result([])

    assert "TerraCipher authentication failed with status 401" in caplog.text


def test_variantvalidator_request(mock_credentials, mock_session):
    """
    Test that VariantValidator receives the correct URL,
    headers, payload and timeout.
    """

    pharmvar_result = [
        {
            "variants": [
                {"hgvs": "NC_000010.11:g.94781859G>A"}
            ]
        }
    ]

    validate_pharmvar_result(pharmvar_result)

    expected_payload = [
        {
            "variant_description": [
                "NC_000010.11:g.94781859G>A"
            ],
            "genome_build": "GRCh38",
            "select_transcripts": ["mane_select"],
        }
    ]

    mock_session.post.assert_called_once_with(
        (
            "https://shaipup.com/market/shaip/variantvalidator"
            "?owner=VariantValidator"
            "&shaip=rest-variantvalidator2"
        ),
        headers={
            "Authorization": "Bearer test-token",
            "Content-Type": "application/json",
        },
        json=expected_payload,
        timeout=60,
    )


def test_variantvalidator_timeout(
    mock_credentials, mock_session, caplog
):
    """
    Test that VariantValidator timeouts are logged and re-raised.
    """

    mock_session.post.side_effect = requests.exceptions.Timeout(
        "Request timed out"
    )

    pharmvar_result = [
        {
            "variants": [
                {"hgvs": "NC_000010.11:g.94781859G>A"}
            ]
        }
    ]

    with pytest.raises(requests.exceptions.Timeout):
        validate_pharmvar_result(pharmvar_result)

    assert "timed out" in caplog.text


def test_variantvalidator_connection_error(
    mock_credentials, mock_session, caplog
):
    """
    Test that VariantValidator connection errors are logged.
    """

    mock_session.post.side_effect = requests.exceptions.ConnectionError(
        "Connection failed"
    )

    pharmvar_result = [
        {
            "variants": [
                {"hgvs": "NC_000010.11:g.94781859G>A"}
            ]
        }
    ]

    with pytest.raises(requests.exceptions.ConnectionError):
        validate_pharmvar_result(pharmvar_result)

    assert "Connection to VariantValidator failed" in caplog.text


def test_variantvalidator_http_error(
    mock_credentials, mock_session, caplog
):
    """
    Test that VariantValidator HTTP errors are logged.
    """

    mock_session.post.return_value.status_code = 500

    mock_session.post.return_value.raise_for_status.side_effect = (
        requests.exceptions.HTTPError("Server error")
    )

    pharmvar_result = [
        {
            "variants": [
                {"hgvs": "NC_000010.11:g.94781859G>A"}
            ]
        }
    ]

    with pytest.raises(requests.exceptions.HTTPError):
        validate_pharmvar_result(pharmvar_result)

    assert "failed with status 500" in caplog.text


def test_variantvalidator_invalid_json(
    mock_credentials, mock_session, caplog
):
    """
    Test that invalid JSON raises JSONDecodeError.
    """

    mock_session.post.return_value.json.side_effect = (
        requests.exceptions.JSONDecodeError(
            "Invalid JSON",
            "not JSON",
            0,
        )
    )

    pharmvar_result = [
        {
            "variants": [
                {"hgvs": "NC_000010.11:g.94781859G>A"}
            ]
        }
    ]

    with pytest.raises(requests.exceptions.JSONDecodeError):
        validate_pharmvar_result(pharmvar_result)

    assert "VariantValidator returned invalid JSON" in caplog.text


def test_variantvalidator_unexpected_response(
    mock_credentials, mock_session, caplog
):
    """
    Test that an unexpected response type returns an empty dict.
    """

    mock_session.post.return_value.json.return_value = []

    pharmvar_result = [
        {
            "variants": [
                {"hgvs": "NC_000010.11:g.94781859G>A"}
            ]
        }
    ]

    result = validate_pharmvar_result(pharmvar_result)

    assert result == {}

    assert "Unexpected VariantValidator response" in caplog.text


def test_variantvalidator_filters_response(
    mock_credentials, mock_session
):
    """
    Test that only entries containing hgvs_transcript_variant
    are returned.
    """

    mock_session.post.return_value.json.return_value = {
        "variant1": {
            "hgvs_transcript_variant": "NM_000769.4:c.681G>A"
        },
        "variant2": {
            "other_field": "not required"
        },
        "metadata": "extra information",
    }

    pharmvar_result = [
        {
            "variants": [
                {"hgvs": "NC_000010.11:g.94781859G>A"}
            ]
        }
    ]

    result = validate_pharmvar_result(pharmvar_result)

    assert result == {
        "variant1": {
            "hgvs_transcript_variant": "NM_000769.4:c.681G>A"
        }
    }


def test_variantvalidator_no_variants(
    mock_credentials, mock_session, caplog
):
    """
    Test that an empty variant list returns an empty dictionary.
    """

    pharmvar_result = [
        {
            "variants": []
        }
    ]

    result = validate_pharmvar_result(pharmvar_result)

    assert result == {}

    mock_session.post.assert_not_called()

    assert "No variants found to validate" in caplog.text


def test_variantvalidator_without_bearer_prefix(
    mock_credentials, mock_session
):
    """
    Test that an authentication token without the Bearer
    prefix is handled correctly.
    """

    mock_session.get.return_value.headers = {
        "Authorization": "test-token"
    }

    pharmvar_result = [
        {
            "variants": [
                {"hgvs": "NC_000010.11:g.94781859G>A"}
            ]
        }
    ]

    validate_pharmvar_result(pharmvar_result)

    headers = mock_session.post.call_args.kwargs["headers"]

    assert headers["Authorization"] == "Bearer test-token"


###############################################################################
# Integration tests
###############################################################################


@pytest.mark.integration
def test_variantvalidator_integration():
    """
    Integration test against the real TerraCipher and
    VariantValidator APIs.

    Requires valid TerraCipher credentials.
    """

    if not os.getenv("TERRACIPHER_EMAIL") or not os.getenv(
        "TERRACIPHER_PASSWORD"
    ):
        pytest.skip("TerraCipher credentials not configured")

    pharmvar_result = [
        {
            "variants": [
                {
                    "hgvs": "NC_000010.11:g.94781859G>A"
                }
            ]
        }
    ]

    result = validate_pharmvar_result(pharmvar_result)

    assert isinstance(result, dict)

    assert len(result) > 0

    assert all(
        isinstance(value, dict)
        and "hgvs_transcript_variant" in value
        for value in result.values()
    )