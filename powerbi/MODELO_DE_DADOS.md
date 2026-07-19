# Modelo de Dados — Toronto LTDA (Power BI)

Esquema **estrela**: 4 dimensões no topo, 5 fatos embaixo. Toda relação é
**1 → muitos** (lado 1 = dimensão, lado muitos = fato), com filtro **single
direction** (da dimensão para o fato). Este é o padrão que o Power BI espera e
que evita ambiguidade.

```
              dim_calendario
                    │ (Data)
      ┌─────────────┼───────────────┬───────────────┬──────────────┐
      ▼             ▼               ▼               ▼              ▼
 fato_pedidos  fato_financeiro  fato_estoque  fato_atividades  fato_funil
      ▲             ▲               ▲               ▲              ▲
      │             │               │               │              │
 dim_produtos  dim_clientes    dim_produtos    dim_vendedores  dim_vendedores
 dim_clientes                                  dim_clientes    dim_clientes
 dim_vendedores
```

## Relações a criar (Model view → arrastar campo a campo)

| # | Dimensão (lado 1) | Campo | Fato (lado muitos) | Campo | Ativa? |
|---|---|---|---|---|---|
| 1 | dim_calendario | Data | fato_pedidos | data_pedido | ✅ |
| 2 | dim_calendario | Data | fato_financeiro | data_emissao | ✅ |
| 3 | dim_calendario | Data | fato_estoque | data_mov | ✅ |
| 4 | dim_calendario | Data | fato_atividades | data_atividade | ✅ |
| 5 | dim_calendario | Data | fato_funil | data_abertura | ✅ |
| 6 | dim_produtos | id_produto | fato_pedidos | id_produto | ✅ |
| 7 | dim_produtos | id_produto | fato_estoque | id_produto | ✅ |
| 8 | dim_clientes | id_cliente | fato_pedidos | id_cliente | ✅ |
| 9 | dim_clientes | id_cliente | fato_financeiro | id_cliente | ✅ |
| 10 | dim_clientes | id_cliente | fato_atividades | id_cliente | ✅ |
| 11 | dim_clientes | id_cliente | fato_funil | id_cliente | ✅ |
| 12 | dim_vendedores | id_vendedor | fato_pedidos | id_vendedor | ✅ |
| 13 | dim_vendedores | id_vendedor | fato_atividades | id_vendedor | ✅ |
| 14 | dim_vendedores | id_vendedor | fato_funil | id_vendedor | ✅ |

**Cardinalidade:** todas 1:*  ·  **Direção do filtro:** Single (dimensão → fato).

## Decisão de modelagem (importante — mostra maturidade)

`dim_clientes` tem a coluna `id_vendedor` (o vendedor dono da carteira). **NÃO**
crie relação `dim_vendedores → dim_clientes`. Se criar, o Power BI teria dois
caminhos até `fato_pedidos` (via cliente e direto), gerando **ambiguidade/loop**.
Os fatos já carregam `id_vendedor` diretamente, então a relação #12–14 basta.
Deixe `dim_clientes[id_vendedor]` como coluna simples (referência), sem relação.

## Marcar a dimensão de data

Selecione a tabela `dim_calendario` → aba **Table tools** → **Mark as date
table** → campo **Data**. Sem isso, as medidas de time intelligence (YTD, YoY,
MoM) não funcionam corretamente.

## Ocultar dos visuais (higiene do modelo)

Oculte (botão direito → Hide) as chaves técnicas que ninguém arrasta pra um
gráfico: todos os `id_*` nos fatos, `cnpj_limpo`, `cnpj_valido`. Mantenha
visíveis os campos descritivos (nome, categoria, região, segmento, etc.).
