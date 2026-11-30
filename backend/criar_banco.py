"""Cria as tabelas do banco a partir do models.py.

Uso (dentro da pasta backend, com o .venv ativo):
    python criar_banco.py

O create_all só CRIA tabelas que não existem; ele não altera as que já existem.
Por isso, depois dele, a função acrescentar_colunas_novas() adiciona as colunas
novas (que aceitam nulo) em tabelas antigas. Assim, ninguém perde os dados de teste
quando o models.py ganha uma coluna opcional (ex.: conteudo.fonte na Sprint 4).
Mudança maior (renomear, apagar ou tornar obrigatória uma coluna): apague o
vida_sem_fumaca.db e rode de novo.
"""
from sqlalchemy import inspect, text
from sqlalchemy.schema import CreateColumn

from app.database import Base, engine
from app import models  # noqa: F401  (importar registra as tabelas no Base)


def acrescentar_colunas_novas(motor=engine) -> list[str]:
    """Migração simples: ALTER TABLE ... ADD COLUMN para colunas que estão no models.py
    mas ainda não existem no banco. Devolve a lista do que foi acrescentado."""
    inspetor = inspect(motor)
    tabelas_no_banco = set(inspetor.get_table_names())
    acrescentadas = []
    with motor.begin() as conexao:
        for tabela in Base.metadata.sorted_tables:
            if tabela.name not in tabelas_no_banco:
                continue  # tabela nova: o create_all cria inteira
            existentes = {c["name"] for c in inspetor.get_columns(tabela.name)}
            for coluna in tabela.columns:
                if coluna.name in existentes:
                    continue
                if not coluna.nullable:
                    raise SystemExit(
                        f"A coluna obrigatória {tabela.name}.{coluna.name} não existe no banco. "
                        "Apague o vida_sem_fumaca.db e rode de novo."
                    )
                definicao = CreateColumn(coluna).compile(dialect=motor.dialect)
                conexao.execute(text(f"ALTER TABLE {tabela.name} ADD COLUMN {definicao}"))
                acrescentadas.append(f"{tabela.name}.{coluna.name}")
    return acrescentadas


if __name__ == "__main__":
    Base.metadata.create_all(bind=engine)
    novas = acrescentar_colunas_novas()
    tabelas = sorted(Base.metadata.tables)
    print(f"Banco pronto com {len(tabelas)} tabelas:")
    for nome in tabelas:
        print(" -", nome)
    if novas:
        print("Colunas acrescentadas agora:", ", ".join(novas))
