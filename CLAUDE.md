# CLAUDE.md — Toronto LTDA

> Carregado automaticamente pelo Claude Code ao abrir esta pasta.
> Contexto do projeto — não apagar.

---

## Projeto

**Toronto LTDA — Portfolio de Dados**
Pipeline completo de dados sobre uma importadora fictícia de vinhos premium B2B:
geração de dados sintéticos → ETL → banco SQLite → dashboard interativo → relatório Excel.

**Finalidade:** portfólio técnico para prospecção e apresentação profissional.

---

## Pipeline de execução (ordem obrigatória)

```bash
python gerar_dados.py          # Gera CSVs brutos em dados_crus/
python etl_pipeline.py         # ETL: limpa, deriva campos, grava toronto_ltda.db
python auditoria.py            # Valida qualidade do banco (exit 0 = ok)
python gerar_dashboard.py      # Gera dashboard.html / index.html
python gerar_excel.py          # Gera Toronto_LTDA_Relatorio.xlsx
```

Painéis analíticos opcionais (rodar após gerar_dashboard.py):
```bash
python gerar_painel_cancelamentos.py
python gerar_painel_conversao.py
python gerar_painel_funil.py
python gerar_painel_mix.py
```

Auditoria end-to-end (roda checks DB × HTML):
```bash
python auditoria_completa.py
```

**Validação de entrega (1 comando — recomendado antes de entregar ao cliente):**
```bash
python validar_entrega.py      # Roda TODO o pipeline + auditorias na ordem,
                               # com gates que BLOQUEIAM na 1ª falha.
                               # exit 0 = aprovado / exit 1 = reprovado (etapa apontada)
```

---

## Estrutura de pastas

```
TORONTO LTDA/
├── dados_crus/                ← CSVs gerados por gerar_dados.py
├── dados_tratados/            ← dados intermediários
├── toronto_ltda.db            ← banco SQLite (output do ETL)
├── index.html                 ← dashboard final (GitHub Pages)
├── dashboard.html             ← cópia local do dashboard
├── Toronto_LTDA_Relatorio.xlsx ← relatório Excel
├── gerar_dados.py
├── etl_pipeline.py
├── auditoria.py               ← validação do banco
├── auditoria_completa.py      ← 18 checks DB × HTML (exit 1 se falhar)
├── validar_entrega.py         ← orquestrador: pipeline + auditorias com gates
├── gerar_dashboard.py
├── gerar_excel.py
├── queries.sql                ← 12 queries de BI
├── requirements.txt
└── chartjs.min.js             ← Chart.js offline
```

---

## Cronograma / status das etapas

| # | Etapa | Status | Validação |
|---|-------|--------|-----------|
| 1 | Geração de dados (`gerar_dados.py`) | ✅ concluído | ✅ |
| 2 | ETL + banco SQLite (`etl_pipeline.py`) | ✅ concluído | ✅ |
| 3 | Auditoria do banco (`auditoria.py`) | ✅ concluído | ✅ |
| 4 | Dashboard interativo (`gerar_dashboard.py`) | ✅ concluído | ✅ |
| 5 | Relatório Excel (`gerar_excel.py`) | ✅ concluído | ✅ |
| 6 | Painéis analíticos complementares | ✅ concluído | ✅ |
| 7 | Auditoria end-to-end (`auditoria_completa.py`) | ✅ concluído | ✅ |
| 8 | Publicação GitHub Pages | ✅ concluído | ✅ |

> Atualizar status ao iniciar e concluir cada etapa.

---

## Regras deste projeto

> Fonte única de verdade. Estas regras valem TODA sessão — não dependem de memória.

### Processo e validação

1. **Cronograma por prioridade** — antes de executar, listar todos os itens e ordenar
   por urgência (P1 bloqueador → P2 alto → P3 médio → P4 baixo). Propor o cronograma e
   **aguardar confirmação** antes de começar. Trabalhar **um tópico por vez**, do P1 em
   diante. Só avançar quando o item atual estiver **100% resolvido e funcional**, e
   confirmar com a usuária antes de passar ao próximo.
2. **Validação automática** — ao concluir qualquer etapa, rodar a auditoria correspondente
   (`auditoria.py` / `auditoria_completa.py`) ou `validar_entrega.py` antes de avançar.
   Nunca declarar etapa concluída sem validação aprovada.
3. **Auditoria empírica** — provar o resultado com checagens concretas (datas no padrão,
   duplicatas por PK, nulos inesperados, tipos de coluna, campos derivados). Nunca confiar
   em "rodou sem erro".
4. **Zero avanço com falha** — qualquer check reprovado = bloqueio. Apresentar solução e
   aguardar aprovação antes de corrigir.
5. **Sequência obrigatória** — nunca pular etapas do pipeline.

### Dados e contexto

6. **Contexto isolado** — este projeto não usa dados, exemplos ou referências de outros
   projetos. Regra inquebrável.
7. **Dados 100% fictícios** — semente aleatória fixa (resultados reproduzíveis). Quando um
   dado faltar ou um resultado parecer implausível (lista vazia, janela curta, distribuição
   colapsada), **completar de forma aleatória e razoável** — não tratar como bloqueador nem
   pedir confirmação. Registrar o critério adotado (tooltip/legenda/código).

### Layout e painéis HTML

8. **Layouts aprovados são imutáveis** — zero alteração visual sem instrução explícita.
9. **Template base obrigatório** — todo novo painel BI parte da estrutura-base definida
   (tema cream `#f5f0e8`, sidebar 210px, logo 96px sem texto, Inter font, Chart.js v4.4.4
   local). Só mudam: dados, cor de acento, seções/abas e nome do arquivo. Não reinventar
   layout, tema ou convenções.
10. **Verificação empírica de painel** — ao gerar/alterar qualquer painel HTML, validar via
    JS (não só visual) antes de declarar concluído:
    - `.app` tem `width:100%` (obrigatório — sem isso cola à esquerda);
    - confirmar `document.querySelector('.app').offsetWidth === window.innerWidth`;
    - Inter font carregada · logo 96px sem texto · sem logo no topbar;
    - 4 links de navegação cruzada presentes · `__DATA__` substituído · `chartjs.min.js` local;
    - **tirar screenshot de confirmação** após qualquer mudança de layout.

---

## Stack técnica

- Python 3.12+ · Pandas · NumPy · OpenPyXL
- SQLite (banco `toronto_ltda.db`)
- Chart.js 4.4.4 (offline, `chartjs.min.js`)
- HTML/CSS/JS — arquivo único, sem servidor

---

## Schema dimensional

```
dim_vendedores ──┐
dim_clientes   ──┼──▶ fato_pedidos
dim_produtos   ──┘         │
                           ├──▶ fato_financeiro
                           ├──▶ fato_estoque
                           ├──▶ fato_atividades
                           └──▶ fato_funil
```

---

## Comandos rápidos

```bash
# Instalar dependências
pip install -r requirements.txt

# Pipeline completo do zero
python gerar_dados.py && python etl_pipeline.py && python auditoria.py && python gerar_dashboard.py && python gerar_excel.py

# Só validar banco
python auditoria.py

# Auditoria completa (DB + HTML)
python auditoria_completa.py

# Abrir dashboard no browser (Windows)
start index.html
```
