"""
OsteoVision — Sayfa 1: Hemogram Analizi
PDF yükle → otomatik parse → ~500 indeks hesapla
"""

import os
import sys
import tempfile
import streamlit as st
import pandas as pd

# Proje kök dizinini path'e ekle
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.pdf_parser import parse_hemogram_pdf
from core.index_engine import calculate_all_indices, calculate_batch_indices, get_calculation_summary
from core.index_definitions import get_all_index_definitions, get_index_summary
from core.normalizer import (
    STANDARD_PARAMETERS,
    PARAMETER_DESCRIPTIONS,
    PARAMETER_UNITS,
    get_missing_parameters,
    validate_hemogram,
)

st.set_page_config(page_title="Hemogram Analizi — OsteoVision", page_icon="📊", layout="wide")

st.markdown("""
<h1 style="background: linear-gradient(135deg, #00BFA6, #7C4DFF);
    -webkit-background-clip: text; -webkit-text-fill-color: transparent;">
    📊 Hemogram Analizi
</h1>
""", unsafe_allow_html=True)

st.markdown("Hemogram PDF'lerini yükleyin → değerler otomatik çekilsin → ~500 indeks hesaplansın.")
st.markdown("---")

# ─── Session state ───
if "patients" not in st.session_state:
    st.session_state.patients = []
if "patient_hemograms" not in st.session_state:
    st.session_state.patient_hemograms = pd.DataFrame()

# ─── PDF Yükleme ───
st.subheader("📂 Hemogram PDF Yükle")

uploaded_files = st.file_uploader(
    "Hemogram PDF dosyalarını sürükle-bırak ile yükleyin",
    type=["pdf"],
    accept_multiple_files=True,
    help="Birden fazla hasta için birden fazla PDF yükleyebilirsiniz.",
)

if uploaded_files:
    new_patients = []

    progress = st.progress(0, text="PDF'ler okunuyor...")

    for i, uploaded_file in enumerate(uploaded_files):
        progress.progress(
            (i + 1) / len(uploaded_files),
            text=f"Okunuyor: {uploaded_file.name}"
        )

        # Geçici dosyaya yaz (pdfplumber dosya yolu istiyor)
        with tempfile.NamedTemporaryFile(suffix=".pdf", delete=False) as tmp:
            tmp.write(uploaded_file.read())
            tmp_path = tmp.name

        try:
            patient_info, hemogram_values = parse_hemogram_pdf(tmp_path)

            patient = {
                "dosya": uploaded_file.name,
                "hasta_adi": patient_info.get("hasta_adi", f"Hasta {i+1}"),
                "info": patient_info,
                "values": hemogram_values,
                "status": "✅ Başarılı",
            }
            new_patients.append(patient)

        except ValueError as e:
            patient = {
                "dosya": uploaded_file.name,
                "hasta_adi": f"Hasta {i+1}",
                "info": {},
                "values": {},
                "status": f"❌ {str(e)}",
            }
            new_patients.append(patient)

        finally:
            os.unlink(tmp_path)

    progress.empty()

    # Session state güncelle
    st.session_state.patients = new_patients

    st.success(f"✅ {len(uploaded_files)} dosya işlendi.")

