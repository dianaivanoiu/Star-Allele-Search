#####################################################################################
# Mariam (Liyamu Ma): AI only used for debugging unless stated otherwise
# Diana: Replaced file-based caching with SQLite database storage. The implementation
# strategy was developed with guidance from ChatGPT (GPT-6.3 Astra), with code
# written by me and reviewed with AI assistance.
#####################################################################################

import requests
from django.shortcuts import render
from django.db import transaction, DatabaseError
import logging
from json import JSONDecodeError
from .module.pharmvar_json import get_pharmvar_json
from .module.hgnc_id import main_hgnc
from .module.vv_validation import validate_pharmvar_result
from .module.clinpgx_aggregate import group_clinpgx_results
from .module.database import get_saved_result, save_result, delete_saved_result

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

    Retrieve stored results from SQLite if they are no more than
    90 days old. Otherwise, retrieve fresh data from PharmVar
    and store the results in the database.
    """

    # Retrieve existing PharmVar data from SQLite
    try:
        allele_info = get_saved_result("PharmVar", star_allele)

    except DatabaseError:
        logger.exception(
            "Database read failed for PharmVar: %s",
            star_allele
        )
        errors["pharmvar"] = (
            "PharmVar data could not be loaded. Please try again."
        )
        return None

    except JSONDecodeError:
        logger.exception(
            "Invalid JSON stored for PharmVar: %s",
            star_allele
        )
        errors["pharmvar"] = (
            "Stored PharmVar data is invalid. Please try again."
        )
        return None

    if allele_info is None:
        try:
            allele_info = get_pharmvar_json(star_allele)

            # Store successful PharmVar results, including valid empty lists
            if allele_info is not None:

                # Save PharmVar and invalidate MANE Select together
                with transaction.atomic():
                    save_result("PharmVar", star_allele, allele_info)
                    delete_saved_result("MANE_Select", star_allele)

                logger.info(
                    "PharmVar result saved to database for %s",
                    star_allele
                )

        except requests.exceptions.RequestException:
            logger.exception(
                "PharmVar API request failed for %s",
                star_allele
            )
            errors["pharmvar"] = (
                "PharmVar data could not be loaded. Refresh to try again."
            )
            return None

        except DatabaseError:
            logger.exception(
                "Database transaction failed for PharmVar: %s",
                star_allele
            )
            errors["pharmvar"] = (
                "PharmVar data could not be saved. Please try again."
            )
            return None

        except (TypeError, ValueError):
            logger.exception(
                "JSON serialisation failed for PharmVar: %s",
                star_allele
            )
            errors["pharmvar"] = (
                "PharmVar data could not be stored. Please try again."
            )
            return None

    return allele_info

def fetch_hgnc(star_allele, errors):
    """
    Return the HGNC ID for the gene associated with
    the specified star allele.

    Retrieve stored results from SQLite if they are no more
    than 90 days old. Otherwise, retrieve fresh data from
    HGNC and store the results in the database.
    """

    try:
        hgnc_id = get_saved_result("HGNC", star_allele)

    except DatabaseError:
        logger.exception(
            "Database read failed for HGNC: %s",
            star_allele
        )
        errors["hgnc"] = (
            "HGNC data could not be loaded. Please try again."
        )
        return None
    
    except JSONDecodeError:
        logger.exception(
            "Invalid JSON stored for HGNC: %s",
            star_allele
        )
        errors["hgnc"] = (
            "Stored HGNC data is invalid. Please try again."
        )
        return None

    if hgnc_id is None:
        try:
            hgnc_id = main_hgnc(star_allele)

            # Store non-empty API results in the database
            if hgnc_id:
                save_result("HGNC", star_allele, hgnc_id)

                logger.info(
                    "HGNC result saved to database for %s",
                    star_allele
                )

        except (requests.exceptions.RequestException, KeyError):
            logger.exception(
                "HGNC API error for %s",
                star_allele
            )
            errors["hgnc"] = (
                "HGNC data could not be loaded. Refresh to try again."
            )
            return None

        except DatabaseError:
            logger.exception(
                "Database write failed for HGNC: %s",
                star_allele
            )
            errors["hgnc"] = (
                "HGNC data could not be saved. Please try again."
            )
            return None
        except (TypeError, ValueError):
            logger.exception(
                "JSON serialisation failed for HGNC: %s",
                star_allele
            )
            errors["hgnc"] = (
                "HGNC data could not be stored. Please try again."
            )
            return None

    return hgnc_id

def fetch_mane_select(star_allele, allele_info, errors):
    """
    Return MANE Select transcript results from VariantValidator.

    Return None if PharmVar data is unavailable or empty.

    Retrieve stored results from SQLite if they are no more
    than 90 days old. Otherwise, retrieve fresh transcript
    results and store them in the database.
    """

    if not allele_info:
        return None

    try:
        transcripts = get_saved_result("MANE_Select", star_allele)

    except DatabaseError:
        logger.exception(
            "Database read failed for MANE Select: %s",
            star_allele
        )
        errors["variantvalidator"] = (
            "VariantValidator data could not be loaded. Please try again."
        )
        return None
    except JSONDecodeError:
        logger.exception(
            "Invalid JSON stored for MANE Select: %s",
            star_allele
        )
        errors["variantvalidator"] = (
            "Stored VariantValidator data is invalid. Please try again."
        )
        return None

    if transcripts is None:
        try:
            vv = validate_pharmvar_result(allele_info)

            transcripts = [
                value["hgvs_transcript_variant"]
                for value in vv
            ]

            # Store non-empty transcript results
            if transcripts:
                save_result("MANE_Select", star_allele, transcripts)

                logger.info(
                    "MANE Select results saved to database for %s",
                    star_allele
                )

        except (
            requests.exceptions.RequestException,
            ValueError,
            KeyError
        ):
            logger.exception(
                "VariantValidator API error for %s",
                star_allele
            )
            errors["variantvalidator"] = (
                "VariantValidator data could not be loaded. "
                "Refresh to try again."
            )
            return None

        except DatabaseError:
            logger.exception(
                "Database write failed for MANE Select: %s",
                star_allele
            )
            errors["variantvalidator"] = (
                "VariantValidator data could not be saved. Please try again."
            )
            return None
        except TypeError:
            logger.exception(
                "JSON serialisation failed for MANE Select: %s",
                star_allele
            )
            errors["variantvalidator"] = (
                "VariantValidator data could not be stored. Please try again."
            )
            return None

    return transcripts

def fetch_clinpgx(star_allele, errors):
    """
    Return ClinPGx findings grouped by drug for the specified star allele.

    Retrieve stored results from SQLite if they are no more
    than 90 days old. Otherwise, retrieve fresh data from
    ClinPGx and store the results in the database.
    """

    try:
        drug_groups = get_saved_result("ClinPGx", star_allele)

    except DatabaseError:
        logger.exception(
            "Database read failed for ClinPGx: %s",
            star_allele
        )
        errors["clinpgx"] = (
            "ClinPGx data could not be loaded. Please try again."
        )
        return None
    except JSONDecodeError:
        logger.exception(
            "Invalid JSON stored for ClinPGx: %s",
            star_allele
        )
        errors["clinpgx"] = (
            "Stored ClinPGx data is invalid. Please try again."
        )
        return None

    if drug_groups is None:
        try:
            drug_groups = group_clinpgx_results(star_allele)

            # Store results, including valid empty lists
            if drug_groups is not None:
                save_result("ClinPGx", star_allele, drug_groups)

                logger.info(
                    "ClinPGx results saved to database for %s",
                    star_allele
                )

        except (
            requests.exceptions.RequestException,
            KeyError,
            IndexError
        ):
            logger.exception(
                "ClinPGx API error for %s",
                star_allele
            )
            errors["clinpgx"] = (
                "ClinPGx data could not be loaded. Refresh to try again."
            )
            return None

        except DatabaseError:
            logger.exception(
                "Database write failed for ClinPGx: %s",
                star_allele
            )
            errors["clinpgx"] = (
                "ClinPGx data could not be saved. Please try again."
            )
            return None
        except (TypeError, ValueError):
            logger.exception(
                "JSON serialisation failed for ClinPGx: %s",
                star_allele
            )
            errors["clinpgx"] = (
                "ClinPGx data could not be stored. Please try again."
            )
            return None

    return drug_groups


