import { useModal } from '../../hooks/useModal'
import './PokemonDetails.css'
import type { Pokemon } from '../../types/pokemon'
import { STATS } from '../../constants/stats'
import { TYPELESS } from '../../constants/pokedex'
import StatBar from '../statBar/StatBar'
import PokemonImage from '../pokemonImage/PokemonImage'

interface PokemonDetailsProps {
    pokemon: Pokemon
    onClose: () => void
    onEdit: (p: Pokemon) => void
    onDelete: (p: Pokemon) => void
}

function PokemonDetails({ pokemon, onClose, onEdit, onDelete }: PokemonDetailsProps) {
    const modalRef = useModal<HTMLDivElement>(onClose)


    return (
        <div className="overlay" onClick={onClose}>
            <div ref={modalRef} tabIndex={-1} className="modal" role="dialog" aria-modal="true" aria-labelledby="pokemon-details-title" onClick={(e) => e.stopPropagation()}>
                <button className="modal-close" onClick={onClose} aria-label="Fechar">✕</button>

                <h2 id="pokemon-details-title">#{String(pokemon.id).padStart(3, '0')} {pokemon.name}</h2>
                <PokemonImage id={pokemon.id} name={pokemon.name} />

                <p>
                    {pokemon.types.length === 0
                        ? TYPELESS
                        : pokemon.types.map((t) => t.name).join(' / ')}
                </p>

                {STATS.map((s) => (
                    <StatBar key={s.key} label={s.label} value={pokemon.stats[s.key]} />
                ))}
                <div className="crud-actions"><button className="crud-button" onClick={() => onEdit(pokemon)}>Editar</button><button className="crud-button danger" onClick={() => onDelete(pokemon)}>Excluir</button></div>
            </div>
        </div>
    )
}

export default PokemonDetails
