package br.com.pokedex.service;

import br.com.pokedex.model.Pokemon;
import br.com.pokedex.model.PokemonStats;
import br.com.pokedex.model.PokemonType;
import br.com.pokedex.repository.PokemonRepository;
import br.com.pokedex.repository.TypeRepository;

import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Objects;

import org.springframework.stereotype.Service;
import org.springframework.data.domain.Sort;
import org.springframework.http.HttpStatus;
import org.springframework.web.server.ResponseStatusException;
import org.springframework.dao.DuplicateKeyException;

@Service
public class PokemonService {

    private final PokemonRepository repository;
    private final TypeRepository types;

    public PokemonService(
            PokemonRepository repository,
            TypeRepository types) {

        this.repository = repository;
        this.types = types;
    }

    public List<Pokemon> listar() {

        return repository.findAll(Sort.by("id"));
    }

    private Integer validarId(Integer id) {

        if (id == null || id <= 0) {
            throw invalido("ID invalido");
        }

        return id;
    }

    public Pokemon buscar(Integer id) {

        return repository.findById(
                Objects.requireNonNull(validarId(id))
            )
            .orElseThrow(() ->
                new ResponseStatusException(
                    HttpStatus.NOT_FOUND,
                    "Pokemon nao encontrado"
                )
            );
    }

    private ResponseStatusException invalido(String mensagem) {

        return new ResponseStatusException(
            HttpStatus.BAD_REQUEST,
            mensagem
        );
    }

    private Pokemon validar(Pokemon pokemon) {

        if (pokemon == null) {
            throw invalido("Pokemon invalido");
        }

        Integer id = validarId(pokemon.id());

        if (pokemon.name() == null
                || pokemon.name().isBlank()
                || pokemon.stats() == null
                || pokemon.types() == null) {

            throw invalido("Dados invalidos");
        }

        PokemonStats stats = pokemon.stats();

        Integer[] atributos = {
            stats.hp(),
            stats.attack(),
            stats.defense(),
            stats.specialAttack(),
            stats.specialDefense(),
            stats.speed()
        };

        for (Integer valor : atributos) {

            if (valor == null || valor < 0 || valor > 255) {
                throw invalido(
                    "Preencha todos os atributos com valores entre 0 e 255"
                );
            }
        }

        Map<Integer, PokemonType> tiposValidos =
            new LinkedHashMap<>();

        for (PokemonType tipo : pokemon.types()) {

            if (tipo == null || tipo.id() == null) {
                throw invalido("Tipo invalido");
            }

            PokemonType tipoEncontrado = types.findById(
                    Objects.requireNonNull(tipo.id())
                )
                .orElseThrow(() ->
                    invalido("Tipo inexistente")
                );

            if (tipoEncontrado.id() != 0) {

                tiposValidos.put(
                    tipoEncontrado.id(),
                    tipoEncontrado
                );
            }
        }

        return new Pokemon(
            id,
            pokemon.name().trim(),
            stats,
            new ArrayList<>(tiposValidos.values())
        );
    }

    public Pokemon cadastrar(Pokemon pokemon) {

        try {

            return repository.insert(
                Objects.requireNonNull(validar(pokemon))
            );

        } catch (DuplicateKeyException e) {

            throw new ResponseStatusException(
                HttpStatus.CONFLICT,
                "ID ja cadastrado"
            );
        }
    }

    public Pokemon atualizar(
            Integer id,
            Pokemon pokemon) {

        buscar(id);

        if (pokemon == null) {
            throw invalido("Pokemon invalido");
        }

        Pokemon atualizado = new Pokemon(
            id,
            pokemon.name(),
            pokemon.stats(),
            pokemon.types()
        );

        return repository.save(
            Objects.requireNonNull(validar(atualizado))
        );
    }

    public void excluir(Integer id) {

        buscar(id);

        repository.deleteById(
            Objects.requireNonNull(validarId(id))
        );
    }
}
