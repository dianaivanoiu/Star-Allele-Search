"""
Strip star allele search and query HGNC ID from https://www.genenames.org/
"""

#####################################################################################
# Mariam (Liyamu Ma): AI only used for debugging unless stated otherwise
#####################################################################################

import requests
import logging


logger = logging.getLogger(__name__)


BASE_URL = "https://rest.genenames.org/fetch/symbol/"


HEADERS = {
    "accept": "application/json",
}


def get_hgnc_json(gene_symbol):
    """
    Retrieve JSON from HGNC.

    Parameters
    ----------
    gene_symbol : str
        Gene symbol or star allele (e.g. "CYP2C19*2").

    Returns
    -------
    dict
        JSON response from HGNC.

    Raises
    ------
    requests.exceptions.Timeout
        If the API request times out.

    requests.exceptions.ConnectionError
        If connection to HGNC fails.

    requests.exceptions.HTTPError
        If HGNC returns an HTTP 4xx or 5xx response.

    requests.exceptions.JSONDecodeError
        If the response is not valid JSON.
    """

    #Splitting input by * and taking the first item.

    hgnc_symbol = gene_symbol.strip().upper().split("*")[0]

    url = f"{BASE_URL}{hgnc_symbol}"

    logger.info(f"Requesting HGNC information for {hgnc_symbol}")

    try:
        response = requests.get(
            url,
            headers=HEADERS,
            timeout=30,
        )

        response.raise_for_status()

    except requests.exceptions.Timeout:
        logger.exception(
            f"HGNC API request for {hgnc_symbol} timed out"
        )
        raise

    except requests.exceptions.ConnectionError:
        logger.exception(
            f"Connection to HGNC API failed for {hgnc_symbol}"
        )
        raise

    except requests.exceptions.HTTPError:
        logger.exception(
            f"HGNC lookup for {hgnc_symbol} failed with status {response.status_code}"
        )
        raise

    try:
        data = response.json()

    except requests.exceptions.JSONDecodeError:
        logger.exception(
            f"HGNC API returned invalid JSON for {hgnc_symbol}"
        )
        raise

    logger.info(
        f"Successfully retrieved HGNC information for {hgnc_symbol}"
    )

    return data


def get_hgnc_id(data):
    """
    Retrieve HGNC ID from JSON.

    Parameters
    ----------
    data : dict
        HGNC JSON response.

    Returns
    -------
    str or None
        HGNC ID if found, otherwise None.
    """

    docs = data["response"]["docs"]

    for entry in docs:
        logger.info(
            f"Successfully retrieved HGNC ID {entry['hgnc_id']}"
        )
        return entry["hgnc_id"]

    logger.warning("No HGNC ID found in response")

    return None


def main_hgnc(query):
    """
    Retrieve HGNC ID from query.

    Parameters
    ----------
    query : str
        Gene symbol or star allele.

    Returns
    -------
    str or None
        HGNC ID if found, otherwise None.
    """

    logger.info(f"Starting HGNC lookup for {query}")

    data = get_hgnc_json(query)

    hgnc_id = get_hgnc_id(data)

    return hgnc_id