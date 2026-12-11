import pytest
from unittest.mock import patch

from star_allele_search.module.clinpgx_aggregate import (
    build_clinpgx_results,
    group_clinpgx_results,
)

###############################################################################
#                           AI use declaration                                #
# ChatGPT model GPT-6.1 Sol was used to assist with the development           #
# of some of the test functions below (not completely generate)               #
###############################################################################


@patch(
    "star_allele_search.module.clinpgx_aggregate."
    "build_guideline_catalog"
)
@patch(
    "star_allele_search.module.clinpgx_aggregate."
    "get_filtered_annotations"
)
def test_build_clinpgx_results(
    mock_annotations, mock_catalog
):
    """
    Test that ClinPGx annotations are aggregated with the correct
    allele phenotype, drugs, diseases and categories.
    """

    filtered_annotation_result = {
        "data":[
            {
                "id": 1451905420,
                "accessionId": "PA166280001",
                "allelePhenotypes": [
                    {
                    "allele": "*1",
                    "phenotype": "Patients carrying the CYP2C19*1 allele in combination"
                                  " with another normal function allele may have decreased "
                                  "response to sulfonylureas (increased risk of sulfonylureas "
                                  "treatment failure and poorer HbA1c response) as compared to p"
                                  "atients carrying two no function alleles. Other genetic and clinical "
                                  "factors may also influence response to sulfonylureas."
                    },
                    {"allele": "*2",
                     "phenotype": "Patients carrying the CYP2C19*2 allele in combination with"
                                  " another no function allele may have increased response to "
                                  "sulfonylureas (reduced risk of sulfonylureas treatment failure "
                                  "and better HbA1c response) as compared to patients carrying two "
                                  "normal function alleles. Other genetic and clinical factors may "
                                  "also influence response to sulfonylureas."
                    },
                ],
                "relatedChemicals": [
                    {"name": "sulfonamides, urea derivatives"}
                ],
                "relatedDiseases": [
                    {"name": "Diabetes Mellitus, Type 2"}
                ],
                "types": ["Efficacy"],
            }
        ]
    }

    mock_annotations.return_value = filtered_annotation_result

    expected_aggregated_result = [
        {
            "annotation_id": "PA166280001",
            "phenotype": "Patients carrying the CYP2C19*2 allele in combination with "
                         "another no function allele may have increased response to "
                         "sulfonylureas (reduced risk of sulfonylureas treatment failure "
                         "and better HbA1c response) as compared to patients carrying two"
                         " normal function alleles. Other genetic and clinical factors may"
                         " also influence response to sulfonylureas.",
            "drugs": [
                "sulfonamides, urea derivatives"
            ],
            "diseases": [
                "Diabetes Mellitus, Type 2"
            ],
            "guidelines": [],
            "categories": [
                "Efficacy"
            ]
        }
    ]

    mock_catalog.return_value = {
        "accessions": [
            {
                "accessionId": "PA166280001",
                "guidelines": [],
            }
        ]
    }

    result = build_clinpgx_results("CYP2C19*2")
    assert result == expected_aggregated_result

@patch(
    "star_allele_search.module.clinpgx_aggregate."
    "build_guideline_catalog"
)
@patch(
    "star_allele_search.module.clinpgx_aggregate."
    "get_filtered_annotations"
)
def test_build_clinpgx_results_no_matching_phenotype(
    mock_annotations, mock_catalog
):
    """
    Test that phenotype is None when no phenotype entry
    matches the requested allele.
    """

    filtered_annotation_result = {
        "data": [
            {
                "id": 1451905420,
                "accessionId": "PA166280001",
                "allelePhenotypes": [
                    {
                        "allele": "*1",
                        "phenotype": "Patients carrying the CYP2C19*1 allele in combination"
                                     " with another normal function allele may have decreased "
                                     "response to sulfonylureas (increased risk of sulfonylureas "
                                     "treatment failure and poorer HbA1c response) as compared to p"
                                     "atients carrying two no function alleles. Other genetic and clinical "
                                     "factors may also influence response to sulfonylureas."
                    },
                ],
                "relatedChemicals": [
                    {"name": "sulfonamides, urea derivatives"}
                ],
                "relatedDiseases": [
                    {"name": "Diabetes Mellitus, Type 2"}
                ],
                "types": ["Efficacy"],
            }
        ]
    }

    mock_annotations.return_value = filtered_annotation_result

    mock_catalog.return_value = {
        "accessions": [
            {
                "accessionId": "PA166280001",
                "guidelines": [],
            }
        ]
    }

    expected_aggregated_result = [
        {
            "annotation_id": "PA166280001",
            "phenotype": None,
            "drugs": [
                "sulfonamides, urea derivatives"
            ],
            "diseases": [
                "Diabetes Mellitus, Type 2"
            ],
            "guidelines": [],
            "categories": [
                "Efficacy"
            ]
        }
    ]

    result = build_clinpgx_results("CYP2C19*2")
    assert result == expected_aggregated_result

