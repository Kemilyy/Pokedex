
import './Header.css'

interface HeaderProps {
  paginaAtiva: string
  onMudarPagina: (pagina: string) => void
  tema: 'dark' | 'light'
  onSelecionarTema: (tema: 'dark' | 'light') => void
}

function Header({
  paginaAtiva,
  onMudarPagina,
  tema,
  onSelecionarTema,
}: HeaderProps) {
  const links = [
    { id: 'pokedex', label: 'Pokédex' },
    { id: 'treinadores', label: 'Treinadores' },
    { id: 'favoritos', label: '♡ Favoritos' },
  ]

  return (
    <header className="header">
      <a
        className="header-logo"
        href="#inicio"
        onClick={(event) => {
          event.preventDefault()
          onMudarPagina('pokedex')
        }}
      >
        <span className="logo-symbol">◉</span>
        <span>pokédex</span>
      </a>

      <nav className="header-nav">
        {links.map((link) => (
          <button
            key={link.id}
            className={
              paginaAtiva === link.id
                ? 'header-link active'
                : 'header-link'
            }
            onClick={() => onMudarPagina(link.id)}
          >
            {link.label}
          </button>
        ))}
      </nav>

      <div className="header-actions">
        <span className="header-region">KANTO / 151</span>
        <div className="theme-switch" role="group" aria-label="Escolher tema">
          <button
            type="button"
            className={`theme-option ${tema === 'light' ? 'is-active' : ''}`}
            onClick={() => onSelecionarTema('light')}
            aria-label="Modo claro"
            aria-pressed={tema === 'light'}
            title="Modo claro"
          >
            <svg viewBox="0 0 24 24" aria-hidden="true">
              <circle cx="12" cy="12" r="4" />
              <path d="M12 2v2m0 16v2M4.93 4.93l1.42 1.42m11.3 11.3 1.42 1.42M2 12h2m16 0h2M4.93 19.07l1.42-1.42m11.3-11.3 1.42-1.42" />
            </svg>
          </button>
          <span className="theme-separator" aria-hidden="true">|</span>
          <button
            type="button"
            className={`theme-option ${tema === 'dark' ? 'is-active' : ''}`}
            onClick={() => onSelecionarTema('dark')}
            aria-label="Modo escuro"
            aria-pressed={tema === 'dark'}
            title="Modo escuro"
          >
            <svg viewBox="0 0 24 24" aria-hidden="true">
              <path d="M20.4 15.2A8.5 8.5 0 0 1 8.8 3.6 8.5 8.5 0 1 0 20.4 15.2Z" />
            </svg>
          </button>
        </div>
      </div>
    </header>
  )
}

export default Header
