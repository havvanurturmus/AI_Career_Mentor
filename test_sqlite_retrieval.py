
import sqlite3
import math

DATABASE_FILE = "career_database.db"


####################################################
# COSINE SIMILARITY
####################################################

def cosine_similarity(vec1, vec2):

    dot = sum(a * b for a, b in zip(vec1, vec2))

    norm1 = math.sqrt(
        sum(a * a for a in vec1)
    )

    norm2 = math.sqrt(
        sum(b * b for b in vec2)
    )

    if norm1 == 0 or norm2 == 0:
        return 0.0

    return dot / (norm1 * norm2)


####################################################
# SQLITE CHUNK TESTİ
####################################################

def test_sqlite_chunks():

    connection = sqlite3.connect(DATABASE_FILE)

    cursor = connection.cursor()

    cursor.execute("""
        SELECT file, chunk_id, content
        FROM chunks
        ORDER BY file, chunk_id
    """)

    rows = cursor.fetchall()

    connection.close()

    print("=" * 60)
    print("SQLITE RETRIEVAL VERİ TESTİ")
    print("=" * 60)

    print()
    print("Toplam chunk:", len(rows))

    print()
    print("İlk 5 chunk:")
    print("-" * 60)

    for row in rows[:5]:

        file_name = row[0]
        chunk_id = row[1]
        content = row[2]

        print(f"Dosya: {file_name}")
        print(f"Chunk ID: {chunk_id}")
        print(f"İçerik: {content[:150]}")
        print("-" * 60)

    print()
    print("=" * 60)
    print("SQLITE RETRIEVAL VERİ TESTİ TAMAMLANDI")
    print("=" * 60)


if __name__ == "__main__":
    test_sqlite_chunks()

