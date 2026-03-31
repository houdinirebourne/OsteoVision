# 🦴 OsteoVision AI

Hemogram-Osteoartrit Korelasyon Analiz Platformu

## Amaç
Hemogram (kan tahlili) sonuçlarından hesaplanan ~500 klinik indeks ile diz osteoartrit (Kellgren-Lawrence) evreleri arasındaki korelasyonu analiz eden Streamlit uygulaması.

## Özellikler
- 📊 **Hemogram PDF Parse** — PDF'den otomatik hemogram değeri çıkarma
- 🧮 **500 İndeks Hesaplama** — 17 temel parametreden oran, çarpım ve üçlü kombinasyonlar
- 🔬 **Korelasyon Analizi** — Spearman korelasyon + Bonferroni/FDR düzeltmesi
- 📈 **İnteraktif Grafikler** — Volcano plot, heatmap, scatter, box plot
- 📥 **Excel Rapor** — Makaleye hazır sonuçlar

## Kurulum

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Kullanım
1. Hemogram PDF'lerini yükle
2. ~500 indeks otomatik hesaplansın
3. KL evrelerini gir (manuel veya Excel)
4. Korelasyon analizi çalıştır
5. Sonuçları görselleştir + Excel indir

## Teknolojiler
Python, Streamlit, Pandas, SciPy, Plotly, pdfplumber
