import re

####################################################
# YASAK SATIRLAR
####################################################

FORBIDDEN_PATTERNS = [

    r"^#+.*$",
    r"^[-]{2,}.*$",
    r"^CHUNK.*$",
    r"^Context.*$",
    r"^CONTEXT.*$",
    r"^Kaynak.*$",
    r"^Soru:?$",
    r"^Kurallar:?$",
    r"^AŞAĞIDAKİ KURALLAR.*$",
    r"^EN ÖNEMLİ KURAL.*$",

    r"^KONU:?$",
    r"^TANIM$",
    r"^NOTLAR$",
    r"^TEMEL KAVRAMLAR$",
    r"^KULLANIM ALANLARI$",
    r"^GEREKLİ TEKNİK BECERİLER$",
    r"^GÖREV VE SORUMLULUKLAR$",
    r"^ÇALIŞMA ALANLARI$",
    r"^KARİYER YOLU$",
    r"^İLGİLİ TEKNOLOJİLER$",

    r"^1\.",
    r"^2\.",
    r"^3\.",
    r"^4\.",
    r"^5\.",
    r"^6\.",
    r"^7\.",
    r"^8\.",
    r"^9\.",
    r"^10\.",
    r"^11\.",
    r"^12\.",
    r"^13\.",
    r"^14\."
]

####################################################
# BAŞLIK LİMİTLERİ
####################################################

SECTION_LIMITS = {

    "🛠 Gerekli Teknik Beceriler": 8,
    "💼 Görev ve Sorumluluklar": 6,
    "🏢 Çalışma Alanları": 5,
    "🚀 Kariyer Tavsiyeleri": 3,
    "🎯 Kullanım Alanları": 5,
    "👨‍💻 Kimler Kullanır?": 5,
    "👨‍💻 Kullanıldığı Meslekler": 5,

}

####################################################
# SATIR TEMİZLE
####################################################

def clean_lines(text):

    cleaned = []

    for line in text.splitlines():

        line = line.rstrip()

        skip = False

        for pattern in FORBIDDEN_PATTERNS:

            if re.search(pattern, line, re.IGNORECASE):
                skip = True
                break

        if skip:
            continue

        lower_line = line.lower()

        blocked_words = [

            "context",
            "chunk",
            "kurallar",
            "türkçe cevap ver",
            "context dışında",
            "kaynak:",
            "dosya:",
            "###"

        ]

        if any(word in lower_line for word in blocked_words):
            continue

        cleaned.append(line)

    return "\n".join(cleaned)

####################################################
# AYNI SATIRI KALDIR
####################################################

def remove_duplicates(text):

    result = []
    seen = set()

    for line in text.splitlines():

        key = line.strip()

        if key == "":
            result.append("")
            continue

        if key in seen:
            continue

        seen.add(key)

        result.append(line)

    return "\n".join(result)

####################################################
# MADDE SAYISI
####################################################

def limit_items(text):

    lines = text.splitlines()

    output = []

    current_limit = None
    counter = 0

    for line in lines:

        stripped = line.strip()

        if stripped in SECTION_LIMITS:

            current_limit = SECTION_LIMITS[stripped]
            counter = 0
            output.append(line)
            continue

        if stripped.startswith((
            "📌",
            "🛠",
            "💼",
            "🏢",
            "🚀",
            "🎯",
            "👨",
            "💡"
        )):

            current_limit = None

        if current_limit:

            if stripped.startswith(("•", "-", "*")):

                counter += 1

                if counter > current_limit:
                    continue

        output.append(line)

    return "\n".join(output)

####################################################
# YARIM CÜMLE TEMİZLE
####################################################

def remove_incomplete_tail(text):

    text = text.rstrip()

    endings = (
        ".",
        "!",
        "?",
        "…"
    )

    if text.endswith(endings):
        return text

    last_dot = max(

        text.rfind("."),
        text.rfind("!"),
        text.rfind("?")

    )

    if last_dot != -1:
        return text[:last_dot + 1]

    return text

####################################################
# BOŞ SATIRLAR
####################################################

def normalize_blank_lines(text):

    return re.sub(
        r"\n{3,}",
        "\n\n",
        text
    ).strip()

####################################################
# VARSAYILAN BAŞLIK EKLE
####################################################

def add_default_title(text, question_type=None):

    if not text.strip():
        return text

    if text.startswith(("📌", "🛠", "💼", "🏢", "🚀", "🎯", "👨", "💡")):
        return text

    if question_type == "career":
        title = "📌 Tanım"

    elif question_type == "technology":
        title = "📌 Tanım"

    elif question_type == "technology_career":
        title = "👨‍💻 Kullanıldığı Meslekler"

    elif question_type == "comparison":
        return text

    else:
        title = "📌 Tanım"

    return f"{title}\n\n{text}"


####################################################
# KARŞILAŞTIRMA TABLOSU DIŞINDAKİ METİNLERİ SİL
####################################################

def keep_only_markdown_table(text):

    lines = text.splitlines()

    table = []

    for line in lines:

        if "|" in line:
            table.append(line)

    if table:
        return "\n".join(table)

    return text

####################################################
# FORMAT TÜRÜ BELİRLE
####################################################

def apply_response_style(text, response_type=None):
    """
    İleride soru tipine göre farklı formatlar uygulanacak.

    Şimdilik hiçbir değişiklik yapmadan
    metni olduğu gibi döndürür.
    """

    return text

####################################################
# FORMATTER
####################################################

def format_response(text, question_type=None):

    if not text:
        return ""

    # Comparison soruları
    if question_type == "comparison":
        return keep_only_markdown_table(text)

    text = clean_lines(text)
    text = remove_duplicates(text)
    text = limit_items(text)
    text = add_default_title(text, question_type)
    text = remove_incomplete_tail(text)
    text = normalize_blank_lines(text)

    return text