####################################################
# ANAHTAR KELİMELER
####################################################

COMPARISON_KEYWORDS = {

    "arasındaki fark",
    "fark nedir",
    "karşılaştır",
    "karşılaştırır mısın",
    "karşılaştırabilir misin",
    "vs",
    " mi yoksa ",
    " ile ",
    "daha iyi",
    "daha hızlı",
    "daha avantajlı",
    "avantajı",
    "dezavantajı"
}


TECHNOLOGY_CAREER_KEYWORDS = {

    "hangi mesleklerde",

    "kim kullanır",

    "kimler kullanır",

    "hangi işleri yapabilir",

    "hangi meslekleri yapabilir",

    "öğrenirsem ne olur",

    "öğrenirsem hangi meslek",

    "öğrenirsem hangi işleri",

    "bilen biri ne iş yapabilir"
}

CAREER_TECHNOLOGY_KEYWORDS = {

    "hangi teknolojileri kullanır",

    "hangi teknolojileri kullanıyor",

    "hangi teknolojileri kullanmaktadır",

    "hangi teknolojileri bilmeliyim",

    "hangi teknolojileri öğrenmeliyim",

    "hangi araçları kullanır",

    "hangi araçları kullanıyor",

    "hangi araçları kullanmaktadır"
}

TECHNOLOGY_KEYWORDS = {

    "nedir",
    "ne işe yarar",
    "nasıl çalışır",
    "kullanımı"

}

CAREER_KEYWORDS = {

    "meslek",

    "kariyer",

    "olmak istiyorum",

    "nasıl olunur",

    "ne iş yapar",

    "ne yapar",

    "developer",

    "engineer",

    "scientist",

    "analist",

    "geliştirici",

    "mühendisi",

    "uzmanı"

}


####################################################
# ORTAK FONKSİYON
####################################################

def contains_keyword(question, keywords):

    return any(

        keyword in question

        for keyword in keywords

    )


####################################################
# CLASSIFIER
####################################################

def detect_question_type(question):

    q = question.lower().strip()

    if contains_keyword(q, COMPARISON_KEYWORDS):
        return "comparison"

    if contains_keyword(q, CAREER_TECHNOLOGY_KEYWORDS):
        return "career_technology"

    if contains_keyword(q, TECHNOLOGY_CAREER_KEYWORDS):
        return "technology_career"

    if contains_keyword(q, TECHNOLOGY_KEYWORDS):
        return "technology"

    if contains_keyword(q, CAREER_KEYWORDS):
        return "career"

    ####################################################
    # Varsayılan
    ####################################################

    return "career"