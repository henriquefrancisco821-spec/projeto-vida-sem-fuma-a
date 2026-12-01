import { createContext, useContext, useEffect, useState } from 'react'
import { CAMPOS_DA_API, api, apagarToken, lerToken, salvarToken, usuarioDaApi } from './api.js'
import { newId } from './utils.js'

// Camada de dados do app. Já usa a API em:
//   Sprint 1: cadastro, login e perfil (/auth/cadastro, /auth/login, /usuarios/me)
//   Sprint 2: diário, progresso, plano do dia e marcos (/registros, /progresso, /plano/hoje, /conquistas)
//   Sprint 3: crises do SOS e unidades de saúde (/crises, /unidades)
//   Sprint 4: comunidade e conteúdos (/publicacoes, /usuarios/{id}/seguir, /conteudos)
// Só a checklist "Metas de hoje" continua apenas no aparelho (localStorage).
// A senha NUNCA é guardada no aparelho: ela vai uma única vez para a API.
//
// Sem internet (RNF02): o app abre com a última cópia do perfil e do painel guardada no aparelho,
// e o que for registrado no SOS entra numa fila que é enviada quando a conexão voltar.
const KEY = 'vsf:v3'
const CHAVE_COPIA = 'vsf:copia' // última cópia do perfil e do painel { usuario, painel }
const CHAVE_FILA = 'vsf:pendentes' // envios esperando internet [{ id, email, caminho, body }]

function lerJson(chave, padrao) {
  try { return JSON.parse(localStorage.getItem(chave)) ?? padrao } catch { return padrao }
}
function gravarJson(chave, valor) {
  try {
    if (valor == null) localStorage.removeItem(chave)
    else localStorage.setItem(chave, JSON.stringify(valor))
  } catch { /* sem espaço ou sem armazenamento */ }
}

// Erro sem status = a requisição nem chegou na API (sem internet ou servidor fora do ar)
const semConexao = (e) => e?.status === undefined

// Chamada simples à API para as telas: devolve { ok: true, dados } ou { ok: false, msg }
async function chamar(caminho, opcoes) {
  try {
    return { ok: true, dados: await api(caminho, opcoes) }
  } catch (e) {
    return { ok: false, msg: e.message, status: e.status }
  }
}

const LOCAL_PADRAO = { goals: { date: '', done: [] } }
const PAINEL_VAZIO = { progresso: null, plano: null, registros: [], conquistas: [], recebidoEm: 0 }

function load() {
  try {
    const raw = JSON.parse(localStorage.getItem(KEY))
    if (raw && raw.locais) return { locais: raw.locais } // "posts" antigos de exemplo são descartados
  } catch { /* ignora */ }
  return { locais: {} }
}

const Ctx = createContext(null)
export const useApp = () => useContext(Ctx)

