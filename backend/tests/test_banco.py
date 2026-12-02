"""Testes da configuração do banco (Sprint 5: PostgreSQL no RDS)."""
import pytest

from app.database import ajustar_url


@pytest.mark.parametrize("entrada, saida", [
    ("postgres://u:s@host:5432/vsf", "postgresql+psycopg://u:s@host:5432/vsf"),
    ("postgresql://u:s@host:5432/vsf", "postgresql+psycopg://u:s@host:5432/vsf"),
    ("postgresql+psycopg://u:s@host/vsf", "postgresql+psycopg://u:s@host/vsf"),
    ("sqlite:///./vida_sem_fumaca.db", "sqlite:///./vida_sem_fumaca.db"),
])
def test_endereco_do_banco_usa_o_driver_psycopg(entrada, saida):
    assert ajustar_url(entrada) == saida
