import os

from fastapi import Depends, FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.database import get_db
from app.routers import auth, conteudos, crises, progresso, publicacoes, registros, unidades, usuarios

# A página /docs ajuda a testar e a apresentar. No servidor ela pode ser desligada com
# MOSTRAR_DOCS=false no .env (quanto menos coisa exposta na internet, melhor).
MOSTRAR_DOCS = os.getenv("MOSTRAR_DOCS", "true").strip().lower() != "false"

app = FastAPI(
    title="Vida Sem Fumaça API",
    version="1.0.0",
    docs_url="/docs" if MOSTRAR_DOCS else None,
    redoc_url="/redoc" if MOSTRAR_DOCS else None,
    openapi_url="/openapi.json" if MOSTRAR_DOCS else None,
)

# Só os endereços listados no .env podem chamar a API pelo navegador
origens = [o.strip() for o in os.getenv("CORS_ORIGINS", "http://localhost:5173").split(",") if o.strip()]
app.add_middleware(
    CORSMiddleware,
    allow_origins=origens,
    allow_credentials=False,  # o login vai no cabeçalho Authorization, não em cookie
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(usuarios.router)
app.include_router(registros.router)
app.include_router(progresso.router)
app.include_router(crises.router)
app.include_router(unidades.router)
app.include_router(publicacoes.router)
app.include_router(conteudos.router)


@app.get("/health", tags=["Saúde da API"])
def health(db: Session = Depends(get_db)):
    db.execute(text("SELECT 1"))
    return {"status": "ok", "banco": "conectado"}
