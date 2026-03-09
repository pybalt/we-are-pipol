import hashlib
import re

SCHEMA_DESC = """
CREATE TABLE product_events (
  id INTEGER PRIMARY KEY,
  date INTEGER,
  client_id INTEGER,
  ga_view_id BIGINT,
  device_type_id BIGINT,
  source_medium_id BIGINT,
  sku TEXT,
  category_ga TEXT,
  cart_additions INTEGER,
  product_revenue REAL,
  cart_removals INTEGER,
  product_detail_views INTEGER,
  product_quantity INTEGER,
  product_name_ga TEXT,
  page_views INTEGER,
  flag_pipol INTEGER,
  sasasa TEXT,
  ga_product_id BIGINT,
  product_name TEXT,
  sku_1 TEXT,
  brand TEXT,
  product_code TEXT,
  category_full TEXT,
  category_main TEXT
);
"""

_FORBIDDEN_SQL = re.compile(
    r"\b(DELETE|INSERT|UPDATE|DROP|ALTER|CREATE|TRUNCATE|REPLACE|"
    r"EXEC(UTE)?|RETURNING|VACUUM|ATTACH|DETACH)\b",
    re.IGNORECASE,
)
_FORBIDDEN_FUNCTIONS = re.compile(
    r"\b(run_sql|exec_sql|execute_sql|load_extension|eval)\s*\(",
    re.IGNORECASE,
)


def normalize_sql(sql: str) -> str:
    out = sql.strip().strip("`").strip()
    for prefix in ("sqlite", "sql"):
        if out.lower().startswith(prefix):
            out = out[len(prefix) :].lstrip()
            break
    return out.rstrip(";").strip()


def is_select_only(sql: str) -> bool:
    cleaned = re.sub(r"\s+", " ", sql.strip()).rstrip(";").strip()
    no_comments = cleaned.split("--")[0].strip()
    if ";" in no_comments:
        return False
    upper = no_comments.upper()
    if not upper.startswith("SELECT"):
        return False
    if _FORBIDDEN_SQL.search(no_comments):
        return False
    if _FORBIDDEN_FUNCTIONS.search(no_comments):
        return False
    return True


def sql_cache_key(normalized_sql: str) -> str:
    canonical = re.sub(r"\s+", " ", normalized_sql.strip()).lower()
    h = hashlib.sha256(canonical.encode()).hexdigest()[:16]
    return f"nlp_sql:{h}"
