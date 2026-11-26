import { useState } from 'react'

interface Props { id: number; name: string; lazy?: boolean }

export default function PokemonImage({ id, name, lazy = false }: Props) {
  const src = `https://raw.githubusercontent.com/PokeAPI/sprites/master/sprites/pokemon/other/home/${id}.png`
  const [failedSrc, setFailedSrc] = useState('')
  const failed = failedSrc === src
  return <img
    src={failed ? '/pokemon-placeholder.svg' : src}
    alt={failed ? `${name} (imagem indisponível)` : name}
    loading={lazy ? 'lazy' : 'eager'}
    onError={failed ? undefined : () => setFailedSrc(src)}
  />
}
