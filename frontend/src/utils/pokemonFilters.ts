import type { Pokemon } from '../types/pokemon.ts'
import { TYPELESS } from '../constants/pokedex.ts'

export function filtrarPokemons(
  pokemons: Pokemon[],
  busca: string,
  tipoSelecionado: string,
): Pokemon[] {
  const textoBusca = busca.trim().toLowerCase()

  return pokemons.filter((pokemon) => {
    const passaNaBusca =
      pokemon.name.toLowerCase().includes(textoBusca) ||
      String(pokemon.id).includes(textoBusca)

    const passaNoTipo =
      tipoSelecionado === '' ||
      (tipoSelecionado === TYPELESS && pokemon.types.length === 0) ||
      pokemon.types.some((tipo) => tipo.name === tipoSelecionado)

    return passaNaBusca && passaNoTipo
  })
}
