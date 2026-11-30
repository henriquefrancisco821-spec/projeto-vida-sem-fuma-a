"""Grava os dados iniciais do app (CONTEXTO_IA.md, seções 4.6 e 5).

Uso (dentro da pasta backend, com o .venv ativo), DEPOIS do criar_banco.py:
    python dados_iniciais.py

Pode rodar quantas vezes quiser: o que já existe não é duplicado.
Sprint 2: marcos de saúde. Sprint 3: UBS e CAPS AD. Sprint 4: conteúdos educativos.
"""
import csv
from pathlib import Path

from sqlalchemy import func, select

from app.database import SessionLocal
from app.models import Conquista, UnidadeSaude

# Lista de UBS e CAPS AD da cidade de São Paulo. De onde veio cada dado: dados/FONTES.md
ARQUIVO_UNIDADES = Path(__file__).parent / "dados" / "unidades_saude.csv"

MINUTO = 60
HORA = 60 * MINUTO
DIA = 24 * HORA

# Marcos de recuperação da saúde. "criterio" = segundos sem fumar para atingir o marco.
# Mesmos prazos e textos da tela de Progresso do front (prazos aproximados, para fins educativos).
MARCOS_DE_SAUDE = [
    ("20 minutos", "Batimentos e pressão começam a voltar ao normal", 20 * MINUTO),
    ("12 horas", "O monóxido de carbono no sangue volta ao normal", 12 * HORA),
    ("2 dias", "Olfato e paladar começam a melhorar", 2 * DIA),
    ("2 semanas", "A circulação melhora e caminhar fica mais fácil", 14 * DIA),
    ("3 meses", "A função dos pulmões aumenta", 90 * DIA),
    ("1 ano", "O risco de doença do coração cai pela metade", 365 * DIA),
]


def gravar_marcos(db) -> int:
    """Grava os marcos que ainda não existem. Devolve quantos foram criados."""
    ja_existem = set(db.scalars(select(Conquista.titulo)))
    novos = [
        Conquista(titulo=titulo, descricao=descricao, tipo="saude", criterio=str(segundos))
        for titulo, descricao, segundos in MARCOS_DE_SAUDE
        if titulo not in ja_existem
    ]
    db.add_all(novos)
    return len(novos)


def ler_unidades(arquivo: Path = ARQUIVO_UNIDADES) -> list[dict]:
    """Lê o CSV (separado por ponto e vírgula). Telefone vazio vira None."""
    with open(arquivo, encoding="utf-8", newline="") as f:
        return [
            {
                "nome": linha["nome"].strip(),
                "tipo": linha["tipo"].strip(),
                "endereco": linha["endereco"].strip(),
                "telefone": linha["telefone"].strip() or None,
                "latitude": float(linha["latitude"]),
                "longitude": float(linha["longitude"]),
            }
            for linha in csv.DictReader(f, delimiter=";")
        ]


def gravar_unidades(db, arquivo: Path = ARQUIVO_UNIDADES) -> tuple[int, int]:
    """Cria as unidades novas e atualiza as que já existem (mesmo nome e tipo).
    Assim, quem corrigir um telefone no CSV só precisa rodar o script de novo.
    Devolve (criadas, atualizadas)."""
    existentes = {(u.nome, u.tipo): u for u in db.scalars(select(UnidadeSaude))}
    criadas = atualizadas = 0
    for dados in ler_unidades(arquivo):
        unidade = existentes.get((dados["nome"], dados["tipo"]))
        if unidade is None:
            db.add(UnidadeSaude(**dados))
            criadas += 1
        elif any(getattr(unidade, campo) != valor for campo, valor in dados.items()):
            for campo, valor in dados.items():
                setattr(unidade, campo, valor)
            atualizadas += 1
    return criadas, atualizadas


if __name__ == "__main__":
    db = SessionLocal()
    try:
        criados = gravar_marcos(db)
        criadas, atualizadas = gravar_unidades(db)
        db.commit()
        total = db.scalar(select(func.count()).select_from(Conquista))
        print(f"Marcos de saúde: {criados} criados agora, {total} no banco.")
        total_ubs = db.scalar(select(func.count()).where(UnidadeSaude.tipo == "UBS"))
        total_caps = db.scalar(select(func.count()).where(UnidadeSaude.tipo == "CAPS AD"))
        print(f"Unidades de saúde: {criadas} criadas e {atualizadas} atualizadas agora; "
              f"{total_ubs} UBS e {total_caps} CAPS AD no banco.")
    finally:
        db.close()