@patch(
    "star_allele_search.module.clinpgx_aggregate."
    "build_guideline_catalog"
)
@patch(
    "star_allele_search.module.clinpgx_aggregate."
    "get_filtered_annotations"
)
def test_build_clinpgx_results_missing_optional_fields(
    mock_annotations, mock_catalog
):
    """
    Test that missing optional annotation fields produce
    None for phenotype and empty lists for the other fields.
    """

    filtered_annotation_result = {
        "data": [
            {
                "accessionId": "PA166280001",
            }
        ]
    }

    mock_annotations.return_value = filtered_annotation_result

    mock_catalog.return_value = {
        "accessions": [
            {
                "accessionId": "PA166280001",
                "guidelines": [],
            }
        ]
    }

    expected_aggregated_result = [
        {
            "annotation_id": "PA166280001",
            "phenotype": None,
            "drugs": [],
            "diseases": [],
            "guidelines": [],
            "categories": []
        }
    ]

    result = build_clinpgx_results("CYP2C19*2")
    assert result == expected_aggregated_result


@patch(
    "star_allele_search.module.clinpgx_aggregate."
    "build_guideline_catalog"
)
@patch(
    "star_allele_search.module.clinpgx_aggregate."
    "get_filtered_annotations"
)
def test_build_clinpgx_results_empty_annotations(
    mock_annotations, mock_catalog
):
    """
    Test that an empty data annotation list
    produces an empty list.
    """

    mock_annotations.return_value = {"data": []}

    mock_catalog.return_value = {
        "accessions": []
    }

    result = build_clinpgx_results("CYP2C19*2")
    assert result == []


@patch(
    "star_allele_search.module.clinpgx_aggregate."
    "build_guideline_catalog"
)
@patch(
    "star_allele_search.module.clinpgx_aggregate."
    "get_filtered_annotations"
)
def test_build_clinpgx_results_non_dictionary_catalog(
    mock_annotations, mock_catalog,
        caplog
):
    """
    Test that a guideline catalogue that is not a dictionary
    raises a ValueError and logs an error.
    """

    mock_annotations.return_value = {"data": []}
    mock_catalog.return_value = []

    with pytest.raises(ValueError, match="ClinPGx guideline catalogue must be a dictionary"):
        build_clinpgx_results("CYP2C19*2")

    assert "ClinPGx guideline catalogue is not a dictionary" in caplog.messages


@patch(
    "star_allele_search.module.clinpgx_aggregate."
    "build_guideline_catalog"
)
@patch(
    "star_allele_search.module.clinpgx_aggregate."
    "get_filtered_annotations"
)
def test_build_clinpgx_results_invalid_accessions_list(
    mock_annotations, mock_catalog,
    caplog
):
    """
    Test that a guideline catalogue whose accessions value is not
    a list raises ValueError and logs an error.
    """

    mock_annotations.return_value = {"data": []}
    mock_catalog.return_value = {
        "accessions": None
    }

    with pytest.raises(ValueError, match="ClinPGx guideline catalogue must contain an accessions list"):
        build_clinpgx_results("CYP2C19*2")

    assert "ClinPGx guideline catalogue does not have a valid accessions list" in caplog.messages


@patch(
    "star_allele_search.module.clinpgx_aggregate."
    "build_guideline_catalog"
)
@patch(
    "star_allele_search.module.clinpgx_aggregate."
    "get_filtered_annotations"
)
def test_build_clinpgx_results_non_dictionary_record(
    mock_annotations, mock_catalog,
    caplog
):
    """
    Test that a non-dictionary annotation record
    raises ValueError and logs an error.
    """

    mock_annotations.return_value = {
        "data": ["not a dictionary"]
    }

    mock_catalog.return_value = {
        "accessions": []
    }

    with pytest.raises(ValueError, match="Each record in the ClinPGx summary annotation list must be a dictionary"):
        build_clinpgx_results("CYP2C19*2")

    assert "ClinPGx summary annotation record is not a dictionary" in caplog.messages


@patch(
    "star_allele_search.module.clinpgx_aggregate."
    "build_guideline_catalog"
)
@patch(
    "star_allele_search.module.clinpgx_aggregate."
    "get_filtered_annotations"
)
def test_build_clinpgx_results_missing_accession_id(
    mock_annotations, mock_catalog, caplog
):
    """
    Test that an annotation record missing accessionId
    raises KeyError and logs an error.
    """

    mock_annotations.return_value = {
        "data": [{}]
    }

    mock_catalog.return_value = {
        "accessions": []
    }

    with pytest.raises(KeyError, match="accessionId"):
        build_clinpgx_results("CYP2C19*2")

    assert (
        "A required key is missing from a dictionary "
        "while aggregating ClinPGx results"
        in caplog.messages
    )


