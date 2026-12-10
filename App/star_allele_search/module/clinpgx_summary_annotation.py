"""
Query ClinPGx clinical annotations by gene and filter by star allele
"""

# import json
import requests
import re
import logging

###############################################################################
#      I generated the code myself (Diana), unless specifically stated
###############################################################################

logger = logging.getLogger(__name__)

BASE_URL = "https://api.clinpgx.org/v1/data/summaryAnnotation"

HEADERS = {
    "accept": "application/json",
}

def get_clinpgx_annotation_json(allele):
    """
    Query ClinPGx and return JSON for the gene the star allele corresponds to.

    Parameters
    ----------
    allele : str
         Star allele to query (e.g. "CYP2C19*2").
         The gene symbol is extracted to retrieve summary annotations for that gene.

    Returns
    -------
    dict
        JSON response from ClinPGx.

    Raises
    ------
    requests.exceptions.Timeout
        If the API request times out.

    requests.exceptions.ConnectionError
        If connection to ClinPGx fails.

    requests.exceptions.HTTPError
        If ClinPGx returns an HTTP 4xx or 5xx response.

    requests.exceptions.JSONDecodeError
        If the response is not valid JSON.
    """

    gene_symbol = allele.strip().upper().split("*")[0]

    logger.info(f"Requesting ClinPGx summary annotations for {gene_symbol}")

    url = f"{BASE_URL}"

    PARAMS = {
        "location.genes.symbol": gene_symbol,
    }

    try:
        response = requests.get(
            url,
            headers=HEADERS,
            params=PARAMS,
            timeout=30,
        )
        response.raise_for_status()
    except requests.exceptions.Timeout:
        logger.exception(f"ClinPGx summary annotation API request for {gene_symbol} timed out")
        raise
    except requests.exceptions.ConnectionError:
        logger.exception("Connection to ClinPGx summary annotation API failed")
        raise
    except requests.exceptions.HTTPError:
        logger.exception(f"Lookup for {gene_symbol} failed with status {response.status_code}")
        raise

    try:
        data = response.json()
    except requests.exceptions.JSONDecodeError:
        logger.exception(f"ClinPGx summary annotation API request for {gene_symbol} returns invalid JSON")
        raise

    logger.info(f"Successfully retrieved summary annotations for {gene_symbol} from ClinPGx API")
    return data

def get_filtered_annotations(allele) -> dict:
    """
      Filter summary annotations to keep only the ones containing the requested allele

      Parameters
      ----------
      allele : str
           Allele to query (e.g. "CYP2C19*2").

      Returns
      -------
      dict
          Dictionary with a "data" key containing the filtered annotation list.

      Raises
      ------
      ValueError
        If the ClinPGx response is not a dictionary containing a "data" list.
      """

    annotation_data = get_clinpgx_annotation_json(allele)
    allele = allele.strip().upper()

    logger.info(f"Filtering ClinPGx summary annotations for {allele}")

    matching_annotations = []

    pattern = re.compile(re.escape(allele) + r"(?![A-Z0-9])") # code generated using AI

    if not isinstance(annotation_data, dict):
        logger.error("ClinPGx summary annotation response is not a dictionary")
        raise ValueError("Unexpected ClinPGx response structure")

    if not isinstance(annotation_data.get("data"), list):
        logger.error("ClinPGx summary annotation dictionary does not have a valid data list")
        raise ValueError("ClinPGx response must contain a data list")

    for record in annotation_data.get("data", []):
        record_text = str(record).upper()

        if pattern.search(record_text):
            matching_annotations.append(record) #code generated using AI

    logger.info(
        f"Found {len(matching_annotations)} matching "
        f"ClinPGx summary annotations for {allele}"
    )
    return {"data": matching_annotations}

# def main():
#     result = get_filtered_annotations("CYP2C19*2")
#
#     with open(
#         "CYP2C19_filtered_annotations.json",
#         "w",
#         encoding="utf-8",
#     ) as file: json.dump(result, file, indent=2)
#
# if __name__ == "__main__":
#     main()
#test for *23
#test for *1/*2
