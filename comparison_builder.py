import re


####################################################
# SABİTLER
####################################################

MISSING_VALUE = "Bulunmamaktadır."


####################################################
# YARDIMCI FONKSİYONLAR
####################################################

def normalize_text(text):
    """
    Karşılaştırma sırasında başlık ve metinlerin
    karşılaştırılmasını kolaylaştırır.
    """

    if text is None:
        return ""

    return re.sub(
        r"\s+",
        " ",
        str(text)
    ).strip().lower()


def clean_value(value):
    """
    Context'ten gelen değeri Markdown tablosuna
    uygun kısa ve temiz bir metne dönüştürür.
    """

    if value is None:
        return MISSING_VALUE

    if isinstance(value, list):
        values = []

        for item in value:
            if item is None:
                continue

            item = str(item).strip()

            if item:
                values.append(item)

        if not values:
            return MISSING_VALUE

        # Alt satıra geçmek (br) yerine maddeleri virgülle yan yana diziyoruz.
        return ", ".join(values)

    value = str(value).strip()

    if not value:
       return MISSING_VALUE

    # Markdown tablosunu bozmaması için satır sonlarını boşluk ile değiştiriyoruz.
    value = re.sub(r"\r\n|\r|\n", " ", value)

    return value


def flatten_context_sections(file_context):
    """
    Bir dosyanın parsed_context içindeki tüm bölümlerini
    tek bir sözlük halinde döndürür.

    Örnek:

    {
        "TANIM": "...",
        "GÖREV VE SORUMLULUKLAR": [...],
        "KULLANIM ALANLARI": [...]
    }
    """

    if not isinstance(file_context, dict):
        return {}

    sections = {}

    for section_name, section_value in file_context.items():

        if section_name is None:
            continue

        section_name = str(section_name).strip()

        if not section_name:
            continue

        sections[section_name] = section_value

    return sections


def find_common_section_name(section_names, target_name):
    """
    Başlıkların birebir aynı olup olmadığını kontrol eder.
    Case-insensitive karşılaştırma yapılır.
    """

    normalized_target = normalize_text(target_name)

    for name in section_names:

        if normalize_text(name) == normalized_target:
            return name

    return None


def get_section_value(file_context, section_name):
    """
    İlgili dosyada verilen başlığın değerini bulur.
    """

    sections = flatten_context_sections(file_context)

    actual_name = find_common_section_name(
        sections.keys(),
        section_name
    )

    if actual_name is None:
        return None

    return sections[actual_name]


def section_to_text(value):
    """
    Liste veya metin şeklindeki Context bilgisini
    karşılaştırılabilir metne dönüştürür.
    """

    if value is None:
        return ""

    if isinstance(value, list):

        parts = []

        for item in value:

            item = str(item).strip()

            if item:
                parts.append(item)

        return " ".join(parts)

    return str(value).strip()


####################################################
# BÖLÜM EŞLEŞTİRME
####################################################

def get_all_section_names(first_context, second_context):
    """
    Her iki tarafın parsed_context içindeki TÜM başlıklarını
    Context'teki sıralamayı koruyarak toplar.

    Aynı başlık iki tarafta da varsa yalnızca bir kez eklenir.
    """

    first_sections = flatten_context_sections(first_context)
    second_sections = flatten_context_sections(second_context)

    section_names = []

    # Önce birinci dosyanın başlıkları
    for name in first_sections.keys():

        normalized = normalize_text(name)

        if not normalized:
            continue

        already_exists = any(
            normalize_text(existing) == normalized
            for existing in section_names
        )

        if not already_exists:
            section_names.append(name)

    # Daha sonra ikinci dosyada olup birincide olmayan başlıklar
    for name in second_sections.keys():

        normalized = normalize_text(name)

        if not normalized:
            continue

        already_exists = any(
            normalize_text(existing) == normalized
            for existing in section_names
        )

        if not already_exists:
            section_names.append(name)

    return section_names


####################################################
# DOSYA ADLARINDAN GÖRÜNÜR İSİM
####################################################