# ─── Parse Sonuçları ───
if st.session_state.patients:
    st.markdown("---")
    st.subheader("🔍 Parse Edilen Hemogram Değerleri")

    # Her hasta için tab
    tabs = st.tabs([
        f"{p['hasta_adi']} ({p['dosya']})" for p in st.session_state.patients
    ])

    for tab, patient in zip(tabs, st.session_state.patients):
        with tab:
            st.markdown(f"**Durum:** {patient['status']}")

            if patient["info"]:
                with st.expander("📋 Hasta Bilgileri", expanded=False):
                    for key, val in patient["info"].items():
                        st.text(f"{key}: {val}")

            if patient["values"]:
                # Değerler tablosu
                values_df = pd.DataFrame([
                    {
                        "Parametre": param,
                        "Açıklama": PARAMETER_DESCRIPTIONS.get(param, ""),
                        "Değer": patient["values"].get(param, None),
                        "Birim": PARAMETER_UNITS.get(param, ""),
                    }
                    for param in STANDARD_PARAMETERS
                ])

                # Bulunan/eksik gösterimi
                values_df["Durum"] = values_df["Değer"].apply(
                    lambda x: "✅" if pd.notna(x) else "❌ Eksik"
                )

                st.dataframe(
                    values_df,
                    use_container_width=True,
                    hide_index=True,
                    column_config={
                        "Değer": st.column_config.NumberColumn(format="%.2f"),
                    },
                )

                # Uyarılar
                warnings = validate_hemogram(patient["values"])
                if warnings:
                    st.warning("⚠️ **Fizyolojik sınır uyarıları:**")
                    for param, msg in warnings.items():
                        st.text(f"  ⚠ {msg}")

                # Eksik parametreler
                missing = get_missing_parameters(patient["values"])
                if missing:
                    st.info(f"ℹ️ Eksik parametreler: {', '.join(missing)}")

                # Manuel düzeltme
                with st.expander("✏️ Manuel Düzeltme", expanded=False):
                    st.markdown("Yanlış parse edilen değerleri düzeltebilirsiniz:")

                    cols = st.columns(3)
                    updated_values = dict(patient["values"])

                    for i, param in enumerate(STANDARD_PARAMETERS):
                        col = cols[i % 3]
                        with col:
                            current = patient["values"].get(param)
                            new_val = st.number_input(
                                f"{param}",
                                value=current if current else 0.0,
                                format="%.2f",
                                key=f"manual_{patient['dosya']}_{param}",
                            )
                            if new_val and new_val != 0.0:
                                updated_values[param] = new_val

                    if st.button("💾 Düzeltmeleri Kaydet", key=f"save_{patient['dosya']}"):
                        patient["values"] = updated_values
                        st.success("Değerler güncellendi!")
                        st.rerun()

            else:
                st.error("Bu dosyadan hemogram verisi çekilemedi.")

    # ─── İndeks Hesaplama ───
    st.markdown("---")
    st.subheader("🧮 İndeks Hesaplama")

    # İndeks istatistikleri
    idx_summary = get_index_summary()
    cols = st.columns(len(idx_summary))
    for col, (cat, count) in zip(cols, idx_summary.items()):
        with col:
            st.metric(cat, count)

    if st.button("🚀 Tüm İndeksleri Hesapla", type="primary", use_container_width=True):
        with st.spinner("~500 indeks hesaplanıyor..."):
            # Tüm hastaları DataFrame'e dönüştür
            rows = []
            for patient in st.session_state.patients:
                if patient["values"]:
                    row = {"hasta_adi": patient["hasta_adi"], **patient["values"]}
                    rows.append(row)

            if not rows:
                st.error("Hesaplama için geçerli hemogram verisi bulunamadı!")
            else:
                patients_df = pd.DataFrame(rows)
                patients_df = patients_df.set_index("hasta_adi")

                # İndeks hesapla
                indices_result = calculate_batch_indices(patients_df)

                # Session state'e kaydet
                st.session_state.hemogram_data = patients_df
                st.session_state.indices_data = indices_result

                st.success(
                    f"✅ {len(indices_result.columns)} indeks, "
                    f"{len(indices_result)} hasta için hesaplandı!"
                )

                # Sonuç tablosu
                st.dataframe(
                    indices_result.head(20).T.style.format("{:.4f}", na_rep="—"),
                    use_container_width=True,
                    height=500,
                )

                # Excel indirme
                csv = indices_result.to_csv()
                st.download_button(
                    "📥 İndeksleri CSV olarak indir",
                    csv,
                    "osteovision_indeksler.csv",
                    "text/csv",
                )

    # Mevcut sonuçları göster
    if st.session_state.indices_data is not None:
        st.markdown("---")
        st.subheader("📊 Hesaplanmış İndeksler")
        st.info(f"Toplam {len(st.session_state.indices_data.columns)} indeks mevcut.")

        # Filtreleme
        search = st.text_input("🔍 İndeks ara", placeholder="NLR, SII, Platelet...")
        if search:
            matching_cols = [
                c for c in st.session_state.indices_data.columns
                if search.upper() in c.upper()
            ]
            if matching_cols:
                st.dataframe(
                    st.session_state.indices_data[matching_cols].T.style.format("{:.4f}", na_rep="—"),
                    use_container_width=True,
                )
            else:
                st.warning(f"'{search}' ile eşleşen indeks bulunamadı.")
