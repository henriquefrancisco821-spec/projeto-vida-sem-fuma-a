"""Testes da Sprint 3: POST /crises, GET /unidades e POST /unidades/{id}/salvar."""
import pytest
from sqlalchemy import select

from app import calculos
from app.database import SessionLocal
from app.models import RegistroCrise
from tests.test_rotas_s2 import cadastrar

# Senac Santo Amaro (aproximadamente), para buscar unidades perto
SENAC = {"lat": -23.6694, "lng": -46.7002}


# ---------- distância ----------
def test_distancia_entre_dois_pontos_conhecidos():
    # Praça da Sé até a Av. Paulista (MASP): cerca de 2,6 km em linha reta
    assert calculos.distancia_km(-23.5503, -46.6340, -23.5614, -46.6559) == pytest.approx(2.6, abs=0.1)


def test_distancia_do_ponto_a_ele_mesmo_e_zero():
    assert calculos.distancia_km(-23.6, -46.7, -23.6, -46.7) == 0


# ---------- crises ----------
def test_crise_exige_login(cliente):
    assert cliente.post("/crises", json={"intensidade": 3, "estrategia": "agua", "resultado": "venceu"}).status_code == 401


def test_registrar_crise(cliente):
    h, id_usuario = cadastrar(cliente)
    r = cliente.post("/crises", headers=h, json={"intensidade": 4, "estrategia": "respiracao", "resultado": "venceu"})
    assert r.status_code == 201
    corpo = r.json()
    assert corpo["intensidade"] == 4 and corpo["estrategia"] == "respiracao" and corpo["resultado"] == "venceu"
    assert corpo["data_hora"].endswith("-03:00")
    db = SessionLocal()
    assert db.scalar(select(RegistroCrise).where(RegistroCrise.id_crise == corpo["id_crise"])).id_usuario == id_usuario
    db.close()


@pytest.mark.parametrize("dados", [
    {"intensidade": 0, "estrategia": "agua", "resultado": "venceu"},
    {"intensidade": 6, "estrategia": "agua", "resultado": "venceu"},
    {"intensidade": 3, "estrategia": "cigarro", "resultado": "venceu"},
    {"intensidade": 3, "estrategia": "agua", "resultado": "perdeu"},
    {"intensidade": 3, "estrategia": "agua"},
])
def test_crise_invalida_e_recusada(cliente, dados):
    h, _ = cadastrar(cliente)
    assert cliente.post("/crises", headers=h, json=dados).status_code == 422


def test_crise_e_gravada_no_usuario_do_token(cliente):
    h_marcos, id_marcos = cadastrar(cliente)
    h_bia, id_bia = cadastrar(cliente, perfil="parou", dias=14)
    r = cliente.post("/crises", headers=h_bia,
                     json={"intensidade": 2, "estrategia": "jogo", "resultado": "venceu", "id_usuario": id_marcos})
    db = SessionLocal()
    assert db.get(RegistroCrise, r.json()["id_crise"]).id_usuario == id_bia
    db.close()


# ---------- unidades ----------
def test_unidades_e_publica_e_ordena_por_distancia(cliente):
    r = cliente.get("/unidades", params=SENAC)
    assert r.status_code == 200
    lista = r.json()
    assert len(lista) == 10
    distancias = [u["distancia_km"] for u in lista]
    assert distancias == sorted(distancias)
    assert distancias[0] < 3  # há UBS a poucos quilômetros do Senac Santo Amaro
    assert all(u["salva"] is False for u in lista)


def test_filtrar_caps_ad(cliente):
    lista = cliente.get("/unidades", params={**SENAC, "tipo": "CAPS AD", "limite": 3}).json()
    assert len(lista) == 3 and {u["tipo"] for u in lista} == {"CAPS AD"}


def test_sem_localizacao_ordena_pelo_nome(cliente):
    lista = cliente.get("/unidades", params={"limite": 5}).json()
    assert [u["nome"] for u in lista] == sorted(u["nome"] for u in lista)
    assert all(u["distancia_km"] is None for u in lista)


@pytest.mark.parametrize("params", [
    {"lat": -23.6},                         # lng faltando
    {"lat": -91, "lng": -46.7},             # latitude impossível
    {"lat": -23.6, "lng": -46.7, "limite": 51},
    {"tipo": "Hospital"},
])
def test_busca_invalida(cliente, params):
    assert cliente.get("/unidades", params=params).status_code == 422


def test_salvar_e_dessalvar_unidade(cliente):
    h, _ = cadastrar(cliente)
    primeira = cliente.get("/unidades", params=SENAC).json()[0]
    assert cliente.post(f"/unidades/{primeira['id_unidade']}/salvar", headers=h).json() == {"salva": True}
    # Logado, a busca marca a unidade salva; e o filtro "salvas" traz só ela
    assert cliente.get("/unidades", params=SENAC, headers=h).json()[0]["salva"] is True
    salvas = cliente.get("/unidades", params={"salvas": "true"}, headers=h).json()
    assert [u["id_unidade"] for u in salvas] == [primeira["id_unidade"]]
    # Chamar de novo desfaz
    assert cliente.post(f"/unidades/{primeira['id_unidade']}/salvar", headers=h).json() == {"salva": False}
    assert cliente.get("/unidades", params={"salvas": "true"}, headers=h).json() == []


def test_unidade_salva_por_um_nao_aparece_para_outro(cliente):
    h1, _ = cadastrar(cliente)
    h2, _ = cadastrar(cliente)
    primeira = cliente.get("/unidades", params=SENAC).json()[0]
    cliente.post(f"/unidades/{primeira['id_unidade']}/salvar", headers=h1)
    assert cliente.get("/unidades", params={"salvas": "true"}, headers=h2).json() == []


def test_salvar_exige_login_e_unidade_existente(cliente):
    assert cliente.post("/unidades/1/salvar").status_code == 401
    h, _ = cadastrar(cliente)
    assert cliente.post("/unidades/999999/salvar", headers=h).status_code == 404


def test_ver_salvas_exige_login(cliente):
    assert cliente.get("/unidades", params={"salvas": "true"}).status_code == 401


def test_token_invalido_na_rota_publica_nao_quebra(cliente):
    r = cliente.get("/unidades", params=SENAC, headers={"Authorization": "Bearer token-falso"})
    assert r.status_code == 200 and all(u["salva"] is False for u in r.json())
