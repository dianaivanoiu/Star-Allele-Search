import requests
from django.shortcuts import render


from .module.pharmvar_json import get_pharmvar_json
from .module.hgnc_id import main_hgnc
from .module.vv_validation import validate_pharmvar_result
from .module.clinpgx_aggregate import group_clinpgx_results
from django.core.cache import cache

def home(request):
    query = request.GET.get('search')
    allele_info = None
    hgnc_id = None
    transcript = None
    drug_groups = []

    if query:

        allele_info_key = f"PharmVar:{query.strip().upper()}"
        allele_info = cache.get(allele_info_key)
        if allele_info is None:
            try:
                allele_info = get_pharmvar_json(query)
                cache.set(allele_info_key, allele_info, 60 * 60 * 24 * 30)
            except requests.exceptions.RequestException as e:
                print("PHARMVAR ERROR:", e)
                allele_info = None

        hgnc_key = f"HGNC:{query.strip().upper()}"
        hgnc_id = cache.get(hgnc_key)
        if hgnc_id is None:
            try:
                hgnc_id = main_hgnc(query)
                #Cache file retained for 30 days
                cache.set(hgnc_key, hgnc_id, 60 * 60 * 24 * 30)
            except (requests.exceptions.RequestException, KeyError):
                hgnc_id = None

        mane_key = f"MANE_Select:{query.strip().upper()}"
        transcript = cache.get(mane_key)
        if transcript is None and allele_info:
            try:
                vv = validate_pharmvar_result(allele_info)
                for value in vv.values():
                    transcript = value["hgvs_transcript_variant"]
                    #Cache file retained for 30 days
                    cache.set(mane_key, transcript, 60 * 60 * 24 * 30)
                    break
            except (requests.exceptions.RequestException, ValueError, KeyError):
                transcript = None

        clinpgx_key = f"clinpgx:{query.strip().upper()}"
        drug_groups = cache.get(clinpgx_key)
        if drug_groups is None:
            try:
                drug_groups = group_clinpgx_results(query)
                #Cache file retained for 30 days
                cache.set(clinpgx_key, drug_groups, 60 * 60 * 24 * 30)
            except (requests.exceptions.RequestException, KeyError, IndexError):
                drug_groups = []
            
    return render(request, 'home.html', {'query': query,
                                         'info': allele_info,
                                         'hgnc_id': hgnc_id,
                                         'transcript': transcript,
                                         'drug_groups': drug_groups,
                                         })


# import json
# from pathlib import Path
# #The below function takes in a json file
# def home(request):
#     query = request.GET.get('search')
#     allele_info = None

#     if query:
#         allele_file = Path(__file__).resolve().parent/f"{query}.json"
#         if allele_file.is_file():
#             with open(allele_file, encoding="utf-8") as f:
#                 allele_info = json.load(f)

#     return render(request, 'home.html', {'query': query, 'info': allele_info})


# Claude suggestions for more robust code

#    if allele_info:
#         try:
#             vv = validate_pharmvar_result(allele_info)
#             for value in vv.values():
#                 if isinstance(value, dict) and "hgvs_transcript_variant" in value:
#                     hgvs_transcript = value["hgvs_transcript_variant"]
#                     break
#         except (requests.exceptions.RequestException, KeyError, AttributeError):
#             hgvs_transcript = None
