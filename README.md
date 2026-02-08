# aa-vena-connector

Pull data from Vena cubes using Python. Filter by dimension, control pagination, handle rate limits.

Built for FP&A teams and consultants who need cube data outside of Excel.

## Install

```bash
pip install aa-vena-connector
```

## Quick Start

```python
from aa_vena_connector import pull, pull_hierarchy

# Pull actuals for 2025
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

print(df.shape)  # (15868, 12)
```

## Requirements

- Python 3.10+
- Vena hub with API access enabled
- API credentials (Admin → Application Tokens)
- Model ID (from the modeler URL)

## Filtering

Filters are the core advantage. Instead of pulling the entire cube and filtering in memory, filters tell the API to return only what you need. One targeted pull instead of thousands of paginated requests.

### Single member

```python
filters=[{"field": "Scenario", "eq": "Actual"}]
```

### Multiple members

```python
filters=[{"field": "Year", "in": ["2024", "2025", "2026"]}]
```

### All children under a parent

```python
filters=[{"field": "Account", "mx": {"bottomLevel": {"name": "Revenue"}}}]
```

### Compound filters

Combine filters across dimensions. They apply as AND:

```python
filters=[
    {"field": "Scenario", "eq": "Actual"},
    {"field": "Year", "in": ["2025", "2026"]},
    {"field": "Department", "eq": "Administration"},
]
```

### Filter rules

- One filter per dimension — use `in` for multiple members within a dimension
- `eq` and `in` work on bottom-level members only — parent members return empty
- Use `mx` with `bottomLevel` to get all children under a parent
- Field names are case-sensitive and must match dimension names exactly

## Hierarchy

Pull the full dimension hierarchy to discover valid member names for filtering:

```python
hierarchy = pull_hierarchy(
    hub="us3",
    api_user="your_api_user",
    api_key="your_api_key",
    model_id="your_model_id",
)

# All dimensions and member counts
print(hierarchy.groupby("dimension").size())

# Just the Account dimension
accounts = pull_hierarchy(..., dimension="Account")
```

Returns a DataFrame with columns: `dimension`, `name`, `alias`, `parent`, `operator`.

## Pagination

The API returns a maximum of 100,000 rows per request. For larger result sets, the connector follows cursor-based pagination automatically.

```python
# Safety cap — stop after 5 pages regardless
df = pull(..., max_pages=5)
```

## Rate Limits

If the API returns a 429 (Too Many Requests), the connector waits 60 seconds and retries automatically. Use filters and large page sizes to minimize API calls.

## API Reference

### `pull()`

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `hub` | str | required | Vena hub name (e.g. "us3", "ca3") |
| `api_user` | str | required | API user ID |
| `api_key` | str | required | API key |
| `model_id` | str | required | Model ID |
| `filters` | list[dict] | None | Dimension filters |
| `page_size` | int | 100,000 | Rows per API call (max 100,000) |
| `max_pages` | int | None | Pagination safety cap |
| `verbose` | bool | True | Print progress |

Returns: `pandas.DataFrame`

### `pull_hierarchy()`

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `hub` | str | required | Vena hub name |
| `api_user` | str | required | API user ID |
| `api_key` | str | required | API key |
| `model_id` | str | required | Model ID |
| `dimension` | str | None | Filter to one dimension |

Returns: `pandas.DataFrame`

## Disclaimer

aa-vena-connector is an independent, open-source project. It is not affiliated with, endorsed by, or supported by Vena Solutions Inc. Vena is a registered trademark of Vena Solutions Inc.

## License

MIT
