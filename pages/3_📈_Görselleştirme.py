"""
OsteoVision — Sayfa 3: Görselleştirme
İnteraktif Plotly grafikler — makaleye hazır görseller
"""

import os
import sys
import streamlit as st
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.visualizer import (
    correlation_heatmap,
    volcano_plot,
    top_correlations_bar,
    scatter_index_vs_kl,
    box_plot_by_kl,
)

st.set_page_config(page_title="Görselleştirme — OsteoVision", page_icon="📈", layout="wide")

st.markdown("""
<h1 style="background: linear-gradient(135deg, #00BFA6, #7C4DFF);
    -webkit-background-clip: text; -webkit-text-fill-color: transparent;">
    📈 Görselleştirme
</h1>
""", unsafe_allow_html=True)

st.markdown("İnteraktif grafiklerle korelasyon sonuçlarını keşfedin.")
st.markdown("---")

# ─── Ön koşul kontrolü ───
if st.session_state.get("correlation_results") is None:
    st.warning("⚠️ Önce **🔬 Korelasyon** sayfasında analizi çalıştırın.")
    st.stop()

results = st.session_state.correlation_results
kl_data = st.session_state.get("kl_data")
indices_df = st.session_state.get("indices_data")

# ─── Taraf seçimi ───
available_sides = list(results.keys())
selected_side = st.selectbox("Analiz Tarafı", available_sides)
corr_df = results[selected_side]

# ─── Grafikler ───

# 1. Volcano Plot
st.subheader("🌋 Volcano Plot")
st.markdown("Her nokta bir indeks. X: korelasyon gücü (ρ), Y: istatistiksel anlamlılık (-log₁₀p).")

p_threshold = st.select_slider(
    "Anlamlılık eşiği",
    options=[0.001, 0.01, 0.05, 0.1],
    value=0.05,
    key="volcano_p",
)

fig_volcano = volcano_plot(corr_df, p_threshold=p_threshold)
st.plotly_chart(fig_volcano, use_container_width=True)

st.markdown("---")

# 2. Top Korelasyonlar Bar Chart
st.subheader("📊 En Güçlü Korelasyonlar")

top_n = st.slider("Gösterilecek indeks sayısı", 10, 50, 20, key="bar_top")
fig_bar = top_correlations_bar(corr_df, top_n=top_n)
st.plotly_chart(fig_bar, use_container_width=True)

st.markdown("---")

# 3. Heatmap
st.subheader("🗺️ Korelasyon Heatmap")

heatmap_n = st.slider("Gösterilecek indeks sayısı", 10, 100, 50, key="heatmap_top")
fig_heatmap = correlation_heatmap(corr_df, top_n=heatmap_n)
st.plotly_chart(fig_heatmap, use_container_width=True)

st.markdown("---")

# 4. Detaylı İndeks İnceleme
st.subheader("🔍 İndeks Detay Görünümü")
st.markdown("Belirli bir indeksin KL evrelerine göre dağılımını inceleyin.")

# Anlamlı indekslerden seç
significant = corr_df[corr_df["Anlamlı"] == True]["İndeks"].tolist()
all_indices = corr_df["İndeks"].tolist()

default_list = significant[:20] if significant else all_indices[:20]

selected_index = st.selectbox(
    "İndeks seçin",
    options=all_indices,
    index=0,
    help="Anlamlı indeksler listede üstte görünür (|ρ| sıralı).",
)

if selected_index and indices_df is not None and kl_data is not None:
    # KL sütununu belirle
    kl_col = "KL_Sag" if "Sağ" in selected_side else "KL_Sol"

    if kl_col in kl_data.columns and selected_index in indices_df.columns:
        common = list(set(indices_df.index) & set(kl_data.index))

        if common:
            idx_vals = indices_df.loc[common, selected_index]
            kl_vals = kl_data.loc[common, kl_col].astype(float)

            col1, col2 = st.columns(2)

            with col1:
                fig_scatter = scatter_index_vs_kl(idx_vals, kl_vals, selected_index)
                st.plotly_chart(fig_scatter, use_container_width=True)

            with col2:
                fig_box = box_plot_by_kl(idx_vals, kl_vals, selected_index)
                st.plotly_chart(fig_box, use_container_width=True)

            # İndeks istatistikleri
            rho_row = corr_df[corr_df["İndeks"] == selected_index].iloc[0]
            st.markdown(f"""
            **{selected_index}** istatistikleri:
            - **ρ (Spearman):** {rho_row['ρ (Spearman)']:.4f}
            - **p-değeri:** {rho_row['p-değeri']:.6f}
            - **Düzeltilmiş p:** {rho_row['Düzeltilmiş p']:.6f}
            - **n:** {rho_row['n']}
            - **Anlamlı:** {'✅ Evet' if rho_row['Anlamlı'] else '❌ Hayır'}
            """)
    else:
        st.info("Bu taraf için KL verisi mevcut değil.")
