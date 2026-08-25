import hashlib
import math
import os
import pickle

from openai import BadRequestError

from config import (
    client,
    EMBEDDING_MODEL,
    MIN_SCORE,
    SUPPORT_GAP,
    TOP_K,
)

####################################################
# DOSYA YOLLARI
####################################################

DATA_FOLDER = "career_data"
CACHE_FILE = "embeddings.pkl"

####################################################
# COSINE SIMILARITY
####################################################

def cosine_similarity(vec1, vec2):
    """
    İki embedding arasındaki cosine similarity değerini hesaplar.
    """

    dot_product = sum(a * b for a, b in zip(vec1, vec2))

    norm1 = math.sqrt(sum(a * a for a in vec1))
    norm2 = math.sqrt(sum(b * b for b in vec2))

    if norm1 == 0 or norm2 == 0:
        return 0.0

    return dot_product / (norm1 * norm2)


####################################################
# HASH
####################################################
def get_file_hash(text):
    """
    Dosyanın değişip değişmediğini anlamak için MD5 hash üretir.
    """

    return hashlib.md5(
        text.encode("utf-8")
    ).hexdigest()


####################################################
# BELGELERİ OKU
####################################################

def load_documents():
    """
    career_data klasöründeki tüm txt dosyalarını okur.
    """

    documents = []

    if not os.path.exists(DATA_FOLDER):
        raise FileNotFoundError(
            f"{DATA_FOLDER} klasörü bulunamadı."
        )

    for file_name in sorted(os.listdir(DATA_FOLDER)):

        if not file_name.endswith(".txt"):
            continue

        path = os.path.join(DATA_FOLDER, file_name)

        with open(
            path,
            "r",
            encoding="utf-8"
        ) as file:

            content = file.read()

        documents.append(
            {
                "file": file_name,
                "content": content,
                "hash": get_file_hash(content),
            }
        )

    return documents


####################################################
# CACHE
####################################################

def load_cache():

    if not os.path.exists(CACHE_FILE):
        return {}

    with open(CACHE_FILE, "rb") as file:
        return pickle.load(file)


def save_cache(cache):

    with open(CACHE_FILE, "wb") as file:
        pickle.dump(cache, file)


####################################################
# EMBEDDING
####################################################

def prepare_embeddings(documents):

    cache = load_cache()

    updated_cache = {}

    for doc in documents:

        file_name = doc["file"]
        file_hash = doc["hash"]

        ################################################
        # CACHE
        ################################################

        if (
            file_name in cache
            and
            cache[file_name]["hash"] == file_hash
        ):


            doc["embedding"] = cache[file_name]["embedding"]

            updated_cache[file_name] = cache[file_name]

            continue

        ################################################
        # YENİ EMBEDDING
        ################################################


        try:

            response = client.embeddings.create(

                model=EMBEDDING_MODEL,

                input=doc["content"]

            )

        except BadRequestError:

            print("\nEmbedding modeli yüklenemedi.")

            print(
                f"Lütfen şu komutu çalıştır:\n"
                f"foundry model load {EMBEDDING_MODEL}"
            )

            raise

        embedding = response.data[0].embedding

        doc["embedding"] = embedding

        updated_cache[file_name] = {

            "hash": file_hash,

            "embedding": embedding

        }

    save_cache(updated_cache)

    return documents


####################################################
# BELGELERİ HAZIRLA
####################################################

documents = load_documents()


documents = prepare_embeddings(documents)

####################################################
# RETRIEVAL
####################################################

def retrieve_documents(question):
    """
    Kullanıcının sorusuna en uygun belgeleri bulur.
    """

    ####################################################
    # SORU EMBEDDING
    ####################################################

    try:

        response = client.embeddings.create(

            model=EMBEDDING_MODEL,

            input=question

        )

    except BadRequestError:

        print("\nEmbedding modeli yüklenemedi.")

        print(
            f"Lütfen şu komutu çalıştır:\n"
            f"foundry model load {EMBEDDING_MODEL}"
        )

        return []

    question_embedding = response.data[0].embedding

    ####################################################
    # TÜM BELGELERİ TARA
    ####################################################

    scores = []

    for doc in documents:

        score = cosine_similarity(

            question_embedding,

            doc["embedding"]

        )

        scores.append((score, doc))

    ####################################################
    # SKORLARI SIRALA
    ####################################################

    scores.sort(

        key=lambda x: x[0],

        reverse=True

    )

    ####################################################
    # SONUÇ YOKSA
    ####################################################

    if not scores:
        return []

    ####################################################
    # EN YÜKSEK SKOR
    ####################################################

    best_score = scores[0][0]

    ####################################################
    # FİLTRELE
    ####################################################

    filtered = []

    for score, doc in scores:

        # Minimum benzerlik

        if score < MIN_SCORE:
            continue

        # Ana belgeye çok uzaksa alma

        if (best_score - score) > SUPPORT_GAP:
            continue

        filtered.append((score, doc))

    ####################################################
    # TOP K
    ####################################################

    filtered = filtered[:TOP_K]

    return filtered

####################################################
# CONTEXT OLUŞTUR
####################################################

def build_context(top_documents):
    """
    LLM'e gönderilecek context'i oluşturur.

    İlk belge ANA BELGE,
    diğer belgeler DESTEK BELGELERİ olarak eklenir.
    """

    ####################################################
    # SONUÇ YOKSA
    ####################################################

    if not top_documents:
        return ""

    context_parts = []

    ####################################################
    # ANA BELGE
    ####################################################

    _, main_doc = top_documents[0]

    context_parts.append(
        "\n".join(
            [
                "#############################",
                "ANA BELGE",
                "#############################",
                "",
                f"Dosya: {main_doc['file']}",
                "",
                main_doc["content"].strip(),
            ]
        )
    )

    ####################################################
    # DESTEK BELGELERİ
    ####################################################

    if len(top_documents) > 1:

        support_sections = []

        for _, doc in top_documents[1:]:

            support_sections.append(
                "\n".join(
                    [
                        f"Dosya: {doc['file']}",
                        "",
                        doc["content"].strip(),
                    ]
                )
            )

        context_parts.append(
            "\n".join(
                [
                    "#############################",
                    "DESTEK BELGELERİ",
                    "#############################",
                    "",
                    "\n\n".join(support_sections),
                ]
            )
        )

    ####################################################
    # TEK METİN DÖNDÜR
    ####################################################

    context = "\n\n".join(context_parts)

    return context