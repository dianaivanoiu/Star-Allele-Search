from django.db import models

###############################################################################
#                           AI use declaration                                #
# ChatGPT model GPT-6.3 Astra was used to design and review the               #
# implementation of SQLite storage support                                    #
###############################################################################

class APIResult(models.Model):
    """
    Django model representing API-derived data stored in the database
    for a specific star allele and data source.

    The combination of source and star_allele must be unique to prevent
    duplicate records and allow existing records to be updated.

    Attributes:
        source: Source of the API data.
        star_allele: Star allele associated with the stored results.
        payload: Processed API results in JSON format.
        fetched_at: Timestamp of the last successful data retrieval.
    """

    source = models.CharField(max_length=30)
    star_allele = models.CharField(max_length=50)
    payload = models.JSONField()
    fetched_at = models.DateTimeField()

    class Meta:
        """
        Define the database table name and uniqueness constraint.
        """
        db_table = "api_result"
        constraints = [
            models.UniqueConstraint(
                fields=["source", "star_allele"],
                name="unique_source_star_allele"
            )
        ]