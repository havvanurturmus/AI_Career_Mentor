from openai import APIError

from config import (
    client,
    CHAT_MODEL,
    MAX_TOKENS,
    TEMPERATURE,
)

from prompt_manager import build_prompt
from response_formatter import format_response

####################################################
# LLM
####################################################

def ask_llm(question, context, system_prompt, question_type=None):

    ####################################################
    # Context boşsa
    ####################################################

    if not context.strip():
        return "Bu bilgi belgelerde bulunmamaktadır."

    ####################################################
    # System Prompt
    ####################################################

    system_message = system_prompt.strip()

    
    ####################################################
    # User Prompt
    ####################################################

    user_message = build_prompt(
        context=context,
        question=question
    )


    ####################################################
    # Chat Completion
    ####################################################

    try:

        response = client.chat.completions.create(

            model=CHAT_MODEL,

            messages=[

                {
                    "role": "system",
                    "content": system_message
                },

                {
                    "role": "user",
                    "content": user_message
                }

            ],

            temperature=TEMPERATURE,

            max_tokens=MAX_TOKENS,

            stream=False,

            timeout=180

        )

    except APIError as e:

        print("\nLLM Hatası\n")
        print(e)

        return "Bu bilgi belgelerde bulunmamaktadır."

    except Exception as e:

        print("\nBeklenmeyen Hata\n")
        print(e)

        return "Bu bilgi belgelerde bulunmamaktadır."

    ####################################################
    # Response Kontrolü
    ####################################################

    if (
        response is None
        or not response.choices
        or response.choices[0].message is None
        or response.choices[0].message.content is None
    ):
        return "Bu bilgi belgelerde bulunmamaktadır."

    answer = response.choices[0].message.content.strip()

    ####################################################
    # Formatter
    ####################################################

    answer = format_response(
    answer,
    question_type=question_type
    )

    ####################################################
    # Son Kontrol
    ####################################################

    if not answer.strip():
        return "Bu bilgi belgelerde bulunmamaktadır."

    return answer.strip()