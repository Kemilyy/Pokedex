package br.com.pokedex.repository;

import br.com.pokedex.model.Pokemon;
import org.springframework.data.mongodb.repository.MongoRepository;

public interface PokemonRepository
        extends MongoRepository<Pokemon, Integer> {
}