def get_display_name(filename):
    """
    Dosya adından karşılaştırma tablosunda kullanılacak
    taraf adını oluşturur.

    Örneğin:
    backend_developer.txt -> Backend Developer
    sql.txt -> SQL
    """

    filename = str(filename)

    filename = filename.rsplit("/", 1)[-1]
    filename = filename.rsplit("\\", 1)[-1]

    if filename.lower().endswith(".txt"):
        filename = filename[:-4]

    filename = filename.replace("_", " ").strip()

    # SQL gibi tamamı büyük/küçük harf hassasiyeti olan
    # bilinen kısa isimleri koru.
    if filename.lower() == "sql":
        return "SQL"

    if filename.lower() == "python":
        return "Python"

    if filename.lower() == "git":
        return "Git"

    if filename.lower() == "docker":
        return "Docker"

    if filename.lower() == "linux":
        return "Linux"

    return filename.title()


####################################################
# CONTEXT DOSYALARINI BELİRLE
####################################################

def get_two_contexts(parsed_context):
    """
    comparison_builder'ın iki taraflı çalışmasını sağlar.

    parsed_context yapısı:

    {
        "backend_developer.txt": {...},
        "sql.txt": {...}
    }
    """

    if not isinstance(parsed_context, dict):
        return None, None

    files = list(parsed_context.keys())

    if len(files) < 2:
        return None, None

    first_file = files[0]
    second_file = files[1]

    return (
        parsed_context[first_file],
        parsed_context[second_file]
    )


####################################################
# TABLO SATIRI
####################################################

def build_table_row(section_name, first_value, second_value):
    """
    Tek bir Markdown tablo satırı oluşturur.
    """

    first_text = clean_value(first_value)
    second_text = clean_value(second_value)

    # Markdown tablosunu bozmaması için | karakterini temizle.
    first_text = first_text.replace("|", "/")
    second_text = second_text.replace("|", "/")

    section_name = str(section_name).strip()
    section_name = section_name.replace("|", "/")

    return (
        f"| {section_name} | "
        f"{first_text} | "
        f"{second_text} |"
    )


####################################################
# ANA COMPARISON BUILDER
####################################################

def build_comparison_table(parsed_context):
    """
    parsed_context içindeki iki tarafı deterministik olarak
    karşılaştırır.

    ÖNEMLİ:
    - LLM kullanılmaz.
    - Genel bilgi kullanılmaz.
    - Tahmin yapılmaz.
    - Context dışından bilgi eklenmez.
    - Her iki dosyanın tüm bölümleri taranır.
    - Bir tarafın bölümü yoksa 'Bulunmamaktadır.' yazılır.
    """

    first_context, second_context = get_two_contexts(
        parsed_context
    )

    if first_context is None or second_context is None:
        return "Bu bilgi belgelerde bulunmamaktadır."

    files = list(parsed_context.keys())

    first_file = files[0]
    second_file = files[1]

    first_name = get_display_name(first_file)
    second_name = get_display_name(second_file)

    section_names = get_all_section_names(
        first_context,
        second_context
    )

    if not section_names:
        return "Bu bilgi belgelerde bulunmamaktadır."

    lines = []

    ####################################################
    # TABLO BAŞLIĞI
    ####################################################

    lines.append(
        f"| Özellik | {first_name} | {second_name} |"
    )

    lines.append(
        "| --- | --- | --- |"
    )

    ####################################################
    # TÜM BÖLÜMLERİ TARA
    ####################################################

    for section_name in section_names:

        first_value = get_section_value(
            first_context,
            section_name
        )

        second_value = get_section_value(
            second_context,
            section_name
        )

        # İki tarafta da bilgi yoksa satır oluşturma.
        if first_value is None and second_value is None:
            continue

        # Bir tarafın bilgisi yoksa açıkça belirt.
        if first_value is None:
            first_value = MISSING_VALUE

        if second_value is None:
            second_value = MISSING_VALUE

        row = build_table_row(
            section_name,
            first_value,
            second_value
        )

        lines.append(row)

    ####################################################
    # SON KONTROL
    ####################################################

    if len(lines) <= 2:
        return "Bu bilgi belgelerde bulunmamaktadır."

    return "\n".join(lines)