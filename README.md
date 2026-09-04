# 🎯 AI Career Mentor

<p align="center">
  <strong>Yerel RAG Mimarisi ile Geliştirilmiş Yapay Zekâ Tabanlı Kariyer ve Teknoloji Mentoru</strong>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.13.3-blue?logo=python" alt="Python 3.13.3">
  <img src="https://img.shields.io/badge/LLM-Phi--4--mini-purple" alt="Phi-4-mini">
  <img src="https://img.shields.io/badge/Microsoft-Azure%20AI%20Foundry%20Local-blue" alt="Azure AI Foundry Local">
  <img src="https://img.shields.io/badge/RAG-Retrieval%20Augmented%20Generation-green" alt="RAG">
  <img src="https://img.shields.io/badge/Database-SQLite-lightgrey?logo=sqlite" alt="SQLite">
  <img src="https://img.shields.io/badge/Interface-CLI-black" alt="CLI">
</p>

---

## 📌 Proje Özeti (Executive Summary)

**AI Career Mentor**, Bilişim Teknolojileri (BT) sektöründe kariyer planlaması yapmak isteyen adaylar için geliştirilmiş, **kullanıcının yerel ortamında (offline) çalışan RAG tabanlı bir kariyer ve teknoloji bilgi asistanıdır.**

Sistem; bilişim sektöründeki **meslek-teknoloji ilişkilerini** yapılandırılmış bir veri modeli üzerinden eşleştirir. Model inference, retrieval ve bilgi tabanı işlemleri tamamen kullanıcının yerel ortamında gerçekleştirilir. Doğrulanmış yerel veri tabanındaki (`career_data`) bilgileri semantik olarak arar. Bilgi tabanına dayalı doğrulanmış yanıtlar sunmayı ve bilgi tabanı dışındaki sorularda halüsinasyon riskini azaltmayı hedefler.

> **🎯 Temel Hedef:** Veri gizliliği yüksek, doğrulanmış yerel bilgi tabanı dışına çıkmayan ve halüsinasyon riski minimize edilmiş bir kariyer mentoru sunmak.

---

## 🏗️ Sistem Mimarisi & Çalışma Mantığı

Proje, Microsoft'un RAG geliştirme rehberindeki CLI yaklaşımı referans alınarak backend ve RAG pipeline'ına odaklanacak şekilde modüler yapıda geliştirilmiştir.

```text
                     ┌─────────────────────┐
                     │     User Query      │
                     └──────────┬──────────┘
                                │
                                ▼
                     ┌─────────────────────┐
                     │     Classifier      │
                     │  Intent Detection   │
                     └──────────┬──────────┘
                                │
                                ▼
                     ┌─────────────────────┐
                     │   Chunk Retriever   │
                     │  Semantic Search    │
                     │  Cosine Similarity  │
                     └──────────┬──────────┘
                                │
                     ┌──────────▼──────────┐
                     │   SQLite Database   │
                     │ Chunks + Embeddings │
                     └──────────┬──────────┘
                                │
                                ▼
                     ┌─────────────────────┐
                     │   Context Parser    │
                     │  Bağlam Ayrıştırma  │
                     └──────────┬──────────┘
                                │
                                ▼
                     ┌─────────────────────┐
                     │   Career Mapper     │
                     │  Job ↔ Technology   │
                     └──────────┬──────────┘
                                │
                                ▼
                     ┌─────────────────────┐
                     │   Prompt Manager    │
                     │ Controlled Prompting│
                     └──────────┬──────────┘
                                │
                                ▼
                     ┌─────────────────────┐
                     │ Azure AI Foundry    │
                     │ Local (Phi-4-mini)  │
                     └──────────┬──────────┘
                                │
                                ▼
                     ┌─────────────────────┐
                     │ Response Formatter  │
                     │  Çıktı Biçimlendirme│
                     └──────────┬──────────┘
                                │
                                ▼
                     ┌─────────────────────┐
                     │    Final Answer     │
                     └─────────────────────┘
```

## ✨ Temel Özellikler

* 🤖 **Yerel (Local) LLM Runtime:** Microsoft Azure AI Foundry Local altyapısı üzerinde phi-4-mini dil modeli yerel ortamda çalıştırılır.
* 🗃️ **Embedding ve Veri Depolama (SQLite):** Doküman parçaları (chunks) ve embedding vektörleri yerel SQLite veritabanında saklanır.
* 🧩 **Akıllı Niyet Sınıflandırma (classifier.py):** Kullanıcı sorguları analiz edilerek ilgili niyet kategorisi belirlenir ve RAG pipeline'ının uygun işlem akışına yönlendirilir.
* 🔗 **Çift Yönlü Kariyer & Teknoloji Haritalama (career_mapper.py):** İş rolleri ile bu rollerde kullanılan teknolojiler arasında çift yönlü veri ilişkisi kurulur.
* 🛡️ **Kontrollü Yanıt Üretimi:** Bilgi tabanında yeterli karşılığı bulunmayan sorularda modelin tahmin yürütmesi sınırlandırılarak halüsinasyon riski azaltılır ve "Bu bilgi belgelerde bulunmamaktadır." yanıtı döndürülür.

---

## 🧰 Teknolojik Mimari & Metrikler (Tech Stack)

