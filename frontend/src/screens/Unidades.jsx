import { useEffect, useState } from 'react'
import { useApp } from '../state.jsx'
import { Icon } from '../components/Icons.jsx'

// RF09: UBS e CAPS AD mais próximos. Dados da API: GET /unidades e POST /unidades/{id}/salvar
const ABAS = [
  ['', 'Todas'],
  ['UBS', 'UBS'],
  ['CAPS AD', 'CAPS AD'],
  ['salvas', 'Salvas'],
]

// 3 casas decimais = uns 100 metros. É o bastante para achar a unidade mais perto,
// sem mandar para a API a posição exata da pessoa (minimização de dados, LGPD).
const arredondar = (n) => Math.round(n * 1000) / 1000

const km = (n) => `${n.toLocaleString('pt-BR', { maximumFractionDigits: 1 })} km`
const comoChegar = (u) =>
  `https://www.google.com/maps/search/?api=1&query=${encodeURIComponent(`${u.endereco}, São Paulo - SP`)}`

export default function Unidades({ go }) {
  const { buscarUnidades, salvarUnidade } = useApp()
  const [aba, setAba] = useState('')
  const [posicao, setPosicao] = useState(null) // { lat, lng }
  const [estado, setEstado] = useState('inicio') // inicio | localizando | carregando | pronto | erro
  const [msg, setMsg] = useState('')
  const [unidades, setUnidades] = useState([])

  const carregar = async (pos = posicao, qual = aba) => {
    if (qual !== 'salvas' && !pos) {
      setUnidades([])
      return setEstado('inicio')
    }
    setEstado('carregando')
    const r = await buscarUnidades({
      lat: pos?.lat, lng: pos?.lng,
      tipo: qual === 'salvas' ? '' : qual,
      salvas: qual === 'salvas',
    })
    if (!r.ok) {
      setMsg(r.msg)
      return setEstado('erro')
    }
    setUnidades(r.unidades)
    setEstado('pronto')
  }

  // Trocar de aba busca de novo
  useEffect(() => { carregar(posicao, aba) }, [aba])

  const localizar = () => {
    if (!('geolocation' in navigator)) {
      setMsg('Este aparelho não informa a localização. Use a aba "Salvas" ou ligue para o 136 (Disque Saúde).')
      return setEstado('erro')
    }
    setEstado('localizando')
    navigator.geolocation.getCurrentPosition(
      (p) => {
        const pos = { lat: arredondar(p.coords.latitude), lng: arredondar(p.coords.longitude) }
        setPosicao(pos)
        carregar(pos, aba === 'salvas' ? '' : aba)
        if (aba === 'salvas') setAba('')
      },
      () => {
        setMsg('Não conseguimos a sua localização. Confira se ela está ligada e se o app tem permissão.')
        setEstado('erro')
      },
      { enableHighAccuracy: false, timeout: 15000, maximumAge: 5 * 60 * 1000 },
    )
  }

  const alternarSalva = async (u) => {
    const r = await salvarUnidade(u.id_unidade)
    if (!r.ok) return setMsg(r.msg)
    setUnidades((lista) =>
      aba === 'salvas' && !r.salva
        ? lista.filter((x) => x.id_unidade !== u.id_unidade)
        : lista.map((x) => (x.id_unidade === u.id_unidade ? { ...x, salva: r.salva } : x)))
  }

  return (
    <div className="screen padded unidades">
      <button className="back" onClick={() => go('home')} aria-label="Voltar"><Icon.back /></button>
      <h1 className="title-teal unidades-titulo">Ajuda perto de você</h1>
      <p className="muted unidades-intro">
        <b>UBS</b>: atendimento do SUS para começar o tratamento contra o tabagismo.{' '}
        <b>CAPS AD</b>: apoio especializado em álcool e outras drogas, sem precisar de encaminhamento.
      </p>

      <div className="chips" role="tablist">
        {ABAS.map(([valor, rotulo]) => (
          <button key={rotulo} role="tab" aria-selected={aba === valor}
            className={`chip ${aba === valor ? 'on' : ''}`} onClick={() => setAba(valor)}>{rotulo}</button>
        ))}
      </div>

      {aba !== 'salvas' && !posicao && (
        <div className="card">
          <b>Onde você está?</b>
          <small className="muted">
            Usamos a sua localização só para calcular a distância. Ela não fica guardada.
          </small>
          <button className="btn-primary" onClick={localizar} disabled={estado === 'localizando'}>
            {estado === 'localizando' ? 'Localizando...' : 'Usar minha localização'}
          </button>
        </div>
      )}

      {estado === 'carregando' && <p className="empty" role="status">Buscando unidades...</p>}
      {estado === 'erro' && <p className="login-msg cadastro-erro" role="alert">{msg}</p>}
      {estado === 'pronto' && unidades.length === 0 && (
        <p className="empty">{aba === 'salvas' ? 'Você ainda não salvou nenhuma unidade.' : 'Nenhuma unidade encontrada.'}</p>
      )}

      {estado === 'pronto' && (
        <ul className="unidade-lista">
          {unidades.map((u) => (
            <li key={u.id_unidade} className="card unidade">
              <div className="row">
                <span className={`tag ${u.tipo === 'CAPS AD' ? 'caps' : ''}`}>{u.tipo}</span>
                {u.distancia_km != null && <small className="muted">{km(u.distancia_km)} em linha reta</small>}
              </div>
              <b>{u.nome}</b>
              <small className="muted">{u.endereco}</small>
              <div className="unidade-acoes">
                {u.telefone && <a className="pill-btn" href={`tel:${u.telefone.replace(/\D/g, '')}`}>Ligar</a>}
                <a className="pill-btn" href={comoChegar(u)} target="_blank" rel="noreferrer">Como chegar</a>
                <button className={`pill-btn ${u.salva ? 'on' : ''}`} aria-pressed={u.salva} onClick={() => alternarSalva(u)}>
                  {u.salva ? 'Salva' : 'Salvar'}
                </button>
              </div>
            </li>
          ))}
        </ul>
      )}

      <small className="muted unidades-rodape">
        Em emergência, ligue 192 (SAMU). Dúvidas sobre o SUS: 136 (Disque Saúde).
        Endereços da Prefeitura de São Paulo; confira o horário antes de ir.
      </small>
    </div>
  )
}
