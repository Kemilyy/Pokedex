package br.com.pokedex.controller;

import br.com.pokedex.model.PokemonType;
import br.com.pokedex.model.Trainer;
import br.com.pokedex.repository.TypeRepository;
import br.com.pokedex.repository.TrainerRepository;

import java.util.List;

import org.springframework.data.domain.Sort;
import org.springframework.web.bind.annotation.*;

@RestController
@RequestMapping("/api")
@CrossOrigin(origins = "http://localhost:5173")
public class DataController {

    private final TypeRepository types;
    private final TrainerRepository trainers;

    public DataController(
            TypeRepository types,
            TrainerRepository trainers) {

        this.types = types;
        this.trainers = trainers;
    }

    @GetMapping("/types")
    public List<PokemonType> tipos() {
        return types.findAll(Sort.by("id"));
    }

    @GetMapping("/trainers")
    public List<Trainer> treinadores() {
        return trainers.findAll(Sort.by("id"));
    }
}