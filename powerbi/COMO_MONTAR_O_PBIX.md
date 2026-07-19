# Como montar o .pbix — Toronto LTDA (passo a passo)

Objetivo: um `Toronto_LTDA.pbix` com modelo estrela, dimensão calendário,
medidas DAX e um relatório de 3 páginas. Tempo estimado: 60–90 min.

> Pré-requisito: rodar `python powerbi/exportar_para_powerbi.py` (gera os 9 CSVs
> em `powerbi/dados_powerbi/`). Se já rodou, siga em frente.

---

## Etapa 1 — Importar os CSVs SEM o bug de decimais

Este é o passo que travou o Lojas Rosário. Faça exatamente assim:

1. Power BI Desktop → **Get data → Text/CSV**.
2. Selecione o primeiro arquivo (`dim_calendario.csv`).
3. Na janela de preview, ajuste no topo:
   - **File Origin:** `65001: Unicode (UTF-8)`
   - **Delimiter:** `Comma`
   - **Data Type Detection:** `Based on entire dataset`
4. Clique **Transform Data** (não "Load" ainda) → abre o Power Query.
5. No Power Query, com a query selecionada: aba **Home → Data source settings**
   não; use aba do passo de origem. O jeito mais simples de garantir decimais:
   clique no ícone de tipo (ABC/123) da coluna numérica → **Using Locale** →
   Data Type **Decimal Number**, Locale **English (United States)**. Faça isso
   nas colunas de valor se alguma vier como texto. Com CSV já em `.` decimal +
   UTF-8, normalmente o Power BI acerta sozinho.
6. Repita **Get data → Text/CSV** para os outros 8 arquivos.
7. **Close & Apply**.

> Regra de ouro: os CSVs já saíram com ponto decimal e datas ISO. O erro do
> Lojas Rosário acontece quando o Power BI lê `.` como separador de milhar por
> causa do locale pt-BR. Importar como **English (United States)** resolve.

## Etapa 2 — Criar as relações

Abra a **Model view** e crie as 14 relações da tabela em
`MODELO_DE_DADOS.md`. Arraste campo → campo. Confira: todas **1:***, direção
**Single**. **Não** ligue dim_vendedores a dim_clientes (evita loop — ver a nota
de modelagem no doc).

## Etapa 3 — Marcar a dimensão de data

`dim_calendario` → **Table tools → Mark as date table** → coluna **Data**.
Em `dim_calendario`, selecione **MesAno** → **Column tools → Sort by column →
AnoMes** (faz Jan/24, Fev/24… ordenar cronologicamente, não alfabético).

## Etapa 4 — Criar as medidas

Crie uma tabela **_Medidas** (Home → Enter data → OK sem digitar nada) e cole
as medidas de `MEDIDAS_DAX.md`, uma por vez. Depois as 3 colunas calculadas da
curva ABC em `dim_produtos`. Aplique a formatação (%, R$, número) indicada.

## Etapa 5 — Montar o relatório (3 páginas)

**Página 1 — Visão Executiva**
- Cartões (KPI): Receita Líquida, Margem Bruta %, Ticket Médio, Atingimento de Meta %.
- Gráfico de linha: Receita Líquida por MesAno (eixo) + Receita Ano Anterior.
- Barras: Receita Líquida por categoria (dim_produtos[categoria]).
- Mapa/barras: Receita por região (dim_clientes[regiao]).
- Segmentação (slicer): Ano, Região.

**Página 2 — Comercial & Carteira**
- Barras: Receita Líquida por vendedor + linha de Meta do Período.
- Tabela: produto, Receita Total Produto, % Receita Acumulada, Classe ABC.
- Barras 100%: Receita por Classe ABC (mostra a concentração A/B/C).
- Funil: contagem por etapa (fato_funil[etapa]); cartão Taxa de Conversão %.

**Página 3 — Financeiro**
- Cartões: Total Emitido, Inadimplência %, Prazo Médio de Recebimento.
- Linha: Inadimplência % por MesAno.
- Tabela: cliente, Total Emitido, Inadimplência R$, Atraso Médio (dias).

## Etapa 6 — Conferir contra o gabarito

Abra `GABARITO_NUMEROS.md` e confira os totais gerais (sem filtro) do teu
relatório contra os números calculados direto do banco. Bateu = modelo correto.

## Etapa 7 — Publicar (portfólio)

- **Salvar** como `Toronto_LTDA.pbix` nesta pasta `powerbi/`.
- **Publish to web** (Power BI Service, conta grátis) → gera link público
  interativo. Como os dados são 100% fictícios, publicar aberto é seguro.
- Colar o link no portfólio e no post do LinkedIn (P4).

> Nota: "Publish to web" deixa o relatório público sem autenticação. Só use
> porque o dataset é fictício — nunca com dado real de cliente.
