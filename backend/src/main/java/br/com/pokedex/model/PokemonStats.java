package br.com.pokedex.model;

public record PokemonStats(
    Integer hp,
    Integer attack,
    Integer defense,
    Integer specialAttack,
    Integer specialDefense,
    Integer speed
) {
}
