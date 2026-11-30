"""Grava os dados iniciais do app (CONTEXTO_IA.md, seções 4.6 e 5).

Uso (dentro da pasta backend, com o .venv ativo), DEPOIS do criar_banco.py:
    python dados_iniciais.py

Pode rodar quantas vezes quiser: o que já existe não é duplicado.
Sprint 2: marcos de saúde. Sprint 3: UBS e CAPS AD. Sprint 4: conteúdos educativos.
"""
import csv
from datetime import date
from pathlib import Path

from sqlalchemy import func, select

from app.database import SessionLocal
from app.models import Conquista, Conteudo, UnidadeSaude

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


# Conteúdos educativos (RF11). Texto escrito pela equipe a partir da fonte citada em cada um:
# não é cópia, e não substitui orientação de um profissional de saúde.
INCA_FOLHETO = "INCA – Você quer parar de fumar? (2014)"
INCA_FOLHETO_LINK = "https://ninho.inca.gov.br/jspui/bitstream/123456789/6987/1/voce-quer-parar-de-fumar.pdf"

CONTEUDOS = [
    {
        "titulo": "A vontade de fumar passa em poucos minutos",
        "categoria": "fissura",
        "resumo": (
            "A fissura, aquela vontade forte e repentina de fumar, não dura mais que alguns minutos. "
            "Ela vem como uma onda: sobe, chega ao ponto mais alto e vai embora, mesmo que você não fume. "
            "O segredo é atravessar esses minutos sem ficar parado: beba um copo de água gelada, chupe "
            "gelo, escove os dentes, coma uma fruta, ocupe as mãos ou converse com alguém. "
            "Cada fissura vencida deixa a próxima mais fraca. Se precisar, use o botão SOS do app."
        ),
        "fonte": INCA_FOLHETO,
        "link": INCA_FOLHETO_LINK,
    },
    {
        "titulo": "O que acontece no corpo quando você para",
        "categoria": "saude",
        "resumo": (
            "O corpo começa a se recuperar logo depois do último cigarro. Em 20 minutos, a pressão e a "
            "pulsação voltam ao normal. Em 2 horas, já não há nicotina circulando no sangue, e em 8 horas "
            "o oxigênio no sangue se normaliza. Entre 12 e 24 horas, os pulmões funcionam melhor; em 2 "
            "dias, olfato e paladar melhoram; em 3 semanas, respirar fica mais fácil e a circulação "
            "melhora. Depois de 1 ano, o risco de morte por infarto cai pela metade, e entre 5 e 10 anos "
            "fica igual ao de quem nunca fumou."
        ),
        "fonte": INCA_FOLHETO,
        "link": INCA_FOLHETO_LINK,
    },
    {
        "titulo": "Ansiedade, irritação e dor de cabeça: é a abstinência",
        "categoria": "abstinencia",
        "resumo": (
            "Nos primeiros dias sem cigarro é comum sentir ansiedade, irritação, dificuldade de "
            "concentração e dor de cabeça. Isso é o corpo se acostumando a ficar sem nicotina, e não um "
            "sinal de que parar faz mal. Esses sintomas desaparecem em até duas semanas. Durma bem, beba "
            "bastante água, faça atividades que você gosta e avise as pessoas próximas de que está "
            "parando. Se ficar difícil, o tratamento gratuito do SUS tem remédios que aliviam a abstinência."
        ),
        "fonte": INCA_FOLHETO,
        "link": INCA_FOLHETO_LINK,
    },
    {
        "titulo": "Tratamento gratuito para parar de fumar na UBS",
        "categoria": "tratamento",
        "resumo": (
            "Em São Paulo, o tratamento do tabagismo é gratuito e completo no SUS. Para começar, procure a "
            "UBS perto da sua casa (ou um CAPS AD) e pergunte como entrar no grupo de tratamento: leve RG, "
            "Cartão do SUS e cartão da UBS. Primeiro é feita uma avaliação da sua dependência de nicotina; "
            "depois vêm, em geral, 4 encontros semanais, seguidos de acompanhamento quinzenal e mensal. "
            "Quem participa pode receber adesivo, goma ou pastilha de nicotina e bupropiona, conforme a "
            "avaliação da equipe. Use a tela \"Ajuda perto de você\" para achar a UBS mais próxima."
        ),
        "fonte": "Prefeitura de São Paulo – Secretaria Municipal da Saúde: Tabagismo",
        "link": "https://prefeitura.sp.gov.br/web/saude/w/tabagismo",
    },
    {
        "titulo": "Cigarro eletrônico não é jeito de parar de fumar",
        "categoria": "mitos",
        "resumo": (
            "Cigarro eletrônico, vape e pod são proibidos no Brasil: a Anvisa veda a fabricação, a venda e "
            "a propaganda desses produtos (RDC nº 855/2024). Eles contêm nicotina, e todo produto com "
            "nicotina causa dependência. Trocar o cigarro pelo vape mantém o vício e traz outros riscos, "
            "como doenças respiratórias e do coração, além de uma lesão grave no pulmão ligada ao uso "
            "desses aparelhos (Evali). Para parar de verdade, o caminho seguro é o tratamento gratuito do SUS."
        ),
        "fonte": "INCA – Dispositivos eletrônicos para fumar: conheça os danos que eles causam (2024)",
        "link": "https://ninho.inca.gov.br/jspui/bitstream/123456789/16707/1/Dispositivos%20eletronicos%20para%20fumar.pdf",
    },
]
DATA_DOS_CONTEUDOS = date(2026, 11, 30)  # quando a equipe escreveu os textos


def gravar_conteudos(db) -> tuple[int, int]:
    """Cria os conteúdos novos e atualiza os que já existem (mesmo título).
    Devolve (criados, atualizados)."""
    existentes = {c.titulo: c for c in db.scalars(select(Conteudo))}
    criados = atualizados = 0
    for dados in CONTEUDOS:
        dados = {**dados, "data_publicacao": DATA_DOS_CONTEUDOS}
        conteudo = existentes.get(dados["titulo"])
        if conteudo is None:
            db.add(Conteudo(**dados))
            criados += 1
        elif any(getattr(conteudo, campo) != valor for campo, valor in dados.items()):
            for campo, valor in dados.items():
                setattr(conteudo, campo, valor)
            atualizados += 1
    return criados, atualizados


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
        conteudos_criados, conteudos_atualizados = gravar_conteudos(db)
        db.commit()
        total = db.scalar(select(func.count()).select_from(Conquista))
        print(f"Marcos de saúde: {criados} criados agora, {total} no banco.")
        total_ubs = db.scalar(select(func.count()).where(UnidadeSaude.tipo == "UBS"))
        total_caps = db.scalar(select(func.count()).where(UnidadeSaude.tipo == "CAPS AD"))
        print(f"Unidades de saúde: {criadas} criadas e {atualizadas} atualizadas agora; "
              f"{total_ubs} UBS e {total_caps} CAPS AD no banco.")
        total_conteudos = db.scalar(select(func.count()).select_from(Conteudo))
        print(f"Conteúdos educativos: {conteudos_criados} criados e {conteudos_atualizados} atualizados agora; "
              f"{total_conteudos} no banco.")
    finally:
        db.close()
