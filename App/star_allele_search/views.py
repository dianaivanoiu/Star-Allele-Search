#####################################################################################
# Mariam (Liyamu Ma): AI only used for debugging unless stated otherwise
# Diana: Replaced file-based caching with SQLite database storage. The implementation
# strategy was developed with guidance from ChatGPT (GPT-6.3 Astra), with code
# written by me and reviewed with AI assistance.
#####################################################################################

import requests
from django.shortcuts import render
from django.db import transaction
import logging

from .module.pharmvar_json import get_pharmvar_json
from .module.hgnc_id import main_hgnc
from .module.vv_validation import validate_pharmvar_result
from .module.clinpgx_aggregate import group_clinpgx_results
from .database import get_saved_result, save_result, delete_saved_result

logger = logging.getLogger(__name__)

#Main function to render the website
def home(request):
    query = request.GET.get('search')
    star_allele = None
    allele_info = None
    hgnc_id = None
    transcripts = None
    drug_groups = None
    errors = {}

    if query:
        star_allele = valid_star_allele(query)

    if star_allele:
        allele_info = fetch_pharmvar(star_allele, errors)
        hgnc_id = fetch_hgnc(star_allele, errors)
        transcripts = fetch_mane_select(star_allele, allele_info, errors)
        drug_groups = fetch_clinpgx(star_allele, errors)
 
    return render(request, 'home.html', {'query': query,
                                         'valid': star_allele,
                                         'info': allele_info,
                                         'hgnc_id': hgnc_id,
                                         'transcripts': transcripts,
                                         'drug_groups': drug_groups,
                                         'errors': errors,
                                         })


def valid_star_allele(search_query):
    """
    Return the cleaned allele name (e.g. CYP2C19*2), or None if invalid.
    """
    query = "".join(search_query.upper().split())
    gene, star, number = query.partition("*")
    if gene.isalnum() and star == "*" and number.isdigit():
        return query
    return None

def fetch_pharmvar(star_allele, errors):
    """
    Return PharmVar data for the specified star allele.

    Retrieve stored results from the SQLite database if they are
    no more than 90 days old.
    Otherwise, retrieve fresh data from PharmVar and store
    the results in the database.
    """

    allele_info = get_saved_result("PharmVar", star_allele)
    if allele_info is None:
        try:
            allele_info = get_pharmvar_json(star_allele)
            #Store successful PharmVar results, including valid empty lists
            if allele_info is not None:
                #Insert or update the stored result and retrieval timestamp
                with transaction.atomic():
                    save_result("PharmVar", star_allele, allele_info)
                    delete_saved_result("MANE_Select", star_allele)
                logger.info("PharmVar result saved to database for %s", star_allele)
        except requests.exceptions.RequestException as e:
            logger.error("PharmVar Error: %s", e)
            errors["pharmvar"] = "PharmVar data could not be loaded. Refresh to try again."
    return allele_info

def fetch_hgnc(star_allele, errors):
    """
    Return the HGNC ID for the gene associated with
    the specified star allele.

    Retrieve stored results from the SQLite database if they are
    no more than 90 days old.
    Otherwise, retrieve fresh data from HGNC and store
    the results in the database.
    """

    hgnc_id = get_saved_result("HGNC", star_allele)
    if hgnc_id is None:
        try:
            hgnc_id = main_hgnc(star_allele)
            #Store non-empty API results in the database
            if hgnc_id:
                #Insert or update the stored result and retrieval timestamp
                save_result("HGNC", star_allele, hgnc_id)
                logger.info("HGNC result saved to database for %s", star_allele)
        except (requests.exceptions.RequestException, KeyError) as e:
            logger.error("HGNC Error: %s", e)
            errors["hgnc"] = "HGNC data could not be loaded. Refresh to try again."
    return hgnc_id

def fetch_mane_select(star_allele, allele_info, errors):
    """
    Return the MANE Select transcript from VariantValidator
    for the specified star allele.

    Return None if PharmVar data is unavailable or empty, as
    VariantValidator requires PharmVar variant information.

    Retrieve stored results from the SQLite database if they are no more
    than 90 days old.
    Otherwise, retrieve fresh transcript results using
    the PharmVar variant information and store them in the database.
    """

    if not allele_info:
        return None
    transcripts = get_saved_result("MANE_Select", star_allele)
    if transcripts is None:
        try:
            vv = validate_pharmvar_result(allele_info)
            transcripts = [value["hgvs_transcript_variant"] for value in vv]
            #Store non-empty transcript results in the database
            if transcripts:
                #Insert or update the stored result and retrieval timestamp
                save_result("MANE_Select", star_allele, transcripts)
                logger.info("MANE Select results saved to database for %s", star_allele)
        except (requests.exceptions.RequestException, ValueError, KeyError) as e:
            logger.error("VariantValidator Error: %s", e)
            errors["variantvalidator"] = ("VariantValidator data could not be loaded. Refresh to try again.")
    return transcripts

def fetch_clinpgx(star_allele, errors):
    """
    Return ClinPGx findings grouped by drug for specified star allele.

    Retrieve stored results from the SQLite database if they are
    no more than 90 days old.
    Otherwise, retrieve fresh data from ClinPGx and store
    the results in the database.
    """

    drug_groups = get_saved_result("ClinPGx", star_allele)
    if drug_groups is None:
        try:
            drug_groups = group_clinpgx_results(star_allele)
            #Store ClinPGx results in the database, including empty lists
            if drug_groups is not None:
                #Insert or update the stored result and retrieval timestamp
                save_result("ClinPGx", star_allele, drug_groups)
                logger.info("ClinPGx results saved to database for %s", star_allele)
        except (requests.exceptions.RequestException, KeyError, IndexError) as e:
            logger.error("ClinPGx Error: %s", e)
            errors["clinpgx"] = ("ClinPGx data could not be loaded. Refresh to try again.")
    return drug_groups



