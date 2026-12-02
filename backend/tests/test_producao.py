"""Testes da Sprint 5: proteções para a API ir para a internet."""
import pytest

from app import limite_login
from tests.test_rotas_s2 import cadastrar


@pytest.fixture(autouse=True)
def relogio(monkeypatch):
    """Relógio de mentira para não precisar esperar 15 minutos de verdade."""
    estado = {"agora": 1_000_000.0}
    monkeypatch.setattr(limite_login, "agora", lambda: estado["agora"])
    limite_login._erros.clear()
    yield estado
    limite_login._erros.clear()


def tentar(cliente, email, senha):
    return cliente.post("/auth/login", json={"email": email, "senha": senha})


def test_cinco_senhas_erradas_bloqueiam_o_email(cliente):
    cliente.post("/auth/cadastro", json={
        "email": "bloqueio@exemplo.com", "senha": "senhacerta123", "apelido": "Teste", "perfil": "fuma",
        "cigarros_por_dia": 10, "preco_maco": 12.5, "gatilhos": [], "motivo": "Pela saúde"})
    for _ in range(5):
        assert tentar(cliente, "bloqueio@exemplo.com", "errada123").status_code == 401
    r = tentar(cliente, "bloqueio@exemplo.com", "senhacerta123")  # nem a senha certa passa agora
    assert r.status_code == 429
    assert r.json()["detail"] == "Muitas tentativas de login. Tente de novo em 15 minutos."
    assert r.headers["retry-after"] == "900"


def test_bloqueio_passa_depois_de_15_minutos(cliente, relogio):
    h, _ = cadastrar(cliente)
    email = "teste" + "@exemplo.com"  # e-mail qualquer: conta também quem não existe
    for _ in range(5):
        tentar(cliente, email, "errada123")
    assert tentar(cliente, email, "errada123").status_code == 429
    relogio["agora"] += 15 * 60
    assert tentar(cliente, email, "errada123").status_code == 401  # voltou a poder tentar


def test_bloqueio_de_um_email_nao_afeta_outro(cliente):
    for _ in range(5):
        tentar(cliente, "atacado@exemplo.com", "errada123")
    assert tentar(cliente, "atacado@exemplo.com", "errada123").status_code == 429
    assert tentar(cliente, "outro@exemplo.com", "errada123").status_code == 401


def test_login_certo_zera_a_contagem(cliente):
    cliente.post("/auth/cadastro", json={
        "email": "zera@exemplo.com", "senha": "senhacerta123", "apelido": "Teste", "perfil": "fuma",
        "cigarros_por_dia": 10, "preco_maco": 12.5, "gatilhos": [], "motivo": "Pela saúde"})
    for _ in range(4):
        tentar(cliente, "zera@exemplo.com", "errada123")
    assert tentar(cliente, "zera@exemplo.com", "senhacerta123").status_code == 200
    for _ in range(4):
        assert tentar(cliente, "zera@exemplo.com", "errada123").status_code == 401  # começou do zero


def test_maiusculas_contam_como_o_mesmo_email(cliente):
    for _ in range(5):
        tentar(cliente, "Caixa@Exemplo.com", "errada123")
    assert tentar(cliente, "caixa@exemplo.com", "errada123").status_code == 429


def test_cors_so_libera_o_endereco_configurado(cliente):
    r = cliente.options("/health", headers={"Origin": "https://site-estranho.com", "Access-Control-Request-Method": "GET"})
    assert "access-control-allow-origin" not in r.headers
    r = cliente.options("/health", headers={"Origin": "http://localhost:5173", "Access-Control-Request-Method": "GET"})
    assert r.headers["access-control-allow-origin"] == "http://localhost:5173"
