#####################################################################################
# Mariam (Liyamu Ma): AI only used for debugging unless stated otherwise
#####################################################################################

import requests
from django.shortcuts import render
from django.core.cache import cache
import logging

from .module.pharmvar_json import get_pharmvar_json
from .module.hgnc_id import main_hgnc
from .module.vv_validation import validate_pharmvar_result
from .module.clinpgx_aggregate import group_clinpgx_results

logger = logging.getLogger(__name__)

#Defining the time constants
one_day = 60 * 60 * 24
thirty_days = one_day * 30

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


def cache_duration(key, item, duration=thirty_days):
    """
    Helper function to make modifying cached file duration easier.
    Save an item in the cache for `duration` seconds (default 30 days).
    """
    cache.set(key, item, duration)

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
    Return PharmVar data for the allele, from the cache if saved.
    """
    key = f"PharmVar:{star_allele}"
    allele_info = cache.get(key)
    if allele_info is None:
        try:
            allele_info = get_pharmvar_json(star_allele)
            #Only saves if allele_info holds data
            if allele_info:
                #Cache file retained for 30 days by default
                cache_duration(key, allele_info)
                logger.info("Cached file saved for %s", key)
        except requests.exceptions.RequestException as e:
            logger.error("PharmVar Error: %s", e)
            errors["pharmvar"] = "PharmVar data could not be loaded. Refresh to try again."
    return allele_info

def fetch_hgnc(star_allele, errors):
    """
    Return the HGNC ID for the allele, from the cache if saved.
    """
    key = f"HGNC:{star_allele}"
    hgnc_id = cache.get(key)
    if hgnc_id is None:
        try:
            hgnc_id = main_hgnc(star_allele)
            #Only saves if hgnc_id holds data
            if hgnc_id:
                #Cache file retained for 30 days by default
                cache_duration(key, hgnc_id)
                logger.info("Cached file saved for %s", key)
        except (requests.exceptions.RequestException, KeyError) as e:
            logger.error("HGNC Error: %s", e)
            errors["hgnc"] = "HGNC data could not be loaded. Refresh to try again."
    return hgnc_id

def fetch_mane_select(star_allele, allele_info, errors):
    """
    Return the MANE Select transcript from VariantValidator, from the cache if saved.
    """
    key = f"MANE_Select:{star_allele}"
    transcripts = cache.get(key)
    if transcripts is None and allele_info:
        try:
            vv = validate_pharmvar_result(allele_info)
            transcripts = [value["hgvs_transcript_variant"]for value in vv]
            #Only saves if transcript holds data
            if transcripts:
                #Cache file retained for 30 days by default
                cache_duration(key, transcripts)
                logger.info("Cached file saved for %s", key)
        except (requests.exceptions.RequestException, ValueError, KeyError) as e:
            logger.error("VariantValidator Error: %s", e)
            errors["variantvalidator"] = ("VariantValidator data could not be loaded. Refresh to try again.")
    return transcripts

def fetch_clinpgx(star_allele, errors):
    """
    Return ClinPGx findings grouped by drug, from the cache if saved.
    """
    key = f"clinpgx:{star_allele}"
    drug_groups = cache.get(key)
    if drug_groups is None:
        try:
            drug_groups = group_clinpgx_results(star_allele)
            #Only saves if drug_groups holds data
            if drug_groups:
                #Cache file retained for 30 days by default
                cache_duration(key, drug_groups)
                logger.info("Cached file saved for %s", key)   
        except (requests.exceptions.RequestException, KeyError, IndexError) as e:
            logger.error("ClinPGx Error: %s", e)
            errors["clinpgx"] = ("ClinPGx data could not be loaded. Refresh to try again.")
    return drug_groups



