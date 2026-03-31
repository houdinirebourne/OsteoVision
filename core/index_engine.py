"""
OsteoVision — İndeks Hesaplama Motoru
Tanımlanan ~500 indeksi güvenli şekilde hesaplar.
Sıfıra bölme, eksik parametre gibi durumları handle eder.
"""

import numpy as np
import pandas as pd
from typing import Dict, List, Optional, Tuple
from core.index_definitions import get_all_index_definitions


def calculate_single_index(
    index_def: Dict, patient_values: Dict[str, float]
) -> Tuple[Optional[float], bool, List[str]]:
    """
    Tek bir indeksi hesapla.

    Returns:
        (değer, hesaplanabildi_mi, eksik_parametreler)
    """
    # Eksik parametre kontrolü
    missing = [p for p in index_def["params"] if p not in patient_values]
    if missing:
        return None, False, missing

    formula_type = index_def["formula_type"]

    try:
        if formula_type == "base":
            # Temel parametre — doğrudan değer
            value = patient_values[index_def["params"][0]]

        elif formula_type == "ratio":
            # A / B
            a = patient_values[index_def["numerator"]]
            b = patient_values[index_def["denominator"]]
            if b == 0:
                return np.nan, True, []
            value = a / b

        elif formula_type == "product":
            # A × B
            a = patient_values[index_def["factor_a"]]
            b = patient_values[index_def["factor_b"]]
            value = a * b

        elif formula_type == "triple":
            # (A × B) / C
            a = patient_values[index_def["factor_a"]]
            b = patient_values[index_def["factor_b"]]
            c = patient_values[index_def["divisor"]]
            if c == 0:
                return np.nan, True, []
            value = (a * b) / c

        elif formula_type == "special_dnlr":
            # dNLR = Neutrophil / (WBC - Neutrophil)
            neu = patient_values["Neutrophil"]
            wbc = patient_values["WBC"]
            denom = wbc - neu
            if denom == 0:
                return np.nan, True, []
            value = neu / denom

        elif formula_type == "special_aisi":
            # AISI = (Neutrophil × Monocyte × Platelet) / Lymphocyte
            neu = patient_values["Neutrophil"]
            mon = patient_values["Monocyte"]
            plt_val = patient_values["Platelet"]
            lym = patient_values["Lymphocyte"]
            if lym == 0:
                return np.nan, True, []
            value = (neu * mon * plt_val) / lym

        elif formula_type == "special_pni":
            # PNI = 10 × Hemoglobin + 0.005 × Lymphocyte
            hgb = patient_values["Hemoglobin"]
            lym = patient_values["Lymphocyte"]
            value = 10 * hgb + 0.005 * lym

        else:
            return None, False, [f"Bilinmeyen formül tipi: {formula_type}"]

        # Sonsuz değer kontrolü
        if np.isinf(value):
            return np.nan, True, []

        return value, True, []

    except (ZeroDivisionError, ValueError, TypeError):
        return np.nan, True, []


def calculate_all_indices(
    patient_values: Dict[str, float],
    index_definitions: Optional[List[Dict]] = None,
) -> pd.DataFrame:
    """
    Bir hasta için tüm indeksleri hesapla.

    Args:
        patient_values: Hastanın hemogram değerleri
        index_definitions: İndeks tanımları (None ise varsayılan ~500)

    Returns:
        DataFrame: name, category, formula, value, calculated, missing_params
    """
    if index_definitions is None:
        index_definitions = get_all_index_definitions()

    results = []
    for idx_def in index_definitions:
        value, calculated, missing = calculate_single_index(idx_def, patient_values)
        results.append({
            "İndeks Adı": idx_def["name"],
            "Kategori": idx_def["category"],
            "Formül": idx_def["formula_display"],
            "Değer": value,
            "Hesaplandı": calculated,
            "Eksik Parametreler": ", ".join(missing) if missing else "",
        })

    return pd.DataFrame(results)


def calculate_batch_indices(
    patients_df: pd.DataFrame,
    index_definitions: Optional[List[Dict]] = None,
) -> pd.DataFrame:
    """
    Birden fazla hasta için tüm indeksleri hesapla.

    Args:
        patients_df: Satırlar = hastalar, sütunlar = hemogram parametreleri
        index_definitions: İndeks tanımları

    Returns:
        DataFrame: Satırlar = hastalar, sütunlar = indeksler
    """
    if index_definitions is None:
        index_definitions = get_all_index_definitions()

    all_results = {}

    for idx, row in patients_df.iterrows():
        patient_values = row.to_dict()
        # NaN değerleri çıkar
        patient_values = {
            k: v for k, v in patient_values.items()
            if pd.notna(v) and isinstance(v, (int, float))
        }

        for idx_def in index_definitions:
            col_name = idx_def["name"]
            value, calculated, _ = calculate_single_index(idx_def, patient_values)

            if col_name not in all_results:
                all_results[col_name] = []
            all_results[col_name].append(value if calculated else np.nan)

    result_df = pd.DataFrame(all_results, index=patients_df.index)
    return result_df


def get_calculation_summary(results_df: pd.DataFrame) -> Dict:
    """Hesaplama özeti."""
    total = len(results_df)
    calculated = results_df["Hesaplandı"].sum()
    has_value = results_df["Değer"].notna().sum()

    return {
        "toplam_indeks": total,
        "hesaplanan": int(calculated),
        "deger_bulunan": int(has_value),
        "hesaplanamayan": int(total - calculated),
        "basari_orani": f"{(calculated / total * 100):.1f}%",
    }
