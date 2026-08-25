import math
import sqlite3
import ast
from collections import defaultdict

from openai import BadRequestError

from config import (
    client,
    EMBEDDING_MODEL,
    MIN_SCORE
)


####################################################
# AYARLAR
####################################################

CHUNK_CACHE_FILE = "chunk_embeddings.pkl"

DATABASE_FILE = "career_database.db"

# En fazla değerlendirilecek dosya sayısı (Sadece en alakalı 1 dosya)
MAX_FILES =3

# Bir dosya içinden alınabilecek maksimum ana chunk
MAX_CHUNKS_PER_FILE = 2

# Sağ ve soldan eklenecek komşu chunk sayısı
NEIGHBOR_DISTANCE = 1

# Skor farkı filtresi
SCORE_GAP = 0.05


####################################################
# CHUNKLARI YÜKLE
####################################################

def load_chunks():
    try:
        import sqlite3
        import ast

        connection = sqlite3.connect("career_database.db")
        cursor = connection.cursor()

        cursor.execute("""
            SELECT file, chunk_id, content, embedding, hash
            FROM chunks
            ORDER BY file, chunk_id
        """)

        rows = cursor.fetchall()
        connection.close()

        chunks = []

        for row in rows:
            chunks.append({
                "file": row[0],
                "chunk_id": row[1],
                "content": row[2],
                "embedding": ast.literal_eval(row[3]),
                "hash": row[4]
            })

        return chunks

    except sqlite3.Error as e:
        print("\nSQLite veritabanı okunamadı.")
        print("Hata:", e)
        return []

####################################################
# COSINE SIMILARITY
####################################################

def cosine_similarity(vec1, vec2):
    dot = sum(a * b for a, b in zip(vec1, vec2))
    norm1 = math.sqrt(sum(a * a for a in vec1))
    norm2 = math.sqrt(sum(b * b for b in vec2))

    if norm1 == 0 or norm2 == 0:
        return 0.0

    return dot / (norm1 * norm2)


####################################################
# SORU EMBEDDING
####################################################

def create_question_embedding(question):
    try:
        response = client.embeddings.create(
            model=EMBEDDING_MODEL,
            input=question
        )
        return response.data[0].embedding
    except BadRequestError:
        print("\nEmbedding modeli yüklenemedi.")
        print("Komut:")
        print("foundry model load qwen3-embedding-0.6b")
        return None


####################################################
# DOSYA SKORLARINI HESAPLA
####################################################

def calculate_file_scores(results):
    """
    Her dosya için ortalama benzerlik skorunu hesaplar.
    Böylece en alakalı dosyalar önce seçilir.
    """
    file_groups = defaultdict(list)

    for item in results:
        file_groups[item["file"]].append(item["score"])

    file_scores = []

    for file_name, scores in file_groups.items():
        avg_score = sum(scores) / len(scores)
        best_score = max(scores)

        file_scores.append({
            "file": file_name,
            "avg_score": avg_score,
            "best_score": best_score
        })

    file_scores.sort(
        key=lambda x: x["best_score"],
        reverse=True
    )

    return file_scores


####################################################
# EN İYİ DOSYALARI SEÇ
####################################################

def select_best_files(file_scores):
    """
    Ortalama skoru en yüksek dosyaları seçer.
    """
    if not file_scores:
        return []

    best_files = []
    first_score = file_scores[0]["best_score"]

    for file in file_scores:
        if len(best_files) >= MAX_FILES:
            break

        if first_score - file["best_score"] > SCORE_GAP:
            break

        best_files.append(file["file"])

    return best_files


####################################################
# DOSYA İÇİNDE EN İYİ CHUNKLARI SEÇ
####################################################

