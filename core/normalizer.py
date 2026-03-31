"""
OsteoVision — Parametre Normalizer
Hemogram parametre isimlerini standart formata dönüştürür.
Farklı hastane formatlarındaki Türkçe/İngilizce isimleri eşler.
"""

from typing import Dict, Optional

# Standart 17 parametre — tüm indeks hesaplamaları bunlar üzerinden yapılır
STANDARD_PARAMETERS = [
    "WBC",
    "Neutrophil",
    "Lymphocyte",
    "Monocyte",
    "Eosinophil",
    "Basophil",
    "RBC",
    "Hemoglobin",
    "Hematocrit",
    "MCV",
    "MCH",
    "MCHC",
    "RDW",
    "Platelet",
    "MPV",
    "PDW",
    "PCT",
]

# Türkçe açıklamalar
PARAMETER_DESCRIPTIONS = {
    "WBC": "Beyaz kan hücresi (toplam)",
    "Neutrophil": "Nötrofil sayısı",
    "Lymphocyte": "Lenfosit sayısı",
    "Monocyte": "Monosit sayısı",
    "Eosinophil": "Eozinofil sayısı",
    "Basophil": "Bazofil sayısı",
    "RBC": "Kırmızı kan hücresi",
    "Hemoglobin": "Hemoglobin",
    "Hematocrit": "Hematokrit",
    "MCV": "Ortalama eritrosit hacmi",
    "MCH": "Ortalama eritrosit hemoglobini",
    "MCHC": "Ort. eritrosit hemoglobin konsantrasyonu",
    "RDW": "Kırmızı hücre dağılım genişliği",
    "Platelet": "Trombosit sayısı",
    "MPV": "Ortalama trombosit hacmi",
    "PDW": "Trombosit dağılım genişliği",
    "PCT": "Plateletcrit",
}

# Birim bilgileri
PARAMETER_UNITS = {
    "WBC": "10³/mm³",
    "Neutrophil": "10³/mm³",
    "Lymphocyte": "10³/mm³",
    "Monocyte": "10³/mm³",
    "Eosinophil": "10³/mm³",
    "Basophil": "10³/mm³",
    "RBC": "10⁶/mm³",
    "Hemoglobin": "g/dL",
    "Hematocrit": "%",
    "MCV": "fL",
    "MCH": "pg",
    "MCHC": "g/dL",
    "RDW": "%",
    "Platelet": "10³/mm³",
    "MPV": "fL",
    "PDW": "",
    "PCT": "%",
}

# Tüm olası isim eşleştirmeleri (büyük/küçük harf duyarsız aranacak)
ALIAS_MAP: Dict[str, str] = {
    # WBC
    "wbc": "WBC",
    "beyaz küre": "WBC",
    "beyaz kan hücresi": "WBC",
    "lökosit": "WBC",
    "leukocyte": "WBC",
    "white blood cell": "WBC",
    # Neutrophil
    "neutrophil": "Neutrophil",
    "neut": "Neutrophil",
    "neu": "Neutrophil",
    "nötrofil": "Neutrophil",
    "neutrofil": "Neutrophil",
    # Lymphocyte
    "lymphocyte": "Lymphocyte",
    "lym": "Lymphocyte",
    "lymp": "Lymphocyte",
    "lenfosit": "Lymphocyte",
    # Monocyte
    "monocyte": "Monocyte",
    "mon": "Monocyte",
    "mono": "Monocyte",
    "monosit": "Monocyte",
    # Eosinophil
    "eosinophil": "Eosinophil",
    "eos": "Eosinophil",
    "eozinofil": "Eosinophil",
    # Basophil
    "basophil": "Basophil",
    "baso": "Basophil",
    "bazofil": "Basophil",
    # RBC
    "rbc": "RBC",
    "kırmızı küre": "RBC",
    "eritrosit": "RBC",
    "red blood cell": "RBC",
    # Hemoglobin
    "hemoglobin": "Hemoglobin",
    "hgb": "Hemoglobin",
    "hb": "Hemoglobin",
    # Hematocrit
    "hematocrit": "Hematocrit",
    "hct": "Hematocrit",
    "hematokrit": "Hematocrit",
    # MCV
    "mcv": "MCV",
    "ortalama eritrosit hacmi": "MCV",
    # MCH
    "mch": "MCH",
    # MCHC
    "mchc": "MCHC",
    # RDW
    "rdw": "RDW",
    "rdw-sw": "RDW",
    "rdw-cv": "RDW",
    # Platelet
    "platelet": "Platelet",
    "plt": "Platelet",
    "trombosit": "Platelet",
    # MPV
    "mpv": "MPV",
    # PDW
    "pdw": "PDW",
    # PCT
    "pct": "PCT",
    "plateletcrit": "PCT",
}


def normalize_parameter_name(raw_name: str) -> Optional[str]:
    """
    Ham parametre ismini standart isme dönüştür.

    Args:
        raw_name: PDF'den gelen ham parametre ismi

    Returns:
        Standart parametre ismi veya None
    """
    if not raw_name:
        return None

    cleaned = raw_name.strip().lower()

    # Doğrudan standart isimler (case-insensitive)
    for std in STANDARD_PARAMETERS:
        if cleaned == std.lower():
            return std

    # Alias eşleştirme
    if cleaned in ALIAS_MAP:
        return ALIAS_MAP[cleaned]

    return None


def get_missing_parameters(values: Dict[str, float]) -> list:
    """Eksik standart parametreleri döndür."""
    return [p for p in STANDARD_PARAMETERS if p not in values]


def get_available_parameters(values: Dict[str, float]) -> list:
    """Mevcut standart parametreleri döndür."""
    return [p for p in STANDARD_PARAMETERS if p in values]


def validate_hemogram(values: Dict[str, float]) -> Dict[str, str]:
    """
    Hemogram değerlerini fizyolojik sınırlara göre kontrol et.
    Çok aşırı değerler parse hatası olabilir.
    """
    warnings = {}

    # Kabul edilebilir fizyolojik aralıklar (çok geniş tutulmuş)
    physiological_limits = {
        "WBC": (0.1, 200),
        "Neutrophil": (0.01, 150),
        "Lymphocyte": (0.01, 100),
        "Monocyte": (0.0, 50),
        "Eosinophil": (0.0, 30),
        "Basophil": (0.0, 10),
        "RBC": (0.5, 15),
        "Hemoglobin": (1, 30),
        "Hematocrit": (5, 75),
        "MCV": (30, 160),
        "MCH": (10, 60),
        "MCHC": (20, 45),
        "RDW": (5, 35),
        "Platelet": (1, 2000),
        "MPV": (3, 20),
        "PDW": (0, 100),
        "PCT": (0, 5),
    }

    for param, value in values.items():
        if param in physiological_limits:
            low, high = physiological_limits[param]
            if value < low or value > high:
                warnings[param] = (
                    f"{param} = {value} fizyolojik sınırlar dışında "
                    f"({low}-{high}). Parse hatası olabilir."
                )

    return warnings
