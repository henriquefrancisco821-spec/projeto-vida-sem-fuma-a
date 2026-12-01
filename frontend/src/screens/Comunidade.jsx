import { useEffect, useState } from 'react'
import { useApp } from '../state.jsx'
import { ago, fileToDataUrl, fmtCount } from '../utils.js'
import { Icon } from '../components/Icons.jsx'
import Avatar from '../components/Avatar.jsx'

// RF10: comunidade de apoio. Dados da API: /publicacoes, /publicacoes/{id}/apoio,
// /publicacoes/{id}/comentarios e /usuarios/{id}/seguir (CONTEXTO_IA.md, seção 6)
const FILTROS = [
  ['todos', 'Todos'],
  ['conquista', 'Conquistas'],
  ['ajuda', 'Preciso de ajuda'],
  ['seguindo', 'Seguindo'],
]
const TEXTO_MAX = 500
const COMENTARIO_MAX = 300

const dias = (n) => (n === 1 ? '1 dia sem fumar' : `${n} dias sem fumar`)

export default function Comunidade({ go }) {
  const { me, carregarFeed, publicar } = useApp()
  const [filtro, setFiltro] = useState('todos')
  const [itens, setItens] = useState([])
  const [pagina, setPagina] = useState(1)
  const [temMais, setTemMais] = useState(false)
  const [estado, setEstado] = useState('carregando') // carregando | pronto | erro
  const [erro, setErro] = useState('')

  const [texto, setTexto] = useState('')
  const [categoria, setCategoria] = useState('conquista')
  const [foto, setFoto] = useState('')
  const [enviando, setEnviando] = useState(false)
  const [erroPublicar, setErroPublicar] = useState('')

  const carregar = async (qual = filtro, pag = 1) => {
    if (pag === 1) setEstado('carregando')
    const r = await carregarFeed(qual, pag)
    if (!r.ok) {
      setErro(r.msg)
      return setEstado('erro')
    }
    setItens((atuais) => (pag === 1 ? r.dados.itens : [...atuais, ...r.dados.itens]))
    setPagina(pag)
    setTemMais(r.dados.tem_mais)
    setEstado('pronto')
  }

  useEffect(() => { carregar(filtro, 1) }, [filtro])

  const enviar = async () => {
    if (!texto.trim() || enviando) return
    setEnviando(true)
    setErroPublicar('')
    const r = await publicar({ texto: texto.trim(), categoria, foto })
    setEnviando(false)
    if (!r.ok) return setErroPublicar(r.msg)
    setTexto('')
    setFoto('')
    // A publicação nova aparece no topo, se combinar com o filtro aberto
    if (filtro === 'todos' || filtro === categoria) setItens((atuais) => [r.dados, ...atuais])
  }

  // Atualiza uma publicação na lista (apoio, comentários) ou todas do mesmo autor (seguir)
  const atualizar = (id, mudanca) => setItens((atuais) => atuais.map((p) => (p.id_publicacao === id ? { ...p, ...mudanca } : p)))
  const atualizarAutor = (idAutor, seguindo) => {
    setItens((atuais) => atuais
      .map((p) => (p.autor.id_usuario === idAutor ? { ...p, seguindo_autor: seguindo } : p))
      .filter((p) => filtro !== 'seguindo' || p.seguindo_autor))
  }
  const remover = (id) => setItens((atuais) => atuais.filter((p) => p.id_publicacao !== id))

  return (
    <div className="screen padded">
      <h1 className="title-teal">Bem vindo a nossa Comunidade!</h1>
      <small className="muted comunidade-regras">
        Aqui todo mundo aparece só pelo apelido. Seja gentil e não compartilhe telefone, endereço ou outros dados pessoais.
      </small>

      <div className="composer">
        <Avatar name={me.name} photo={me.photo} size={34} />
        <input placeholder="Compartilhe o que você está pensando hoje..." value={texto} maxLength={TEXTO_MAX}
          aria-label="Texto da publicação"
          onChange={(e) => setTexto(e.target.value)} onKeyDown={(e) => e.key === 'Enter' && enviar()} />
        <button className="pill-btn" onClick={enviar} disabled={enviando || !texto.trim()}>
          {enviando ? 'Publicando...' : 'Publicar'}
        </button>
      </div>
      {(texto || foto) && (
        <div className="composer-opts">
          <button className={`tab ${categoria === 'conquista' ? 'on' : ''}`} aria-pressed={categoria === 'conquista'} onClick={() => setCategoria('conquista')}>Conquista</button>
          <button className={`tab ${categoria === 'ajuda' ? 'on' : ''}`} aria-pressed={categoria === 'ajuda'} onClick={() => setCategoria('ajuda')}>Preciso de ajuda</button>
          <label className="tab"><Icon.camera width={14} /> {foto ? 'Trocar foto' : 'Foto'}
            <input type="file" accept="image/*" hidden onChange={async (e) => e.target.files[0] && setFoto(await fileToDataUrl(e.target.files[0], 800))} />
          </label>
          <small className="muted contador">{texto.length}/{TEXTO_MAX}</small>
        </div>
      )}
      {categoria === 'ajuda' && texto && (
        <p className="aviso-crise">
          Vontade forte agora? O <button className="link" onClick={() => go('sos')}>botão SOS</button> ajuda a atravessar os próximos minutos.
        </p>
      )}
      {erroPublicar && <p className="login-msg cadastro-erro" role="alert">{erroPublicar}</p>}

      <div className="tabs" role="tablist">
        {FILTROS.map(([id, rotulo]) => (
          <button key={id} role="tab" aria-selected={filtro === id} className={`tab ${filtro === id ? 'on' : ''}`} onClick={() => setFiltro(id)}>{rotulo}</button>
        ))}
      </div>

      {estado === 'carregando' && <p className="empty" role="status">Carregando publicações...</p>}
      {estado === 'erro' && (
        <div className="empty">
          <p role="alert">{erro}</p>
          <button className="pill-btn" onClick={() => carregar(filtro, 1)}>Tentar de novo</button>
        </div>
      )}

      {estado === 'pronto' && itens.map((p) => (
        <Publicacao key={p.id_publicacao} p={p} onMudar={atualizar} onSeguir={atualizarAutor} onApagar={remover} />
      ))}

      {estado === 'pronto' && itens.length === 0 && (
        <p className="empty">
          {filtro === 'seguindo'
            ? 'Você ainda não segue ninguém, ou quem você segue ainda não publicou.'
            : 'Ainda não há publicações aqui. Que tal ser o primeiro a compartilhar?'}
        </p>
      )}
      {estado === 'pronto' && temMais && (
        <button className="btn-outline" onClick={() => carregar(filtro, pagina + 1)}>Ver mais publicações</button>
      )}
    </div>
  )
}

