from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app import calculos
from app.database import get_db
from app.models import UnidadeSaude, Usuario
from app.schemas import SalvarUnidadeOut, TipoUnidade, UnidadeOut
from app.seguranca import usuario_atual, usuario_opcional

router = APIRouter(prefix="/unidades", tags=["Unidades de saúde"])


@router.get("", response_model=list[UnidadeOut])
def listar_unidades(
    lat: Optional[float] = Query(default=None, ge=-90, le=90, description="Latitude de quem busca"),
    lng: Optional[float] = Query(default=None, ge=-180, le=180, description="Longitude de quem busca"),
    tipo: Optional[TipoUnidade] = Query(default=None, description="UBS ou CAPS AD. Sem tipo: as duas"),
    limite: int = Query(default=10, ge=1, le=50),
    salvas: bool = Query(default=False, description="true = só as unidades que eu salvei (exige login)"),
    usuario: Optional[Usuario] = Depends(usuario_opcional),
    db: Session = Depends(get_db),
):
    """UBS e CAPS AD mais próximos (RF09). Rota pública: quem está logado vê também quais salvou.
    Com lat e lng: ordena pela distância em linha reta. Sem: ordena pelo nome, sem distância.
    A localização de quem busca é usada só para o cálculo: a API não guarda."""
    if (lat is None) != (lng is None):
        raise HTTPException(status.HTTP_422_UNPROCESSABLE_CONTENT, "Envie lat e lng juntos, ou nenhum dos dois.")
    if salvas and usuario is None:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Faça login para ver as unidades salvas.")

    ids_salvos = {u.id_unidade for u in usuario.unidades_salvas} if usuario else set()

    consulta = select(UnidadeSaude)
    if tipo:
        consulta = consulta.where(UnidadeSaude.tipo == tipo)
    if salvas:
        consulta = consulta.where(UnidadeSaude.id_unidade.in_(ids_salvos))
    unidades = list(db.scalars(consulta))

    def distancia(u: UnidadeSaude) -> Optional[float]:
        return None if lat is None else calculos.distancia_km(lat, lng, u.latitude, u.longitude)

    if lat is None:
        unidades.sort(key=lambda u: u.nome)
    else:
        unidades.sort(key=lambda u: (distancia(u), u.nome))

    return [
        UnidadeOut(
            id_unidade=u.id_unidade,
            nome=u.nome,
            tipo=u.tipo,
            endereco=u.endereco,
            telefone=u.telefone,
            latitude=u.latitude,
            longitude=u.longitude,
            distancia_km=distancia(u),
            salva=u.id_unidade in ids_salvos,
        )
        for u in unidades[:limite]
    ]


@router.post("/{id_unidade}/salvar", response_model=SalvarUnidadeOut)
def salvar_unidade(id_unidade: int, usuario: Usuario = Depends(usuario_atual), db: Session = Depends(get_db)):
    """Salva a unidade na lista da pessoa; chamar de novo tira da lista (alterna)."""
    unidade = db.get(UnidadeSaude, id_unidade)
    if unidade is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Unidade de saúde não encontrada.")
    if unidade in usuario.unidades_salvas:
        usuario.unidades_salvas.remove(unidade)
        salva = False
    else:
        usuario.unidades_salvas.append(unidade)
        salva = True
    db.commit()
    return SalvarUnidadeOut(salva=salva)
