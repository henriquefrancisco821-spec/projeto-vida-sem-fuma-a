"""Testes dos dados iniciais (equipe Banco). Rodar dentro de backend:  pytest
Conferem se o CSV das unidades respeita as regras da tabela unidade_saude (CONTEXTO_IA.md, seção 5)."""
import re

from sqlalchemy import func, select

from app.database import SessionLocal
from app.models import Conquista, UnidadeSaude
from dados_iniciais import ARQUIVO_UNIDADES, gravar_marcos, gravar_unidades, ler_unidades

UNIDADES = ler_unidades()


def test_tem_ubs_e_caps_ad():
    tipos = [u["tipo"] for u in UNIDADES]
    assert tipos.count("UBS") > 400
    assert tipos.count("CAPS AD") >= 30
    assert set(tipos) == {"UBS", "CAPS AD"}  # os únicos valores do CHECK do banco


def test_textos_cabem_nas_colunas():
    for u in UNIDADES:
        assert 0 < len(u["nome"]) <= 120, u["nome"]
        assert 0 < len(u["endereco"]) <= 200, u["nome"]
        assert u["telefone"] is None or len(u["telefone"]) <= 20, u["nome"]


def test_telefone_no_formato_combinado():
    for u in UNIDADES:
        if u["telefone"]:
            assert re.fullmatch(r"\(11\) \d{4,5}-\d{4}", u["telefone"]), u["telefone"]


def test_todas_ficam_na_cidade_de_sao_paulo():
    # Retângulo que contém o município (latitude negativa = sul do Equador)
    for u in UNIDADES:
        assert -24.1 < u["latitude"] < -23.3, u["nome"]
        assert -46.9 < u["longitude"] < -46.3, u["nome"]


def test_nome_e_tipo_nao_se_repetem():
    # gravar_unidades usa (nome, tipo) para saber se a unidade já existe
    chaves = [(u["nome"], u["tipo"]) for u in UNIDADES]
    assert len(chaves) == len(set(chaves))


def test_rodar_de_novo_nao_duplica():
    db = SessionLocal()
    try:
        antes = db.scalar(select(func.count()).select_from(UnidadeSaude))
        assert gravar_unidades(db) == (0, 0)
        assert gravar_marcos(db) == 0
        db.commit()
        assert db.scalar(select(func.count()).select_from(UnidadeSaude)) == antes == len(UNIDADES)
        assert db.scalar(select(func.count()).select_from(Conquista)) == 6
    finally:
        db.close()


def test_correcao_no_csv_atualiza_a_unidade(tmp_path):
    # Copia o CSV, troca um telefone e confere que a unidade foi atualizada (sem criar outra)
    linhas = ARQUIVO_UNIDADES.read_text(encoding="utf-8").splitlines()
    cabecalho, primeira = linhas[0], linhas[1].split(";")
    original = primeira[3]
    primeira[3] = "(11) 0000-0000"
    copia = tmp_path / "unidades.csv"
    copia.write_text(cabecalho + "\n" + ";".join(primeira) + "\n", encoding="utf-8")

    db = SessionLocal()
    try:
        assert gravar_unidades(db, copia) == (0, 1)
        db.commit()
        unidade = db.scalar(select(UnidadeSaude).where(UnidadeSaude.nome == primeira[0]))
        assert unidade.telefone == "(11) 0000-0000"
        # Volta como estava, para não atrapalhar os outros testes
        unidade.telefone = original or None
        db.commit()
    finally:
        db.close()
