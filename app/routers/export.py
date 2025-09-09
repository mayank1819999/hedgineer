
from fastapi import APIRouter, Response
import sqlite3
import pandas as pd
from openpyxl import Workbook
from io import BytesIO

router = APIRouter()

DB_PATH = "/app/data/index.db"

@router.get("/export-data")
def export_data():
    conn = sqlite3.connect(DB_PATH)

    # Export index performance
    perf_df = pd.read_sql_query("SELECT * FROM index_performance", conn)
    print("[DEBUG] index_performance:")
    print(perf_df)

    # Export daily compositions
    comp_df = pd.read_sql_query("SELECT * FROM index_composition", conn)
    print("[DEBUG] index_composition:")
    print(comp_df)

    # Export composition changes (example: stocks entered/exited per day)
    # For demo, just dump all composition data
    changes_df = comp_df.copy()
    print("[DEBUG] composition_changes:")
    print(changes_df)

    # Write to Excel
    output = BytesIO()
    with pd.ExcelWriter(output, engine="openpyxl") as writer:
        perf_df.to_excel(writer, sheet_name="Performance", index=False)
        comp_df.to_excel(writer, sheet_name="Composition", index=False)
        changes_df.to_excel(writer, sheet_name="Changes", index=False)
    output.seek(0)

    headers = {
        "Content-Disposition": "attachment; filename=exported_data.xlsx"
    }
    return Response(content=output.read(), media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet", headers=headers)
