####################################################
# MESLEK -> TEKNOLOJİ EŞLEŞTİRMESİ
####################################################

####################################################
# MESLEK -> BİLGİ HARİTASI
####################################################

def build_career_map(parsed_context):

    career_map = {}

    for filename, sections in parsed_context.items():

        ####################################################
        # 1. DOSYA BİLGİLERİNİ AL
        ####################################################

        related_jobs = sections.get(
            "İLGİLİ MESLEKLER",
            []
        )

        related_technologies = sections.get(
            "İLGİLİ TEKNOLOJİLER",
            []
        )

        used_technologies = sections.get(
            "KULLANILAN TEKNOLOJİLER",
            []
        )

        topic = sections.get(
            "KONU",
            ""
        )

        ####################################################
        # 2. TEKNOLOJİLERİ NORMALLEŞTİR
        ####################################################

        technologies = []

        if isinstance(used_technologies, str):

            technologies = [
                tech.strip("• ").strip()
                for tech in used_technologies.splitlines()
                if tech.strip("• ").strip()
            ]

        elif isinstance(used_technologies, list):

            technologies = [
                str(tech).strip("• ").strip()
                for tech in used_technologies
                if str(tech).strip("• ").strip()
            ]

        elif isinstance(related_technologies, str):

            technologies = [
               tech.strip("• ").strip()
               for tech in related_technologies.splitlines()
               if tech.strip("• ").strip()
            ]

        elif isinstance(related_technologies, list):

            technologies = [
                str(tech).strip("• ").strip()
                for tech in related_technologies
                if str(tech).strip("• ").strip()
            ]

        ####################################################
        # 3. MESLEK DOSYASI
        ####################################################
        #
        # Meslek dosyasının ayırt edici özelliği:
        #
        # KONU: Veri Analisti
        # KULLANILAN TEKNOLOJİLER:
        # SQL
        # Excel
        # Power BI
        #
        # Bu nedenle KULLANILAN TEKNOLOJİLER varsa
        # dosyayı meslek dosyası olarak kabul ediyoruz.
        ####################################################

        if used_technologies and topic:

            job = normalize_job_name(topic)
            
            career_map[job] = {

                "tanim": sections.get(
                    "TANIM",
                    ""
                ),

                "teknolojiler": technologies,

                "beceriler": sections.get(
                    "GEREKLİ TEKNİK BECERİLER",
                    []
                ),

                "alanlar": sections.get(
                    "ÇALIŞMA ALANLARI",
                    []
                ),

                "gorevler": sections.get(
                    "GÖREV VE SORUMLULUKLAR",
                    []
                ),

                "kariyer_yolu": sections.get(
                    "KARİYER YOLU",
                    []
                ),

                "notlar": sections.get(
                    "NOTLAR",
                    ""
                ),

                "kaynak_teknoloji": ""

            }

            continue

        ####################################################
        # 4. TEKNOLOJİ DOSYASI
        ####################################################
        #
        # Teknoloji dosyalarında:
        #
        # KONU: SQL
        # İLGİLİ MESLEKLER:
        # Veri Analisti
        # Veri Bilimci
        #
        ####################################################

        if related_jobs and topic:

            technology_name = topic.strip()

            if technology_name and technology_name not in technologies:

                technologies = [
                    technology_name
                ] + technologies

            for job in related_jobs:

                job = normalize_job_name(job)

                if not job:
                    continue

                # Eğer bu meslek daha önce oluşturulduysa
                # mevcut bilgileri koru ve teknolojiyi ekle.

                if job in career_map:

                    existing_technologies = career_map[job].get(
                        "teknolojiler",
                        []
                    )

                    for technology in technologies:

                        if technology not in existing_technologies:

                            existing_technologies.append(
                                technology
                            )

                    career_map[job][
                        "teknolojiler"
                    ] = existing_technologies

                    continue

                career_map[job] = {

                    "tanim": sections.get(
                        "TANIM",
                        ""
                    ),

                    "teknolojiler": technologies,

                    "beceriler": sections.get(
                        "GEREKLİ TEKNİK BECERİLER",
                        []
                    ),

                    "alanlar": sections.get(
                        "ÇALIŞMA ALANLARI",
                        []
                    ),

                    "gorevler": sections.get(
                        "GÖREV VE SORUMLULUKLAR",
                        []
                    ),

                    "kariyer_yolu": [],

                    "notlar": sections.get(
                        "NOTLAR",
                        ""
                    ),

                    "kaynak_teknoloji": topic

                }

    return career_map

