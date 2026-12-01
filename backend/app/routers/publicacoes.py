from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app import calculos
from app.database import get_db
from app.datas import agora_utc, para_sp
from app.models import Comentario, Publicacao, RegistroConsumo, Usuario, apoio, seguidor
from app.schemas import (
    ApoioOut, AutorComentarioOut, AutorOut, Categoria, ComentarioIn, ComentarioOut, FeedOut,
    PublicacaoIn, PublicacaoOut,
)
from app.seguranca import usuario_atual

router = APIRouter(prefix="/publicacoes", tags=["Comunidade"])

POR_PAGINA = 20
SEGUNDOS_POR_DIA = 24 * 60 * 60


# ---------- Consultas ao banco ----------
def buscar_publicacao(db: Session, id_publicacao: int) -> Publicacao:
    publicacao = db.get(Publicacao, id_publicacao)
    if publicacao is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Publicação não encontrada.")
    return publicacao


def contar_por_publicacao(db: Session, coluna, ids: list[int]) -> dict[int, int]:
    """Quantas linhas cada publicação tem numa tabela (apoios ou comentários), numa consulta só."""
    if not ids:
        return {}
    linhas = db.execute(select(coluna, func.count()).where(coluna.in_(ids)).group_by(coluna))
    return dict(linhas.all())


def ids_seguidos(db: Session, id_usuario: int) -> set[int]:
    return set(db.scalars(select(seguidor.c.id_seguido).where(seguidor.c.id_seguidor == id_usuario)))


def dias_sem_fumar_dos_autores(db: Session, autores: list[Usuario]) -> dict[int, int]:
    """Dias inteiros sem fumar de cada autor (mesma regra do GET /progresso)."""
    ids = [a.id_usuario for a in autores]
    ultimos = dict(db.execute(
        select(RegistroConsumo.id_usuario, func.max(RegistroConsumo.data_hora))
        .where(RegistroConsumo.id_usuario.in_(ids), RegistroConsumo.tipo == "cigarro")
        .group_by(RegistroConsumo.id_usuario)
    ).all()) if ids else {}
    agora = agora_utc()
    return {
        a.id_usuario: calculos.segundos_sem_fumar(a.data_inicio, ultimos.get(a.id_usuario), agora) // SEGUNDOS_POR_DIA
        for a in autores
    }


def montar_publicacoes(db: Session, publicacoes: list[Publicacao], usuario: Usuario) -> list[PublicacaoOut]:
    """Junta os dados que a tela precisa. O e-mail do autor NUNCA sai daqui: só apelido e foto (RNF04)."""
    ids = [p.id_publicacao for p in publicacoes]
    apoios = contar_por_publicacao(db, apoio.c.id_publicacao, ids)
    comentarios = contar_por_publicacao(db, Comentario.id_publicacao, ids)
    apoiadas = set(db.scalars(
        select(apoio.c.id_publicacao).where(apoio.c.id_usuario == usuario.id_usuario, apoio.c.id_publicacao.in_(ids))
    )) if ids else set()
    seguidos = ids_seguidos(db, usuario.id_usuario)
    autores = {p.usuario.id_usuario: p.usuario for p in publicacoes}
    dias = dias_sem_fumar_dos_autores(db, list(autores.values()))
    return [
        PublicacaoOut(
            id_publicacao=p.id_publicacao,
            autor=AutorOut(
                id_usuario=p.usuario.id_usuario,
                apelido=p.usuario.apelido,
                foto_perfil=p.usuario.foto_perfil,
                dias_sem_fumar=dias[p.usuario.id_usuario],
            ),
            texto=p.texto,
            categoria=p.categoria,
            foto=p.foto,
            data_hora=para_sp(p.data_hora),
            qtd_apoios=apoios.get(p.id_publicacao, 0),
            qtd_comentarios=comentarios.get(p.id_publicacao, 0),
            apoiado_por_mim=p.id_publicacao in apoiadas,
            seguindo_autor=p.id_usuario in seguidos,
            minha=p.id_usuario == usuario.id_usuario,
        )
        for p in publicacoes
    ]


