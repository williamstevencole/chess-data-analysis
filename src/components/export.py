import io

import pandas as pd

from src import config


def to_excel(
    sheets: dict[str, pd.DataFrame],
    detail: pd.DataFrame | None = None,
) -> bytes:
    buffer = io.BytesIO()
    with pd.ExcelWriter(buffer, engine="openpyxl") as writer:
        for nombre, df in sheets.items():
            df.to_excel(writer, sheet_name=nombre, index=False)
        if detail is not None and not detail.empty:
            detail.head(config.EXPORT_DETAIL_LIMIT).to_excel(
                writer, sheet_name="Detalle", index=False)
    return buffer.getvalue()
