import sqlite3

DATABASE_FILE = "career_database.db"


def test_sqlite():

    connection = sqlite3.connect(DATABASE_FILE)
    cursor = connection.cursor()

    print("=" * 60)
    print("SQLITE DOĞRULAMA TESTİ")
    print("=" * 60)

    # 1. Toplam kayıt sayısı
    cursor.execute("SELECT COUNT(*) FROM chunks")
    total = cursor.fetchone()[0]

    print("\nToplam chunk:", total)

    # 2. Dosya sayılarını kontrol et
    cursor.execute("""
        SELECT file, COUNT(*)
        FROM chunks
        GROUP BY file
        ORDER BY file
    """)

    file_counts = cursor.fetchall()

    print("\nDosya bazında chunk sayıları:")
    print("-" * 60)

    for file_name, count in file_counts:
        print(f"{file_name:<40} {count}")

    # 3. Örnek Python chunk'larını kontrol et
    cursor.execute("""
        SELECT file, chunk_id, content
        FROM chunks
        WHERE file = 'python.txt'
        ORDER BY chunk_id
    """)

    python_chunks = cursor.fetchall()

    print("\nPython.txt kontrolü:")
    print("-" * 60)

    for file_name, chunk_id, content in python_chunks:
        print(f"\nDosya: {file_name}")
        print(f"Chunk ID: {chunk_id}")
        print("İçerik:")
        print(content[:300])

    connection.close()

    print("\n" + "=" * 60)
    print("SQLITE DOĞRULAMA TESTİ TAMAMLANDI")
    print("=" * 60)


if __name__ == "__main__":
    test_sqlite()