function Publicacao({ p, onMudar, onSeguir, onApagar }) {
  const { apoiar, seguir, apagarPublicacao } = useApp()
  const [abertos, setAbertos] = useState(false) // comentários
  const [confirmar, setConfirmar] = useState(false)
  const [msg, setMsg] = useState('')

  const clicarApoio = async () => {
    const r = await apoiar(p.id_publicacao)
    if (!r.ok) return setMsg(r.msg)
    onMudar(p.id_publicacao, { apoiado_por_mim: r.dados.apoiado, qtd_apoios: r.dados.qtd_apoios })
  }
  const clicarSeguir = async () => {
    const r = await seguir(p.autor.id_usuario)
    if (!r.ok) return setMsg(r.msg)
    onSeguir(p.autor.id_usuario, r.dados.seguindo)
  }
  const clicarApagar = async () => {
    const r = await apagarPublicacao(p.id_publicacao)
    if (!r.ok) return setMsg(r.msg)
    onApagar(p.id_publicacao)
  }

  return (
    <article className="post">
      <header>
        <Avatar name={p.autor.apelido} photo={p.autor.foto_perfil} size={34} />
        <div>
          <b>{p.autor.apelido}</b>
          <small>{ago(new Date(p.data_hora).getTime())} · {dias(p.autor.dias_sem_fumar)}</small>
        </div>
        {!p.minha && (
          <button className={`pill-btn small ${p.seguindo_autor ? 'on' : ''}`} aria-pressed={p.seguindo_autor} onClick={clicarSeguir}>
            {p.seguindo_autor ? 'Seguindo' : '+ Seguir'}
          </button>
        )}
      </header>
      {p.categoria === 'ajuda' && <span className="tag ajuda">Pedido de ajuda</span>}
      <p>{p.texto}</p>
      {p.foto && <img src={p.foto} alt="" />}
      <footer>
        <button className={p.apoiado_por_mim ? 'on' : ''} aria-pressed={p.apoiado_por_mim} onClick={clicarApoio}>
          <Icon.bookmark width={14} /> Apoiar - {fmtCount(p.qtd_apoios)}
        </button>
        <button onClick={() => setAbertos(!abertos)} aria-expanded={abertos}>Comentar - {fmtCount(p.qtd_comentarios)}</button>
        {p.minha && !confirmar && <button className="apagar" onClick={() => setConfirmar(true)}>Apagar</button>}
        {p.minha && confirmar && (
          <span className="confirmar">
            Apagar? <button className="apagar" onClick={clicarApagar}>Sim</button>
            <button onClick={() => setConfirmar(false)}>Não</button>
          </span>
        )}
      </footer>
      {msg && <small className="cadastro-erro" role="alert">{msg}</small>}
      {abertos && <Comentarios id={p.id_publicacao} onNovo={(qtd) => onMudar(p.id_publicacao, { qtd_comentarios: qtd })} />}
    </article>
  )
}

function Comentarios({ id, onNovo }) {
  const { verComentarios, comentar } = useApp()
  const [lista, setLista] = useState(null)
  const [texto, setTexto] = useState('')
  const [msg, setMsg] = useState('')
  const [enviando, setEnviando] = useState(false)

  useEffect(() => {
    verComentarios(id).then((r) => (r.ok ? setLista(r.dados) : setMsg(r.msg)))
  }, [id])

  const enviar = async () => {
    if (!texto.trim() || enviando) return
    setEnviando(true)
    const r = await comentar(id, texto.trim())
    setEnviando(false)
    if (!r.ok) return setMsg(r.msg)
    const nova = [...(lista || []), r.dados]
    setLista(nova)
    setTexto('')
    onNovo(nova.length)
  }

  return (
    <div className="comentarios">
      {lista === null && !msg && <small className="muted">Carregando comentários...</small>}
      {lista?.length === 0 && <small className="muted">Ninguém comentou ainda. Mande uma palavra de apoio!</small>}
      {lista?.map((c) => (
        <div key={c.id_comentario} className="comentario">
          <b>{c.autor.apelido}</b> <span>{c.texto}</span>
          <small className="muted"> · {ago(new Date(c.data_hora).getTime())}</small>
        </div>
      ))}
      <div className="comentar">
        <input placeholder="Escreva um comentário..." value={texto} maxLength={COMENTARIO_MAX} aria-label="Comentário"
          onChange={(e) => setTexto(e.target.value)} onKeyDown={(e) => e.key === 'Enter' && enviar()} />
        <button className="pill-btn small" onClick={enviar} disabled={enviando || !texto.trim()}>Enviar</button>
      </div>
      {msg && <small className="cadastro-erro" role="alert">{msg}</small>}
    </div>
  )
}
