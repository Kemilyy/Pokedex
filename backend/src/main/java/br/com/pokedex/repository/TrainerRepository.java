package br.com.pokedex.repository;

import br.com.pokedex.model.Trainer;
import org.springframework.data.mongodb.repository.MongoRepository;

public interface TrainerRepository
        extends MongoRepository<Trainer, Integer> {
}