def normalize_job_name(job):
    """Aynı mesleğin farklı yazımlarını tek bir standart isme dönüştürür."""

    job = job.strip("• ").strip()

    if "(" in job:
        job = job.split("(")[0].strip()

    aliases = {
        "Arka Uç Geliştiricisi": "Backend Geliştirici",
        "Backend Developer": "Backend Geliştirici",

        "Ön Uç Geliştiricisi": "Frontend Geliştirici",
        "Frontend Developer": "Frontend Geliştirici",

        "Tam Yığın Geliştiricisi": "Full Stack Geliştirici",
        "Full Stack Developer": "Full Stack Geliştirici",

        "Veri Analisti": "Veri Analisti",
        "Data Analyst": "Veri Analisti",

        "Veri Bilimci": "Veri Bilimci",
        "Data Scientist": "Veri Bilimci",

        "İş Analisti": "İş Analisti",
        "Business Analyst": "İş Analisti",

        "Yapay Zekâ Mühendisi": "Yapay Zekâ Mühendisi",
        "Yapay Zeka Mühendisi": "Yapay Zekâ Mühendisi",
        "AI Engineer": "Yapay Zekâ Mühendisi",

        "Makine Öğrenmesi Mühendisi": "Makine Öğrenmesi Mühendisi",
        "Machine Learning Engineer": "Makine Öğrenmesi Mühendisi",

        "Bulut Mühendisi": "Bulut Mühendisi",
        "Cloud Engineer": "Bulut Mühendisi",

        "DevOps Mühendisi": "DevOps Mühendisi",
        "DevOps Engineer": "DevOps Mühendisi",

        "Siber Güvenlik Uzmanı": "Siber Güvenlik Uzmanı",
        "Cyber Security Specialist": "Siber Güvenlik Uzmanı",

        "Finansal Analist": "Finansal Analist",
        "Financial Analyst": "Finansal Analist",

        "Proje Yöneticisi": "Proje Yöneticisi",
        "Project Manager": "Proje Yöneticisi",

        "Operasyon Uzmanı": "Operasyon Uzmanı",
        "Operations Specialist": "Operasyon Uzmanı",

        "Muhasebeci": "Muhasebeci",
        "Accountant": "Muhasebeci",

        "Tedarik Zinciri Analisti": "Tedarik Zinciri Analisti",
        "Supply Chain Analyst": "Tedarik Zinciri Analisti",

        "Otomasyon Geliştiricisi": "Otomasyon Geliştiricisi",
        "Automation Developer": "Otomasyon Geliştiricisi",

        "Mobil Uygulama Geliştiricisi": "Mobil Uygulama Geliştiricisi",
        "Mobile Developer": "Mobil Uygulama Geliştiricisi"
    }

    return aliases.get(job, job)

####################################################
# TEKNOLOJİ -> MESLEK HARİTASI
####################################################

def build_technology_map(career_map):

    technology_map = {}

    for job, info in career_map.items():

        technologies = info.get("teknolojiler", [])

        if isinstance(technologies, str):
            technologies = [
                tech.strip()
                for tech in technologies.splitlines()
                if tech.strip()
            ]

        for technology in technologies:

            technology = technology.strip()

            if not technology:
                continue

            technology_map.setdefault(
                technology,
                []
            )

            if job not in technology_map[technology]:
                technology_map[technology].append(job)

    return technology_map

####################################################
# LİSTE BÖLÜMÜ OLUŞTUR
####################################################

def add_list_section(response, title, items):

    if not items:
        return

    response.append(title)

    for item in items:
        response.append(f"- {item}")

    response.append("")

####################################################
# MESLEK ADINI TEMİZLE
####################################################

def clean_job_name(job):

    job = job.strip("• ").strip()

    if "(" in job:
        job = job.split("(")[0].strip()

    return job

####################################################
# METİN BÖLÜMÜ OLUŞTUR
####################################################

def add_text_section(response, title, text):

    if not text:
        return

    response.append(title)
    response.append(text)
    response.append("")

#####################################################
# BAŞLIK EKLE
####################################################

def add_title(response, job):

    response.append("📌 Meslek")
    response.append(job)
    response.append("")

####################################################
# KARİYER YOLU BÖLÜMÜ
####################################################

def add_career_path(response, jobs):

    if not jobs:
        return

    response.append("📈 Kariyer Yolu")

    for job in jobs:
        response.append(f"- {clean_job_name(job)}")

    response.append("")

####################################################
# MESLEK SORGUSU
####################################################

