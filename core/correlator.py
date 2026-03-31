"""
OsteoVision — Korelasyon Analizi
Hemogram indeksleri ile KL evreleri arasında Spearman korelasyon.
Bonferroni ve FDR (Benjamini-Hochberg) düzeltmeleri dahil.
"""

import numpy as np
import pandas as pd
from scipy import stats
from typing import Optional, Literal


def spearman_correlation(
    indices_df: pd.DataFrame,
    kl_grades: pd.Series,
    correction: Literal["bonferroni", "fdr", "none"] = "bonferroni",
    alpha: float = 0.05,
) -> pd.DataFrame:
    """
    Tüm indeksler ile KL evreleri arasında Spearman korelasyon hesapla.

    Args:
        indices_df: Satırlar = hastalar, sütunlar = indeksler
        kl_grades: KL evreleri (0-4)
        correction: Çoklu karşılaştırma düzeltmesi
        alpha: Anlamlılık eşiği

    Returns:
        DataFrame: indeks adı, rho, p, adjusted_p, anlamlı_mı
    """
    results = []

    for col in indices_df.columns:
        values = indices_df[col]

        # NaN'leri ortak çıkar
        mask = values.notna() & kl_grades.notna()
        x = values[mask]
        y = kl_grades[mask]

        if len(x) < 5:  # Minimum 5 gözlem
            results.append({
                "İndeks": col,
                "ρ (Spearman)": np.nan,
                "p-değeri": np.nan,
                "n": len(x),
                "Düzeltilmiş p": np.nan,
                "Anlamlı": False,
            })
            continue

        try:
            rho, p_val = stats.spearmanr(x, y)
        except Exception:
            rho, p_val = np.nan, np.nan

        results.append({
            "İndeks": col,
            "ρ (Spearman)": rho,
            "p-değeri": p_val,
            "n": len(x),
        })

    df = pd.DataFrame(results)

    # Çoklu karşılaştırma düzeltmesi
    valid_mask = df["p-değeri"].notna()
    p_values = df.loc[valid_mask, "p-değeri"].values
    n_tests = len(p_values)

    if correction == "bonferroni" and n_tests > 0:
        adjusted_p = np.minimum(p_values * n_tests, 1.0)
        df.loc[valid_mask, "Düzeltilmiş p"] = adjusted_p

    elif correction == "fdr" and n_tests > 0:
        # Benjamini-Hochberg FDR
        sorted_idx = np.argsort(p_values)
        sorted_p = p_values[sorted_idx]
        adjusted = np.zeros_like(sorted_p)

        for i in range(n_tests):
            adjusted[i] = sorted_p[i] * n_tests / (i + 1)

        # Monoton azalan yap
        for i in range(n_tests - 2, -1, -1):
            adjusted[i] = min(adjusted[i], adjusted[i + 1])

        adjusted = np.minimum(adjusted, 1.0)

        # Orijinal sıraya geri döndür
        result_adjusted = np.zeros_like(adjusted)
        result_adjusted[sorted_idx] = adjusted
        df.loc[valid_mask, "Düzeltilmiş p"] = result_adjusted

    else:
        df["Düzeltilmiş p"] = df["p-değeri"]

    # Anlamlılık
    df["Anlamlı"] = df["Düzeltilmiş p"] < alpha

    # ρ'ya göre sırala (mutlak değer)
    df["|ρ|"] = df["ρ (Spearman)"].abs()
    df = df.sort_values("|ρ|", ascending=False).reset_index(drop=True)

    return df


def pearson_correlation(
    indices_df: pd.DataFrame,
    kl_grades: pd.Series,
    alpha: float = 0.05,
) -> pd.DataFrame:
    """Pearson korelasyon (opsiyonel, parametrik)."""
    results = []

    for col in indices_df.columns:
        values = indices_df[col]
        mask = values.notna() & kl_grades.notna()
        x = values[mask]
        y = kl_grades[mask]

        if len(x) < 5:
            continue

        try:
            r, p_val = stats.pearsonr(x, y)
            results.append({
                "İndeks": col,
                "r (Pearson)": r,
                "p-değeri": p_val,
                "n": len(x),
            })
        except Exception:
            pass

    return pd.DataFrame(results).sort_values(
        "r (Pearson)", key=abs, ascending=False
    ).reset_index(drop=True)


def get_significant_indices(
    corr_df: pd.DataFrame,
    p_threshold: float = 0.05,
    min_rho: float = 0.0,
) -> pd.DataFrame:
    """Anlamlı indeksleri filtrele."""
    mask = (
        (corr_df["Düzeltilmiş p"] < p_threshold)
        & (corr_df["|ρ|"] >= min_rho)
    )
    return corr_df[mask].copy()


def correlation_summary(corr_df: pd.DataFrame) -> dict:
    """Korelasyon analizi özeti."""
    total = len(corr_df)
    significant = corr_df["Anlamlı"].sum()
    positive = ((corr_df["ρ (Spearman)"] > 0) & corr_df["Anlamlı"]).sum()
    negative = ((corr_df["ρ (Spearman)"] < 0) & corr_df["Anlamlı"]).sum()

    top_positive = corr_df[corr_df["ρ (Spearman)"] > 0].head(5)
    top_negative = corr_df[corr_df["ρ (Spearman)"] < 0].head(5)

    return {
        "toplam_indeks": total,
        "anlamli_indeks": int(significant),
        "pozitif_korelasyon": int(positive),
        "negatif_korelasyon": int(negative),
        "en_guclu_pozitif": top_positive[["İndeks", "ρ (Spearman)", "Düzeltilmiş p"]].to_dict("records"),
        "en_guclu_negatif": top_negative[["İndeks", "ρ (Spearman)", "Düzeltilmiş p"]].to_dict("records"),
    }
