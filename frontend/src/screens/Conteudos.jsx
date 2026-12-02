import { useEffect, useState } from 'react'
import { useApp } from '../state.jsx'
import { Icon } from '../components/Icons.jsx'

// Conteúdos educativos. Dados da API: GET /conteudos e POST /conteudos/{id}/salvar
const CATEGORIAS = {
  fissura: 'Vontade de fumar',
  saude: 'Saúde',
  abstinencia: 'Abstinência',
  tratamento: 'Tratamento',
  mitos: 'Mitos',
}
const ABAS = [['', 'Todos'], ...Object.entries(CATEGORIAS), ['salvos', 'Salvos']]

// Guarda a última lista no aparelho para ler sem internet (só textos públicos, nada pessoal)
const CHAVE_COPIA = 'vsf:conteudos'
const lerCopia = () => {
  try { return JSON.parse(localStorage.getItem(CHAVE_COPIA)) || [] } catch { return [] }
}
const gravarCopia = (lista) => {
  try { localStorage.setItem(CHAVE_COPIA, JSON.stringify(lista)) } catch { /* sem espaço */ }
}

export default function Conteudos({ go }) {
  const { buscarConteudos, salvarConteudo } = useApp()
  const [aba, setAba] = useState('')
  const [lista, setLista] = useState(null)
  const [aviso, setAviso] = useState('')
  const [abertos, setAbertos] = useState([])

  useEffect(() => {
    let ativo = true
    setLista(null)
    setAviso('')
    buscarConteudos({ categoria: aba === 'salvos' ? '' : aba, salvos: aba === 'salvos' }).then((r) => {
      if (!ativo) return
      if (r.ok) {
        if (!aba) gravarCopia(r.dados)
        return setLista(r.dados)
      }
      // Sem internet: mostra a última cópia (filtrando a categoria aqui mesmo)
      const copia = lerCopia().filter((c) => (aba === 'salvos' ? c.salvo : !aba || c.categoria === aba))
      setLista(copia)
      setAviso(copia.length ? 'Sem conexão: mostrando a última versão salva no celular.' : r.msg)
    })
    return () => { ativo = false }
  }, [aba])

  const alternarSalvo = async (c) => {
    const r = await salvarConteudo(c.id_conteudo)
    if (!r.ok) return setAviso(r.msg)
    setLista((atual) => (aba === 'salvos' && !r.dados.salvo
      ? atual.filter((x) => x.id_conteudo !== c.id_conteudo)
      : atual.map((x) => (x.id_conteudo === c.id_conteudo ? { ...x, salvo: r.dados.salvo } : x))))
  }

  const alternarAberto = (id) => setAbertos((a) => (a.includes(id) ? a.filter((x) => x !== id) : [...a, id]))

  return (
    <div className="screen padded conteudos">
      <button className="back" onClick={() => go('home')} aria-label="Voltar"><Icon.back /></button>
      <h1 className="title-teal unidades-titulo">Aprenda sobre parar</h1>
      <p className="muted unidades-intro">
        Textos curtos escritos a partir de fontes oficiais. Não substituem a orientação de um profissional de saúde.
      </p>

      <div className="chips" role="tablist">
        {ABAS.map(([valor, rotulo]) => (
          <button key={rotulo} role="tab" aria-selected={aba === valor}
            className={`chip ${aba === valor ? 'on' : ''}`}
            onClick={() => { if (valor !== aba) { setLista(null); setAba(valor) } }}>{rotulo}</button>
        ))}
      </div>

      {aviso && <p className="aviso-offline" role="status">{aviso}</p>}
      {lista === null && <p className="empty" role="status">Carregando conteúdos...</p>}
      {lista?.length === 0 && !aviso && (
        <p className="empty">{aba === 'salvos' ? 'Você ainda não salvou nenhum conteúdo.' : 'Nenhum conteúdo nesta categoria.'}</p>
      )}

      <ul className="unidade-lista">
        {lista?.map((c) => {
          const aberto = abertos.includes(c.id_conteudo)
          return (
            <li key={c.id_conteudo} className="card conteudo">
              <span className="tag">{CATEGORIAS[c.categoria] || c.categoria}</span>
              <b>{c.titulo}</b>
              <p className={aberto ? '' : 'resumo-curto'}>{c.resumo}</p>
              <button className="link" onClick={() => alternarAberto(c.id_conteudo)} aria-expanded={aberto}>
                {aberto ? 'Ler menos' : 'Ler mais'}
              </button>
              {c.fonte && (
                <small className="muted">
                  Fonte: {c.link ? <a href={c.link} target="_blank" rel="noreferrer">{c.fonte}</a> : c.fonte}
                </small>
              )}
              <div className="unidade-acoes">
                <button className={`pill-btn ${c.salvo ? 'on' : ''}`} aria-pressed={c.salvo} onClick={() => alternarSalvo(c)}>
                  {c.salvo ? 'Salvo' : 'Salvar'}
                </button>
              </div>
            </li>
          )
        })}
      </ul>
    </div>
  )
}
