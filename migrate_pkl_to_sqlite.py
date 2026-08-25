import sqlite3
import pickle

PKL_FILE = "chunk_embeddings.pkl"
DATABASE_FILE = "career_database.db"


def migrate():
    # Mevcut PKL dosyasını oku
    with open(PKL_FILE, "rb") as f:
        chunks = pickle.load(f)

    connection = sqlite3.connect(DATABASE_FILE)
    cursor = connection.cursor()

    # Daha önce aktarım yapıldıysa aynı kayıtları tekrar eklememek için temizle
    cursor.execute("DELETE FROM chunks")

    for chunk in chunks:

        cursor.execute(
            """
            INSERT INTO chunks (
                file,
                chunk_id,
                content,
                embedding,
                hash
            )
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                chunk["file"],
                chunk["chunk_id"],
                chunk["content"],
                str(chunk["embedding"]),
                chunk.get("hash", "")
            )
        )

    connection.commit()

    # SQLite'taki kayıt sayısını kontrol et
    cursor.execute("SELECT COUNT(*) FROM chunks")
    count = cursor.fetchone()[0]

    connection.close()

    print("============================================")
    print("PKL → SQLite aktarımı tamamlandı.")
    print("PKL'deki chunk sayısı:", len(chunks))
    print("SQLite'daki chunk sayısı:", count)
    print("============================================")


if __name__ == "__main__":
    migrate()