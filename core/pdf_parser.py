"""
OsteoVision — Hemogram PDF Parser
Sultan 2. Abdülhamid Han EAH lab rapor formatına optimize edilmiştir.
Diğer hastane formatlarını da destekler (genel regex fallback).
"""

import re
import pdfplumber
import pandas as pd
from typing import Dict, Optional, List, Tuple


# PDF'deki test isimlerini standart isimlere eşle
PDF_NAME_MAP = {
    "WBC": "WBC",
    "RBC": "RBC",
    "HGB": "Hemoglobin",
    "HCT": "Hematocrit",
    "MCV": "MCV",
    "MCH": "MCH",
    "MCHC": "MCHC",
    "RDW-SW": "RDW",
    "RDW-CV": "RDW",
    "RDW": "RDW",
    "PLT": "Platelet",
    "MPV": "MPV",
    "PDW": "PDW",
    "PCT": "PCT",
    "NEUT%": "Neutrophil_pct",
    "LYM %": "Lymphocyte_pct",
    "LYM%": "Lymphocyte_pct",
    "MON%": "Monocyte_pct",
    "EOS%": "Eosinophil_pct",
    "BASO%": "Basophil_pct",
    "NEUT": "Neutrophil",
    "LYM": "Lymphocyte",
    "MON": "Monocyte",
    "EOS": "Eosinophil",
    "BASO": "Basophil",
    # Türkçe alternatifler
    "NÖTROFİL": "Neutrophil",
    "LENFOSİT": "Lymphocyte",
    "MONOSİT": "Monocyte",
    "EOZİNOFİL": "Eosinophil",
    "BAZOFİL": "Basophil",
    "HEMOGLOBİN": "Hemoglobin",
    "HEMATOKRİT": "Hematocrit",
    "TROMBOSİT": "Platelet",
}


def parse_turkish_number(value_str: str) -> Optional[float]:
    """Türkçe sayı formatını (virgüllü) float'a çevir."""
    if not value_str:
        return None
    try:
        # "6,83" -> 6.83 | "12.9" -> 12.9
        cleaned = value_str.strip().replace(",", ".")
        # Yıldız (*) veya flag karakterlerini temizle
        cleaned = re.sub(r"[*]", "", cleaned).strip()
        return float(cleaned)
    except (ValueError, TypeError):
        return None


def extract_patient_info(text: str) -> Dict[str, str]:
    """PDF metninden hasta bilgilerini çek."""
    info = {}

    # Hasta adı
    match = re.search(r"Hastanın Adı,?\s*Soyadı\s*:\s*(.+?)(?:\n|TC)", text)
    if match:
        info["hasta_adi"] = match.group(1).strip()

    # TC
    match = re.search(r"TC\s*Kimlik\s*:\s*(\S+)", text)
    if match:
        info["tc_kimlik"] = match.group(1).strip()

    # Doğum tarihi ve cinsiyet
    match = re.search(r"Doğum Tarihi,?\s*Cinsiyeti\s*:\s*(.+?)(?:\n|Protokol)", text)
    if match:
        parts = match.group(1).strip()
        info["dogum_tarihi_cinsiyet"] = parts

    # Protokol no
    match = re.search(r"Protokol\s*/\s*Dosya\s*/\s*İşlem\s*No\s*:\s*(\S+)", text)
    if match:
        info["protokol_no"] = match.group(1).strip()

    # Rapor tarihi
    match = re.search(r"Tetkik İstek Zamanı:\s*(\d{2}/\d{2}/\d{4})", text)
    if match:
        info["rapor_tarihi"] = match.group(1).strip()

    return info