def select_chunks_from_files(results, selected_files):
    """
    Seçilen dosyaların yalnızca en alakalı chunklarını döndürür.
    """
    selected = []

    for file_name in selected_files:
        file_chunks = [
            item for item in results
            if item["file"] == file_name
        ]

        file_chunks.sort(
            key=lambda x: x["score"],
            reverse=True
        )

        if not file_chunks:
            continue

        best_score = file_chunks[0]["score"]
        count = 0

        for chunk in file_chunks:
            if chunk["score"] < MIN_SCORE:
                continue

            if best_score - chunk["score"] > SCORE_GAP:
                break

            selected.append(chunk)
            count += 1

            if count >= MAX_CHUNKS_PER_FILE:
                break

    return selected


####################################################
# KOMŞU CHUNKLARI EKLE
####################################################

def add_neighbor_chunks(selected_chunks, all_chunks):
    """
    Seçilen chunkların sağ ve sol komşularını ekler.
    """
    expanded = []
    added = set()

    for chunk in selected_chunks:
        key = (chunk["file"], chunk["chunk_id"])

        if key not in added:
            expanded.append(chunk)
            added.add(key)

        for candidate in all_chunks:
            if candidate["file"] != chunk["file"]:
                continue

            distance = abs(candidate["chunk_id"] - chunk["chunk_id"])

            if distance == 0 or distance > NEIGHBOR_DISTANCE:
                continue

            neighbor_key = (candidate["file"], candidate["chunk_id"])

            if neighbor_key in added:
                continue

            expanded.append({
                "score": chunk["score"] - 0.01,
                "file": candidate["file"],
                "chunk_id": candidate["chunk_id"],
                "content": candidate["content"]
            })

            added.add(neighbor_key)

    return expanded

####################################################
# DOSYANIN TÜM CHUNKLARINI GETİR
####################################################

def get_all_chunks_from_file(file_name, all_chunks):
    """
    Tek dosya seçildiğinde o dosyanın tüm chunklarını döndürür.
    """

    file_chunks = [
        chunk for chunk in all_chunks
        if chunk["file"] == file_name
    ]

    file_chunks.sort(
        key=lambda x: x["chunk_id"]
    )

    return file_chunks

####################################################
# DOSYANIN İLK CHUNKLARINI GETİR
####################################################

def get_first_chunks(files, results):
    """
    Karşılaştırma sorularında her dosyanın ilk chunk'larını getirir.
    """

    selected = []

    for file_name in files:

        file_chunks = [
            chunk for chunk in results
            if chunk["file"] == file_name
        ]

        file_chunks.sort(
            key=lambda x: x["chunk_id"]
        )

        selected.extend(file_chunks[:2])

    return selected


####################################################
# ANA RETRIEVER
####################################################

