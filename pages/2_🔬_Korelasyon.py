"""
OsteoVision — Sayfa 2: Korelasyon Analizi
KL evrelerini gir → Spearman korelasyon → anlamlı indeksleri keşfet
"""

import os
import sys
import streamlit as st
import pandas as pd
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.correlator import spearman_correlation, correlation_summary, get_significant_indices
from core.reporter import generate_excel_report

st.set_page_config(page_title="Korelasyon — OsteoVision", page_icon="🔬", layout="wide")

st.markdown("""
<h1 style="background: linear-gradient(135deg, #00BFA6, #7C4DFF);
    -webkit-background-clip: text; -webkit-text-fill-color: transparent;">
    🔬 Korelasyon Analizi
</h1>
""", unsafe_allow_html=True)

st.markdown("Hemogram indeksleri ile Kellgren-Lawrence evreleri arasındaki korelasyonu analiz edin.")
st.markdown("---")

# ─── Ön koşul kontrolü ───
if st.session_state.get("indices_data") is None:
    st.warning("⚠️ Önce **📊 Hemogram Analizi** sayfasında PDF'leri yükleyip indeksleri hesaplayın.")
    st.stop()

indices_df = st.session_state.indices_data
patient_names = list(indices_df.index)

# ─── KL Verisi Girişi ───
st.subheader("🦴 KL Evresi Girişi")

kl_input_method = st.radio(
    "KL verisi nasıl girilecek?",
    ["Manuel Giriş", "Excel Yükle"],
    horizontal=True,
)

kl_data = pd.DataFrame()

if kl_input_method == "Manuel Giriş":
    st.markdown("Her hasta için sağ ve sol diz KL evresini girin (0-4):")

    kl_rows = []
    for i, name in enumerate(patient_names):
        col1, col2, col3 = st.columns([2, 1, 1])
        with col1:
            st.markdown(f"**{name}**")
        with col2:
            kl_right = st.selectbox(
                "Sağ Diz",
                options=[None, 0, 1, 2, 3, 4],
                key=f"kl_right_{i}",
                label_visibility="collapsed",
            )
        with col3:
            kl_left = st.selectbox(
                "Sol Diz",
                options=[None, 0, 1, 2, 3, 4],
                key=f"kl_left_{i}",
                label_visibility="collapsed",
            )
        kl_rows.append({
            "hasta": name,
            "KL_Sag": kl_right,
            "KL_Sol": kl_left,
        })

    if st.button("💾 KL Verilerini Kaydet"):
        kl_data = pd.DataFrame(kl_rows).set_index("hasta")
        st.session_state.kl_data = kl_data
        st.success("KL verileri kaydedildi!")

elif kl_input_method == "Excel Yükle":
    st.markdown("""
    Excel dosyası şu formatta olmalı:

    | hasta | KL_Sag | KL_Sol |
    |-------|--------|--------|
    | Hasta Adı | 2 | 3 |
    """)

    kl_file = st.file_uploader("KL Excel dosyası yükle", type=["xlsx", "xls", "csv"])

    if kl_file:
        try:
            if kl_file.name.endswith(".csv"):
                kl_data = pd.read_csv(kl_file)
            else:
                kl_data = pd.read_excel(kl_file)

            # İlk sütunu index yap
            if "hasta" in kl_data.columns:
                kl_data = kl_data.set_index("hasta")

            st.session_state.kl_data = kl_data
            st.success(f"✅ {len(kl_data)} hasta için KL verisi yüklendi.")
            st.dataframe(kl_data, use_container_width=True)

        except Exception as e:
            st.error(f"Excel okunamadı: {e}")

