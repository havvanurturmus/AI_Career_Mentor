import re

SECTION_HEADERS = [

    "TANIM",

    "TEMEL KAVRAMLAR",

    "KULLANIM ALANLARI",

    "İLGİLİ MESLEKLER",

    "İLGİLİ TEKNOLOJİLER",

    "YAYGIN VERİTABANI SİSTEMLERİ",

    "GÖREV VE SORUMLULUKLAR",

    "ÇALIŞMA ALANLARI",

    "KARİYER YOLU",

    "KULLANILAN TEKNOLOJİLER",

    "GEREKLİ TEKNİK BECERİLER",

    "NOTLAR"
]

LIST_SECTIONS = {

    "İLGİLİ MESLEKLER",

    "İLGİLİ TEKNOLOJİLER",

    "GEREKLİ TEKNİK BECERİLER",

    "GÖREV VE SORUMLULUKLAR",

    "ÇALIŞMA ALANLARI"

}

####################################################
# BÖLÜM METNİNİ TEMİZLE
####################################################

def clean_section_lines(lines):

    cleaned = []
    seen = set()

    broken_suffixes = (
        "Pand",
        "Admi",
        "Analys",
        "şirk",
        "ihtiyaçların",
        "Veri Gör",
        "Inte"
    )

    for line in lines:

        line = line.strip()

        if not line:
            continue

        # Ayırıcı çizgileri kaldır
        if line == "--------------------------------------------------":
            continue

        # OCR kırıkları
        if any(line.endswith(suffix) for suffix in broken_suffixes):
            continue

        # Küçük harfle başlayan kırık satırlar
        if line and line[0].islower():
            continue

        # Aynı satırı iki kez ekleme
        if line in seen:
            continue

        seen.add(line)
        cleaned.append(line)

    return cleaned

def split_context_by_file(context):
    """
    Context'i dosya bazında ayırır.

    Örnek çıktı:

    {
        "python.txt": "...",
        "sql.txt": "..."
    }
    """

    files = {}

    current_file = None
    buffer = []

    for line in context.splitlines():

        line = line.strip()
        line = line.lstrip("•").strip()

        ####################################################
        # Eski format: ### python.txt
        ####################################################

        if line.startswith("### "):

            if current_file is not None:
               files[current_file] = "\n".join(buffer).strip()

            current_file = line.replace("### ", "").strip()

            buffer = []

            continue

        ####################################################
        # Yeni format: Kaynak: python.txt
        ####################################################

        if line.startswith("Kaynak:"):

            if current_file is not None:
                files[current_file] = "\n".join(buffer).strip()

            current_file = line.replace("Kaynak:", "").strip()

            buffer = []

            continue

        if current_file is not None:
            buffer.append(line)

    if current_file is not None:
        files[current_file] = "\n".join(buffer).strip()

    return files

def parse_sections(file_text):

    sections = {}

    current_section = None

    buffer = []

    for line in file_text.splitlines():

        line = line.strip()

        if not line:
            continue

        if line.startswith("KONU:"):
            sections["KONU"] = line.replace("KONU:", "", 1).strip()
            continue

        if line in SECTION_HEADERS:

            # Önce bir önceki bölümü kaydet
            if current_section is not None:
                cleaned = clean_section_lines(buffer)

                if current_section in LIST_SECTIONS:
                    sections[current_section] = [
                        item.strip("• ").strip()
                        for item in cleaned
                        if item.strip()
                    ]
                else:
                    sections[current_section] = "\n".join(cleaned)

            # Yeni bölüme geç
            current_section = line
            buffer = []

            continue

        # Bölüm içeriğini buffer'a ekle
        if current_section is not None:
            buffer.append(line)

    # Döngü bittikten sonra son bölümü kaydet
    if current_section is not None:
        cleaned = clean_section_lines(buffer)

        if current_section in LIST_SECTIONS:
            sections[current_section] = [
                item.strip("• ").strip()
                for item in cleaned
                if item.strip()
            ]
        else:
           sections[current_section] = "\n".join(cleaned)

    return sections       

def parse_context(context):
    """
    Tüm Context'i yapılandırılmış sözlüğe dönüştürür.

    Örnek çıktı:

    {
        "python.txt": {
            "TANIM": "...",
            "KULLANIM ALANLARI": "...",
            "İLGİLİ MESLEKLER": "..."
        },
        "sql.txt": {
            "TANIM": "...",
            "KULLANIM ALANLARI": "...",
            "İLGİLİ MESLEKLER": "..."
        }
    }
    """

    files = split_context_by_file(context)

    parsed = {}

    for file_name, file_text in files.items():

        parsed[file_name] = parse_sections(file_text)

    return parsed

       

