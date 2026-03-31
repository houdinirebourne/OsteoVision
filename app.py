"""
OsteoVision AI — Ana Sayfa
Hemogram-Osteoartrit Korelasyon Analiz Platformu
"""

import streamlit as st

# Sayfa konfigürasyonu
st.set_page_config(
    page_title="OsteoVision AI",
    page_icon="🦴",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Session state başlat
if "hemogram_data" not in st.session_state:
    st.session_state.hemogram_data = None
if "indices_data" not in st.session_state:
    st.session_state.indices_data = None
if "kl_data" not in st.session_state:
    st.session_state.kl_data = None
if "correlation_results" not in st.session_state:
    st.session_state.correlation_results = None

# ─── Ana Sayfa İçeriği ───

st.markdown("""
<style>
    .main-title {
        text-align: center;
        padding: 2rem 0 0.5rem 0;
    }
    .main-title h1 {
        font-size: 3rem;
        background: linear-gradient(135deg, #00BFA6, #7C4DFF);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 0;
    }
    .subtitle {
        text-align: center;
        color: #78909C;
        font-size: 1.2rem;
        margin-bottom: 2rem;
    }
    .feature-card {
        background: linear-gradient(135deg, #1A1F2E, #252B3B);
        border: 1px solid #2A3040;
        border-radius: 12px;
        padding: 1.5rem;
        margin: 0.5rem 0;
        transition: transform 0.2s, box-shadow 0.2s;
    }
    .feature-card:hover {
        transform: translateY(-2px);
        box-shadow: 0 8px 25px rgba(0, 191, 166, 0.15);
    }
    .feature-card h3 {
        color: #00BFA6;
        margin-top: 0;
    }
    .step-number {
        display: inline-block;
        width: 32px;
        height: 32px;
        background: linear-gradient(135deg, #00BFA6, #7C4DFF);
        border-radius: 50%;
        text-align: center;
        line-height: 32px;
        font-weight: bold;
        margin-right: 12px;
        color: white;
    }
    .status-bar {
        background: #1A1F2E;
        border-radius: 8px;
        padding: 1rem;
        margin: 1rem 0;
        border-left: 4px solid #00BFA6;
    }
</style>
""", unsafe_allow_html=True)

# Başlık
st.markdown("""
<div class="main-title">
    <h1>🦴 OsteoVision AI</h1>
</div>
<p class="subtitle">Hemogram-Osteoartrit Korelasyon Analiz Platformu</p>
""", unsafe_allow_html=True)

st.markdown("---")

# Özellik kartları
col1, col2, col3 = st.columns(3)

with col1:
    st.markdown("""
    <div class="feature-card">
        <h3>📊 Hemogram Analizi</h3>
        <p>Hemogram PDF'lerini yükleyin, değerler otomatik olarak çekilsin.
        <strong>~500 klinik indeks</strong> tek tıkla hesaplansın.</p>
    </div>
    """, unsafe_allow_html=True)

with col2:
    st.markdown("""
    <div class="feature-card">
        <h3>🔬 Korelasyon Analizi</h3>
        <p>Kellgren-Lawrence evreleri ile hemogram indeksleri arasındaki
        <strong>Spearman korelasyonu</strong> hesaplayın.</p>
    </div>
    """, unsafe_allow_html=True)

with col3:
    st.markdown("""
    <div class="feature-card">
        <h3>📈 Görselleştirme</h3>
        <p>İnteraktif grafikler ile sonuçları keşfedin.
        <strong>Makaleye hazır</strong> görseller indirin.</p>
    </div>
    """, unsafe_allow_html=True)

st.markdown("---")

# Kullanım adımları
st.subheader("🗺️ Nasıl Kullanılır?")

steps = [
    ("1", "Hemogram Analizi", "Soldaki menüden **📊 Hemogram Analizi** sayfasına gidin. Hemogram PDF'lerini sürükle-bırak ile yükleyin."),
    ("2", "İndeks Hesaplama", "Yüklenen PDF'ler otomatik parse edilir. **~500 klinik indeks** tek tıkla hesaplanır."),
    ("3", "KL Evresi Girişi", "**🔬 Korelasyon** sayfasında her hasta için sağ/sol diz KL evresini girin veya Excel yükleyin."),
    ("4", "Korelasyon & Raporlama", "Spearman korelasyon analizi çalıştırın. Anlamlı indeksleri keşfedin, Excel rapor indirin."),
    ("5", "Görselleştirme", "**📈 Görselleştirme** sayfasında interaktif grafiklerle sonuçları inceleyin."),
]

for num, title, desc in steps:
    st.markdown(f"""
    <div style="display: flex; align-items: flex-start; margin-bottom: 12px;">
        <span class="step-number">{num}</span>
        <div>
            <strong>{title}</strong><br>
            <span style="color: #B0BEC5; font-size: 0.9rem;">{desc}</span>
        </div>
    </div>
    """, unsafe_allow_html=True)

st.markdown("---")

# Durum çubuğu
st.subheader("📋 Mevcut Durum")

col1, col2, col3, col4 = st.columns(4)

with col1:
    n_patients = len(st.session_state.hemogram_data) if st.session_state.hemogram_data is not None else 0
    st.metric("Yüklenen Hasta", n_patients)

with col2:
    n_indices = len(st.session_state.indices_data.columns) if st.session_state.indices_data is not None else 0
    st.metric("Hesaplanan İndeks", n_indices)

with col3:
    n_kl = len(st.session_state.kl_data) if st.session_state.kl_data is not None else 0
    st.metric("KL Verisi", n_kl)

with col4:
    has_corr = "✅" if st.session_state.correlation_results is not None else "❌"
    st.metric("Korelasyon", has_corr)

# Footer
st.markdown("---")
st.markdown("""
<div style="text-align: center; color: #546E7A; font-size: 0.85rem;">
    OsteoVision AI — Hemogram-Osteoartrit Korelasyon Analiz Platformu<br>
    Sağlık Bilimleri Üniversitesi · Ortopedi ve Travmatoloji
</div>
""", unsafe_allow_html=True)
