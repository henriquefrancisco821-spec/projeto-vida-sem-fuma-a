"""Testes da Sprint 4: comunidade (publicações, apoio, comentários, seguir) e conteúdos."""
import pytest

from tests.test_rotas_s2 import cadastrar


def publicar(cliente, h, texto="Primeira semana sem fumar!", categoria="conquista", **extra):
    r = cliente.post("/publicacoes", headers=h, json={"texto": texto, "categoria": categoria, **extra})
    assert r.status_code == 201, r.json()
    return r.json()


def feed(cliente, h, **params):
    r = cliente.get("/publicacoes", headers=h, params=params)
    assert r.status_code == 200, r.json()
    return r.json()


# ---------- publicar e ver o feed ----------
def test_comunidade_exige_login(cliente):
    assert cliente.get("/publicacoes").status_code == 401
    assert cliente.post("/publicacoes", json={"texto": "oi", "categoria": "ajuda"}).status_code == 401


def test_publicar_e_aparecer_no_topo_do_feed(cliente):
    h, id_usuario = cadastrar(cliente, perfil="parou", dias=7)
    p = publicar(cliente, h, "Passei pela primeira semana limpa!")
    assert p["autor"] == {"id_usuario": id_usuario, "apelido": "Teste", "foto_perfil": None, "dias_sem_fumar": 7}
    assert p["minha"] is True and p["qtd_apoios"] == 0 and p["qtd_comentarios"] == 0
    assert p["data_hora"].endswith("-03:00")
    assert feed(cliente, h)["itens"][0]["id_publicacao"] == p["id_publicacao"]


def test_feed_nao_mostra_email_de_ninguem(cliente):
    h, _ = cadastrar(cliente)
    publicar(cliente, h)
    assert "@exemplo.com" not in str(feed(cliente, h))  # uso anônimo (RNF04): só o apelido


def test_filtrar_por_categoria(cliente):
    h, _ = cadastrar(cliente)
    publicar(cliente, h, "Preciso de ajuda agora", "ajuda")
    itens = feed(cliente, h, categoria="ajuda")["itens"]
    assert itens and {i["categoria"] for i in itens} == {"ajuda"}


@pytest.mark.parametrize("dados", [
    {"texto": "", "categoria": "ajuda"},
    {"texto": "     ", "categoria": "ajuda"},          # só espaços
    {"texto": "x" * 501, "categoria": "ajuda"},
    {"texto": "oi", "categoria": "desabafo"},
    {"texto": "oi"},
])
def test_publicacao_invalida(cliente, dados):
    h, _ = cadastrar(cliente)
    assert cliente.post("/publicacoes", headers=h, json=dados).status_code == 422


def test_publicacao_vai_para_o_autor_do_token(cliente):
    h1, id1 = cadastrar(cliente)
    h2, id2 = cadastrar(cliente)
    p = publicar(cliente, h2, id_usuario=id1)  # tentar se passar por outra pessoa não funciona
    assert p["autor"]["id_usuario"] == id2


def test_paginacao_de_20_em_20(cliente):
    autor, id_autor = cadastrar(cliente)
    leitor, _ = cadastrar(cliente)
    cliente.post(f"/usuarios/{id_autor}/seguir", headers=leitor)
    ids = [publicar(cliente, autor, f"post {n}")["id_publicacao"] for n in range(21)]
    pagina1 = feed(cliente, leitor, seguindo="true")
    pagina2 = feed(cliente, leitor, seguindo="true", pagina=2)
    assert len(pagina1["itens"]) == 20 and pagina1["tem_mais"] is True
    assert len(pagina2["itens"]) == 1 and pagina2["tem_mais"] is False
    # Mais recente primeiro: o último publicado abre a página 1, o primeiro fecha a página 2
    assert pagina1["itens"][0]["id_publicacao"] == ids[-1]
    assert pagina2["itens"][0]["id_publicacao"] == ids[0]


# ---------- apagar ----------
def test_so_o_autor_apaga(cliente):
    dono, _ = cadastrar(cliente)
    outro, _ = cadastrar(cliente)
    p = publicar(cliente, dono)
    assert cliente.delete(f"/publicacoes/{p['id_publicacao']}", headers=outro).status_code == 403
    assert cliente.delete(f"/publicacoes/{p['id_publicacao']}", headers=dono).status_code == 204
    assert cliente.delete(f"/publicacoes/{p['id_publicacao']}", headers=dono).status_code == 404


def test_apagar_leva_junto_apoios_e_comentarios(cliente):
    dono, _ = cadastrar(cliente)
    p = publicar(cliente, dono)
    cliente.post(f"/publicacoes/{p['id_publicacao']}/apoio", headers=dono)
    cliente.post(f"/publicacoes/{p['id_publicacao']}/comentarios", headers=dono, json={"texto": "valeu"})
    assert cliente.delete(f"/publicacoes/{p['id_publicacao']}", headers=dono).status_code == 204
    assert cliente.get(f"/publicacoes/{p['id_publicacao']}/comentarios", headers=dono).status_code == 404


# ---------- apoiar ----------
def test_apoiar_e_desfazer(cliente):
    dono, _ = cadastrar(cliente)
    fa1, _ = cadastrar(cliente)
    fa2, _ = cadastrar(cliente)
    id_p = publicar(cliente, dono)["id_publicacao"]
    assert cliente.post(f"/publicacoes/{id_p}/apoio", headers=fa1).json() == {"apoiado": True, "qtd_apoios": 1}
    assert cliente.post(f"/publicacoes/{id_p}/apoio", headers=fa2).json() == {"apoiado": True, "qtd_apoios": 2}
    assert cliente.post(f"/publicacoes/{id_p}/apoio", headers=fa1).json() == {"apoiado": False, "qtd_apoios": 1}
    item = next(i for i in feed(cliente, fa2)["itens"] if i["id_publicacao"] == id_p)
    assert item["apoiado_por_mim"] is True and item["qtd_apoios"] == 1


