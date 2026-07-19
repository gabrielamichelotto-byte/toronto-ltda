# Receituário DAX — Toronto LTDA

Medidas prontas para colar no Power BI (**Modeling → New measure**, uma por vez).
Crie uma tabela vazia chamada **_Medidas** (Enter data → tabela sem colunas) e
guarde todas as medidas ali — mantém o modelo organizado.

Nomes de colunas seguem o schema do banco. Receita considera apenas pedidos
**Faturado** (exclui Devolvido/Cancelado) — decisão de negócio explícita.

---

## 1. Base — Receita, Custo, Margem

```dax
Receita Líquida =
CALCULATE ( SUM ( fato_pedidos[valor_liquido] ), fato_pedidos[status_pedido] = "Faturado" )
```
```dax
Receita Bruta =
CALCULATE ( SUM ( fato_pedidos[valor_bruto] ), fato_pedidos[status_pedido] = "Faturado" )
```
```dax
Custo Total =
CALCULATE (
    SUMX ( fato_pedidos, fato_pedidos[quantidade] * RELATED ( dim_produtos[custo_unit] ) ),
    fato_pedidos[status_pedido] = "Faturado"
)
```
```dax
Margem Bruta R$ = [Receita Líquida] - [Custo Total]
```
```dax
Margem Bruta % = DIVIDE ( [Margem Bruta R$], [Receita Líquida] )
```

## 2. Volume e ticket

```dax
Qtd Pedidos =
CALCULATE ( DISTINCTCOUNT ( fato_pedidos[id_pedido] ), fato_pedidos[status_pedido] = "Faturado" )
```
```dax
Qtd Itens Vendidos =
CALCULATE ( SUM ( fato_pedidos[quantidade] ), fato_pedidos[status_pedido] = "Faturado" )
```
```dax
Ticket Médio = DIVIDE ( [Receita Líquida], [Qtd Pedidos] )
```
```dax
Clientes Ativos =
CALCULATE ( DISTINCTCOUNT ( fato_pedidos[id_cliente] ), fato_pedidos[status_pedido] = "Faturado" )
```

## 3. Devoluções e cancelamentos

```dax
Valor Devolvido =
CALCULATE ( SUM ( fato_pedidos[valor_liquido] ), fato_pedidos[status_pedido] = "Devolvido" )
```
```dax
Valor Cancelado =
CALCULATE ( SUM ( fato_pedidos[valor_liquido] ), fato_pedidos[status_pedido] = "Cancelado" )
```
```dax
Taxa Devolução % =
DIVIDE ( [Valor Devolvido], [Receita Líquida] + [Valor Devolvido] )
```

## 4. Time intelligence (requer dim_calendario marcada como Date table)

```dax
Receita YTD = TOTALYTD ( [Receita Líquida], dim_calendario[Data] )
```
```dax
Receita Mês Anterior =
CALCULATE ( [Receita Líquida], DATEADD ( dim_calendario[Data], -1, MONTH ) )
```
```dax
Crescimento MoM % =
DIVIDE ( [Receita Líquida] - [Receita Mês Anterior], [Receita Mês Anterior] )
```
```dax
Receita Ano Anterior =
CALCULATE ( [Receita Líquida], SAMEPERIODLASTYEAR ( dim_calendario[Data] ) )
```
```dax
Crescimento YoY % =
DIVIDE ( [Receita Líquida] - [Receita Ano Anterior], [Receita Ano Anterior] )
```

## 5. Meta e atingimento

```dax
Meta Mensal Equipe = SUM ( dim_vendedores[meta_mensal] )
```
```dax
Meta do Período =
[Meta Mensal Equipe] * DISTINCTCOUNT ( dim_calendario[AnoMes] )
```
```dax
Atingimento de Meta % = DIVIDE ( [Receita Líquida], [Meta do Período] )
```

## 6. Financeiro e inadimplência

```dax
Total Emitido = SUM ( fato_financeiro[valor] )
```
```dax
Inadimplência R$ =
CALCULATE ( SUM ( fato_financeiro[valor] ), fato_financeiro[status_titulo] = "Vencido" )
```
```dax
Inadimplência % = DIVIDE ( [Inadimplência R$], [Total Emitido] )
```
```dax
Atraso Médio (dias) =
CALCULATE ( AVERAGE ( fato_financeiro[dias_atraso] ), fato_financeiro[status_titulo] = "Vencido" )
```
```dax
Prazo Médio de Recebimento =
AVERAGEX (
    FILTER ( fato_financeiro, fato_financeiro[status_titulo] = "Pago" ),
    DATEDIFF ( fato_financeiro[data_emissao], fato_financeiro[data_pagamento], DAY )
)
```

## 7. Funil de vendas

```dax
Oportunidades = DISTINCTCOUNT ( fato_funil[id_oportunidade] )
```
```dax
Valor Pipeline =
CALCULATE ( SUM ( fato_funil[valor_estimado] ),
    NOT ( fato_funil[etapa] IN { "Ganho", "Perdido" } ) )
```
```dax
Oportunidades Ganhas =
CALCULATE ( COUNTROWS ( fato_funil ), fato_funil[etapa] = "Ganho" )
```
```dax
Oportunidades Perdidas =
CALCULATE ( COUNTROWS ( fato_funil ), fato_funil[etapa] = "Perdido" )
```
```dax
Taxa de Conversão % =
DIVIDE ( [Oportunidades Ganhas], [Oportunidades Ganhas] + [Oportunidades Perdidas] )
```
```dax
Valor Ganho =
CALCULATE ( SUM ( fato_funil[valor_estimado] ), fato_funil[etapa] = "Ganho" )
```

---

## 8. Curva ABC de produtos (colunas calculadas em dim_produtos)

A curva ABC é a tua assinatura analítica. Aqui via **colunas calculadas**
(Modeling → New column, na tabela `dim_produtos`) — robusto e fácil de usar em
tabela/gráfico.

```dax
Receita Total Produto =
CALCULATE ( SUM ( fato_pedidos[valor_liquido] ), fato_pedidos[status_pedido] = "Faturado" )
```
```dax
% Receita Acumulada =
VAR atual = dim_produtos[Receita Total Produto]
VAR total = SUMX ( ALL ( dim_produtos ), dim_produtos[Receita Total Produto] )
VAR acumulado =
    SUMX (
        FILTER ( ALL ( dim_produtos ), dim_produtos[Receita Total Produto] >= atual ),
        dim_produtos[Receita Total Produto]
    )
RETURN DIVIDE ( acumulado, total )
```
```dax
Classe ABC =
SWITCH (
    TRUE (),
    dim_produtos[% Receita Acumulada] <= 0.80, "A",
    dim_produtos[% Receita Acumulada] <= 0.95, "B",
    "C"
)
```

Regra: classe **A** = produtos que somam até 80% da receita, **B** = próximos 15%,
**C** = últimos 5%. Use `Classe ABC` como eixo/legenda pra mostrar a concentração
da carteira (o achado de negócio que vende o projeto).

---

## Formatação (aplicar após criar)

- `%` (todas): formato **Percentage**, 1 casa.
- `R$` (receita/custo/margem/valores): **Currency**, símbolo R$, 0 casas.
- Dias/quantidades: **Whole number**.
