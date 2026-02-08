"""
aa-vena-connector — Pull data from Vena cubes via REST API.

Lightweight Python connector with filter support, controlled pagination,
and rate limit handling. No dependencies beyond requests and pandas.

Usage:
    from aa_vena_connector import pull, pull_hierarchy

    df = pull(
        hub="us3",
        api_user="your_api_user",
        api_key="your_api_key",
        model_id="your_model_id",
        filters=[
            {"field": "Scenario", "eq": "Actual"},
            {"field": "Year", "eq": "2025"},
        ],
    )
"""

import json
import time
from urllib.parse import urlencode

import pandas as pd
import requests

__version__ = "0.1.0"


def pull(
    hub: str,
    api_user: str,
    api_key: str,
    model_id: str,
    filters: list[dict] | None = None,
    page_size: int = 100_000,
    max_pages: int | None = None,
    verbose: bool = True,
) -> pd.DataFrame:
    """
    Pull intersections from a Vena cube.

    Connects to the Vena public REST API and returns cube data as a
    pandas DataFrame. Supports dimension filtering, cursor-based
    pagination, and automatic rate limit handling.

    Args:
        hub:        Vena hub name (e.g. "us3", "ca3", "eu2")
        api_user:   API user ID (from Vena Admin → Application Tokens)
        api_key:    API key
        model_id:   Model ID (from the Vena modeler URL)
        filters:    Optional list of dimension filter dicts.
                    Supported expressions:

                    Single member (bottom-level only):
                        {"field": "Scenario", "eq": "Actual"}

                    Multiple members (bottom-level only):
                        {"field": "Year", "in": ["2024", "2025"]}

                    All children under a parent:
                        {"field": "Account", "mx": {"bottomLevel": {"name": "Revenue"}}}

                    Rules:
                    - One filter per dimension
                    - Multiple dimensions combine as AND
                    - Parent members in eq/in return empty — use mx instead
                    - Field names are case-sensitive

        page_size:  Rows per API call (max 100,000, default 100,000)
        max_pages:  Safety cap on pagination. None = no limit.
        verbose:    Print progress to stdout

    Returns:
        pandas DataFrame with one row per intersection.
        Columns match the model's dimension names plus Value.
    """
    base_url = f"https://{hub}.vena.io/api/public/v1/models/{model_id}/intersections"
    auth = (api_user, api_key)
    headers = {"accept": "application/json"}

    params = {"pageSize": min(page_size, 100_000)}
    if filters:
        params["filters"] = json.dumps(filters)

    url = f"{base_url}?{urlencode(params)}"

    all_rows = []
    column_headers = []
    page = 0
    total_records = 0
    start_time = time.time()

    while url:
        page += 1

        if max_pages and page > max_pages:
            if verbose:
                print(f"  Stopped at max_pages={max_pages} ({total_records} records)")
            break

        resp = requests.get(url, auth=auth, headers=headers)

        if resp.status_code == 429:
            if verbose:
                print(f"  Rate limited on page {page}. Waiting 60s...")
            time.sleep(60)
            resp = requests.get(url, auth=auth, headers=headers)

        resp.raise_for_status()

        data = resp.json()
        metadata = data.get("metadata", {})
        rows = data.get("data", [])

        if page == 1:
            column_headers = metadata.get("headers", [])

        all_rows.extend(rows)
        total_records += metadata.get("recordsReturned", len(rows))

        if verbose:
            elapsed = round(time.time() - start_time, 2)
            print(
                f"  Page {page}: +{metadata.get('recordsReturned', len(rows))} rows "
                f"(total: {total_records}, {elapsed}s)"
            )

        url = metadata.get("nextPage")

    elapsed = round(time.time() - start_time, 2)
    if verbose:
        print(f"  Done: {total_records} records in {page} pages ({elapsed}s)")

    df = pd.DataFrame(all_rows, columns=column_headers if column_headers else None)
    return df


def pull_hierarchy(
    hub: str,
    api_user: str,
    api_key: str,
    model_id: str,
    dimension: str | None = None,
) -> pd.DataFrame:
    """
    Pull the dimension hierarchy from a Vena model.

    Returns all members with their parent-child relationships,
    aliases, and aggregation operators.

    Args:
        hub:        Vena hub name
        api_user:   API user ID
        api_key:    API key
        model_id:   Model ID
        dimension:  Optional — filter to a single dimension name
                    (e.g. "Account", "Department")

    Returns:
        pandas DataFrame with columns: dimension, name, alias, parent, operator
    """
    url = f"https://{hub}.vena.io/api/public/v1/models/{model_id}/hierarchy"
    auth = (api_user, api_key)
    headers = {"accept": "application/json"}

    resp = requests.get(url, auth=auth, headers=headers)
    resp.raise_for_status()

    data = resp.json()
    rows = data.get("data", [])

    df = pd.DataFrame(rows)

    if dimension and "dimension" in df.columns:
        df = df[df["dimension"] == dimension].reset_index(drop=True)

    return df