def test_apoiar_publicacao_que_nao_existe(cliente):
    h, _ = cadastrar(cliente)
    assert cliente.post("/publicacoes/999999/apoio", headers=h).status_code == 404


# ---------- comentar ----------
def test_comentarios_em_ordem_de_conversa(cliente):
    dono, _ = cadastrar(cliente)
    amigo, id_amigo = cadastrar(cliente)
    id_p = publicar(cliente, dono, "Estou com muita vontade", "ajuda")["id_publicacao"]
    r = cliente.post(f"/publicacoes/{id_p}/comentarios", headers=amigo, json={"texto": "  Força! Bebe uma água.  "})
    assert r.status_code == 201
    assert r.json()["autor"] == {"id_usuario": id_amigo, "apelido": "Teste"}
    assert r.json()["texto"] == "Força! Bebe uma água."  # espaços das pontas removidos
    cliente.post(f"/publicacoes/{id_p}/comentarios", headers=dono, json={"texto": "Obrigado, passou!"})
    textos = [c["texto"] for c in cliente.get(f"/publicacoes/{id_p}/comentarios", headers=dono).json()]
    assert textos == ["Força! Bebe uma água.", "Obrigado, passou!"]
    item = next(i for i in feed(cliente, dono)["itens"] if i["id_publicacao"] == id_p)
    assert item["qtd_comentarios"] == 2


@pytest.mark.parametrize("texto", ["", "   ", "x" * 301])
def test_comentario_invalido(cliente, texto):
    h, _ = cadastrar(cliente)
    id_p = publicar(cliente, h)["id_publicacao"]
    assert cliente.post(f"/publicacoes/{id_p}/comentarios", headers=h, json={"texto": texto}).status_code == 422


# ---------- seguir ----------
def test_seguir_e_deixar_de_seguir(cliente):
    eu, _ = cadastrar(cliente)
    outra, id_outra = cadastrar(cliente)
    id_p = publicar(cliente, outra)["id_publicacao"]
    assert cliente.post(f"/usuarios/{id_outra}/seguir", headers=eu).json() == {"seguindo": True}
    item = next(i for i in feed(cliente, eu, seguindo="true")["itens"] if i["id_publicacao"] == id_p)
    assert item["seguindo_autor"] is True
    assert cliente.post(f"/usuarios/{id_outra}/seguir", headers=eu).json() == {"seguindo": False}
    assert feed(cliente, eu, seguindo="true")["itens"] == []


def test_nao_segue_a_si_mesmo_nem_quem_nao_existe(cliente):
    eu, meu_id = cadastrar(cliente)
    assert cliente.post(f"/usuarios/{meu_id}/seguir", headers=eu).status_code == 400
    assert cliente.post("/usuarios/999999/seguir", headers=eu).status_code == 404
    assert cliente.post(f"/usuarios/{meu_id}/seguir").status_code == 401


# ---------- conteúdos ----------
def test_conteudos_sao_publicos_e_citam_a_fonte(cliente):
    lista = cliente.get("/conteudos").json()
    assert len(lista) == 5
    assert all(c["fonte"] and c["link"].startswith("https://") for c in lista)
    assert all(c["salvo"] is False for c in lista)


def test_filtrar_conteudos_por_categoria(cliente):
    lista = cliente.get("/conteudos", params={"categoria": "fissura"}).json()
    assert len(lista) == 1 and lista[0]["categoria"] == "fissura"


def test_salvar_conteudo(cliente):
    h, _ = cadastrar(cliente)
    outro, _ = cadastrar(cliente)
    id_c = cliente.get("/conteudos").json()[0]["id_conteudo"]
    assert cliente.post(f"/conteudos/{id_c}/salvar", headers=h).json() == {"salvo": True}
    assert [c["id_conteudo"] for c in cliente.get("/conteudos", params={"salvos": "true"}, headers=h).json()] == [id_c]
    assert cliente.get("/conteudos", params={"salvos": "true"}, headers=outro).json() == []
    assert cliente.post(f"/conteudos/{id_c}/salvar", headers=h).json() == {"salvo": False}


def test_salvar_conteudo_exige_login_e_conteudo_existente(cliente):
    assert cliente.post("/conteudos/1/salvar").status_code == 401
    assert cliente.get("/conteudos", params={"salvos": "true"}).status_code == 401
    h, _ = cadastrar(cliente)
    assert cliente.post("/conteudos/999999/salvar", headers=h).status_code == 404


# ---------- LGPD: apagar a conta apaga a participação na comunidade ----------
def test_cascade_apaga_publicacoes_e_apoios_do_usuario(cliente):
    from app.database import SessionLocal
    from app.models import Publicacao, Usuario

    dono, id_dono = cadastrar(cliente)
    fa, _ = cadastrar(cliente)
    id_p = publicar(cliente, dono)["id_publicacao"]
    cliente.post(f"/publicacoes/{id_p}/apoio", headers=fa)
    db = SessionLocal()
    db.delete(db.get(Usuario, id_dono))
    db.commit()
    assert db.get(Publicacao, id_p) is None
    db.close()
