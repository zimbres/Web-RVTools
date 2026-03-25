import pandas as pd
from fastapi import APIRouter, HTTPException
from services import store
from models import TabsResponse, ColumnsResponse, ColumnMeta, TabResponse

router = APIRouter(prefix="/api")

# Columns that use contains matching instead of exact match
CONTAINS_MATCH_COLUMNS = {"vdatastore:Hosts"}


def _infer_type(series: pd.Series) -> str:
    dtype = str(series.dtype)
    if "int" in dtype or "float" in dtype:
        return "number"
    if "bool" in dtype:
        return "boolean"
    # Heuristic: try parsing a sample as date
    sample = series.dropna().head(5)
    for val in sample:
        try:
            pd.to_datetime(str(val))
            if len(str(val)) >= 8 and ("/" in str(val) or "-" in str(val)):
                return "date"
        except Exception:
            pass
    return "string"


@router.get("/tabs", response_model=TabsResponse)
def get_tabs():
    return TabsResponse(tabs=store.get_tabs())


@router.get("/tab/{tab_name}/columns", response_model=ColumnsResponse)
def get_columns(tab_name: str):
    df = store._store.get(tab_name)
    if df is None:
        raise HTTPException(status_code=404, detail=f"Tab '{tab_name}' not found")
    cols = [
        ColumnMeta(name=col, type=_infer_type(df[col]))
        for col in df.columns
    ]
    return ColumnsResponse(columns=cols)


@router.get("/tab/{tab_name}", response_model=TabResponse)
def get_tab_data(
    tab_name: str,
    search: str = "",
    col: str = "",
    val: str = "",
    page: int = 1,
    size: int = 100,
):
    if page < 1:
        page = 1
    if size > 1000:
        size = 1000
    df = store._store.get(tab_name)
    if df is None:
        raise HTTPException(status_code=404, detail=f"Tab '{tab_name}' not found")

    # Apply col/val filter
    if col and val and col in df.columns:
        key = f"{tab_name}:{col}"
        if key in CONTAINS_MATCH_COLUMNS:
            mask = df[col].str.contains(val, case=False, na=False)
        else:
            mask = df[col].str.lower() == val.lower()
        df = df[mask]

    # Apply full-text search across all string columns
    if search:
        search_lower = search.lower()
        string_cols = df.select_dtypes(include="object").columns
        mask = df[string_cols].apply(
            lambda c: c.str.lower().str.contains(search_lower, na=False)
        ).any(axis=1)
        df = df[mask]

    total = len(df)
    start = (page - 1) * size
    end = start + size
    rows = df.iloc[start:end].to_dict(orient="records")

    return TabResponse(total=total, page=page, size=size, rows=rows)
