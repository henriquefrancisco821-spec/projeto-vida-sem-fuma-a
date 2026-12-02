"""Limite de tentativas de login (Sprint 5: a API vai para a internet).

Sem limite, um robô pode testar milhares de senhas no mesmo e-mail (ataque de força bruta).
Regra: 5 senhas erradas para o mesmo e-mail em 15 minutos bloqueiam esse e-mail por 15 minutos.
O bloqueio é por e-mail (e não por IP), porque atrás do CloudFront todos chegam pelo mesmo caminho.

Fica na memória do processo: é simples e basta para o MVP, que roda com 1 processo (uvicorn
--workers 1). Se a API reiniciar, a contagem zera. Com vários servidores, isto iria para o banco
ou para um Redis.
"""
import math
import time
from threading import Lock

MAXIMO_DE_ERROS = 5
JANELA_SEGUNDOS = 15 * 60

_erros: dict[str, list[float]] = {}  # e-mail -> momentos das tentativas erradas
_trava = Lock()  # duas requisições ao mesmo tempo não bagunçam a contagem


def agora() -> float:
    return time.monotonic()  # relógio que só anda para frente (não muda com o horário de verão)


def _recentes(email: str, momento: float) -> list[float]:
    return [t for t in _erros.get(email, []) if momento - t < JANELA_SEGUNDOS]


def minutos_de_bloqueio(email: str) -> int:
    """0 se o e-mail pode tentar; senão, quantos minutos faltam para liberar."""
    with _trava:
        momento = agora()
        recentes = _recentes(email, momento)
        _erros[email] = recentes
        if len(recentes) < MAXIMO_DE_ERROS:
            return 0
        libera_em = recentes[-MAXIMO_DE_ERROS] + JANELA_SEGUNDOS
        return max(1, math.ceil((libera_em - momento) / 60))


def registrar_erro(email: str) -> None:
    with _trava:
        momento = agora()
        _erros[email] = _recentes(email, momento) + [momento]


def limpar(email: str) -> None:
    """Login certo zera a contagem daquele e-mail."""
    with _trava:
        _erros.pop(email, None)