# ---------- Rotas ----------
@router.get("", response_model=FeedOut)
def ver_feed(
    categoria: Optional[Categoria] = Query(default=None, description="conquista ou ajuda. Sem categoria: todas"),
    seguindo: bool = Query(default=False, description="true = só de quem eu sigo"),
    pagina: int = Query(default=1, ge=1, le=1000),
    usuario: Usuario = Depends(usuario_atual),
    db: Session = Depends(get_db),
):
    """Feed da comunidade (RF10), mais recente primeiro, 20 por página."""
    consulta = select(Publicacao).order_by(Publicacao.data_hora.desc(), Publicacao.id_publicacao.desc())
    if categoria:
        consulta = consulta.where(Publicacao.categoria == categoria)
    if seguindo:
        consulta = consulta.where(Publicacao.id_usuario.in_(ids_seguidos(db, usuario.id_usuario)))
    # Busca 1 a mais que o tamanho da página: se vier, existe uma próxima página
    linhas = list(db.scalars(consulta.offset((pagina - 1) * POR_PAGINA).limit(POR_PAGINA + 1)))
    return FeedOut(
        itens=montar_publicacoes(db, linhas[:POR_PAGINA], usuario),
        pagina=pagina,
        tem_mais=len(linhas) > POR_PAGINA,
    )


@router.post("", response_model=PublicacaoOut, status_code=status.HTTP_201_CREATED)
def publicar(dados: PublicacaoIn, usuario: Usuario = Depends(usuario_atual), db: Session = Depends(get_db)):
    publicacao = Publicacao(
        id_usuario=usuario.id_usuario,  # sempre do token (anti-IDOR)
        texto=dados.texto,
        categoria=dados.categoria,
        foto=dados.foto,
        data_hora=agora_utc(),
    )
    db.add(publicacao)
    db.commit()
    db.refresh(publicacao)
    return montar_publicacoes(db, [publicacao], usuario)[0]


@router.delete("/{id_publicacao}", status_code=status.HTTP_204_NO_CONTENT)
def apagar(id_publicacao: int, usuario: Usuario = Depends(usuario_atual), db: Session = Depends(get_db)):
    """Só o autor apaga. Os apoios e comentários saem junto (CASCADE)."""
    publicacao = buscar_publicacao(db, id_publicacao)
    if publicacao.id_usuario != usuario.id_usuario:
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Você só pode apagar as suas publicações.")
    db.delete(publicacao)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.post("/{id_publicacao}/apoio", response_model=ApoioOut)
def apoiar(id_publicacao: int, usuario: Usuario = Depends(usuario_atual), db: Session = Depends(get_db)):
    """Alterna: apoia; chamar de novo tira o apoio."""
    publicacao = buscar_publicacao(db, id_publicacao)
    if usuario in publicacao.apoiadores:
        publicacao.apoiadores.remove(usuario)
        apoiado = False
    else:
        publicacao.apoiadores.append(usuario)
        apoiado = True
    db.commit()
    total = contar_por_publicacao(db, apoio.c.id_publicacao, [id_publicacao]).get(id_publicacao, 0)
    return ApoioOut(apoiado=apoiado, qtd_apoios=total)


@router.get("/{id_publicacao}/comentarios", response_model=list[ComentarioOut])
def ver_comentarios(id_publicacao: int, usuario: Usuario = Depends(usuario_atual), db: Session = Depends(get_db)):
    """Comentários da publicação, do mais antigo para o mais novo (ordem de conversa)."""
    buscar_publicacao(db, id_publicacao)
    comentarios = db.scalars(
        select(Comentario).where(Comentario.id_publicacao == id_publicacao)
        .order_by(Comentario.data_hora, Comentario.id_comentario)
    )
    return [montar_comentario(c) for c in comentarios]


@router.post("/{id_publicacao}/comentarios", response_model=ComentarioOut, status_code=status.HTTP_201_CREATED)
def comentar(id_publicacao: int, dados: ComentarioIn, usuario: Usuario = Depends(usuario_atual),
             db: Session = Depends(get_db)):
    buscar_publicacao(db, id_publicacao)
    comentario = Comentario(
        id_publicacao=id_publicacao, id_usuario=usuario.id_usuario, texto=dados.texto, data_hora=agora_utc()
    )
    db.add(comentario)
    db.commit()
    db.refresh(comentario)
    return montar_comentario(comentario)


def montar_comentario(c: Comentario) -> ComentarioOut:
    return ComentarioOut(
        id_comentario=c.id_comentario,
        autor=AutorComentarioOut(id_usuario=c.usuario.id_usuario, apelido=c.usuario.apelido),
        texto=c.texto,
        data_hora=para_sp(c.data_hora),
    )
