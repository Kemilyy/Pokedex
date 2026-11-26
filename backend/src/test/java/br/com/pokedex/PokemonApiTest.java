package br.com.pokedex;

import br.com.pokedex.controller.ApiExceptionHandler;
import br.com.pokedex.controller.DataController;
import br.com.pokedex.controller.PokemonController;
import br.com.pokedex.model.Pokemon;
import br.com.pokedex.model.PokemonStats;
import br.com.pokedex.model.PokemonType;
import br.com.pokedex.repository.PokemonRepository;
import br.com.pokedex.repository.TrainerRepository;
import br.com.pokedex.repository.TypeRepository;
import br.com.pokedex.service.PokemonService;
import java.lang.reflect.Proxy;
import java.util.ArrayList;
import java.util.List;
import java.util.Optional;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.springframework.dao.DataAccessResourceFailureException;
import org.springframework.dao.DuplicateKeyException;
import org.springframework.http.MediaType;
import org.springframework.test.web.servlet.MockMvc;
import org.springframework.test.web.servlet.setup.MockMvcBuilders;

import static org.junit.jupiter.api.Assertions.*;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.*;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.*;

class PokemonApiTest {
    private MockMvc mvc;
    private final PokemonType electric = new PokemonType(4, "Electric");
    private final Pokemon pikachu = new Pokemon(25, "Pikachu",
        new PokemonStats(35, 55, 40, 50, 50, 90), List.of(electric));
    private final List<Pokemon> writes = new ArrayList<>();
    private Integer deletedId;
    private boolean duplicate;
    private boolean unavailable;
    private boolean missingType;
    private static final String JSON = """
        {"id":25,"name":" Pikachu ","stats":{"hp":35,"attack":55,"defense":40,
        "specialAttack":50,"specialDefense":50,"speed":90},"types":[{"id":4,"name":"Outro"}]}
        """;

    @BeforeEach
    void setup() {
        // Repository test doubles: HTTP, JSON conversion and service rules run for real.
        // A live MongoDB is required separately to verify actual persistence.
        PokemonRepository repository = (PokemonRepository) Proxy.newProxyInstance(
            PokemonRepository.class.getClassLoader(), new Class<?>[]{PokemonRepository.class},
            (proxy, method, args) -> {
                if (unavailable) throw new DataAccessResourceFailureException("mongodb://private");
                return switch (method.getName()) {
                    case "findAll" -> List.of(pikachu);
                    case "findById" -> Integer.valueOf(25).equals(args[0]) ? Optional.of(pikachu) : Optional.empty();
                    case "insert", "save" -> {
                        if (duplicate) throw new DuplicateKeyException("duplicate");
                        writes.add((Pokemon) args[0]);
                        yield args[0];
                    }
                    case "deleteById" -> { deletedId = (Integer) args[0]; yield null; }
                    default -> throw new UnsupportedOperationException(method.getName());
                };
            });
        TypeRepository types = (TypeRepository) Proxy.newProxyInstance(
            TypeRepository.class.getClassLoader(), new Class<?>[]{TypeRepository.class},
            (proxy, method, args) -> switch (method.getName()) {
                case "findAll" -> List.of(electric);
                case "findById" -> !missingType && Integer.valueOf(4).equals(args[0]) ? Optional.of(electric) : Optional.empty();
                default -> throw new UnsupportedOperationException(method.getName());
            });
        TrainerRepository trainers = (TrainerRepository) Proxy.newProxyInstance(
            TrainerRepository.class.getClassLoader(), new Class<?>[]{TrainerRepository.class},
            (proxy, method, args) -> List.of());
        mvc = MockMvcBuilders.standaloneSetup(
            new PokemonController(new PokemonService(repository, types)),
            new DataController(types, trainers))
            .setControllerAdvice(new ApiExceptionHandler()).build();
    }

    @Test
    void listaComAtributosETiposNoFormatoDoFrontend() throws Exception {
        mvc.perform(get("/api/pokemons")).andExpect(status().isOk())
            .andExpect(jsonPath("$[0].id").value(25))
            .andExpect(jsonPath("$[0].stats.specialAttack").value(50))
            .andExpect(jsonPath("$[0].types[0].id").value(4));
    }

