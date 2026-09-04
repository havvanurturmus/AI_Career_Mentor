from rich.console import Console
from rich.markdown import Markdown

console = Console()

from colorama import Fore, Style, init as colorama_init

from classifier import detect_question_type
from llm import ask_llm
from prompt_manager import get_prompt

from chunk_retriever import (
    retrieve_documents,
    build_context
)

from context_parser import parse_context

from comparison_builder import build_comparison_table

from career_mapper import (
    build_career_map,
    build_technology_map,
    build_career_response,
    build_technology_response,
    build_technology_info_response,
    build_career_technology_response
)

####################################################
# Colorama
####################################################

colorama_init(autoreset=True)


####################################################
# Banner
####################################################

def print_banner():

    print()
    print(Fore.CYAN + "╔══════════════════════════════════════════════════════════╗")
    print(Fore.CYAN + "║" + Fore.YELLOW + "              AI CAREER MENTOR                       " + Fore.CYAN + "║")
    print(Fore.CYAN + "╚══════════════════════════════════════════════════════════╝")
    print()
    print(
        Fore.WHITE
        + "   Kariyer ve teknoloji sorularınız için yerel AI mentor"
    )
    print(
        Fore.WHITE
        + "   Bilgi tabanına dayalı RAG sistemi"
    )
    print()


####################################################
# Program
####################################################

def main():

    print_banner()

    while True:

        print()

        question = input(
            Fore.YELLOW
            + "➜ Sorunuzu yazın "
            + Fore.WHITE
            + "(Çıkmak için 'çıkış'): "
        ).strip()

        ####################################################
        # Çıkış
        ####################################################

        if question.lower() in {

            "çıkış",
            "exit",
            "quit"

        }:

            print(
                Fore.CYAN
                + "\nGörüşmek üzere.\n"
            )

            break

        ####################################################
        # Boş soru
        ####################################################

        if not question:

            print(
                Fore.RED
                + "\n⚠ Lütfen bir soru giriniz.\n"
            )

            continue


        question_type = detect_question_type(question)

        top_documents = retrieve_documents(
            question,
            question_type=question_type
        )


        if not top_documents:

            print(
                Fore.RED
                + "\n⚠ Bu konuda bilgi tabanımda yeterli bilgi bulunmuyor.\n"
            )

            continue


        ####################################################
        # Context
        ####################################################

        context = build_context(
            top_documents,
            question_type=question_type
        )


        ####################################################
        # Career Map
        ####################################################

        parsed_context = parse_context(context)

        career_map = build_career_map(parsed_context)

        technology_map = build_technology_map(career_map)


        ####################################################
        # MESLEK -> TEKNOLOJİ SORGUSU
        ####################################################

        if question_type == "career_technology":

            career_technology_response = build_career_technology_response(
                question,
                career_map
            )

            if career_technology_response:

                print(Fore.CYAN + "=" * 60)
                print(Fore.GREEN + "                         CEVAP")
                print(Fore.CYAN + "=" * 60)

                print(
                    Fore.WHITE
                    + career_technology_response
                )

                print(
                    Fore.CYAN
                    + "\n"
                    + "=" * 60
                )

                continue


        ####################################################
        # Career Response
        ####################################################

        career_response = build_career_response(
            question,
            career_map
        )

        if career_response:

            print(Fore.CYAN + "=" * 60)
            print(Fore.GREEN + "                         CEVAP")
            print(Fore.CYAN + "=" * 60)

            print(
                Fore.WHITE
                + career_response
            )

            print(
                Fore.CYAN
                + "\n"
                + "=" * 60
            )

            continue


        ####################################################
        # Teknoloji Bilgi Sorgusu
        ####################################################

        if question_type == "technology":

            technology_info_response = build_technology_info_response(
                question,
                parsed_context
            )

            print(Fore.CYAN + "=" * 60)
            print(Fore.GREEN + "                         CEVAP")
            print(Fore.CYAN + "=" * 60)

            if technology_info_response:

                print(
                    Fore.WHITE
                    + technology_info_response
                )

            else:

                print(
                    Fore.RED
                    + "⚠ Bu bilgi belgelerde bulunmamaktadır."
                )

            print(
                Fore.CYAN
                + "\n"
                + "=" * 60
            )

            continue


        ####################################################
        # Teknoloji -> Meslek Sorgusu
        ####################################################

        if question_type == "technology_career":

            technology_response = build_technology_response(
                question,
                technology_map
            )

            if technology_response:

                print(Fore.CYAN + "=" * 60)
                print(Fore.GREEN + "                         CEVAP")
                print(Fore.CYAN + "=" * 60)

                print(
                    Fore.WHITE
                    + technology_response
                )

                print(
                    Fore.CYAN
                    + "\n"
                    + "=" * 60
                )

                continue


        ####################################################
        # Comparison
        # Deterministic Python Builder
        ####################################################

        if question_type == "comparison":

            print(
                Fore.CYAN
                + "\nAI Career Mentor düşünüyor...\n"
            )

            response = build_comparison_table(parsed_context)

            print(Fore.CYAN + "=" * 60)
            print(Fore.GREEN + "                         CEVAP")
            print(Fore.CYAN + "=" * 60)

            clean_response = response.replace("<br>", "\n")
            console.print(Markdown(clean_response))

            print(
                Fore.CYAN
                + "\n"
                + "=" * 60
            )

            continue


        system_prompt = get_prompt(question_type)

        print(
            Fore.CYAN
            + "\nAI Career Mentor düşünüyor...\n"
        )

        print(Fore.CYAN + "=" * 60)
        print(Fore.GREEN + "                         CEVAP")
        print(Fore.CYAN + "=" * 60)


        response = ask_llm(
            question=question,
            context=context,
            system_prompt=system_prompt,
            question_type=question_type
        )

        clean_response = response.replace("<br>", "\n")
        console.print(Markdown(clean_response))

        print(
            Fore.CYAN
            + "\n"
            + "=" * 60
        )


if __name__ == "__main__":
    main()