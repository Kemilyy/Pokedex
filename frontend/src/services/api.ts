import type { Pokemon, PokemonType, Trainer } from '../types/pokemon'
const base = import.meta.env.VITE_API_URL || '/api'
async function request<T>(path: string, method = 'GET', body?: Pokemon): Promise<T> {
  const response = await fetch(base + path, { method, headers: body ? {'Content-Type':'application/json'} : {}, body: body ? JSON.stringify(body) : undefined })
  if (!response.ok) {
    const error = await response.json().catch(() => ({}))
    throw new Error(error.message || `Erro HTTP ${response.status}`)
  }
  return response.status === 204 ? undefined as T : await response.json() as T
}
export const listar = () => request<Pokemon[]>('/pokemons')
export const tipos = () => request<PokemonType[]>('/types')
export const treinadores = () => request<Trainer[]>('/trainers')
export const buscar = (id: number) => request<Pokemon>(`/pokemons/${id}`)
export const cadastrar = (p: Pokemon) => request<Pokemon>('/pokemons', 'POST', p)
export const atualizar = (p: Pokemon) => request<Pokemon>(`/pokemons/${p.id}`, 'PUT', p)
export const excluir = (id: number) => request<void>(`/pokemons/${id}`, 'DELETE')
