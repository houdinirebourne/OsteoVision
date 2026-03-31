"""
OsteoVision — Görselleştirme Modülü
Plotly ile interaktif grafikler — Streamlit'te embed edilir.
"""

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from typing import Optional


# Renk paleti — tıbbi tema
COLORS = {
    "primary": "#00BFA6",
    "secondary": "#7C4DFF",
    "positive": "#00E676",
    "negative": "#FF5252",
    "neutral": "#78909C",
    "bg": "#0E1117",
    "card_bg": "#1A1F2E",
    "text": "#E0E0E0",
    "grid": "#2A2F3E",
}


def correlation_heatmap(
    corr_df: pd.DataFrame,
    top_n: int = 50,
    title: str = "Top Korelasyonlar — Heatmap",
) -> go.Figure:
    """En güçlü top_n korelasyonun heatmap'i."""
    top = corr_df.head(top_n).copy()

    fig = go.Figure(data=go.Heatmap(
        z=[top["ρ (Spearman)"].values],
        x=top["İndeks"].values,
        y=["ρ"],
        colorscale=[
            [0, "#FF5252"],
            [0.5, "#1A1F2E"],
            [1, "#00E676"],
        ],
        zmin=-1,
        zmax=1,
        text=[[f"{v:.3f}" for v in top["ρ (Spearman)"].values]],
        texttemplate="%{text}",
        textfont={"size": 9},
        colorbar=dict(title="ρ"),
    ))

    fig.update_layout(
        title=title,
        template="plotly_dark",
        paper_bgcolor=COLORS["bg"],
        plot_bgcolor=COLORS["card_bg"],
        height=300,
        margin=dict(l=40, r=40, t=60, b=120),
        xaxis_tickangle=-45,
    )

    return fig


def volcano_plot(
    corr_df: pd.DataFrame,
    p_threshold: float = 0.05,
    title: str = "Volcano Plot — ρ vs -log₁₀(p)",
) -> go.Figure:
    """Volcano plot: x=ρ, y=-log10(p)."""
    df = corr_df.copy()
    df = df[df["p-değeri"].notna() & (df["p-değeri"] > 0)]
    df["-log10(p)"] = -np.log10(df["Düzeltilmiş p"].clip(lower=1e-300))

    # Renklendirme
    df["Durum"] = "Anlamsız"
    df.loc[
        (df["Düzeltilmiş p"] < p_threshold) & (df["ρ (Spearman)"] > 0),
        "Durum"
    ] = "Pozitif Korelasyon"
    df.loc[
        (df["Düzeltilmiş p"] < p_threshold) & (df["ρ (Spearman)"] < 0),
        "Durum"
    ] = "Negatif Korelasyon"

    color_map = {
        "Pozitif Korelasyon": COLORS["positive"],
        "Negatif Korelasyon": COLORS["negative"],
        "Anlamsız": COLORS["neutral"],
    }

    fig = px.scatter(
        df,
        x="ρ (Spearman)",
        y="-log10(p)",
        color="Durum",
        color_discrete_map=color_map,
        hover_data=["İndeks", "ρ (Spearman)", "Düzeltilmiş p"],
        title=title,
    )

    # Anlamlılık çizgisi
    if p_threshold > 0:
        fig.add_hline(
            y=-np.log10(p_threshold),
            line_dash="dash",
            line_color=COLORS["primary"],
            annotation_text=f"p = {p_threshold}",
        )

    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor=COLORS["bg"],
        plot_bgcolor=COLORS["card_bg"],
        height=500,
    )

    return fig


def top_correlations_bar(
    corr_df: pd.DataFrame,
    top_n: int = 20,
    title: str = "En Güçlü Korelasyonlar",
) -> go.Figure:
    """Top pozitif + negatif korelasyonlar bar chart."""
    df = corr_df[corr_df["ρ (Spearman)"].notna()].copy()

    top_pos = df[df["ρ (Spearman)"] > 0].head(top_n // 2)
    top_neg = df[df["ρ (Spearman)"] < 0].tail(top_n // 2) if len(df[df["ρ (Spearman)"] < 0]) > 0 else pd.DataFrame()

    combined = pd.concat([top_pos, top_neg]).sort_values("ρ (Spearman)")

    colors = [
        COLORS["positive"] if v > 0 else COLORS["negative"]
        for v in combined["ρ (Spearman)"]
    ]

    fig = go.Figure(go.Bar(
        x=combined["ρ (Spearman)"],
        y=combined["İndeks"],
        orientation="h",
        marker_color=colors,
        text=[f"{v:.3f}" for v in combined["ρ (Spearman)"]],
        textposition="outside",
    ))

    fig.update_layout(
        title=title,
        template="plotly_dark",
        paper_bgcolor=COLORS["bg"],
        plot_bgcolor=COLORS["card_bg"],
        height=max(400, len(combined) * 28),
        xaxis_title="ρ (Spearman)",
        yaxis_title="",
        margin=dict(l=200),
    )

    return fig


def scatter_index_vs_kl(
    index_values: pd.Series,
    kl_grades: pd.Series,
    index_name: str,
    title: Optional[str] = None,
) -> go.Figure:
    """Seçilen indeks vs KL evresi scatter plot."""
    if title is None:
        title = f"{index_name} vs KL Evresi"

    df = pd.DataFrame({
        "İndeks Değeri": index_values,
        "KL Evresi": kl_grades,
    }).dropna()

    fig = px.strip(
        df,
        x="KL Evresi",
        y="İndeks Değeri",
        title=title,
        color="KL Evresi",
        color_discrete_sequence=px.colors.sequential.Teal,
    )

    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor=COLORS["bg"],
        plot_bgcolor=COLORS["card_bg"],
        height=450,
    )

    return fig


def box_plot_by_kl(
    index_values: pd.Series,
    kl_grades: pd.Series,
    index_name: str,
) -> go.Figure:
    """Her KL evresi için indeks dağılımı box plot."""
    df = pd.DataFrame({
        "İndeks Değeri": index_values,
        "KL Evresi": kl_grades,
    }).dropna()

    fig = px.box(
        df,
        x="KL Evresi",
        y="İndeks Değeri",
        title=f"{index_name} — KL Evrelerine Göre Dağılım",
        color="KL Evresi",
        color_discrete_sequence=px.colors.sequential.Teal,
    )

    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor=COLORS["bg"],
        plot_bgcolor=COLORS["card_bg"],
        height=450,
    )

    return fig
