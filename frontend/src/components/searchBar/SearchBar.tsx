import './SearchBar.css'

interface SearchBarProps {
    value: string
    onChange: (texto: string) => void
}

function SearchBar({ value, onChange }: SearchBarProps) {
    return (
        <input
            type="text"
            className="search-bar"
            placeholder="Pesquisar Pokémon..."
            aria-label="Pesquisar Pokémon por nome ou ID"
            value={value}
            onChange={(e) => onChange(e.target.value)}
        />
    )
}

export default SearchBar
