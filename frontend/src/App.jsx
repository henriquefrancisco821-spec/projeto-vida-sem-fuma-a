import { useEffect, useState } from 'react'
import { useApp } from './state.jsx'
import BottomNav from './components/BottomNav.jsx'
import Login from './screens/Login.jsx'
import Cadastro from './screens/Cadastro.jsx'
import Home from './screens/Home.jsx'
import Comunidade from './screens/Comunidade.jsx'
import Sos from './screens/Sos.jsx'
import Progresso from './screens/Progresso.jsx'
import Perfil from './screens/Perfil.jsx'
import Unidades from './screens/Unidades.jsx'
import Conteudos from './screens/Conteudos.jsx'

const SCREENS = { home: Home, comunidade: Comunidade, sos: Sos, progresso: Progresso, perfil: Perfil, unidades: Unidades, conteudos: Conteudos }

// Tela a partir do endereço (#comunidade, #sos...). Assim, recarregar a página mantém a tela.
const telaDoEndereco = () => {
  const tela = window.location.hash.slice(1)
  return tela in SCREENS ? tela : 'home'
}

export default function App() {
  const { me, carregando } = useApp()
  const [screen, setScreen] = useState(telaDoEndereco)
  const [pending, setPending] = useState(null) // e-mail e senha vindos da tela de login, antes do cadastro

  // Cada troca de tela vira uma "página" no histórico do navegador.
  // Assim, o botão "voltar" do celular volta para a tela anterior em vez de fechar o app.
  const go = (s) => {
    if (s === screen) return
    window.history.pushState({ tela: s }, '', `#${s}`)
    setScreen(s)
  }

  // Botão "voltar" (ou "avançar") do navegador/celular
  useEffect(() => {
    window.history.replaceState({ tela: screen }, '', `#${screen}`)
    const voltar = (e) => setScreen(e.state?.tela in SCREENS ? e.state.tela : telaDoEndereco())
    window.addEventListener('popstate', voltar)
    return () => window.removeEventListener('popstate', voltar)
  }, [])

  // Ao sair da conta, a próxima entrada começa sempre pela tela inicial
  useEffect(() => {
    if (!me) {
      setScreen('home')
      window.history.replaceState({ tela: 'home' }, '', '#home')
    }
  }, [me])

  if (carregando) {
    return <div className="app"><p className="empty" role="status">Carregando...</p></div>
  }

  if (!me) {
    return (
      <div className="app">
        {pending
          ? <Cadastro creds={pending} onBack={() => setPending(null)} onDone={() => setPending(null)} />
          : <Login onRegister={setPending} />}
      </div>
    )
  }

  const Current = SCREENS[screen]
  return (
    <div className="app">
      <Current go={go} />
      <BottomNav screen={screen} go={go} />
    </div>
  )
}