    @Test
    void consultaDetalhes() throws Exception {
        mvc.perform(get("/api/pokemons/25"))
            .andExpect(status().isOk()).andExpect(jsonPath("$.name").value("Pikachu"));
    }

    @Test
    void cadastroNormalizaNomeEUsaTipoDoBanco() throws Exception {
        mvc.perform(post("/api/pokemons").contentType(MediaType.APPLICATION_JSON).content(JSON))
            .andExpect(status().isCreated()).andExpect(jsonPath("$.name").value("Pikachu"))
            .andExpect(jsonPath("$.types[0].name").value("Electric"));
        assertEquals(List.of(pikachu), writes);
    }

    @Test
    void idDuplicadoRetornaConflitoComMensagem() throws Exception {
        duplicate = true;
        mvc.perform(post("/api/pokemons").contentType(MediaType.APPLICATION_JSON).content(JSON))
            .andExpect(status().isConflict()).andExpect(jsonPath("$.detail").value("ID ja cadastrado"));
    }

    @Test
    void atualizacaoMantemIdDaRota() throws Exception {
        mvc.perform(put("/api/pokemons/25").contentType(MediaType.APPLICATION_JSON)
                .content(JSON.replace("\"id\":25", "\"id\":99")))
            .andExpect(status().isOk()).andExpect(jsonPath("$.id").value(25));
        assertEquals(List.of(pikachu), writes);
    }

    @Test
    void exclusaoRetornaSemConteudo() throws Exception {
        mvc.perform(delete("/api/pokemons/25")).andExpect(status().isNoContent());
        assertEquals(25, deletedId);
    }

    @Test
    void inexistenteNaoPodeSerConsultadoAtualizadoOuExcluido() throws Exception {
        mvc.perform(get("/api/pokemons/999")).andExpect(status().isNotFound());
        mvc.perform(put("/api/pokemons/999").contentType(MediaType.APPLICATION_JSON).content(JSON))
            .andExpect(status().isNotFound());
        mvc.perform(delete("/api/pokemons/999")).andExpect(status().isNotFound());
        assertTrue(writes.isEmpty());
        assertNull(deletedId);
    }

    @Test
    void rejeitaAtributosForaDoLimiteETipoInexistente() throws Exception {
        mvc.perform(post("/api/pokemons").contentType(MediaType.APPLICATION_JSON)
                .content(JSON.replace("\"hp\":35", "\"hp\":256")))
            .andExpect(status().isBadRequest());
        missingType = true;
        mvc.perform(post("/api/pokemons").contentType(MediaType.APPLICATION_JSON).content(JSON))
            .andExpect(status().isBadRequest()).andExpect(jsonPath("$.detail").value("Tipo inexistente"));
        assertTrue(writes.isEmpty());
    }

    @Test
    void jsonInvalidoRetorna400() throws Exception {
        mvc.perform(post("/api/pokemons").contentType(MediaType.APPLICATION_JSON).content("{"))
            .andExpect(status().isBadRequest()).andExpect(jsonPath("$.detail").exists());
    }

    @Test
    void atributosAusentesNulosOuNegativosNaoSaoGravados() throws Exception {
        for (String valor : List.of("null", "-1")) {
            mvc.perform(post("/api/pokemons").contentType(MediaType.APPLICATION_JSON)
                    .content(JSON.replace("\"hp\":35", "\"hp\":" + valor)))
                .andExpect(status().isBadRequest());
        }
        mvc.perform(post("/api/pokemons").contentType(MediaType.APPLICATION_JSON)
                .content(JSON.replace("\"hp\":35,", "")))
            .andExpect(status().isBadRequest());
        assertTrue(writes.isEmpty());
    }

    @Test
    void bancoIndisponivelRetorna503SemExporCredenciais() throws Exception {
        unavailable = true;
        mvc.perform(get("/api/pokemons")).andExpect(status().isServiceUnavailable())
            .andExpect(jsonPath("$.detail").value("MongoDB indisponível. Verifique a conexão do backend com o banco de dados."));
    }

    @Test
    void listaTiposETreinadores() throws Exception {
        mvc.perform(get("/api/types")).andExpect(status().isOk())
            .andExpect(jsonPath("$[0].name").value("Electric"));
        mvc.perform(get("/api/trainers")).andExpect(status().isOk())
            .andExpect(content().json("[]"));
    }
}
