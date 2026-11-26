import { useState } from 'react'
import type { FormEvent } from 'react'
import type { Pokemon, PokemonType } from '../../types/pokemon'
import { STATS } from '../../constants/stats'
import './PokemonForm.css'
interface Props { pokemon?: Pokemon; types: PokemonType[]; onSave: (p: Pokemon) => Promise<void>; onClose: () => void }
export default function PokemonForm({pokemon, types, onSave, onClose}: Props) {
  const [p, setP] = useState<Pokemon>(pokemon ?? {id:0,name:'',stats:{hp:0,attack:0,defense:0,specialAttack:0,specialDefense:0,speed:0},types:[]})
  const [erro,setErro] = useState('')
  const [busy,setBusy] = useState(false)
  async function submit(e: FormEvent) { e.preventDefault(); setBusy(true); setErro(''); try { await onSave(p) } catch(e) { setErro(String(e)) } finally { setBusy(false) } }
  return <div className="overlay"><form className="modal pokemon-form" onSubmit={submit}>
    <h2>{pokemon ? 'Editar Pokémon' : 'Cadastrar Pokémon'}</h2>
    {erro && <p role="alert">{erro}</p>}
    <label>ID<input type="number" min={1} required disabled={!!pokemon} value={p.id || ''} onChange={e => setP({...p,id:Number(e.target.value)})}/></label>
    <label>Nome<input required value={p.name} onChange={e => setP({...p,name:e.target.value})}/></label>
    <div className="form-grid">{STATS.map(s => <label key={s.key}>{s.label}<input type="number" min={0} max={255} required value={p.stats[s.key]} onChange={e => setP({...p,stats:{...p.stats,[s.key]:Number(e.target.value)}})}/></label>)}</div>
    <fieldset><legend>Tipos</legend><div className="form-grid">{types.filter(t=>t.id!==0).map(t=><label className="check-type" key={t.id}><input type="checkbox" checked={p.types.some(x=>x.id===t.id)} onChange={e=>setP({...p,types:e.target.checked?[...p.types,t]:p.types.filter(x=>x.id!==t.id)})}/>{t.name}</label>)}</div></fieldset>
    <div className="crud-actions"><button className="crud-button" type="button" disabled={busy} onClick={onClose}>Cancelar</button><button className="crud-button" disabled={busy} type="submit">{busy?'Salvando...':'Salvar'}</button></div>
  </form></div>
}
