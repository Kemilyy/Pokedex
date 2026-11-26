import assert from 'node:assert/strict'
import test from 'node:test'
import type { Pokemon, PokemonType } from '../src/types/pokemon.ts'
import { filtrarPokemons } from '../src/utils/pokemonFilters.ts'

const fire: PokemonType = { id: 10, name: 'Fire' }
const water: PokemonType = { id: 11, name: 'Water' }

const pokemons: Pokemon[] = [
  { id: 4, name: 'Charmander', stats: {} as Pokemon['stats'], types: [fire] },
  { id: 7, name: 'Squirtle', stats: {} as Pokemon['stats'], types: [water] },
  { id: 100, name: 'Voltorb', stats: {} as Pokemon['stats'], types: [] },
]

test('filtra pelo nome sem diferenciar maiúsculas e espaços externos', () => {
  assert.deepEqual(filtrarPokemons(pokemons, '  CHAR  ', '').map((p) => p.id), [4])
})

test('filtra pelo ID parcial', () => {
  assert.deepEqual(filtrarPokemons(pokemons, '0', '').map((p) => p.id), [100])
})

test('combina busca e tipo', () => {
  assert.deepEqual(filtrarPokemons(pokemons, 's', 'Water').map((p) => p.id), [7])
})

test('reconhece Pokémon sem tipo como Typeless', () => {
  assert.deepEqual(filtrarPokemons(pokemons, '', 'Typeless').map((p) => p.id), [100])
})

test('retorna todos quando busca e tipo estão vazios', () => {
  assert.deepEqual(filtrarPokemons(pokemons, '  ', '').map((p) => p.id), [4, 7, 100])
})
