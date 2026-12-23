"""
Provide SQL-based database operations for storing and retrieving API results.

Implement lazy refreshing by treating records older than 90 days
as missing, reducing unnecessary external API requests while
maintaining data freshness.
"""

import json
from django.db import connection

###############################################################################
#                           AI use declaration                                #
# ChatGPT model GPT-6.3 Astra was used to guide the design and review         #
# of SQL-based database retrieval, storage                                    #
# and lazy refresh functionality                                              #
###############################################################################

def get_saved_result(source, star_allele):
    """
    Retrieve a stored API result for a specific data source and star allele.

    Results older than 90 days are treated as missing to allow
    fresh data to be retrieved from the corresponding API.

    Parameters
    ----------
    source : str
        Source of the API data (e.g., "PharmVar").

    star_allele : str
        Star allele associated with the stored result (e.g., "CYP2C19*2").

    Returns
    -------
    dict, list, str or None
        Deserialised API result if a record exists and is no more than
        90 days old. None if the record is missing or outdated
    """

    with connection.cursor() as cursor:
        cursor.execute(
            """
            SELECT payload
            FROM api_result
            WHERE source = %s
            AND star_allele = %s
            AND fetched_at >= datetime('now', '-90 days')
            """,
            [source, star_allele]
        )
        row = cursor.fetchone()

    if row is None:
        return None

    return json.loads(row[0])

def save_result(source, star_allele, payload):
    """

    :param source:
    :param star_allele:
    :param payload:
    :return:
    """

    serialised_payload = json.dumps(payload)



