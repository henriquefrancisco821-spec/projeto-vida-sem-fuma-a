from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.datas import agora_utc, para_sp
from app.models import RegistroCrise, Usuario
from app.schemas import CriseIn, CriseOut
from app.seguranca import usuario_atual

router = APIRouter(prefix="/crises", tags=["Crises (SOS)"])


@router.post("", response_model=CriseOut, status_code=status.HTTP_201_CREATED)
def registrar_crise(dados: CriseIn, usuario: Usuario = Depends(usuario_atual), db: Session = Depends(get_db)):
    """Guarda como foi uma crise de vontade enfrentada no botão SOS (RF08).
    Se o resultado for "fumou", o front também envia um POST /registros do tipo "cigarro"."""
    crise = RegistroCrise(
        id_usuario=usuario.id_usuario,  # sempre do token (anti-IDOR)
        intensidade=dados.intensidade,
        estrategia=dados.estrategia,
        resultado=dados.resultado,
        data_hora=agora_utc(),
    )
    db.add(crise)
    db.commit()
    db.refresh(crise)
    return CriseOut(
        id_crise=crise.id_crise,
        intensidade=crise.intensidade,
        estrategia=crise.estrategia,
        resultado=crise.resultado,
        data_hora=para_sp(crise.data_hora),
    )