def retrieve_chunks(question, question_type=None):

    chunks = load_chunks()


    ####################################################
    # Karşılaştırmada geçen dosyaları bul
    ####################################################

    all_files = {

        chunk["file"]

        for chunk in chunks

    }

    requested_files = detect_requested_files(
        question,
        all_files
    )

    technology_files = []

    if question_type == "technology_career":
        technology_files = find_files_containing_term(
            question,
            chunks
        )

    ####################################################
    # CAREER -> TECHNOLOGY SORULARINDA
    # SORUDA GEÇEN MESLEK DOSYASINI ÖNCELİKLENDİR
    ####################################################

    if question_type == "career_technology" and len(requested_files) >= 1:

        selected_chunks = get_all_chunks_from_file(
            requested_files[0],
            chunks
        )

        return selected_chunks

    if question_type == "comparison" and len(requested_files) < 2:
        return []

    if not chunks:
        return []

    ####################################################
    # TEKNOLOJİ BİLGİ SORULARINDA
    # SORUDA GEÇEN TEKNOLOJİ DOSYASINI ÖNCELİKLENDİR
    ####################################################

    if question_type == "technology" and len(requested_files) >= 1:

        selected_chunks = get_all_chunks_from_file(
            requested_files[0],
            chunks
        )

        return selected_chunks


    if question_type == "technology_career" and technology_files:

        selected_chunks = []

        for file_name in technology_files:

            selected_chunks.extend(
                get_all_chunks_from_file(
                    file_name,
                    chunks
                )
            )

        return selected_chunks

    ####################################################
    # ÖZEL DOSYA SORGULARI
    ####################################################

    if question_type in {
        "career_technology",
        "technology_career"
    } and len(requested_files) >= 1:

      selected_chunks = get_all_chunks_from_file(
        requested_files[0],
        chunks
      )

      return selected_chunks


    question_embedding = create_question_embedding(question)

    if question_embedding is None:
        return []

    results = []



    for chunk in chunks:
        score = cosine_similarity(
            question_embedding,
            chunk["embedding"]
        )

        results.append({
            "score": score,
            "file": chunk["file"],
            "chunk_id": chunk["chunk_id"],
            "content": chunk["content"]
        })

    results.sort(
        key=lambda x: x["score"],
        reverse=True
    )


    ####################################################
    # Karşılaştırma sorularında ilk chunkları kullan
    ####################################################

    if len(requested_files) >= 2:

       selected_chunks = get_first_chunks(
           requested_files,
           results
       )

       return add_neighbor_chunks(
          selected_chunks,
          chunks
       )


    file_scores = calculate_file_scores(results)

    selected_files = select_best_files(file_scores)


    ####################################################
    # Karşılaştırma sorularında istenen dosyaları ekle
    ####################################################

    if len(requested_files) >= 2:

        for file in requested_files:

            if file not in selected_files:

              selected_files.append(file)

    ####################################################
    # Career sorularında tek dosyanın tamamını getir
    ####################################################

    if len(selected_files) == 1:

       expanded_chunks = get_all_chunks_from_file(
          selected_files[0],
          chunks
       )

    else:

      selected_chunks = select_chunks_from_files(
          results,
          selected_files
      )

      expanded_chunks = add_neighbor_chunks(
          selected_chunks,
          chunks
      )


    grouped = defaultdict(list)
    for chunk in expanded_chunks:
        grouped[chunk["file"]].append(chunk)

    final_chunks = []
    for file_name in selected_files:
        if file_name not in grouped:
            continue

        file_chunks = sorted(
            grouped[file_name],
            key=lambda x: x["chunk_id"]
        )
        final_chunks.extend(file_chunks)

    return final_chunks


####################################################
# CONTEXT OLUŞTUR
####################################################

def build_context(top_chunks, question_type=None):

    if not top_chunks:
        return ""

    if question_type == "comparison":

        grouped = defaultdict(list)

        for chunk in top_chunks:
            grouped[chunk["file"]].append(chunk)

        context = []

        for file_name in sorted(grouped.keys()):

            context.append(f"### {file_name}")

            file_chunks = sorted(
                grouped[file_name],
                key=lambda x: x["chunk_id"]
            )

            for chunk in file_chunks:
                context.append(chunk["content"].strip())

            context.append("")

        return "\n".join(context)

    grouped = defaultdict(list)

    for chunk in top_chunks:
        grouped[chunk["file"]].append(chunk)

    context = []

    for file_name in grouped:
        context.append(f"Kaynak: {file_name}")

        file_chunks = sorted(
            grouped[file_name],
            key=lambda x: x["chunk_id"]
        )

        for chunk in file_chunks:
            context.append(chunk["content"].strip())

    return "\n\n".join(context)

    ####################################################
    # Gelecekte karşılaştırma soruları için kullanılacak
    ####################################################

    is_comparison = (question_type == "comparison")

    grouped = defaultdict(list)
    for chunk in top_chunks:
        grouped[chunk["file"]].append(chunk)

    context = []
    for file_name in grouped:
        context.append(f"Kaynak: {file_name}")

        file_chunks = sorted(
            grouped[file_name],
            key=lambda x: x["chunk_id"]
        )

        for chunk in file_chunks:
            context.append(chunk["content"].strip())

    return "\n\n".join(context)

