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


def responder_citizen_assist(pergunta_usuario: str, consumo_custom_kwh: float | None = None) -> str:
    cenarios = carregar_cenarios()
    analise = comparar_alternativas(cenarios)
    base = dict(analise["base"])
    fator_emissao = base["emissao_mensal_kgco2"] / base["consumo_mensal_kwh"]

    if consumo_custom_kwh is not None and consumo_custom_kwh > 0:
        fator_escala = consumo_custom_kwh / base["consumo_mensal_kwh"]
        base["consumo_mensal_kwh"] = round(consumo_custom_kwh, 2)
        base["custo_mensal_brl"] = round(base["consumo_mensal_kwh"] * base["tarifa_kwh_brl"], 2)
        base["emissao_mensal_kgco2"] = round(base["consumo_mensal_kwh"] * fator_emissao, 2)

        alternativas = []
        for alt in analise["alternativas"]:
            economia_kwh = round(alt["economia_mensal_kwh"] * fator_escala, 2)
            economia_brl = round(economia_kwh * base["tarifa_kwh_brl"], 2)
            co2_evitado_kg = round(economia_kwh * fator_emissao, 2)
            payback = (
                round(alt["investimento_brl"] / economia_brl, 1)
                if economia_brl > 0 and alt["investimento_brl"] > 0
                else None
            )
            alternativas.append({
                **alt,
                "economia_mensal_kwh": economia_kwh,
                "economia_mensal_brl": economia_brl,
                "co2_evitado_mensal_kg": co2_evitado_kg,
                "payback_estimado_meses": payback,
            })
    else:
        alternativas = analise["alternativas"]

    linhas = [
        "=== Citizen Assist AI | Modulo: Energias Renovaveis e Sustentaveis ===",
        f"Contexto: {base['descricao']}",
        (
            f"Consumo base considerado: {base['consumo_mensal_kwh']} kWh/mes | "
            f"Custo estimado: R$ {base['custo_mensal_brl']:.2f}/mes | "
            f"Emissao estimada: {base['emissao_mensal_kgco2']} kg CO2/mes"
        ),
        f'Pergunta do cidadao: "{pergunta_usuario}"',
        "",
        "Comparacao mensal das alternativas (mesmo periodo de 30 dias):",
    ]

    for alt in alternativas:
        payback_txt = (
            f"~{alt['payback_estimado_meses']} meses"
            if alt["payback_estimado_meses"] is not None
            else "nao aplicavel"
        )
        linhas.append(
            f"* {alt['descricao']}:\n"
            f"  - Economia mensal estimada: {alt['economia_mensal_kwh']} kWh/mes (R$ {alt['economia_mensal_brl']:.2f}/mes)\n"
            f"  - Reducao estimada de CO2: {alt['co2_evitado_mensal_kg']} kg CO2/mes\n"
            f"  - Investimento inicial estimado: R$ {alt['investimento_brl']:.2f} | Payback simples estimado: {payback_txt}"
        )

    linhas.extend([
        "",
        "Recomendacoes praticas:",
        "- Comece por eficiencia energetica e ajustes de uso (menor investimento inicial e retorno mais rapido).",
        "- Avalie energia solar fotovoltaica se houver espaco adequado, boa insolacao e horizonte de medio/longo prazo.",
        "",
        "Limitacoes e premissas:",
        "- Os valores de consumo, tarifa (R$ 0,90/kWh), fator de emissao e payback sao estimativas/premissas e NAO constituem garantia de economia ou geracao.",
        "- Resultados reais variam conforme habitos de uso, irradiacao local, condicoes do imovel e regras tarifarias/compensacao vigentes.",
        "Fontes de referencia: EPE (Dados Abertos - Consumo de Energia Eletrica / Anuario Estatistico) e metodologias PROCEL/ANEEL.",
    ])

    return "\n".join(linhas)


if __name__ == "__main__":
    print(responder_citizen_assist("Como economizar na conta de luz e comparar energia solar?"))
