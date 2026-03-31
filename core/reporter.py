"""
OsteoVision — Rapor Üretici
Excel ve CSV formatlarında indirilebilir raporlar.
"""

import io
import pandas as pd
from typing import Optional


def generate_excel_report(
    hemogram_df: pd.DataFrame,
    indices_df: pd.DataFrame,
    corr_df: Optional[pd.DataFrame] = None,
    corr_right: Optional[pd.DataFrame] = None,
    corr_left: Optional[pd.DataFrame] = None,
) -> io.BytesIO:
    """
    Makaleye hazır Excel raporu üret.

    Sheets:
        1. Tüm Korelasyonlar
        2. Anlamlı Korelasyonlar
        3. Sağ Diz Korelasyonları
        4. Sol Diz Korelasyonları
        5. Ham Hemogram Verileri
        6. Hesaplanan İndeksler
    """
    output = io.BytesIO()

    with pd.ExcelWriter(output, engine="xlsxwriter") as writer:
        workbook = writer.book

        # Format tanımları
        header_fmt = workbook.add_format({
            "bold": True,
            "bg_color": "#00BFA6",
            "font_color": "#FFFFFF",
            "border": 1,
        })
        significant_fmt = workbook.add_format({
            "bg_color": "#E8F5E9",
        })

        # Sheet 1: Tüm Korelasyonlar
        if corr_df is not None and len(corr_df) > 0:
            corr_df.to_excel(writer, sheet_name="Tüm Korelasyonlar", index=False)
            ws = writer.sheets["Tüm Korelasyonlar"]
            for col_num, value in enumerate(corr_df.columns):
                ws.write(0, col_num, value, header_fmt)
            ws.set_column("A:A", 30)
            ws.set_column("B:F", 18)

        # Sheet 2: Anlamlı Korelasyonlar
        if corr_df is not None and "Anlamlı" in corr_df.columns:
            sig_df = corr_df[corr_df["Anlamlı"] == True].copy()
            if len(sig_df) > 0:
                sig_df.to_excel(
                    writer, sheet_name="Anlamlı Korelasyonlar", index=False
                )
                ws = writer.sheets["Anlamlı Korelasyonlar"]
                for col_num, value in enumerate(sig_df.columns):
                    ws.write(0, col_num, value, header_fmt)
                ws.set_column("A:A", 30)

        # Sheet 3: Sağ Diz
        if corr_right is not None and len(corr_right) > 0:
            corr_right.to_excel(
                writer, sheet_name="Sağ Diz Korelasyonları", index=False
            )
            ws = writer.sheets["Sağ Diz Korelasyonları"]
            for col_num, value in enumerate(corr_right.columns):
                ws.write(0, col_num, value, header_fmt)

        # Sheet 4: Sol Diz
        if corr_left is not None and len(corr_left) > 0:
            corr_left.to_excel(
                writer, sheet_name="Sol Diz Korelasyonları", index=False
            )
            ws = writer.sheets["Sol Diz Korelasyonları"]
            for col_num, value in enumerate(corr_left.columns):
                ws.write(0, col_num, value, header_fmt)

        # Sheet 5: Ham Hemogram
        if len(hemogram_df) > 0:
            hemogram_df.to_excel(
                writer, sheet_name="Ham Hemogram Verileri", index=False
            )
            ws = writer.sheets["Ham Hemogram Verileri"]
            for col_num, value in enumerate(hemogram_df.columns):
                ws.write(0, col_num, value, header_fmt)

        # Sheet 6: Hesaplanan İndeksler
        if len(indices_df) > 0:
            indices_df.to_excel(
                writer, sheet_name="Hesaplanan İndeksler", index=False
            )
            ws = writer.sheets["Hesaplanan İndeksler"]
            for col_num, value in enumerate(indices_df.columns):
                ws.write(0, col_num, value, header_fmt)

    output.seek(0)
    return output


def generate_csv_report(df: pd.DataFrame) -> str:
    """DataFrame'i CSV string'e çevir."""
    return df.to_csv(index=False)