def find_files_containing_term(question, chunks):
    """
    Soruda geçen teknoloji/terimin hangi dosyalarda
    bulunduğunu tespit eder.
    """

    q = question.lower()

    technology_aliases = {
        "javascript": ["javascript"],
        "python": ["python"],
        "sql": ["sql"],
        "html": ["html"],
        "css": ["css"],
        "react": ["react"],
        "docker": ["docker"],
        "git": ["git"],
        "power bi": ["power bi"],
        "excel": ["excel"],
        "rest api": ["rest api"],
        "machine learning": [
            "machine learning",
            "makine öğrenmesi"
        ]
    }

    matched_terms = []

    for technology, aliases in technology_aliases.items():

        for alias in aliases:

            if alias in q:
                matched_terms.append(technology)
                break

    if not matched_terms:
        return []

    matched_files = []

    for file_name in {
        chunk["file"]
        for chunk in chunks
    }:

        file_chunks = [
            chunk for chunk in chunks
            if chunk["file"] == file_name
        ]

        file_text = " ".join(
            chunk["content"].lower()
            for chunk in file_chunks
        )

        for technology in matched_terms:

            aliases = technology_aliases[technology]

            if any(alias in file_text for alias in aliases):

                matched_files.append(file_name)
                break

    return matched_files

####################################################
# KARŞILAŞTIRILAN DOSYALARI BUL
####################################################

def detect_requested_files(question, file_names):

    q = question.lower()

    matched = []

    aliases = {

        ####################################################
        # MESLEK DOSYALARI
        ####################################################

        "data_analyst.txt": [
            "veri analisti",
            "data analyst"
        ],

        "data_scientist.txt": [
            "veri bilimci",
            "data scientist"
        ],

        "business_analyst.txt": [
            "iş analisti",
            "business analyst"
        ],

        "ai_engineer.txt": [
            "yapay zekâ mühendisi",
            "yapay zeka mühendisi",
            "ai engineer"
        ],

        "backend_developer.txt": [
            "backend geliştiricisi",
            "backend geliştirici",
            "arka uç geliştiricisi",
            "backend developer"
        ],

        "frontend_developer.txt": [
            "frontend geliştiricisi",
            "frontend geliştirici",
            "ön uç geliştiricisi",
            "frontend developer"
        ],

        "full_stack_developer.txt": [
            "full stack geliştiricisi",
            "full stack geliştirici",
            "tam yığın geliştiricisi",
            "full stack developer"
        ],

        "cloud_engineer.txt": [
            "bulut mühendisi",
            "cloud engineer"
        ],

        "devops_engineer.txt": [
            "devops mühendisi",
            "devops engineer"
        ],

        "cyber_security_specialist.txt": [
            "siber güvenlik uzmanı",
            "cyber security specialist"
        ],

        ####################################################
        # TEKNOLOJİ DOSYALARI
        ####################################################

        "git.txt": [
            "git"
        ],

        "python.txt": [
            "python"
        ],

        "docker.txt": [
            "docker"
        ],

        "sql.txt": [
            "sql"
        ],

        "excel.txt": [
            "excel",
            "microsoft excel"
        ],

        "power_bi.txt": [
            "power bi"
        ],

        "rest_api.txt": [
            "rest api"
        ],

        "html.txt": [
            "html"
        ],

        "css.txt": [
            "css"
        ],

        "react.txt": [
            "react"
        ],

        "typescript.txt": [
            "typescript"
        ],

        "azure_ai_foundry.txt": [
            "azure ai foundry"
        ],

        "machine_learning.txt": [
            "machine learning",
            "makine öğrenmesi"
        ]

    }

    for file in file_names:

        name = (
            file
            .replace(".txt", "")
            .replace("_", " ")
            .lower()
        )

        ####################################################
        # 1. Normal dosya adı kontrolü
        ####################################################

        if name in q:

            matched.append(file)
            continue

        ####################################################
        # 2. Türkçe / İngilizce alias kontrolü
        ####################################################

        for alias in aliases.get(file, []):

            if alias in q:

                matched.append(file)
                break

    return matched

####################################################
# career_rag.py UYUMLULUK
####################################################

def retrieve_documents(question, question_type=None):
    return retrieve_chunks(question, question_type)