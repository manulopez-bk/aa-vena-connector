"""
Example: Pull filtered data from a Vena cube.

Replace the credentials below with your own.
Get them from Vena: Admin → Application Tokens.
"""

from aa_vena_connector import pull, pull_hierarchy

# ── Credentials ──────────────────────────────────────────────
HUB = "us3"                          # Your hub region
API_USER = "your_api_user_id"        # uid.cid format
API_KEY = "your_api_key"             # From Application Tokens
MODEL_ID = "your_model_id"           # From the modeler URL

# ── Pull hierarchy first to see what's in the cube ───────────
hierarchy = pull_hierarchy(
    hub=HUB,
    api_user=API_USER,
    api_key=API_KEY,
    model_id=MODEL_ID,
)

print("Dimensions:")
print(hierarchy.groupby("dimension").size())
print()

# ── Pull filtered data ───────────────────────────────────────
df = pull(
    hub=HUB,
    api_user=API_USER,
    api_key=API_KEY,
    model_id=MODEL_ID,
    filters=[
        {"field": "Scenario", "eq": "Actual"},
        {"field": "Year", "eq": "2025"},
    ],
)

print(f"\nPulled {len(df)} rows × {len(df.columns)} columns")
print(df.head())
