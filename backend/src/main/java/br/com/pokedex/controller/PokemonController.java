package br.com.pokedex.controller;

import br.com.pokedex.model.Pokemon;
import br.com.pokedex.service.PokemonService;

import java.util.List;

import org.springframework.http.HttpStatus;
import org.springframework.web.bind.annotation.*;

@RestController
@RequestMapping("/api/pokemons")
@CrossOrigin(origins = "http://localhost:5173")
public class PokemonController {

    private final PokemonService service;

    public PokemonController(PokemonService service) {
        this.service = service;
    }

    @GetMapping
    public List<Pokemon> listar() {
        return service.listar();
    }

    @GetMapping("/{id}")
    public Pokemon buscar(@PathVariable Integer id) {
        return service.buscar(id);
    }

    @PostMapping
    @ResponseStatus(HttpStatus.CREATED)
    public Pokemon cadastrar(@RequestBody Pokemon p) {
        return service.cadastrar(p);
    }

    @PutMapping("/{id}")
    public Pokemon atualizar(
            @PathVariable Integer id,
            @RequestBody Pokemon p) {

        return service.atualizar(id, p);
    }

    @DeleteMapping("/{id}")
    @ResponseStatus(HttpStatus.NO_CONTENT)
    public void excluir(@PathVariable Integer id) {
        service.excluir(id);
    }
}