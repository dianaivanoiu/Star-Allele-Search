#!/usr/bin/env python3

###################################################################################################################################
# AI use declaration
# Copilot powered by GPT-5 was used to develop most of the functions and was amended manually. Amendments indicated using #"edit"
###################################################################################################################################

"""
Validate PharmVar variants using VariantValidator.
"""

import os
import requests
import logging
from pathlib import Path
from dotenv import load_dotenv


load_dotenv(Path(__file__).resolve().parents[3] / ".env")  #Edit


logger = logging.getLogger(__name__)


def validate_pharmvar_result(pharmvar_result):
    """
    Validate variants returned by the PharmVar API using VariantValidator.

    For each variant, this function:

    - Submits the genomic HGVS description to VariantValidator.
    - Retrieves the corresponding transcript-level HGVS description.

    Parameters
    ----------
    pharmvar_result : list
        JSON response returned by the PharmVar allele endpoint.

    Returns
    -------
    list[dict]
        List of dictionaries containing filtered VariantValidator
        responses with transcript-level HGVS descriptions.
        
    Raises
    ------
    ValueError
        If TerraCipher credentials or Authorization header are missing.

    requests.exceptions.Timeout
        If an API request times out.

    requests.exceptions.ConnectionError
        If connection to TerraCipher fails.

    requests.exceptions.HTTPError
        If the API returns an HTTP 4xx or 5xx response.

    requests.exceptions.JSONDecodeError
        If the API response is not valid JSON.
    """

    email = os.getenv("TERRACIPHER_EMAIL")  #Edit
    password = os.getenv("TERRACIPHER_PASSWORD")  #Edit

    if not email or not password:  #Edit
        logger.error("TerraCipher login credentials are missing")

        raise ValueError(
            "Please set login details to terra, instructions in technical manual"
        )

    session = requests.Session()

    logger.info("Requesting TerraCipher authentication token")

    try:
        auth_response = session.get(
            "https://shaipup.com/market/token",
            auth=(email, password),
            timeout=60,
        )

        auth_response.raise_for_status()

    except requests.exceptions.Timeout:
        logger.exception("TerraCipher authentication request timed out")
        raise

    except requests.exceptions.ConnectionError:
        logger.exception("Connection to TerraCipher authentication API failed")
        raise

    except requests.exceptions.HTTPError:
        logger.exception(
            f"TerraCipher authentication failed with status {auth_response.status_code}"
        )
        raise

    authorization_header = auth_response.headers.get("Authorization")

    if not authorization_header:
        logger.error("No Authorization header returned by TerraCipher")

        raise ValueError(
            "No Authorization header was returned by TerraCipher."
        )

    if authorization_header.lower().startswith("bearer "):
        id_token = authorization_header.split(" ", 1)[1]
    else:
        id_token = authorization_header

    logger.info("Successfully authenticated with TerraCipher")
    results = []

    for allele in pharmvar_result:

        for variant in allele["variants"]:

            genomic_hgvs = variant["hgvs"].replace(
                "&amp;amp;gt;",
                "&gt;",
            )

            logger.info(
                f"Validating variant {genomic_hgvs} using VariantValidator"
            )

            payload = [
                {
                    "variant_description": [
                        genomic_hgvs
                    ],
                    "genome_build": "GRCh38",
                    "select_transcripts": [
                        "mane_select"
                    ],
                }
            ]

            try:
                response = session.post(
                    (
                        "https://shaipup.com/market/shaip/variantvalidator"
                        "?owner=VariantValidator"
                        "&shaip=rest-variantvalidator2"
                    ),
                    headers={
                        "Authorization": f"Bearer {id_token}",
                        "Content-Type": "application/json",
                    },
                    json=payload,
                    timeout=60,
                )

                response.raise_for_status()

            except requests.exceptions.Timeout:
                logger.exception(
                    f"VariantValidator request for {genomic_hgvs} timed out"
                )
                raise

            except requests.exceptions.ConnectionError:
                logger.exception(
                    f"Connection to VariantValidator failed for {genomic_hgvs}"
                )
                raise

            except requests.exceptions.HTTPError:
                logger.exception(
                    f"Validation of {genomic_hgvs} failed with status {response.status_code}"
                )
                raise

            try:
                vv_result = response.json()

            except requests.exceptions.JSONDecodeError:
                logger.exception(
                    f"VariantValidator returned invalid JSON for {genomic_hgvs}"
                )
                raise

            if not isinstance(vv_result, dict):
                logger.warning(
                    f"Unexpected VariantValidator response for {genomic_hgvs}"
                )
                continue

            logger.info(
                f"Successfully validated variant {genomic_hgvs}"
            )

            for key, value in vv_result.items():
                if isinstance(value, dict) and "hgvs_transcript_variant" in value:
                    results.append(value)

    if not results:
        logger.warning("No matching transcript results found")

    return results