| Katman | Teknoloji | Kullanım Amacı |
| :--- | :--- | :--- |
| **Language** | Python 3.13.3 | Uygulama mantığı ve veri işleme hatları |
| **LLM Runtime** | Microsoft Azure AI Foundry Local | Yerel model çalıştırma ortamı |
| **Language Model** | Phi-4-mini | Yerel LLM ile yanıt üretimi |
| **Embedding Model** | Qwen3 Embedding 0.6B | Metinleri vektörel temsillere dönüştürme |
| **Database** | SQLite (`career_database.db`) | Chunk ve embedding kayıtlarının depolanması |
| **Vector Search** | Cosine Similarity | Semantik benzerlik arama algoritması |
| **Interface** | CLI (Terminal) | Arka plan veri ve model mimarisine odaklı arayüz |

---

## 📊 Proje Metrikleri (Project Metrics)

| Metrik | Değer |
| :--- | :--- |
| **Knowledge Base Chunks** | 161 Text Chunks |
| **Embedding Dimension** | 1024 |
| **Retrieval Method** | Cosine Similarity |
| **Interface Type** | CLI (Terminal) |

---

## 📁 Proje Dosya Yapısı

```text
AI_Career_Mentor/
├── .gitignore                   # Git tarafından izlenmeyecek dosyalar
├── requirements.txt             # Proje Python bağımlılıkları
├── README.md                    # Proje dökümantasyonu
├── career_data/                 # Ham bilgi dokümanları (.txt)
├── career_database.db           # Önceden oluşturulmuş yerel SQLite bilgi tabanı
├── career_rag.py                # Ana RAG uygulaması ve CLI giriş noktası
├── app.py                       # Uygulama başlangıç / entegrasyon modülü
├── config.py                    # Sistem ve model konfigürasyonları
├── llm.py                       # Azure AI Foundry Local entegrasyonu
├── classifier.py                # Soru niyet sınıflandırıcısı
├── career_mapper.py             # Meslek ↔ Teknoloji ilişkilendirici
├── comparison_builder.py        # Karşılaştırma bağlamı oluşturma
├── comparison_validator.py      # Karşılaştırma çıktısını doğrulama
├── chunk_retriever.py           # Cosine similarity ile arama modülü
├── context_parser.py            # Bağlam ayrıştırma ve zenginleştirme
├── prompt_manager.py            # Sistem ve güvenlik prompt yönetimi
├── response_formatter.py        # Model çıktısını biçimlendirme
└── build_chunked_embeddings.py  # Veri hazırlama ve vektörleştirme betiği
```

## ⚙️ Kurulum ve Çalıştırma

> **📌 Ön Gereksinim:** Uygulamanın çalışabilmesi için sisteminizde **Microsoft Azure AI Foundry Local** uygulamasının kurulu olması ve `phi-4-mini` model servisinin arka planda aktif durumda bulunması gerekmektedir.

### 1. Repository'yi Klonlayın

    git clone https://github.com/havvanurturmus/AI_Career_Mentor.git
    cd AI_Career_Mentor

### 2. Sanal Ortamı Hazırlayın

    python -m venv .venv
    .\.venv\Scripts\Activate.ps1

### 3. Bağımlılıkları Yükleyin

    pip install -r requirements.txt

### 4. Uygulamayı Çalıştırın

    python career_rag.py

---

## 💬 Örnek Kullanım ve Senaryolar

* **Meslek Bilgisi Sorgusu:**  
  * **Kullanıcı:** Veri Analisti ne iş yapar?  
  * **Sistem:** *(İlgili chunk'lar bulunur -> Context oluşturulur -> Phi-4-mini yanıt üretir)*

* **Teknoloji ↔ Meslek Eşleme:**  
  * **Kullanıcı:** Python hangi mesleklerde kullanılır?  
  * **Sistem:** *(Sorgu sınıflandırılır -> ilgili bilgiler retrieval ile bulunur -> Career Mapper ile ilişkili roller eşleştirilir)

* **Kapsam Dışı / Desteklenmeyen Soru:**  
  * **Kullanıcı:** JavaScript'in 2026 yılındaki en popüler framework'ü nedir?  
  * **Sistem:** *"Bu bilgi belgelerde bulunmamaktadır."*  
  *(Sistem, yerel bilgi tabanında yeterli karşılığı bulunmayan sorularda modelin tahmin yürütmesini sınırlandırarak halüsinasyon riskini azaltır.)*

---

## 🚀 Gelecek Yol Haritası (Future Roadmap)

* **Streamlit Web UI:** Sistem mimarisinin görsel bir kullanıcı arayüzüne dönüştürülmesi.
* **Hybrid Search:** Semantik aramaya kelime bazlı (BM25) arama entegre edilerek veri getirme hassasiyetinin artırılması.
* **Gelişmiş Veri Metrikleri:** Yanıt doğruluğunu ve retrieval performansını ölçecek değerlendirme (evaluation) katmanının eklenmesi.

---

## 📜 Lisans & Teşekkür

Bu proje **Microsoft Internship** programı kapsamında geliştirilmiştir. Sağlanan araçlar ve altyapı desteği için Microsoft Azure AI Foundry ekibine teşekkür ederim.

**Geliştirici:** Havva Nur Turmuş  
**GitHub:** [github.com/havvanurturmus/AI_Career_Mentor](https://github.com/havvanurturmus/AI_Career_Mentor)