def build_career_response(question, career_map):

    question = question.lower()

    question = (
        question
        .replace("backend developer", "backend geliştirici")
        .replace("frontend developer", "frontend geliştirici")
        .replace("full stack developer", "full stack geliştirici")
        .replace("data analyst", "veri analisti")
        .replace("data scientist", "veri bilimci")
        .replace("business analyst", "iş analisti")
        .replace("ai engineer", "yapay zekâ mühendisi")
        .replace("cloud engineer", "bulut mühendisi")
        .replace("devops engineer", "devops mühendisi")
        .replace("cyber security specialist", "siber güvenlik uzmanı")
    )

    for job, info in career_map.items():

        if job.lower() in question:

            response = []

            add_title(response, job)

            sections = [

                ("📖 Tanım", "text", "tanim"),

                ("🛠 Öğrenmen Gereken Teknolojiler", "list", "teknolojiler"),

                ("💡 Gerekli Teknik Beceriler", "list", "beceriler"),

                ("🏢 Çalışma Alanları", "list", "alanlar"),

                ("💼 Görev ve Sorumluluklar", "list", "gorevler")

            ]

            for title, section_type, key in sections:

                value = info.get(key)

                if section_type == "text":

                   add_text_section(
                      response,
                      title,
                      value
                  )

                else:

                    add_list_section(
                      response,
                      title,
                      value
                    )

            ####################################################
            # Kariyer Yolu
            ####################################################

            add_career_path(
                response,
                info["kariyer_yolu"]
            )

            ####################################################
            # Notlar
            ####################################################

            add_text_section(
                response,
                "📝 Notlar",
                info["notlar"]
            )

            return "\n".join(response)

    return None

####################################################
# TEKNOLOJİ SORGUSU
####################################################

ROLE_ALIASES = {
    "Arka Uç Geliştiricisi": "Backend Geliştirici",
    "Tam Yığın Geliştiricisi": "Full Stack Geliştirici",
    "Ön Uç Geliştiricisi": "Frontend Geliştirici"
}


def build_technology_response(question, technology_map):

    question = question.lower()

    for technology, jobs in technology_map.items():

        if technology.lower() in question:

            response = []

            response.append(f"🛠 Teknoloji\n{technology}\n")

            response.append(
                "Bu teknoloji aşağıdaki mesleklerde kullanılmaktadır:\n"
            )

            unique_jobs = []

            for job in jobs:

                normalized_job = ROLE_ALIASES.get(
                    job,
                    job
                )

                if normalized_job not in unique_jobs:
                    unique_jobs.append(normalized_job)

            for job in unique_jobs:
                response.append(f"- {job}")

            return "\n".join(response)

    return None

####################################################
# TEKNOLOJİ BİLGİ SORGUSU
####################################################

def build_technology_info_response(question, parsed_context):

    question = question.lower().strip()

    for filename, sections in parsed_context.items():

        ####################################################
        # Teknoloji adını bul
        ####################################################

        technology = sections.get("KONU", "")

        # KONU parsed_context içinde yoksa dosya adından bul
        if not technology:

            technology = filename.rsplit(".", 1)[0]

        technology = technology.strip()

        ####################################################
        # Soru bu teknoloji hakkında mı?
        ####################################################

        if technology.lower() not in question:
            continue

        response = []

        ####################################################
        # TANIM
        ####################################################

        definition = sections.get("TANIM", "")

        if definition:

            response.append("📌 Tanım")
            response.append(definition.strip())
            response.append("")

        ####################################################
        # KULLANIM ALANLARI
        ####################################################

        usage_areas = sections.get(
            "KULLANIM ALANLARI",
            []
        )

        if isinstance(usage_areas, str):

            usage_areas = [
                item.strip()
                for item in usage_areas.splitlines()
                if item.strip()
            ]

        if usage_areas:

            response.append("🎯 Kullanım Alanları")

            for area in usage_areas:

                response.append(
                    f"- {area}"
                )

            response.append("")

        ####################################################
        # NOTLAR
        ####################################################

        notes = sections.get("NOTLAR", "")

        if notes:

            response.append("💡 Not")
            response.append(notes.strip())
            response.append("")

        return "\n".join(response).strip()

    return None

####################################################
# MESLEK -> TEKNOLOJİ SORGUSU
####################################################

def build_career_technology_response(question, career_map):

    question = question.lower().strip()

    for job, info in career_map.items():

        if job.lower() in question:

            technologies = info.get("teknolojiler", [])

            if not technologies:
                return None

            response = []

            response.append("🛠 Gerekli Teknolojiler")
            response.append("")

            for technology in technologies:
                response.append(f"- {technology}")

            return "\n".join(response)

    return None