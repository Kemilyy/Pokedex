import { useState } from 'react'
import type { FormEvent } from 'react'
import type { Pokemon, PokemonType } from '../../types/pokemon'
import { STATS } from '../../constants/stats'
import { useModal } from '../../hooks/useModal'
import './PokemonForm.css'

interface Props {
  pokemon?: Pokemon
  types: PokemonType[]
  onSave: (p: Pokemon) => Promise<void>
  onClose: () => void
}

export default function PokemonForm({ pokemon, types, onSave, onClose }: Props) {
  const [p, setP] = useState<Pokemon>(pokemon ?? {
    id: 0, name: '',
    stats: { hp: 0, attack: 0, defense: 0, specialAttack: 0, specialDefense: 0, speed: 0 },
    types: [],
  })
  const [erro, setErro] = useState('')
  const [busy, setBusy] = useState(false)
  const modalRef = useModal<HTMLFormElement>(onClose, busy)

  async function submit(event: FormEvent) {
    event.preventDefault()
    if (busy) return
    if (!p.name.trim()) { setErro('Preencha o nome do Pokémon.'); return }
    setBusy(true)
    setErro('')
    try { await onSave({ ...p, name: p.name.trim() }) }
    catch (error) { setErro(error instanceof Error ? error.message : 'Não foi possível salvar o Pokémon.') }
    finally { setBusy(false) }
  }

  return <div className="overlay" onClick={() => { if (!busy) onClose() }}>
    <form ref={modalRef} tabIndex={-1} className="modal pokemon-form" onSubmit={submit}
      role="dialog" aria-modal="true" aria-labelledby="pokemon-form-title" aria-busy={busy}
      onClick={event => event.stopPropagation()}>
      <h2 id="pokemon-form-title">{pokemon ? 'Editar Pokémon' : 'Cadastrar Pokémon'}</h2>
      {erro && <p role="alert">{erro}</p>}
      <label>ID
        <input type="number" min={1} max={2147483647} step={1} required
          disabled={!!pokemon || busy} value={p.id || ''}
          onChange={event => setP({ ...p, id: Number(event.target.value) })} />
      </label>
      <label>Nome
        <input required disabled={busy} value={p.name}
          onChange={event => setP({ ...p, name: event.target.value })} />
      </label>
      <div className="form-grid">{STATS.map(stat => <label key={stat.key}>{stat.label}
        <input type="number" min={0} max={255} step={1} required disabled={busy}
          value={p.stats[stat.key]}
          onChange={event => setP({ ...p, stats: { ...p.stats, [stat.key]: Number(event.target.value) } })} />
      </label>)}</div>
      <fieldset disabled={busy}>
        <legend>Tipos</legend>
        <p>Sem seleção: Pokémon sem tipo.</p>
        <div className="form-grid">{types.filter(type => type.id !== 0).map(type =>
          <label className="check-type" key={type.id}>
            <input type="checkbox" checked={p.types.some(item => item.id === type.id)}
              onChange={event => setP({ ...p, types: event.target.checked
                ? [...p.types, type] : p.types.filter(item => item.id !== type.id) })} />
            {type.name}
          </label>,
        )}</div>
      </fieldset>
      <div className="crud-actions">
        <button className="crud-button" type="button" disabled={busy} onClick={onClose}>Cancelar</button>
        <button className="crud-button" disabled={busy} type="submit">{busy ? 'Salvando...' : 'Salvar'}</button>
      </div>
    </form>
  </div>
}
