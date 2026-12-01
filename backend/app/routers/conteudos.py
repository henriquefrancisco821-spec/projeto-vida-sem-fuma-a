from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Conteudo, Usuario
from app.schemas import ConteudoOut, SalvarConteudoOut
from app.seguranca import usuario_atual, usuario_opcional

router = APIRouter(prefix="/conteudos", tags=["Conteúdos educativos"])


@router.get("", response_model=list[ConteudoOut])
def listar_conteudos(
    categoria: Optional[str] = Query(default=None, max_length=40, description="ex.: fissura, saude, tratamento"),
    salvos: bool = Query(default=False, description="true = só os que eu salvei (exige login)"),
    usuario: Optional[Usuario] = Depends(usuario_opcional),
    db: Session = Depends(get_db),
):
    """Conteúdos educativos, na ordem em que a equipe cadastrou. Rota pública:
    quem está logado vê também quais salvou."""
    if salvos and usuario is None:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Faça login para ver os conteúdos salvos.")
    ids_salvos = {c.id_conteudo for c in usuario.conteudos_salvos} if usuario else set()

    consulta = select(Conteudo).order_by(Conteudo.id_conteudo)
    if categoria:
        consulta = consulta.where(Conteudo.categoria == categoria)
    if salvos:
        consulta = consulta.where(Conteudo.id_conteudo.in_(ids_salvos))
    return [
        ConteudoOut(
            id_conteudo=c.id_conteudo, titulo=c.titulo, categoria=c.categoria, resumo=c.resumo,
            data_publicacao=c.data_publicacao, fonte=c.fonte, link=c.link, salvo=c.id_conteudo in ids_salvos,
        )
        for c in db.scalars(consulta)
    ]


@router.post("/{id_conteudo}/salvar", response_model=SalvarConteudoOut)
def salvar_conteudo(id_conteudo: int, usuario: Usuario = Depends(usuario_atual), db: Session = Depends(get_db)):
    """Salva o conteúdo na lista da pessoa; chamar de novo tira da lista (alterna)."""
    conteudo = db.get(Conteudo, id_conteudo)
    if conteudo is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Conteúdo não encontrado.")
    if conteudo in usuario.conteudos_salvos:
        usuario.conteudos_salvos.remove(conteudo)
        salvo = False
    else:
        usuario.conteudos_salvos.append(conteudo)
        salvo = True
    db.commit()
    return SalvarConteudoOut(salvo=salvo)
