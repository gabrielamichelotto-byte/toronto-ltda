# -*- coding: utf-8 -*-
# ============================================================
# validar_entrega.py — Orquestrador de entrega Toronto LTDA
# ------------------------------------------------------------
# Roda o pipeline completo NA ORDEM OBRIGATORIA e valida cada
# etapa. Para na primeira falha (regra: zero avanco com falha).
# Um comando -> projeto inteiro validado para entrega ao cliente.
#
#   python validar_entrega.py
#
# Exit code 0 = tudo passou (pronto para o cliente)
# Exit code 1 = falhou (etapa apontada na saida)
# ============================================================
import subprocess
import sys
import os
import time

BASE = os.path.dirname(os.path.abspath(__file__))

# Cada etapa: (rotulo, script, eh_gate)
#   eh_gate=True  -> script de auditoria; falha dele bloqueia a entrega
#   eh_gate=False -> script de geracao; precisa apenas rodar sem erro
ETAPAS = [
    ("1. Geracao de dados",        "gerar_dados.py",                 False),
    ("2. ETL + banco SQLite",      "etl_pipeline.py",                False),
    ("3. GATE: auditoria do banco", "auditoria.py",                  True),
    ("4. Dashboard interativo",    "gerar_dashboard.py",             False),
    ("5. Relatorio Excel",         "gerar_excel.py",                 False),
    ("6. Painel cancelamentos",    "gerar_painel_cancelamentos.py",  False),
    ("6. Painel conversao",        "gerar_painel_conversao.py",      False),
    ("6. Painel funil",            "gerar_painel_funil.py",          False),
    ("6. Painel mix",              "gerar_painel_mix.py",            False),
    ("7. GATE: auditoria completa (DB x HTML)", "auditoria_completa.py", True),
]

LINHA = "=" * 64


def roda(rotulo, script, eh_gate):
    caminho = os.path.join(BASE, script)
    if not os.path.exists(caminho):
        print(f"\n[ X ] {rotulo}: script nao encontrado -> {script}")
        return False

    tag = "GATE " if eh_gate else "RODA "
    print(f"\n{LINHA}")
    print(f"[ {tag}] {rotulo}  ({script})")
    print(LINHA)

    env = dict(os.environ)
    env["PYTHONIOENCODING"] = "utf-8"  # evita erro de encoding no console Windows

    t0 = time.time()
    res = subprocess.run([sys.executable, caminho], cwd=BASE, env=env)
    dt = time.time() - t0

    if res.returncode != 0:
        print(f"\n[ FALHOU ] {rotulo} retornou codigo {res.returncode} ({dt:.1f}s)")
        return False

    print(f"\n[ OK ] {rotulo} ({dt:.1f}s)")
    return True


def main():
    print(LINHA)
    print("  VALIDACAO DE ENTREGA - Toronto LTDA")
    print("  Pipeline completo + auditorias, com bloqueio na falha")
    print(LINHA)

    inicio = time.time()
    for rotulo, script, eh_gate in ETAPAS:
        if not roda(rotulo, script, eh_gate):
            print(f"\n{LINHA}")
            print("  RESULTADO: REPROVADO")
            print(f"  Bloqueado em: {rotulo}")
            print("  Corrija a etapa acima antes de entregar ao cliente.")
            print(LINHA)
            sys.exit(1)

    total = time.time() - inicio
    print(f"\n{LINHA}")
    print("  RESULTADO: APROVADO")
    print(f"  Todas as etapas passaram em {total:.1f}s.")
    print("  Projeto validado e pronto para entrega ao cliente.")
    print(LINHA)
    sys.exit(0)


if __name__ == "__main__":
    main()
