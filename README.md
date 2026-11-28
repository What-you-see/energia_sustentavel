# energia_sustentavel
# Contribuição: Soluções em Energias Renováveis e Sustentáveis — Citizen Assist AI

Nome: Pedro Vianna de Toledo Barros

RM:570747

## 1. Identificação da Contribuição
Este módulo apresenta a contribuição da disciplina Soluções em Energias Renováveis e Sustentáveis ao projeto Citizen Assist AI, sem necessidade de hardware físico.

- Público-alvo: Moradores residenciais urbanos buscando reduzir gastos com energia elétrica e tomar decisões mais sustentáveis.
- Necessidade energética: Reduzir o consumo mensal em kWh, avaliar custos/viabilidade e comparar uma medida de eficiência energética com uma alternativa de fonte renovável (energia solar fotovoltaica).

## 2. Dados, Fontes e Premissas
- Fonte de referência: Empresa de Pesquisa Energética (EPE — Dados Abertos de Consumo Mensal de Energia Elétrica e Anuário Estatístico) e referências de consumo residencial PROCEL/ANEEL.
- Arquivo: data/consumo_residencial.csv (contém premissas e estimativas claramente indicadas, unidade em kWh/mês, tarifa em R$/kWh, emissão em kgCO2/kWh e investimento em R$).
- Limitações: Estimativas não são resultados garantidos; dependem de hábitos de uso, incidência solar, condições da instalação e tarifas/regras locais.

## 3. Como Executar
Na raiz do repositório:

bash
python energia_sustentavel/energy_assistant.py
