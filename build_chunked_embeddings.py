import os
import math
import pickle
import hashlib

from config import client, EMBEDDING_MODEL

DATA_FOLDER = "career_data"
OUTPUT_FILE = "chunk_embeddings.pkl"

CHUNK_SIZE = 500
OVERLAP = 100

####################################################
# BÖLÜM BAŞLIKLARI
####################################################

SECTION_HEADERS = [

    "TANIM",
    "TEMEL KAVRAMLAR",
    "GÖREV VE SORUMLULUKLAR",
    "GEREKLİ TEKNİK BECERİLER",
    "KULLANILAN TEKNOLOJİLER",
    "KULLANIM ALANLARI",
    "ÇALIŞMA ALANLARI",
    "YAYGIN VERİTABANI SİSTEMLERİ",
    "İLGİLİ MESLEKLER",
    "İLGİLİ TEKNOLOJİLER",
    "NOTLAR"

]

####################################################
# BÖLÜMLERE GÖRE CHUNK OLUŞTUR
####################################################

def split_text(text):

    chunks = []

    lines = text.splitlines()

    current_chunk = []

    for line in lines:

        stripped = line.strip()

        # Yeni bölüm başlığı geldiyse önce önceki chunk'ı kaydet
        if stripped in SECTION_HEADERS:

            if current_chunk:
                chunks.append("\n".join(current_chunk).strip())

            current_chunk = [stripped]

        else:
            current_chunk.append(line)

    # Son bölümü de ekle
    if current_chunk:
        chunks.append("\n".join(current_chunk).strip())

    return chunks

####################################################
# HASH
####################################################

def get_hash(text):
    return hashlib.md5(text.encode("utf-8")).hexdigest()



####################################################
# TÜM DOSYALARI OKU
####################################################

documents = []

for filename in sorted(os.listdir(DATA_FOLDER)):

    if not filename.endswith(".txt"):
        continue

    path = os.path.join(DATA_FOLDER, filename)

    with open(path, "r", encoding="utf-8") as f:
        text = f.read()

    chunks = split_text(text)

    print(f"{filename} -> {len(chunks)} chunk")

    for i, chunk in enumerate(chunks):

        documents.append({

            "file": filename,

            "chunk_id": i,

            "hash": get_hash(chunk),

            "content": chunk

        })


####################################################
# EMBEDDING
####################################################

results = []

print("\nEmbedding oluşturuluyor...\n")

for doc in documents:

    response = client.embeddings.create(

        model=EMBEDDING_MODEL,

        input=doc["content"]

    )

    embedding = response.data[0].embedding

    results.append({

        "file": doc["file"],

        "chunk_id": doc["chunk_id"],

        "content": doc["content"],

        "embedding": embedding

    })

print("\nKaydediliyor...")

for item in results:
    if item["file"] == "backend_developer.txt":
        print("=" * 60)
        print("CHUNK", item["chunk_id"])
        print(item["content"])

with open(OUTPUT_FILE, "wb") as f:
    pickle.dump(results, f)

print(f"\nTamamlandı -> {OUTPUT_FILE}")

print("Toplam Chunk:", len(results))