def parse_hemogram_text(text: str) -> Dict[str, float]:
    """
    PDF metin çıktısından hemogram değerlerini çek.
    Sultan 2. Abdülhamid Han EAH formatına optimize.
    """
    results = {}

    # Her satırı işle
    lines = text.split("\n")
    for line in lines:
        line = line.strip()
        if not line:
            continue

        # Pattern: TEST_ADI   [*] SONUÇ  [Y/D]  BİRİM  REF_MIN - REF_MAX
        # Örnek:   WBC                   6,83            10^3/mm^3          3,6 - 11
        # Örnek:   RBC               *   6,19       Y 10^6/mm^3            4,3 - 5,7

        for pdf_name, std_name in PDF_NAME_MAP.items():
            # Test adı satırın başında (veya boşluktan sonra) olmalı
            # İsmin ardından sayısal değer gelmeli
            pattern = rf"^\s*{re.escape(pdf_name)}\s+[*]?\s*([\d]+[,.][\d]+|\d+)\s"
            match = re.match(pattern, line, re.IGNORECASE)

            if match:
                value = parse_turkish_number(match.group(1))
                if value is not None:
                    # Yüzde değerlerini (_pct) ana değerle karıştırma
                    if std_name not in results:
                        results[std_name] = value
                break

    return results


def parse_hemogram_tables(pdf_path: str) -> Dict[str, float]:
    """
    pdfplumber tablo çıkarma yöntemi ile hemogram parse.
    Bazı PDF'ler tablo yapısında olabiliyor.
    """
    results = {}

    try:
        with pdfplumber.open(pdf_path) as pdf:
            for page in pdf.pages:
                tables = page.extract_tables()
                for table in tables:
                    for row in table:
                        if not row or len(row) < 2:
                            continue

                        # İlk hücre test adı, ikinci (veya sonraki) hücre sonuç
                        test_name = str(row[0] or "").strip().upper()

                        for pdf_name, std_name in PDF_NAME_MAP.items():
                            if test_name == pdf_name.upper():
                                # Sonuç değerini bul
                                for cell in row[1:]:
                                    val = parse_turkish_number(str(cell or ""))
                                    if val is not None:
                                        results[std_name] = val
                                        break
                                break
    except Exception:
        pass

    return results


def parse_hemogram_pdf(pdf_path: str) -> Tuple[Dict[str, str], Dict[str, float]]:
    """
    Hemogram PDF'ini parse et. Önce metin tabanlı, sonra tablo tabanlı dener.

    Returns:
        (hasta_bilgileri, hemogram_degerleri)
    """
    patient_info = {}
    hemogram_values = {}

    try:
        with pdfplumber.open(pdf_path) as pdf:
            full_text = ""
            for page in pdf.pages:
                page_text = page.extract_text() or ""
                full_text += page_text + "\n"

        # Hasta bilgileri
        patient_info = extract_patient_info(full_text)

        # Yöntem 1: Metin tabanlı parse (layout korunmuş)
        hemogram_values = parse_hemogram_text(full_text)

        # Yöntem 2: Tablo tabanlı (eksik değerler varsa tamamla)
        if len(hemogram_values) < 10:
            table_values = parse_hemogram_tables(pdf_path)
            for key, val in table_values.items():
                if key not in hemogram_values:
                    hemogram_values[key] = val

    except Exception as e:
        raise ValueError(f"PDF okunamadı: {str(e)}")

    # Minimum kontrol
    essential = ["WBC", "Neutrophil", "Lymphocyte", "Platelet", "Hemoglobin"]
    found = [k for k in essential if k in hemogram_values]

    if len(found) < 3:
        raise ValueError(
            f"Yeterli hemogram verisi bulunamadı. "
            f"Bulunan parametreler: {list(hemogram_values.keys())}"
        )

    return patient_info, hemogram_values


def parse_multiple_pdfs(pdf_paths: List[str]) -> pd.DataFrame:
    """
    Birden fazla hemogram PDF'ini parse edip DataFrame'e dönüştür.
    Her satır bir hasta.
    """
    all_patients = []

    for path in pdf_paths:
        try:
            patient_info, values = parse_hemogram_pdf(path)
            row = {**patient_info, **values}
            row["_dosya"] = path
            all_patients.append(row)
        except ValueError as e:
            row = {"_dosya": path, "_hata": str(e)}
            all_patients.append(row)

    return pd.DataFrame(all_patients)
