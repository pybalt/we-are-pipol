import pandas as pd
from pathlib import Path
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.models.product_event import ProductEvent


CSV_TO_MODEL = {
    "id_tie_fecha_valor": "date",
    "id_cli_cliente": "client_id",
    "id_ga_vista": "ga_view_id",
    "id_ga_tipo_dispositivo": "device_type_id",
    "id_ga_fuente_medio": "source_medium_id",
    "desc_ga_sku_producto": "sku",
    "desc_ga_categoria_producto": "category_ga",
    "fc_agregado_carrito_cant": "cart_additions",
    "fc_ingreso_producto_monto": "product_revenue",
    "fc_retirado_carrito_cant": "cart_removals",
    "fc_detalle_producto_cant": "product_detail_views",
    "fc_producto_cant": "product_quantity",
    "desc_ga_nombre_producto": "product_name_ga",
    "fc_visualizaciones_pag_cant": "page_views",
    "flag_pipol": "flag_pipol",
    "SASASA": "sasasa",
    "id_ga_producto": "ga_product_id",
    "desc_ga_nombre_producto_1": "product_name",
    "desc_ga_sku_producto_1": "sku_1",
    "desc_ga_marca_producto": "brand",
    "desc_ga_cod_producto": "product_code",
    "desc_categoria_producto": "category_full",
    "desc_categoria_prod_principal": "category_main",
}


def _parse_int(val) -> int | None:
    if pd.isna(val) or val == "":
        return None
    try:
        return int(float(val))
    except (ValueError, TypeError):
        return None


def _parse_float(val) -> float:
    if pd.isna(val) or val == "":
        return 0.0
    try:
        return float(val)
    except (ValueError, TypeError):
        return 0.0


def _parse_str(val) -> str | None:
    if pd.isna(val):
        return None
    s = str(val).strip()
    return s if s else None


def load_csv_to_records() -> list[dict]:
    path = Path(settings.csv_path)
    if not path.exists():
        return []
    df = pd.read_csv(path)
    records = []
    for _, row in df.iterrows():
        rec = {}
        for csv_col, model_col in CSV_TO_MODEL.items():
            if csv_col not in df.columns:
                continue
            val = row[csv_col]
            if model_col in ("date", "client_id", "cart_additions", "product_detail_views",
                             "product_quantity", "page_views", "flag_pipol", "ga_product_id"):
                rec[model_col] = _parse_int(val) if model_col != "ga_product_id" else _parse_int(val) or 0
            elif model_col in ("ga_view_id", "device_type_id", "source_medium_id"):
                rec[model_col] = _parse_int(val) or 0
            elif model_col == "product_revenue":
                rec[model_col] = _parse_float(val)
            elif model_col == "cart_removals":
                rec[model_col] = _parse_int(val)
            else:
                rec[model_col] = _parse_str(val)
        records.append(rec)
    return records


async def ensure_data_loaded(session: AsyncSession) -> None:
    result = await session.execute(text("SELECT COUNT(*) FROM product_events"))
    count = result.scalar() or 0
    if count > 0:
        return
    records = load_csv_to_records()
    if not records:
        return
    for rec in records:
        event = ProductEvent(**rec)
        session.add(event)
    await session.commit()
