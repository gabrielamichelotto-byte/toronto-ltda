"""
Toronto LTDA — Exportação do modelo estrela para Power BI
=========================================================
Lê o banco `toronto_ltda.db` (output do ETL) e exporta cada tabela como CSV
limpo, pronto para importar no Power BI Desktop SEM o bug de locale/decimais.

Convenções de saída (bulletproof para import "English (United States)"):
  - Encoding : UTF-8 com BOM (utf-8-sig)  -> acentos corretos (Negociação, Rosé)
  - Decimais : ponto  "."                 -> 8907.46
  - Separador: vírgula ","
  - Datas    : ISO  YYYY-MM-DD
  - Colunas  : mantém os nomes do banco (o modelo/DAX referencia esses nomes)

Também gera a dimensão que o banco NÃO tem e o Power BI PRECISA:
  - dim_calendario  -> chave de time intelligence (YTD, YoY, MoM)

Saída: powerbi/dados_powerbi/*.csv

Uso:
    python powerbi/exportar_para_powerbi.py
"""

import os
import sqlite3
import pandas as pd

# ---------------------------------------------------------------- caminhos
AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(AQUI)
DB = os.path.join(RAIZ, "toronto_ltda.db")
SAIDA = os.path.join(AQUI, "dados_powerbi")
os.makedirs(SAIDA, exist_ok=True)

TABELAS = [
    "dim_vendedores",
    "dim_clientes",
    "dim_produtos",
    "fato_pedidos",
    "fato_financeiro",
    "fato_estoque",
    "fato_atividades",
    "fato_funil",
]

# nomes PT-BR para a dimensão calendário
MESES = ["Jan", "Fev", "Mar", "Abr", "Mai", "Jun",
         "Jul", "Ago", "Set", "Out", "Nov", "Dez"]
MESES_FULL = ["Janeiro", "Fevereiro", "Março", "Abril", "Maio", "Junho",
              "Julho", "Agosto", "Setembro", "Outubro", "Novembro", "Dezembro"]
DIAS = ["Segunda", "Terça", "Quarta", "Quinta", "Sexta", "Sábado", "Domingo"]


def exportar_csv(df: pd.DataFrame, nome: str) -> None:
    caminho = os.path.join(SAIDA, f"{nome}.csv")
    df.to_csv(caminho, index=False, encoding="utf-8-sig",
              sep=",", decimal=".", date_format="%Y-%m-%d")
    print(f"  {nome:<20} {len(df):>7,} linhas  {len(df.columns)} colunas")


def gerar_dim_calendario(inicio: str, fim: str) -> pd.DataFrame:
    """Dimensão de datas contínua (sem buracos) cobrindo anos inteiros."""
    ini = pd.Timestamp(inicio[:4] + "-01-01")
    fimm = pd.Timestamp(fim[:4] + "-12-31")
    datas = pd.date_range(ini, fimm, freq="D")
    df = pd.DataFrame({"Data": datas})
    df["Ano"] = df.Data.dt.year
    df["Trimestre"] = df.Data.dt.quarter
    df["NomeTrimestre"] = "T" + df.Trimestre.astype(str)
    df["Mes"] = df.Data.dt.month
    df["NomeMes"] = df.Mes.map(lambda m: MESES[m - 1])
    df["NomeMesCompleto"] = df.Mes.map(lambda m: MESES_FULL[m - 1])
    # chave inteira ordenável AAAAMM (para ordenar "MesAno" no Power BI)
    df["AnoMes"] = df.Ano * 100 + df.Mes
    df["MesAno"] = df.NomeMes + "/" + df.Ano.astype(str).str[-2:]
    df["DiaDoMes"] = df.Data.dt.day
    df["DiaSemanaNum"] = df.Data.dt.weekday + 1          # 1=Segunda ... 7=Domingo
    df["NomeDiaSemana"] = df.Data.dt.weekday.map(lambda d: DIAS[d])
    df["FimDeSemana"] = df.Data.dt.weekday.isin([5, 6])
    return df


def main() -> None:
    if not os.path.exists(DB):
        raise SystemExit(f"Banco não encontrado: {DB}\nRode o pipeline antes (ver CLAUDE.md).")

    print("Exportando modelo estrela para Power BI...\n")
    con = sqlite3.connect(DB)

    # 1) tabelas do banco -------------------------------------------------
    for t in TABELAS:
        df = pd.read_sql_query(f"SELECT * FROM {t}", con)
        # normaliza colunas de data conhecidas para datetime (import limpo)
        for col in df.columns:
            if col.startswith("data_"):
                df[col] = pd.to_datetime(df[col], errors="coerce")
        exportar_csv(df, t)

    # 2) dimensão calendário (não existe no banco) ------------------------
    faixa = con.execute(
        "SELECT MIN(data_pedido), MAX(data_pedido) FROM fato_pedidos"
    ).fetchone()
    con.close()
    dim_cal = gerar_dim_calendario(faixa[0], faixa[1])
    exportar_csv(dim_cal, "dim_calendario")

    print(f"\nOK. {len(TABELAS) + 1} arquivos em: {SAIDA}")
    print("Próximo: importar no Power BI com Locale = English (United States).")
    print("Guia completo em powerbi/COMO_MONTAR_O_PBIX.md")


if __name__ == "__main__":
    main()
