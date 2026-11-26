package br.com.pokedex.model;
import java.util.List;
import org.springframework.data.annotation.Id;
import org.springframework.data.mongodb.core.mapping.Document;
@Document(collection = "types")
public record PokemonType(@Id Integer id, String name) {}
