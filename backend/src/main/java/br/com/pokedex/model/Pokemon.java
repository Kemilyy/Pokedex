package br.com.pokedex.model;
import java.lang.annotation.Documented;
import java.util.List;
import org.springframework.data.annotation.Id;
import org.springframework.data.mongodb.core.mapping.Document;
@Documented(collection = "pokemons")
public record Pokemon(@Id Integer id, String name, PokemonStats stats, List<PokemonType> types) {}
