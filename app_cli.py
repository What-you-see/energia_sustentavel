from energy_assistant import responder_citizen_assist


def executar_assistente_interativo() -> None:
    print("Citizen Assist AI - Assistente de Energia e Sustentabilidade")
    print("Digite sua duvida (ou 'sair' para encerrar).\n")

    while True:
        pergunta = input("Cidadao > ").strip()
        if not pergunta:
            continue
        if pergunta.lower() in {"sair", "exit", "q"}:
            print("Encerrando assistente.")
            break

        consumo_txt = input("Consumo mensal em kWh (Enter para usar padrao de 250 kWh): ").strip()
        consumo_val = None
        if consumo_txt:
            try:
                consumo_val = float(consumo_txt.replace(",", "."))
            except ValueError:
                print("Valor invalido; usando padrao de 250 kWh.\n")
                consumo_val = None

        print("\n" + responder_citizen_assist(pergunta, consumo_val) + "\n")


if __name__ == "__main__":
    executar_assistente_interativo()
