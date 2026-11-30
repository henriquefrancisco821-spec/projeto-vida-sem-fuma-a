"""Testes dos dados iniciais (equipe Banco). Rodar dentro de backend:  pytest
Conferem se o CSV das unidades respeita as regras da tabela unidade_saude (CONTEXTO_IA.md, seção 5)."""
import re

from sqlalchemy import func, select

from app.database import SessionLocal
from sqlalchemy import create_engine, inspect, text

from app.models import Conquista, Conteudo, UnidadeSaude
from criar_banco import acrescentar_colunas_novas
from dados_iniciais import ARQUIVO_UNIDADES, CONTEUDOS, gravar_conteudos, gravar_marcos, gravar_unidades, ler_unidades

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


# ---------- Sprint 4: conteúdos educativos ----------
def test_cinco_conteudos_com_fonte_oficial():
    assert len(CONTEUDOS) == 5
    for c in CONTEUDOS:
        assert 0 < len(c["titulo"]) <= 120 and 0 < len(c["categoria"]) <= 40
        assert c["fonte"] and len(c["fonte"]) <= 120
        # Só fontes oficiais, sempre por HTTPS
        assert re.match(r"https://(ninho\.inca\.gov\.br|prefeitura\.sp\.gov\.br|www\.gov\.br)/", c["link"]), c["link"]
        assert len(c["link"]) <= 300


def test_titulos_dos_conteudos_nao_se_repetem():
    # gravar_conteudos usa o título para saber se o conteúdo já existe
    titulos = [c["titulo"] for c in CONTEUDOS]
    assert len(titulos) == len(set(titulos))


def test_conteudos_nao_duplicam():
    db = SessionLocal()
    try:
        assert gravar_conteudos(db) == (0, 0)
        assert db.scalar(select(func.count()).select_from(Conteudo)) == 5
    finally:
        db.close()


def test_migracao_acrescenta_coluna_nova_sem_perder_dados(tmp_path):
    # Banco "antigo": tabela conteudo da Sprint 1, sem fonte e link, com uma linha
    motor = create_engine(f"sqlite:///{tmp_path / 'antigo.db'}")
    with motor.begin() as c:
        c.execute(text("CREATE TABLE conteudo (id_conteudo INTEGER PRIMARY KEY, titulo VARCHAR(120), "
                       "categoria VARCHAR(40), resumo TEXT, data_publicacao DATE)"))
        c.execute(text("INSERT INTO conteudo (titulo, categoria, resumo) VALUES ('Antigo', 'saude', 'texto')"))

    assert sorted(acrescentar_colunas_novas(motor)) == ["conteudo.fonte", "conteudo.link"]
    colunas = {col["name"] for col in inspect(motor).get_columns("conteudo")}
    assert {"fonte", "link"} <= colunas
    with motor.connect() as c:
        assert c.execute(text("SELECT titulo FROM conteudo")).scalar() == "Antigo"  # o dado continua lá
    assert acrescentar_colunas_novas(motor) == []  # rodar de novo não faz nada
