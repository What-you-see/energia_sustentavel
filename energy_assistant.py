from pathlib import Path
import csv

DATA_PATH = Path(__file__).parent / "data" / "consumo_residencial.csv"


def carregar_cenarios(caminho: Path = DATA_PATH) -> list[dict]:
    cenarios = []
    with caminho.open(mode="r", encoding="utf-8", newline="") as arquivo:
        leitor = csv.DictReader(arquivo)
        for linha in leitor:
            consumo = float(linha["consumo_mensal_kwh"])
            tarifa = float(linha["tarifa_kwh_brl"])
            emissao = float(linha["fator_emissao_kgco2_kwh"])
            investimento = float(linha["custo_estimado_investimento_brl"])

            cenarios.append({
                "cenario": linha["cenario"],
                "descricao": linha["descricao"],
                "consumo_mensal_kwh": consumo,
                "tarifa_kwh_brl": tarifa,
                "custo_mensal_brl": round(consumo * tarifa, 2),
                "emissao_mensal_kgco2": round(consumo * emissao, 2),
                "investimento_brl": investimento,
                "observacao_dado": linha["observacao_dado"],
            })
    return cenarios


def comparar_alternativas(cenarios: list[dict]) -> dict:
    base = next(c for c in cenarios if c["cenario"] == "base")
    comparacoes = []

    for item in cenarios:
        if item["cenario"] == "base":
            continue

        economia_kwh = round(base["consumo_mensal_kwh"] - item["consumo_mensal_kwh"], 2)
        economia_brl = round(base["custo_mensal_brl"] - item["custo_mensal_brl"], 2)
        co2_evitado_kg = round(base["emissao_mensal_kgco2"] - item["emissao_mensal_kgco2"], 2)
        payback_meses = (
            round(item["investimento_brl"] / economia_brl, 1)
            if economia_brl > 0 and item["investimento_brl"] > 0
            else None
        )

        comparacoes.append({
            "cenario": item["cenario"],
            "descricao": item["descricao"],
            "economia_mensal_kwh": economia_kwh,
            "economia_mensal_brl": economia_brl,
            "co2_evitado_mensal_kg": co2_evitado_kg,
            "investimento_brl": item["investimento_brl"],
            "payback_estimado_meses": payback_meses,
            "observacao_dado": item["observacao_dado"],
        })

    return {"base": base, "alternativas": comparacoes}


def responder_citizen_assist(pergunta_usuario: str) -> str:
    cenarios = carregar_cenarios()
    analise = comparar_alternativas(cenarios)
    base = analise["base"]

    linhas = [
        "Citizen Assist AI — Orientacao de Energia e Sustentabilidade",
        f"Contexto analisado: {base['descricao']} (Base: {base['consumo_mensal_kwh']} kWh/mes | R$ {base['custo_mensal_brl']:.2f}/mes).",
        f"Pergunta considerada: \"{pergunta_usuario}\"",
        "",
        "Comparacao mensal das alternativas:",
    ]

    for alt in analise["alternativas"]:
        payback_txt = (
            f"~{alt['payback_estimado_meses']} meses"
            if alt["payback_estimado_meses"] is not None
            else "nao aplicavel"
        )
        linhas.append(
            f"- {alt['descricao']}: economia de {alt['economia_mensal_kwh']} kWh/mes "
            f"(R$ {alt['economia_mensal_brl']:.2f}/mes), reducao estimada de "
            f"{alt['co2_evitado_mensal_kg']} kg CO2/mes | Investimento: R$ {alt['investimento_brl']:.2f} "
            f"| Payback simples estimado: {payback_txt}."
        )

    linhas.extend([
        "",
        "Limitacoes e premissas:",
        "- Valores de consumo, tarifa (R$ 0,90/kWh), fator de emissao e payback sao estimativas/premissas e NAO representam garantia de economia ou geracao.",
        "- Viabilidade real depende do perfil de uso, irradiacao local, condicoes do imovel e regras tarifarias/compensacao vigentes.",
        "Fontes de referencia: EPE (Dados Abertos - Consumo de Energia Elétrica / Anuário Estatístico) e metodologias PROCEL/ANEEL de consumo residencial.",
    ])

    return "\n".join(linhas)


if __name__ == "__main__":
    print(responder_citizen_assist("Como posso reduzir minha conta de luz e usar energia limpa?"))
