
import PokemonForm from './components/pokemonForm/PokemonForm'
import * as api from './services/api'
import PokemonList from './components/pokemonList/PokemonList'
import PokemonDetails from './components/pokemonDetails/PokemonDetails'
import SearchBar from './components/searchBar/SearchBar'
import TypeFilter from './components/typeFilter/TypeFilter'
import Header from './components/header/Header'
import Trainers from './components/trainers/Trainers'
import Favorites from './components/favorites/Favorites'
import { filtrarPokemons } from './utils/pokemonFilters'
import './App.css'

import type { PokedexData, Pokemon } from './types/pokemon'
import { useEffect, useState } from 'react'

function App() {
  const [tema, setTema] = useState<'dark' | 'light'>(() => {
    try {
      return localStorage.getItem('pokedex-theme') === 'light' ? 'light' : 'dark'
    } catch {
      return 'dark'
    }
  })
  const [busca, setBusca] = useState('')
  const [tipoSelecionado, setTipoSelecionado] = useState('')
  const [dados, setDados] = useState<PokedexData>({pokemon: [], types: [], trainers: []})
  const [pokemonSelecionado, setPokemonSelecionado] = useState<Pokemon | null>(null)
  const [carregando, setCarregando] = useState(true)
  const [tentativa, setTentativa] = useState(0)
  const [erro, setErro] = useState('')
  const [formAberto, setFormAberto] = useState(false)
  const [editando, setEditando] = useState<Pokemon | undefined>()
  useEffect(() => {
    document.documentElement.dataset.theme = tema
    try {
      localStorage.setItem('pokedex-theme', tema)
    } catch {
      // O tema permanece ativo até a página ser fechada se o armazenamento falhar.
    }
  }, [tema])

  useEffect(() => {
    let ativo = true
    Promise.all([api.listar(), api.tipos(), api.treinadores()])
      .then(([pokemon, types, trainers]) => { if (ativo) setDados({pokemon, types, trainers}) })
      .catch(e => { if (ativo) setErro(String(e.message)) })
      .finally(() => { if (ativo) setCarregando(false) })
    return () => { ativo = false }
  }, [tentativa])
  function recarregar() {
    setErro('')
    setCarregando(true)
    setTentativa(t => t + 1)
  }
  async function selecionar(id: number) {
    try { setErro(''); setPokemonSelecionado(await api.buscar(id)) }
    catch (e) { setErro(String(e)) }
  }
  function abrirForm(p?: Pokemon) { setPokemonSelecionado(null); setEditando(p); setFormAberto(true) }
  async function salvar(p: Pokemon) {
    const salvo = editando ? await api.atualizar(p) : await api.cadastrar(p)
    setDados(d => ({...d, pokemon: [...d.pokemon.filter(x => x.id !== salvo.id), salvo].sort((a,b) => a.id-b.id)}))
    setFormAberto(false)
  }
  async function remover(p: Pokemon) {
    if (!window.confirm(`Excluir ${p.name}?`)) return
    try {
      await api.excluir(p.id)
      setDados(d => ({...d, pokemon: d.pokemon.filter(x => x.id !== p.id)}))
      setFavoritos(f => f.filter(id => id !== p.id))
      setPokemonSelecionado(null)
    } catch (e) { setErro(String(e)) }
  }
  const [paginaAtiva, setPaginaAtiva] = useState('pokedex')

  const [favoritos, setFavoritos] = useState<number[]>(() => {
    try {
      const salvos = localStorage.getItem('pokemon-favoritos')
      const ids: unknown = salvos ? JSON.parse(salvos) : []
      return Array.isArray(ids) ? ids.filter((id): id is number => Number.isInteger(id) && id > 0) : []
    } catch {
      return []
    }
  })

  const pokemonsFiltrados = filtrarPokemons(
    dados.pokemon,
    busca,
    tipoSelecionado,
  )

  function alternarFavorito(id: number) {
    setFavoritos((atuais) => 
      atuais.includes(id)
        ? atuais.filter((favId) => favId !== id)
        : [...atuais, id]
    )
  }

  useEffect(() => {
    try {
      localStorage.setItem('pokemon-favoritos', JSON.stringify(favoritos))
    } catch {
      // Os favoritos continuam disponíveis durante a sessão se o armazenamento estiver bloqueado.
    }
  }, [favoritos])

  const pokemonsFavoritos = dados.pokemon.filter((pokemon) =>
    favoritos.includes(pokemon.id)
  )

  return (
    <>
      <Header
        paginaAtiva={paginaAtiva}
        onMudarPagina={pagina => { setPaginaAtiva(pagina); setPokemonSelecionado(null) }}
        tema={tema}
        onSelecionarTema={setTema}
      />

      <main className="app">
        {erro && <div role="alert"><p>{erro}</p><button className="crud-button" disabled={carregando} onClick={recarregar}>Tentar novamente</button></div>}
        {carregando ? <p>Carregando...</p> : paginaAtiva === 'treinadores' ? (
          <Trainers
            trainers={dados.trainers}
            pokemons={dados.pokemon}
          />
        ) : paginaAtiva === 'favoritos' ? (
          <Favorites
            pokemons={pokemonsFavoritos}
            onSelect={selecionar}
            favoritos={favoritos}
            onToggleFavorite={alternarFavorito}
          />
        ) : (
          <>
            <h1>Pokédex</h1>
            <button className="crud-button" disabled={!!erro} onClick={() => abrirForm()}>+ Cadastrar Pokémon</button>

            <SearchBar
              value={busca}
              onChange={setBusca}
            />

            <TypeFilter
              types={dados.types}
              value={tipoSelecionado}
              onChange={setTipoSelecionado}
            />

            {pokemonsFiltrados.length === 0 ? (
              <p className="no-results">
                Nenhum Pokémon encontrado.
              </p>
            ) : (
              <PokemonList
                pokemons={pokemonsFiltrados}
                onSelect={selecionar}
                favoritos={favoritos}
                onToggleFavorite={alternarFavorito}
              />
            )}

          </>
        )}
        {pokemonSelecionado && <PokemonDetails pokemon={pokemonSelecionado} onClose={() => setPokemonSelecionado(null)} onEdit={abrirForm} onDelete={remover} />}
        {formAberto && <PokemonForm pokemon={editando} types={dados.types} onSave={salvar} onClose={() => setFormAberto(false)} />}
      </main>
    </>
  )
}

export default App