# Kayıtlı KL verisi varsa göster
if st.session_state.get("kl_data") is not None:
    kl_data = st.session_state.kl_data

    st.markdown("---")
    st.subheader("📊 Kayıtlı KL Verileri")
    st.dataframe(kl_data, use_container_width=True)

    # ─── Korelasyon Analizi ───
    st.markdown("---")
    st.subheader("⚡ Korelasyon Analizi")

    col1, col2, col3 = st.columns(3)
    with col1:
        correction = st.selectbox(
            "Çoklu Karşılaştırma Düzeltmesi",
            ["bonferroni", "fdr", "none"],
            help="Bonferroni (muhafazakâr), FDR/Benjamini-Hochberg (liberal), None (düzeltmesiz)"
        )
    with col2:
        alpha = st.selectbox(
            "Anlamlılık Eşiği (α)",
            [0.05, 0.01, 0.001],
        )
    with col3:
        analysis_type = st.selectbox(
            "Analiz Tipi",
            ["Sağ Diz (KL_Sag)", "Sol Diz (KL_Sol)", "Her İkisi"],
        )

    if st.button("🚀 Korelasyon Analizi Çalıştır", type="primary", use_container_width=True):
        with st.spinner("Spearman korelasyon hesaplanıyor..."):
            results = {}

            # Hasta eşleştirme
            common_patients = list(set(indices_df.index) & set(kl_data.index))

            if len(common_patients) < 5:
                st.error(
                    f"❌ Yeterli eşleşen hasta bulunamadı (bulunan: {len(common_patients)}, "
                    f"minimum: 5). Hasta isimlerinin eşleştiğinden emin olun."
                )
                st.info(
                    f"İndeks hastaları: {list(indices_df.index[:5])}...\n\n"
                    f"KL hastaları: {list(kl_data.index[:5])}..."
                )
                st.stop()

            matched_indices = indices_df.loc[common_patients]
            matched_kl = kl_data.loc[common_patients]

            # Sağ Diz
            if analysis_type in ["Sağ Diz (KL_Sag)", "Her İkisi"]:
                if "KL_Sag" in matched_kl.columns:
                    kl_right = matched_kl["KL_Sag"].astype(float)
                    corr_right = spearman_correlation(
                        matched_indices, kl_right,
                        correction=correction, alpha=alpha
                    )
                    results["Sağ Diz"] = corr_right

            # Sol Diz
            if analysis_type in ["Sol Diz (KL_Sol)", "Her İkisi"]:
                if "KL_Sol" in matched_kl.columns:
                    kl_left = matched_kl["KL_Sol"].astype(float)
                    corr_left = spearman_correlation(
                        matched_indices, kl_left,
                        correction=correction, alpha=alpha
                    )
                    results["Sol Diz"] = corr_left

            st.session_state.correlation_results = results

            # ─── Sonuçlar ───
            for side, corr_df in results.items():
                st.markdown(f"### 🦵 {side} Korelasyonları")

                summary = correlation_summary(corr_df)

                col1, col2, col3, col4 = st.columns(4)
                with col1:
                    st.metric("Toplam İndeks", summary["toplam_indeks"])
                with col2:
                    st.metric("Anlamlı İndeks", summary["anlamli_indeks"])
                with col3:
                    st.metric("Pozitif Korelasyon", summary["pozitif_korelasyon"])
                with col4:
                    st.metric("Negatif Korelasyon", summary["negatif_korelasyon"])

                # Anlamlı indeksler tablosu
                sig_df = get_significant_indices(corr_df, p_threshold=alpha)

                if len(sig_df) > 0:
                    st.markdown("#### ✅ Anlamlı İndeksler")
                    st.dataframe(
                        sig_df[["İndeks", "ρ (Spearman)", "p-değeri", "Düzeltilmiş p", "n"]].style.format({
                            "ρ (Spearman)": "{:.4f}",
                            "p-değeri": "{:.6f}",
                            "Düzeltilmiş p": "{:.6f}",
                        }),
                        use_container_width=True,
                        hide_index=True,
                    )
                else:
                    st.info("Bu eşik değerinde anlamlı korelasyon bulunamadı.")

                # Tüm sonuçlar (genişletilebilir)
                with st.expander(f"📋 Tüm {side} Korelasyonları ({len(corr_df)} adet)"):
                    st.dataframe(
                        corr_df.style.format({
                            "ρ (Spearman)": "{:.4f}",
                            "p-değeri": "{:.6f}",
                            "Düzeltilmiş p": "{:.6f}",
                            "|ρ|": "{:.4f}",
                        }),
                        use_container_width=True,
                        hide_index=True,
                        height=400,
                    )

            # ─── Excel Rapor İndirme ───
            st.markdown("---")
            st.subheader("📥 Rapor İndirme")

            hemogram_df = st.session_state.get("hemogram_data", pd.DataFrame())

            excel_data = generate_excel_report(
                hemogram_df=hemogram_df,
                indices_df=indices_df,
                corr_df=results.get("Sağ Diz", results.get("Sol Diz")),
                corr_right=results.get("Sağ Diz"),
                corr_left=results.get("Sol Diz"),
            )

            st.download_button(
                "📥 Excel Rapor İndir (Makaleye Hazır)",
                excel_data,
                "osteovision_korelasyon_rapor.xlsx",
                "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                type="primary",
                use_container_width=True,
            )
