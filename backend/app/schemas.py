from datetime import date, datetime
from decimal import Decimal
from typing import Annotated, Literal, Optional

from pydantic import BaseModel, ConfigDict, EmailStr, Field, model_validator

# Os "formulários" de entrada e saída de cada rota, com os nomes do contrato da API
Perfil = Literal["fuma", "parou"]
Gatilho = Annotated[str, Field(min_length=1, max_length=40)]
Foto = Annotated[str, Field(max_length=700_000)]  # ~500 KB de imagem em data URL


class CadastroIn(BaseModel):
    email: EmailStr
    senha: str = Field(min_length=8, max_length=72)
    apelido: str = Field(min_length=2, max_length=40)
    perfil: Perfil
    cigarros_por_dia: int = Field(ge=1, le=100)
    preco_maco: Decimal = Field(ge=1, le=100, decimal_places=2)
    cigarros_por_maco: int = Field(default=20, ge=1, le=40)
    dias_sem_fumar: Optional[int] = Field(default=None, ge=0, le=3650)
    gatilhos: list[Gatilho] = Field(default_factory=list, max_length=15)
    motivo: str = Field(min_length=3, max_length=140)
    foto_motivo: Optional[Foto] = None


class LoginIn(BaseModel):
    email: EmailStr
    senha: str


class UsuarioOut(BaseModel):
    id_usuario: int
    email: str
    apelido: str
    perfil: Perfil
    data_inicio: datetime
    cigarros_por_dia: int
    preco_maco: float
    cigarros_por_maco: int
    data_alvo: Optional[date]
    gatilhos: list[str]
    motivo: Optional[str]
    foto_motivo: Optional[str]
    foto_perfil: Optional[str]
    lembretes: bool


class TokenOut(BaseModel):
    access_token: str
    token_type: str = "bearer"
    usuario: UsuarioOut


class UsuarioUpdate(BaseModel):
    """PATCH: o front manda só o que mudou. Tudo é opcional."""
    apelido: Optional[str] = Field(default=None, min_length=2, max_length=40)
    motivo: Optional[str] = Field(default=None, min_length=3, max_length=140)
    foto_motivo: Optional[Foto] = None
    foto_perfil: Optional[Foto] = None
    lembretes: Optional[bool] = None
    perfil: Optional[Perfil] = None


# ---------------------------------------------------------------------------
# Sprint 2: registros, progresso, plano do dia e conquistas (seção 6.4)
# ---------------------------------------------------------------------------
TipoRegistro = Literal["cigarro", "vontade"]


class RegistroIn(BaseModel):
    tipo: TipoRegistro
    gatilho: Optional[Gatilho] = None
    quantidade: Optional[int] = Field(default=None, ge=1, le=40)
    nivel_vontade: Optional[int] = Field(default=None, ge=1, le=5)

    @model_validator(mode="after")
    def ajustar_quantidade(self):
        # Cigarro: quantidade padrão 1. Vontade vencida: nenhum cigarro fumado (0).
        if self.tipo == "cigarro":
            self.quantidade = self.quantidade or 1
        else:
            self.quantidade = 0
        return self


class RegistroOut(BaseModel):
    id_registro: int
    tipo: TipoRegistro
    gatilho: Optional[str]
    quantidade: int
    nivel_vontade: Optional[int]
    data_hora: datetime


class ProgressoOut(BaseModel):
    perfil: Perfil
    data_inicio: datetime
    dia_jornada: int
    segundos_sem_fumar: int
    cigarros_evitados: int
    economia: float
    marcos_atingidos: int
    limite_hoje: Optional[int]  # null no perfil "parou"
    fumados_hoje: int
    vontades_vencidas: int


class PlanoFumaOut(BaseModel):
    perfil: Literal["fuma"] = "fuma"
    dia_plano: int
    limite_hoje: int
    fumados_hoje: int
    reduzidos_ate_hoje: int
    data_alvo: Optional[date]
    mensagem: str


class PlanoParouOut(BaseModel):
    perfil: Literal["parou"] = "parou"
    gatilhos: list[str]
    motivo: Optional[str]
    mensagem: str


class ConquistaOut(BaseModel):
    id_conquista: int
    titulo: str
    descricao: str
    segundos_necessarios: int
    atingida: bool
    data_obtida: Optional[datetime]


# ---------- Sprint 3: crises (SOS) e unidades de saúde ----------
Estrategia = Literal["respiracao", "agua", "jogo", "cvv", "outra"]
ResultadoCrise = Literal["venceu", "fumou"]
TipoUnidade = Literal["UBS", "CAPS AD"]


class CriseIn(BaseModel):
    intensidade: int = Field(ge=1, le=5)
    estrategia: Estrategia
    resultado: ResultadoCrise


class CriseOut(BaseModel):
    id_crise: int
    intensidade: int
    estrategia: Estrategia
    resultado: ResultadoCrise
    data_hora: datetime


class UnidadeOut(BaseModel):
    id_unidade: int
    nome: str
    tipo: TipoUnidade
    endereco: str
    telefone: Optional[str]
    latitude: float
    longitude: float
    distancia_km: Optional[float]  # null quando a busca não manda lat e lng
    salva: bool  # false para quem não está logado


class SalvarUnidadeOut(BaseModel):
    salva: bool


# ---------- Sprint 4: comunidade e conteúdos ----------
Categoria = Literal["conquista", "ajuda"]


class PublicacaoIn(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)  # "   " vira "" e é recusado
    texto: str = Field(min_length=1, max_length=500)
    categoria: Categoria
    foto: Optional[Foto] = None


class AutorOut(BaseModel):
    id_usuario: int
    apelido: str
    foto_perfil: Optional[str]
    dias_sem_fumar: int


class PublicacaoOut(BaseModel):
    id_publicacao: int
    autor: AutorOut
    texto: str
    categoria: Categoria
    foto: Optional[str]
    data_hora: datetime
    qtd_apoios: int
    qtd_comentarios: int
    apoiado_por_mim: bool
    seguindo_autor: bool
    minha: bool


class FeedOut(BaseModel):
    itens: list[PublicacaoOut]
    pagina: int
    tem_mais: bool


class ApoioOut(BaseModel):
    apoiado: bool
    qtd_apoios: int


class ComentarioIn(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)
    texto: str = Field(min_length=1, max_length=300)


class AutorComentarioOut(BaseModel):
    id_usuario: int
    apelido: str


class ComentarioOut(BaseModel):
    id_comentario: int
    autor: AutorComentarioOut
    texto: str
    data_hora: datetime


class SeguirOut(BaseModel):
    seguindo: bool


class ConteudoOut(BaseModel):
    id_conteudo: int
    titulo: str
    categoria: str
    resumo: str
    data_publicacao: Optional[date]
    fonte: Optional[str]
    link: Optional[str]
    salvo: bool  # false para quem não está logado


class SalvarConteudoOut(BaseModel):
    salvo: bool
