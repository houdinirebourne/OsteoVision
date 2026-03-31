"""
OsteoVision — Sayfa 4: KL Sınıflandırma (Yakında)
Röntgen görüntülerinden otomatik KL evrelendirmesi — gelecek sürüm.
"""

import streamlit as st

st.set_page_config(page_title="KL Sınıflandırma — OsteoVision", page_icon="🦴", layout="wide")

st.markdown("""
<h1 style="background: linear-gradient(135deg, #00BFA6, #7C4DFF);
    -webkit-background-clip: text; -webkit-text-fill-color: transparent;">
    🦴 KL Sınıflandırma (AI)
</h1>
""", unsafe_allow_html=True)

st.markdown("---")

st.markdown("""
<div style="text-align: center; padding: 4rem 2rem;">
    <div style="font-size: 5rem; margin-bottom: 1rem;">🚧</div>
    <h2 style="color: #00BFA6;">Yakında!</h2>
    <p style="color: #78909C; font-size: 1.1rem; max-width: 600px; margin: 0 auto;">
        Bu modül, diz röntgen görüntülerinden
        <strong>Kellgren-Lawrence evrelemesini otomatik</strong> olarak yapacak
        bir derin öğrenme modeli içerecektir.
    </p>
    <br>
    <div style="background: #1A1F2E; border-radius: 12px; padding: 2rem;
                max-width: 500px; margin: 0 auto; border: 1px solid #2A3040;">
        <h4 style="color: #E0E0E0;">Planlanan Özellikler</h4>
        <ul style="text-align: left; color: #B0BEC5;">
            <li>🖼️ Röntgen görüntüsü yükleme</li>
            <li>🎯 Otomatik diz bölgesi tespiti (Object Detection)</li>
            <li>📊 KL evresi tahmini (0-4)</li>
            <li>🔥 Grad-CAM ile karar açıklaması</li>
            <li>📋 Toplu röntgen analizi</li>
        </ul>
    </div>
</div>
""", unsafe_allow_html=True)
