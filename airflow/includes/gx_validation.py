"""
Great Expectations v1.x validation module.
Uses: Expectation Suite, Validation Definition, Checkpoint, Data Docs.
"""

import great_expectations as gx
import great_expectations.expectations as gxe
import pandas as pd
import os
import shutil
import glob
from datetime import datetime


REPORTS_DIR = "/opt/airflow/data/gx_reports"


def build_expectation_suite(suite, df):
    """Add all validation expectations to the suite."""

    required_columns = [
        "amount", "account_age_days", "shipping_distance_km",
        "total_transactions_user", "avg_amount_user",
        "transaction_hour", "transaction_day",
        "promo_used", "avs_match", "three_ds_flag", "cvv_result",
        "country", "bin_country", "merchant_category", "channel",
    ]

    # Schema: required columns must exist
    for col in required_columns:
        suite.add_expectation(gxe.ExpectColumnToExist(column=col))

    #Completeness: null checks on present columns 
    for col in required_columns:
        if col in df.columns:
            suite.add_expectation(
                gxe.ExpectColumnValuesToNotBeNull(column=col)
            )

    #Validity: range checks 
    range_checks = {
        "amount": (0, 100000),
        "account_age_days": (0, 36500),
        "transaction_hour": (0, 23),
        "transaction_day": (0, 6),
        "shipping_distance_km": (0, 50000),
    }
    for col, (min_val, max_val) in range_checks.items():
        if col in df.columns:
            suite.add_expectation(
                gxe.ExpectColumnValuesToBeBetween(
                    column=col, min_value=min_val, max_value=max_val
                )
            )

    #Consistency: categorical value checks
    if "channel" in df.columns:
        suite.add_expectation(
            gxe.ExpectColumnValuesToBeInSet(
                column="channel",
                value_set=["web", "mobile", "in_store", "phone", "app"]
            )
        )
    if "country" in df.columns:
        suite.add_expectation(
            gxe.ExpectColumnValuesToBeInSet(
                column="country",
                value_set=[
                    "US", "UK", "CA", "FR", "DE", "JP", "AU", "IN", "BR",
                    "MX", "IT", "ES", "NL", "SE", "NO", "DK", "FI", "CH",
                    "AT", "BE", "PT", "IE", "NZ", "SG", "HK", "KR", "TW",
                    "CN", "RU", "ZA",
                ]
            )
        )

    return suite


def validate_dataframe(df, file_name="unknown"):
    """
    Validate a dataframe using GX v1.
    Uses: Ephemeral Context, Expectation Suite, Validation Definition,
          Checkpoint, Data Docs.

    Returns a dict with validation stats and report name.
    """
    os.makedirs(REPORTS_DIR, exist_ok=True)

    #Ephemeral context (fresh each run, no disk accumulation)
    context = gx.get_context()

    # Data Source + Batch Definition 
    data_source = context.data_sources.add_pandas("pandas_source")
    data_asset = data_source.add_dataframe_asset("ingested_data")
    batch_definition = data_asset.add_batch_definition_whole_dataframe(
        "full_batch"
    )

    #Expectation Suite
    suite = gx.ExpectationSuite(name="ingestion_suite")
    suite = build_expectation_suite(suite, df)
    suite = context.suites.add(suite)

    #Validation Definition
    validation_def = gx.ValidationDefinition(
        data=batch_definition,
        suite=suite,
        name="ingestion_validation",
    )
    validation_def = context.validation_definitions.add(validation_def)

    #Checkpoint with Data Docs action
    checkpoint = gx.Checkpoint(
        name="ingestion_checkpoint",
        validation_definitions=[validation_def],
        actions=[
            gx.checkpoint.UpdateDataDocsAction(name="update_data_docs"),
        ],
    )
    checkpoint = context.checkpoints.add(checkpoint)

    #Run validation
    checkpoint_result = checkpoint.run(
        batch_parameters={"dataframe": df}
    )

    # Extract results
    total_rows = len(df)
    failed_indices = set()
    error_details = {}
    schema_error = False

    for run_result in checkpoint_result.run_results.values():
        for exp_result in run_result.results:
            if not exp_result.success:
                exp_type = exp_result.expectation_config.type
                unexpected_count = exp_result.result.get(
                    "unexpected_count", 0
                )

                error_details[exp_type] = (
                    error_details.get(exp_type, 0) + unexpected_count
                )

                idx_list = exp_result.result.get(
                    "unexpected_index_list", []
                )
                if idx_list:
                    failed_indices.update(idx_list)

                if "column_to_exist" in exp_type.lower():
                    schema_error = True

    failed_rows = (
        len(failed_indices) if failed_indices
        else min(sum(error_details.values()), total_rows)
    )
    failure_ratio = failed_rows / total_rows if total_rows > 0 else 0

    #Criticality
    if schema_error or failure_ratio > 0.5:
        criticality = "HIGH"
    elif failure_ratio > 0.1:
        criticality = "MEDIUM"
    elif failure_ratio > 0:
        criticality = "LOW"
    else:
        criticality = "NONE"

    #Build and persist Data Docs report
    report_name = (
        f"report_{file_name}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.html"
    )
    report_path = os.path.join(REPORTS_DIR, report_name)

    try:
        context.build_data_docs()
        # Find generated HTML from ephemeral context
        docs_urls = context.get_docs_sites_urls()
        if docs_urls:
            site_url = docs_urls[0].get("site_url", "")
            if site_url.startswith("file://"):
                site_url = site_url[7:]
            if os.path.exists(site_url):
                shutil.copy2(site_url, report_path)
    except Exception as e:
        print(f"Data Docs generation warning: {e}")

    print(f"Validation done: {criticality} | {failed_rows}/{total_rows} | "
          f"Report: {report_name}")

    return {
        "total_rows": total_rows,
        "failed_rows": failed_rows,
        "failure_ratio": round(failure_ratio, 4),
        "criticality": criticality,
        "error_details": error_details,
        "failed_indices": list(failed_indices),
        "report_name": report_name,
    }
