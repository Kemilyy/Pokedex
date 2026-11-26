import type { Pokemon, PokemonType, Trainer } from '../types/pokemon'
const base = (import.meta.env.VITE_API_URL || '/api').replace(/\/$/, '')
async function request<T>(path: string, method = 'GET', body?: Pokemon): Promise<T> {
  let response: Response
  try {
    response = await fetch(base + path, { method, headers: body ? {'Content-Type':'application/json'} : {}, body: body ? JSON.stringify(body) : undefined })
  } catch {
    throw new Error('Não foi possível conectar à API. Verifique se o backend está em execução.')
  }
  if (!response.ok) {
    const error = await response.json().catch(() => ({}))
    throw new Error(error.detail || error.message || (response.status >= 500
      ? 'API indisponível. Verifique se o backend e o MongoDB estão em execução.'
      : `Erro HTTP ${response.status}`))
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
