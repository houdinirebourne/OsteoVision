"""
OsteoVision — 500 İndeks Tanım Motoru
17 temel hemogram parametresinden ~500 klinik indeks üretir.

Kategori 1: Temel parametreler (17)
Kategori 2: İkili oranlar A/B (~240)
Kategori 3: İkili çarpımlar A×B (~120)
Kategori 4: Üçlü kombinasyonlar (A×B)/C (~125)

Toplam: ~500 indeks
"""

from typing import List, Dict, Tuple
from itertools import permutations, combinations
from core.normalizer import STANDARD_PARAMETERS, PARAMETER_DESCRIPTIONS

# ─────────────────────────────────────────────────
# Kategori 1: Temel Parametreler (17 adet)
# ─────────────────────────────────────────────────

BASE_INDICES = [
    {
        "name": param,
        "category": "Temel Parametre",
        "formula_display": param,
        "params": [param],
        "formula_type": "base",
    }
    for param in STANDARD_PARAMETERS
]


# ─────────────────────────────────────────────────
# Kategori 2: İkili Oranlar — A / B (~240 adet)
# ─────────────────────────────────────────────────

# Bilinen klinik indeksler (özel isimler)
KNOWN_RATIOS = {
    ("Neutrophil", "Lymphocyte"): "NLR",
    ("Platelet", "Lymphocyte"): "PLR",
    ("Monocyte", "Lymphocyte"): "MLR",
    ("Eosinophil", "Lymphocyte"): "ELR",
    ("Basophil", "Lymphocyte"): "BLR",
    ("Neutrophil", "Monocyte"): "NMR",
    ("Platelet", "Monocyte"): "PMR",
    ("Lymphocyte", "Monocyte"): "LMR",
    ("Neutrophil", "Platelet"): "NPR",
    ("Lymphocyte", "Platelet"): "LPR",
    ("Hemoglobin", "RBC"): "Hb/RBC",
    ("RDW", "Platelet"): "RPR",
    ("MPV", "Platelet"): "MPR",
    ("PDW", "Platelet"): "PPR",
    ("RDW", "RBC"): "RDW/RBC",
    ("MCV", "RBC"): "MCV/RBC",
}

# dNLR özel formülü: Neutrophil / (WBC - Neutrophil)
SPECIAL_RATIOS = [
    {
        "name": "dNLR",
        "category": "İkili Oran (Özel)",
        "formula_display": "Neutrophil / (WBC - Neutrophil)",
        "params": ["Neutrophil", "WBC"],
        "formula_type": "special_dnlr",
    },
]


def _generate_ratio_indices() -> List[Dict]:
    """17 parametreden tüm mantıklı A/B oranlarını üret."""
    indices = []

    # Anlamsız oranları filtrele (aynı parametre, veya çok benzer parametreler)
    skip_pairs = {
        # Kendisiyle bölme
        (p, p) for p in STANDARD_PARAMETERS
    }
    # Yüzde ile mutlak değer karışmasını engelle (ikisi de ayrı parametre değil)
    # Ama biz zaten yüzdeleri standart 17'ye dahil etmiyoruz

    for a, b in permutations(STANDARD_PARAMETERS, 2):
        if (a, b) in skip_pairs:
            continue

        # Bilinen ismi varsa onu kullan
        if (a, b) in KNOWN_RATIOS:
            name = KNOWN_RATIOS[(a, b)]
        else:
            name = f"{a}/{b}"

        indices.append({
            "name": name,
            "category": "İkili Oran",
            "formula_display": f"{a} / {b}",
            "params": [a, b],
            "formula_type": "ratio",
            "numerator": a,
            "denominator": b,
        })

    return indices


# ─────────────────────────────────────────────────
# Kategori 3: İkili Çarpımlar — A × B (~120 adet)
# ─────────────────────────────────────────────────

KNOWN_PRODUCTS = {
    ("Neutrophil", "Platelet"): "Neutrophil×Platelet",
    ("WBC", "MPV"): "WBC×MPV",
    ("Monocyte", "Platelet"): "Monocyte×Platelet",
    ("RDW", "MPV"): "RDW×MPV",
    ("Lymphocyte", "Platelet"): "Lymphocyte×Platelet",
    ("WBC", "RDW"): "WBC×RDW",
    ("Neutrophil", "MPV"): "Neutrophil×MPV",
}


def _generate_product_indices() -> List[Dict]:
    """17 parametreden tüm mantıklı A×B çarpımlarını üret."""
    indices = []

    for a, b in combinations(STANDARD_PARAMETERS, 2):
        # Bilinen ismi varsa onu kullan
        if (a, b) in KNOWN_PRODUCTS:
            name = KNOWN_PRODUCTS[(a, b)]
        elif (b, a) in KNOWN_PRODUCTS:
            name = KNOWN_PRODUCTS[(b, a)]
        else:
            name = f"{a}×{b}"

        indices.append({
            "name": name,
            "category": "İkili Çarpım",
            "formula_display": f"{a} × {b}",
            "params": [a, b],
            "formula_type": "product",
            "factor_a": a,
            "factor_b": b,
        })

    return indices


# ─────────────────────────────────────────────────
# Kategori 4: Üçlü Kombinasyonlar — (A × B) / C (~125 adet)
# ─────────────────────────────────────────────────