@patch(
    "star_allele_search.module.clinpgx_aggregate."
    "build_clinpgx_results"
)
def test_group_clinpgx_results_same_drugs(mock_results):
    """
    Test that annotations with the same drug are grouped together
    regardless of drug order.
    """

    aggregated_clinpgx_results = [
        {
        "annotation_id": "PA166280001",
        "drugs": [
            "sulfonamides",
            "urea derivatives",
            ],
        },
        {
        "annotation_id": "PA166221861",
        "drugs" : [
            "urea derivatives",
            "sulfonamides",
            ],
        },
    ]

    mock_results.return_value = aggregated_clinpgx_results

    grouped_clinpgx_results =[
        {
            "drugs": [
                "sulfonamides",
                "urea derivatives",
            ],
            "findings": [
                {
                    "annotation_id": "PA166280001",
                    "drugs": [
                        "sulfonamides",
                        "urea derivatives",
                    ],
                },
                {
                    "annotation_id": "PA166221861",
                    "drugs": [
                        "urea derivatives",
                        "sulfonamides",
                    ],
                },
            ],
        }
    ]

    result = group_clinpgx_results("CYP2C19*2")

    assert result == grouped_clinpgx_results


@patch(
    "star_allele_search.module.clinpgx_aggregate."
    "build_clinpgx_results"
)
def test_group_clinpgx_results_different_drugs(mock_results):
    """
    Test that annotations with different drug combinations
    are placed in different groups.
    """

    aggregated_clinpgx_results = [
        {
            "annotation_id": "PA166280001",
            "drugs": [
                "sulfonamides",
                "urea derivatives",
            ],
        },
        {
            "annotation_id": "PA166221861",
            "drugs": [
                "clobazam",
            ],
        },
    ]

    mock_results.return_value = aggregated_clinpgx_results

    grouped_clinpgx_results = [
        {
            "drugs": [
                "sulfonamides",
                "urea derivatives",
            ],
            "findings": [
                {
                    "annotation_id": "PA166280001",
                    "drugs": [
                        "sulfonamides",
                        "urea derivatives",
                    ],
                },
            ],
        },
        {
            "drugs": [
                "clobazam"
            ],
            "findings": [
                {
                    "annotation_id": "PA166221861",
                    "drugs": [
                        "clobazam",
                    ],
                },
            ],
        },
    ]

    result = group_clinpgx_results("CYP2C19*2")

    assert result == grouped_clinpgx_results


@patch(
    "star_allele_search.module.clinpgx_aggregate."
    "build_clinpgx_results"
)
def test_group_clinpgx_results_no_drugs(mock_results):
    """
    Test that annotations with empty drug lists
    are retained together in one group.
    """

    aggregated_clinpgx_results = [
        {
            "annotation_id": "PA166280001",
            "drugs": [],
        },
        {
            "annotation_id": "PA166221861",
            "drugs": [],
        },
    ]

    mock_results.return_value = aggregated_clinpgx_results

    grouped_clinpgx_results = [
        {
            "drugs": [],
            "findings": [
                {
                    "annotation_id": "PA166280001",
                    "drugs": [],
                },
                {
                    "annotation_id": "PA166221861",
                    "drugs": [],
                },
            ],
        }
    ]

    result = group_clinpgx_results("CYP2C19*2")

    assert result == grouped_clinpgx_results

@patch(
    "star_allele_search.module.clinpgx_aggregate."
    "build_clinpgx_results"
)
def test_group_clinpgx_results_empty_annotations(mock_results):
    """
    Test that an empty annotation list produces an empty group list.
    """

    mock_results.return_value = []

    result = group_clinpgx_results("CYP2C19*2")

    assert result == []


@patch(
    "star_allele_search.module.clinpgx_aggregate."
    "build_clinpgx_results"
)
def test_group_clinpgx_results_missing_drugs(mock_results, caplog):
    """
    Test that an annotation missing the drugs key
    raises KeyError and logs an error.
    """

    aggregated_clinpgx_results = [
        {
            "annotation_id": "PA166280001",
        },
        {
            "annotation_id": "PA166221861",
        },
    ]

    mock_results.return_value = aggregated_clinpgx_results

    with pytest.raises(KeyError, match="drugs"):
        group_clinpgx_results("CYP2C19*2")

    assert "A required dictionary key is missing while grouping ClinPGx results by drug" in caplog.messages


@patch(
    "star_allele_search.module.clinpgx_aggregate."
    "build_clinpgx_results"
)
def test_group_clinpgx_results_invalid_drugs(mock_results, caplog):
    """
    Test that an invalid drugs value raises TypeError
    and logs an error.
    """

    aggregated_clinpgx_results = [
        {
            "annotation_id": "PA166280001",
            "drugs": None
        },
    ]

    mock_results.return_value = aggregated_clinpgx_results

    with pytest.raises(TypeError):
        group_clinpgx_results("CYP2C19*2")

    assert (
        "Invalid data types encountered while "
        "grouping ClinPGx results by drug"
        in caplog.messages
    )