export function AppProvider({ children }) {
  const copia = lerToken() ? lerJson(CHAVE_COPIA, null) : null
  const [db, setDb] = useState(load) // dados que ainda ficam no aparelho
  const [usuario, setUsuario] = useState(copia?.usuario ?? null) // dados que vêm da API
  // Com uma cópia guardada, o app já abre na hora (mesmo sem internet) e confere com a API depois
  const [carregando, setCarregando] = useState(() => !!lerToken() && !copia)
  // Dados da Sprint 2, vindos da API. "recebidoEm" deixa o contador andar sozinho entre uma consulta e outra.
  const [painel, setPainel] = useState(copia?.painel ?? PAINEL_VAZIO)
  const [fila, setFila] = useState(() => lerJson(CHAVE_FILA, []))

  const carregarProgresso = async () => {
    try {
      const [progresso, plano, registros, conquistas] = await Promise.all([
        api('/progresso'), api('/plano/hoje'), api('/registros?dias=7'), api('/conquistas'),
      ])
      setPainel({ progresso, plano, registros, conquistas, recebidoEm: Date.now() })
    } catch { /* sem internet: mantém os últimos dados */ }
  }

  // Envia o que ficou na fila (só o que é desta conta). Para no primeiro erro de conexão.
  const enviarFila = async () => {
    if (!usuario) return
    let restante = lerJson(CHAVE_FILA, [])
    let enviou = false
    for (const item of restante.filter((i) => i.email === usuario.email)) {
      try {
        await api(item.caminho, { method: 'POST', body: item.body })
        enviou = true
      } catch (e) {
        if (semConexao(e)) break
        // A API recusou (ex.: dado inválido): tentar de novo não adianta, então sai da fila
      }
      restante = restante.filter((i) => i.id !== item.id)
      gravarJson(CHAVE_FILA, restante)
      setFila(restante)
    }
    if (enviou) carregarProgresso()
  }

  // POST que não pode se perder: sem internet, vai para a fila
  const enviarOuGuardar = async (caminho, body) => {
    try {
      await api(caminho, { method: 'POST', body })
      return { ok: true }
    } catch (e) {
      if (!semConexao(e)) return { ok: false, msg: e.message }
      const nova = [...lerJson(CHAVE_FILA, []), { id: newId(), email: usuario.email, caminho, body }]
      gravarJson(CHAVE_FILA, nova)
      setFila(nova)
      return { ok: true, offline: true }
    }
  }

  // Sempre que alguém entra: envia o que ficou pendente e busca o progresso dessa pessoa
  useEffect(() => {
    if (usuario) {
      enviarFila()
      carregarProgresso()
    } else setPainel(PAINEL_VAZIO)
  }, [usuario?.id])

  // Quando a internet volta, envia a fila
  useEffect(() => {
    const voltou = () => enviarFila()
    window.addEventListener('online', voltou)
    return () => window.removeEventListener('online', voltou)
  }, [usuario?.id])

  // Guarda a última cópia do perfil e do painel para abrir sem internet
  useEffect(() => {
    if (usuario && lerToken()) gravarJson(CHAVE_COPIA, { usuario, painel })
  }, [usuario, painel])

  useEffect(() => {
    try { localStorage.setItem(KEY, JSON.stringify(db)) } catch { /* sem espaço */ }
  }, [db])

  // Ao abrir o app: se já existe um crachá guardado, pergunta à API quem é o usuário.
  // Sem internet, continua com a cópia. O crachá só é apagado se a API disser 401 (o api.js faz isso).
  useEffect(() => {
    if (!lerToken()) return
    api('/usuarios/me')
      .then((u) => setUsuario(usuarioDaApi(u)))
      .catch(() => { /* 401: o api.js já avisou; sem internet: fica com a cópia */ })
      .finally(() => setCarregando(false))
  }, [])

  // Se a API disser que o crachá venceu (401), volta para a tela de login
  useEffect(() => {
    const sair = () => {
      gravarJson(CHAVE_COPIA, null)
      setUsuario(null)
      setCarregando(false)
    }
    window.addEventListener('vsf:sessao-expirada', sair)
    return () => window.removeEventListener('vsf:sessao-expirada', sair)
  }, [])

  const me = usuario ? { ...LOCAL_PADRAO, ...(db.locais[usuario.email] || {}), ...usuario } : null

  // Atualiza só a parte que ainda fica no aparelho
  const patchLocal = (patch) =>
    setDb((d) => ({ ...d, locais: { ...d.locais, [usuario.email]: { ...(d.locais[usuario.email] || {}), ...patch } } }))

  const entrar = (resposta) => {
    salvarToken(resposta.access_token)
    setUsuario(usuarioDaApi(resposta.usuario))
  }

  const value = {
    db,
    me,
    carregando,
    ...painel,
    carregarProgresso,
    pendentes: usuario ? fila.filter((i) => i.email === usuario.email).length : 0,

    // Milissegundos sem fumar agora: o valor da API + o tempo que passou desde a consulta
    tempoSemFumar(agora) {
      const p = painel.progresso
      return p ? p.segundos_sem_fumar * 1000 + Math.max(0, agora - painel.recebidoEm) : 0
    },

    // POST /auth/login
    async login(email, senha) {
      try {
        entrar(await api('/auth/login', { method: 'POST', body: { email, senha } }))
        return { ok: true }
      } catch (e) {
        return { ok: false, msg: e.message }
      }
    },

    // POST /auth/cadastro: as 4 etapas vão de uma vez e a API já devolve o crachá
    async register(creds, profile) {
      try {
        entrar(await api('/auth/cadastro', {
          method: 'POST',
          body: {
            email: creds.email,
            senha: creds.senha,
            apelido: profile.apelido,
            perfil: profile.perfil,
            cigarros_por_dia: profile.cigsPerDay,
            preco_maco: profile.packPrice,
            cigarros_por_maco: 20,
            dias_sem_fumar: profile.perfil === 'parou' ? profile.quitDays : null,
            gatilhos: profile.triggers,
            motivo: profile.reason,
            foto_motivo: profile.reasonPhoto || null,
          },
        }))
        return { ok: true }
      } catch (e) {
        return { ok: false, msg: e.message }
      }
    },

    // Sair apaga o crachá e a cópia do perfil. A fila de pendentes também sai: ela é desta conta.
    logout() {
      apagarToken()
      gravarJson(CHAVE_COPIA, null)
      gravarJson('vsf:conteudos', null) // cópia dos conteúdos marca o que ESTA conta salvou
      gravarJson(CHAVE_FILA, lerJson(CHAVE_FILA, []).filter((i) => i.email !== usuario?.email))
      setFila(lerJson(CHAVE_FILA, []))
      setUsuario(null)
    },

    // Separa o que vai para a API (PATCH /usuarios/me) do que fica no aparelho
    async patchMe(patch) {
      const paraApi = {}
      const paraLocal = {}
      for (const [campo, valor] of Object.entries(patch)) {
        if (campo in CAMPOS_DA_API) paraApi[CAMPOS_DA_API[campo]] = valor
        else paraLocal[campo] = valor
      }
      if (Object.keys(paraLocal).length) patchLocal(paraLocal)
      if (!Object.keys(paraApi).length) return { ok: true }
      try {
        setUsuario(usuarioDaApi(await api('/usuarios/me', { method: 'PATCH', body: paraApi })))
        return { ok: true }
      } catch (e) {
        return { ok: false, msg: e.message }
      }
    },

    // POST /registros (cigarro fumado ou vontade vencida) e atualiza a Home
    async addLog({ type, trigger, nivel }) {
      try {
        await api('/registros', { method: 'POST', body: { tipo: type, gatilho: trigger || null, nivel_vontade: nivel ?? null } })
        await carregarProgresso()
        return { ok: true }
      } catch (e) {
        return { ok: false, msg: e.message }
      }
    },

    toggleGoal(index, today) {
      const g = me.goals?.date === today ? me.goals : { date: today, done: [] }
      const done = g.done.includes(index) ? g.done.filter((i) => i !== index) : [...g.done, index]
      patchLocal({ goals: { date: today, done } })
    },

    // SOS: POST /crises e, junto, POST /registros (vontade vencida ou cigarro). Funciona sem internet.
    async registrarCrise({ intensidade, estrategia, resultado }) {
      const crise = await enviarOuGuardar('/crises', { intensidade, estrategia, resultado })
      if (!crise.ok) return crise
      const registro = resultado === 'fumou'
        ? { tipo: 'cigarro', gatilho: null, nivel_vontade: null }
        : { tipo: 'vontade', gatilho: null, nivel_vontade: intensidade }
      const r = await enviarOuGuardar('/registros', registro)
      if (r.ok && !r.offline && !crise.offline) carregarProgresso()
      return { ok: r.ok, offline: crise.offline || r.offline, msg: r.msg }
    },

    // GET /unidades: UBS e CAPS AD mais perto. "lat" e "lng" já arredondados pela tela.
    async buscarUnidades({ lat, lng, tipo, salvas } = {}) {
      const p = new URLSearchParams({ limite: '15' })
      if (lat != null && lng != null) { p.set('lat', lat); p.set('lng', lng) }
      if (tipo) p.set('tipo', tipo)
      if (salvas) p.set('salvas', 'true')
      try {
        return { ok: true, unidades: await api(`/unidades?${p}`) }
      } catch (e) {
        return { ok: false, msg: e.message }
      }
    },

    // POST /unidades/{id}/salvar (alterna salvar / tirar dos salvos)
    async salvarUnidade(id) {
      try {
        return { ok: true, ...(await api(`/unidades/${id}/salvar`, { method: 'POST' })) }
      } catch (e) {
        return { ok: false, msg: e.message }
      }
    },

    // ---------- Comunidade (Sprint 4) ----------
    // GET /publicacoes: feed com 20 por página. "filtro": todos | conquista | ajuda | seguindo
    carregarFeed(filtro = 'todos', pagina = 1) {
      const p = new URLSearchParams({ pagina: String(pagina) })
      if (filtro === 'seguindo') p.set('seguindo', 'true')
      else if (filtro !== 'todos') p.set('categoria', filtro)
      return chamar(`/publicacoes?${p}`)
    },

    // POST /publicacoes
    publicar({ texto, categoria, foto }) {
      return chamar('/publicacoes', { method: 'POST', body: { texto, categoria, foto: foto || null } })
    },

    // DELETE /publicacoes/{id} (só o autor)
    apagarPublicacao(id) {
      return chamar(`/publicacoes/${id}`, { method: 'DELETE' })
    },

    // POST /publicacoes/{id}/apoio (alterna). Devolve { apoiado, qtd_apoios }
    apoiar(id) {
      return chamar(`/publicacoes/${id}/apoio`, { method: 'POST' })
    },

    // GET e POST /publicacoes/{id}/comentarios
    verComentarios(id) {
      return chamar(`/publicacoes/${id}/comentarios`)
    },
    comentar(id, texto) {
      return chamar(`/publicacoes/${id}/comentarios`, { method: 'POST', body: { texto } })
    },

    // POST /usuarios/{id}/seguir (alterna). Seguir é por id, não por nome (dois "João" são pessoas diferentes)
    seguir(idUsuario) {
      return chamar(`/usuarios/${idUsuario}/seguir`, { method: 'POST' })
    },

    // ---------- Conteúdos educativos (Sprint 4) ----------
    buscarConteudos({ categoria, salvos } = {}) {
      const p = new URLSearchParams()
      if (categoria) p.set('categoria', categoria)
      if (salvos) p.set('salvos', 'true')
      const busca = p.toString() // (p.size não existe em celulares mais antigos)
      return chamar(`/conteudos${busca ? `?${busca}` : ''}`)
    },
    salvarConteudo(id) {
      return chamar(`/conteudos/${id}/salvar`, { method: 'POST' })
    },
  }

  return <Ctx.Provider value={value}>{children}</Ctx.Provider>
}
