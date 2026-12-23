#!/usr/bin/env python3

###################################################################################################################################
# AI use declaration
# Copilot powered by GPT-5 was used to develop most of the functions and was amended manually. Amendments indicated using #"edit"
###################################################################################################################################

"""
fetch_guidelines.py

Build a guideline catalogue from a ClinPGx gene-search response.

Workflow
--------
1. Receive a ClinPGx JSON response object.
2. Iterate through every accession in the response.
3. Extract all related GuidelineAnnotation IDs.
4. Retrieve each GuidelineAnnotation from ClinPGx.
5. Extract:
   - summaryMarkdown
   - textMarkdown
   - hyperlinks contained in the HTML
6. Group guidelines under their originating accession.
7. Return a JSON-serialisable dictionary.
"""

import requests
import logging
from functools import lru_cache
from bs4 import BeautifulSoup


logger = logging.getLogger(__name__)


BASE_URL = "https://api.clinpgx.org/v1"


@lru_cache()
def extract_links(html):
    """
    Extract hyperlinks from HTML.

    Parameters
    ----------
    html : str
        HTML content.

    Returns
    -------
    list[dict]
        Extracted hyperlinks.
    """

    soup = BeautifulSoup(
        html,
        "html.parser"
    )

    links = []

    for link in soup.find_all(
        "a",
        href=True
    ):

        links.append(
            {
                "text": link.get_text(
                    strip=True
                ),
                "url": link["href"],
            }
        )

    return links


def get_guideline(guideline_id):
    """
    Retrieve a ClinPGx GuidelineAnnotation.

    Parameters
    ----------
    guideline_id : str
        Guideline annotation ID.

    Returns
    -------
    dict
        GuidelineAnnotation JSON.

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

    logger.info(f"Requesting ClinPGx guideline {guideline_id}")

    url = f"{BASE_URL}/data/guidelineAnnotation/{guideline_id}"

    try:
        response = requests.get(
            url,
            timeout=60,
        )

        response.raise_for_status()

    except requests.exceptions.Timeout:
        logger.exception(
            f"ClinPGx API request for {guideline_id} timed out, please try again." # Edit
        )
        raise

    except requests.exceptions.ConnectionError:
        logger.exception(
            f"Connection to ClinPGx API failed for {guideline_id}, please try again" # Edit
        )
        raise

    except requests.exceptions.HTTPError:
        logger.exception(
            f"Lookup for {guideline_id} failed with status {response.status_code}"
        )
        raise

    try:
        data = response.json()

    except requests.exceptions.JSONDecodeError:
        logger.exception(
            f"ClinPGx API request for {guideline_id} returned invalid JSON"
        )
        raise

    logger.info(
        f"Successfully retrieved guideline {guideline_id} from ClinPGx"
    )

    return data["data"]


def build_guideline_catalog(clinpgx_response):
    """
    Build a guideline catalogue grouped by accession.

    Retrieve each unique guideline from the ClinPGx API and reuse its
    data across accessions within the same function call to avoid
    redundant API requests.

    Guideline data is not retained between function calls, ensuring
    fresh data is retrieved during subsequent database refreshes.

    Parameters
    ----------
    clinpgx_response : dict
        JSON response supplied by the ClinPGx gene/allele search function.

    Returns
    -------
    dict
        JSON-serialisable structure containing guidelines grouped
        by their originating accession.
    """

    logger.info("Building ClinPGx guideline catalogue")

    results = {
        "accessions": []
    }

    retrieved_guidelines = {}

    for record in clinpgx_response.get(
        "data",
        []
    ):

        accession_id = record.get(
            "accessionId"
        )

        accession_result = {
            "accessionId": accession_id,
            "guidelines": [],
        }

        for guideline_ref in record.get(
            "relatedGuidelines",
            []
        ):

            guideline_id = guideline_ref["id"]

            guideline_name = guideline_ref["name"]

            logger.info(
                f"Fetching guideline {guideline_id}"
            )

            try:
                if guideline_id not in retrieved_guidelines:
                    retrieved_guidelines[guideline_id] = get_guideline(guideline_id)

                guideline = retrieved_guidelines[guideline_id]

                summary = guideline.get(
                    "summaryMarkdown",
                    {}
                )

                text = guideline.get(
                    "textMarkdown",
                    {}
                )

                summary_html = summary.get(
                    "html",
                    ""
                )

                text_html = text.get(
                    "html",
                    ""
                )

                links = (
                    extract_links(summary_html)
                    +
                    extract_links(text_html)
                )

                accession_result[
                    "guidelines"
                ].append(
                    {
                        "id": guideline_id,

                        "name": guideline_name,

                        "summaryMarkdown": summary,

                        "textMarkdown": text,

                        "links": links,
                    }
                )

                logger.info(
                    f"Successfully processed guideline {guideline_id}"
                )

            except Exception as exc:

                logger.exception(
                    f"Failed to process guideline {guideline_id}"
                )

                accession_result[
                    "guidelines"
                ].append(
                    {
                        "id": guideline_id,

                        "name": guideline_name,

                        "error": str(exc),
                    }
                )

        results[
            "accessions"
        ].append(
            accession_result
        )

    logger.info(
        "Finished building ClinPGx guideline catalogue"
    )

    return results