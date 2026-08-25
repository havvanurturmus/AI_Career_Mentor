import re


FALLBACK_TEXT = "Bulunmamaktadır."


def normalize_text(text):
    """
    Karşılaştırma doğrulaması için metni normalize eder.
    """

    text = text.lower()

    text = text.replace("ı", "i")
    text = text.replace("ğ", "g")
    text = text.replace("ü", "u")
    text = text.replace("ş", "s")
    text = text.replace("ö", "o")
    text = text.replace("ç", "c")

    text = re.sub(r"\s+", " ", text)

    return text.strip()


def get_source_text(parsed_context):
    """
    İlk iki Context kaynağını alır.
    """

    files = list(parsed_context.keys())

    if len(files) < 2:
        return None, None

    first_context = str(parsed_context[files[0]])
    second_context = str(parsed_context[files[1]])

    return first_context, second_context


def cell_supported(cell, source_context):
    """
    LLM tarafından üretilen hücrenin Context tarafından
    desteklenip desteklenmediğini kontrol eder.

    Birebir cümle eşleşmesi yerine hücredeki anlamlı
    kelimelerin Context içerisinde bulunmasını kontrol eder.
    """

    cell = cell.strip()

    if not cell:
        return False

    if cell == FALLBACK_TEXT:
        return True

    normalized_cell = normalize_text(cell)
    normalized_context = normalize_text(source_context)

    # Önce birebir eşleşmeyi dene.
    if normalized_cell in normalized_context:
        return True

    # Anlamlı kelimeleri çıkar.
    words = re.findall(
        r"[a-zA-Z0-9ğüşöçıİĞÜŞÖÇ]+",
        normalized_cell
    )

    # Çok kısa / genel kelimeleri çıkar.
    stop_words = {
        "ve",
        "ile",
        "bir",
        "bu",
        "için",
        "olan",
        "olarak",
        "the",
        "and",
        "of"
    }

    meaningful_words = [
        word
        for word in words
        if len(word) >= 3
        and word not in stop_words
    ]

    if not meaningful_words:
        return False

    supported_count = 0

    for word in meaningful_words:

        if word in normalized_context:
            supported_count += 1

    support_ratio = (
        supported_count / len(meaningful_words)
    )

    return support_ratio >= 0.50


def validate_comparison_response(response, parsed_context):
    """
    LLM tarafından oluşturulan karşılaştırma tablosunu doğrular.

    Geçerliyse True
    Geçersizse False döndürür.

    DEBUG:
    Hangi satırın doğrulamadan geçmediğini terminalde gösterir.
    """

    if not response or not response.strip():
        print("VALIDATOR DEBUG: LLM cevabı boş.")
        return False

    first_context, second_context = get_source_text(
        parsed_context
    )

    if not first_context or not second_context:
        print("VALIDATOR DEBUG: İki Context bulunamadı.")
        return False

    lines = response.splitlines()

    table_rows = []

    for line in lines:

        if "|" not in line:
            continue

        stripped = line.strip()

        if stripped.startswith("|---") or stripped.startswith("| ---"):
            continue

        parts = [
            part.strip()
            for part in stripped.strip("|").split("|")
        ]

        if len(parts) == 3:
            table_rows.append(parts)

    if len(table_rows) < 2:
        print("VALIDATOR DEBUG: Yeterli tablo satırı bulunamadı.")
        return False

    # Header
    header = table_rows[0]

    if header[0] != "Özellik":
        print(
            f"VALIDATOR DEBUG: Header hatalı: {header[0]}"
        )
        return False

    # Veri satırlarını kontrol et
    for row in table_rows[1:]:

        feature = row[0]
        first_cell = row[1]
        second_cell = row[2]

        if not feature:
            print("VALIDATOR DEBUG: Özellik boş.")
            return False

        # Birinci taraf
        if not cell_supported(
            first_cell,
            first_context
        ):
            print("\nVALIDATOR DEBUG: BİRİNCİ TARAF BAŞARISIZ")
            print("Özellik:", feature)
            print("Hücre:", first_cell)
            print()
            return False

        # İkinci taraf
        if not cell_supported(
            second_cell,
            second_context
        ):
            print("\nVALIDATOR DEBUG: İKİNCİ TARAF BAŞARISIZ")
            print("Özellik:", feature)
            print("Hücre:", second_cell)
            print()
            return False

    print("VALIDATOR DEBUG: BAŞARILI")
    return True