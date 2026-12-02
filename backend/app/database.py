import os
from dotenv import load_dotenv
from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker, DeclarativeBase

load_dotenv()  # lê o arquivo .env



def ajustar_url(url: str) -> str:
    """O RDS e outros serviços entregam o endereço como postgres://... ou postgresql://...
    O SQLAlchemy precisa saber qual "driver" usar; o nosso é o psycopg (versão 3)."""
    for prefixo in ("postgres://", "postgresql://"):
        if url.startswith(prefixo):
            return "postgresql+psycopg://" + url[len(prefixo):]
    return url


DATABASE_URL = ajustar_url(os.getenv("DATABASE_URL", "sqlite:///./vida_sem_fumaca.db"))
E_SQLITE = DATABASE_URL.startswith("sqlite")

if E_SQLITE:
    # O SQLite precisa dessa opção extra
    engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
else:
    # PostgreSQL (Sprint 5, no RDS): pool_pre_ping testa a conexão antes de usar.
    # Assim, uma conexão que o servidor do banco fechou por ficar parada não vira erro 500.
    engine = create_engine(DATABASE_URL, pool_pre_ping=True, pool_size=5, max_overflow=5)

if E_SQLITE:
    # O SQLite vem com a checagem de chaves estrangeiras DESLIGADA.
    # Sem isto, ele aceitaria um registro de um usuário que não existe.
    # (O PostgreSQL já checa sempre; por isso só vale para o SQLite.)
    @event.listens_for(engine, "connect")
    def ligar_chaves_estrangeiras(conexao, _registro):
        cursor = conexao.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()

SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)


class Base(DeclarativeBase):
    pass


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