# Bilinen klinik indeksler
KNOWN_TRIPLE = {
    ("Neutrophil", "Platelet", "Lymphocyte"): "SII",       # Systemic Immune-Inflammation Index
    ("Neutrophil", "Monocyte", "Lymphocyte"): "SIRI",      # Systemic Inflammation Response Index
    ("Neutrophil", "Platelet", "Monocyte"): "AISI_v1",     # Aggregate Index variant
    ("Neutrophil", "Monocyte", "Platelet"): "NMP_index",
    ("Platelet", "MPV", "Lymphocyte"): "PMI",              # Platelet Mass Index / Lymphocyte
    ("WBC", "Platelet", "Lymphocyte"): "WPL_index",
    ("Neutrophil", "RDW", "Lymphocyte"): "NRL_index",
    ("Monocyte", "Platelet", "Lymphocyte"): "MPL_index",
}

# AISI özel formülü: (Neutrophil × Monocyte × Platelet) / Lymphocyte
SPECIAL_TRIPLE = [
    {
        "name": "AISI",
        "category": "Üçlü Kombinasyon (Özel)",
        "formula_display": "(Neutrophil × Monocyte × Platelet) / Lymphocyte",
        "params": ["Neutrophil", "Monocyte", "Platelet", "Lymphocyte"],
        "formula_type": "special_aisi",
    },
    {
        "name": "PNI",
        "category": "Üçlü Kombinasyon (Özel)",
        "formula_display": "10 × Hemoglobin + 0.005 × Lymphocyte",
        "params": ["Hemoglobin", "Lymphocyte"],
        "formula_type": "special_pni",
    },
]


def _generate_triple_indices() -> List[Dict]:
    """
    Üçlü kombinasyonlar: (A × B) / C
    Klinik olarak en anlamlı olanları üret.
    """
    indices = []
    seen_names = set()

    # Hücresel parametreler (üçlü kombinasyonlar için en anlamlı olanlar)
    cellular = ["WBC", "Neutrophil", "Lymphocyte", "Monocyte", "Eosinophil",
                "Basophil", "Platelet"]
    others = ["RBC", "Hemoglobin", "Hematocrit", "MCV", "MCH", "MCHC",
              "RDW", "MPV", "PDW", "PCT"]

    # Hücresel × Hücresel / Hücresel
    for a, b in combinations(cellular, 2):
        for c in cellular:
            if c == a or c == b:
                continue

            key = (a, b, c)
            if key in KNOWN_TRIPLE:
                name = KNOWN_TRIPLE[key]
            else:
                name = f"({a}×{b})/{c}"

            if name not in seen_names:
                seen_names.add(name)
                indices.append({
                    "name": name,
                    "category": "Üçlü Kombinasyon",
                    "formula_display": f"({a} × {b}) / {c}",
                    "params": [a, b, c],
                    "formula_type": "triple",
                    "factor_a": a,
                    "factor_b": b,
                    "divisor": c,
                })

    # Hücresel × Diğer / Hücresel (en önemli olanlar)
    key_others = ["RDW", "MPV", "PDW", "Hemoglobin"]
    for a in cellular:
        for b in key_others:
            for c in cellular:
                if c == a or b == a or b == c:
                    continue

                name = f"({a}×{b})/{c}"
                if name not in seen_names:
                    seen_names.add(name)
                    indices.append({
                        "name": name,
                        "category": "Üçlü Kombinasyon",
                        "formula_display": f"({a} × {b}) / {c}",
                        "params": [a, b, c],
                        "formula_type": "triple",
                        "factor_a": a,
                        "factor_b": b,
                        "divisor": c,
                    })

            # Limit: toplam ~125 üçlü yeterli
            if len(indices) >= 130:
                break
        if len(indices) >= 130:
            break

    return indices


# ─────────────────────────────────────────────────
# Ana fonksiyon: Tüm indeksleri üret
# ─────────────────────────────────────────────────

def get_all_index_definitions() -> List[Dict]:
    """
    Tüm ~500 indeks tanımını döndür.

    Returns:
        List of dicts, her biri:
        - name: İndeks adı
        - category: Kategori (Temel, İkili Oran, İkili Çarpım, Üçlü)
        - formula_display: Gösterim formülü
        - params: Gereken parametreler
        - formula_type: Hesaplama tipi
    """
    all_indices = []

    # Kategori 1: Temel
    all_indices.extend(BASE_INDICES)

    # Kategori 2: İkili oranlar + özel oranlar
    all_indices.extend(_generate_ratio_indices())
    all_indices.extend(SPECIAL_RATIOS)

    # Kategori 3: İkili çarpımlar
    all_indices.extend(_generate_product_indices())

    # Kategori 4: Üçlü kombinasyonlar + özel üçlüler
    all_indices.extend(_generate_triple_indices())
    all_indices.extend(SPECIAL_TRIPLE)

    return all_indices


def get_index_summary() -> Dict[str, int]:
    """Her kategorideki indeks sayısını döndür."""
    all_indices = get_all_index_definitions()

    summary = {}
    for idx in all_indices:
        cat = idx["category"]
        summary[cat] = summary.get(cat, 0) + 1

    summary["TOPLAM"] = len(all_indices)
    return summary
