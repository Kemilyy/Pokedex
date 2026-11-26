package br.com.pokedex.service;
import br.com.pokedex.model.*;
import br.com.pokedex.repository.*;
import java.util.*;
import org.springframework.stereotype.Service;
import org.springframework.data.domain.Sort;
import org.springframework.http.HttpStatus;
import org.springframework.web.server.ResponseStatusException;
import org.springframework.dao.DuplicateKeyException;
@Service
public class PokemonService {
 private final PokemonRepository repository;
 private final TypeRepository types;
 public PokemonService(PokemonRepository repository, TypeRepository types) { this.repository=repository; this.types=types; }
 public List<Pokemon> listar(){ return repository.findAll(Sort.by("id")); }
 public Pokemon buscar(Integer id){ return repository.findById(id).orElseThrow(()->new ResponseStatusException(HttpStatus.NOT_FOUND,"Pokemon nao encontrado")); }
 private ResponseStatusException invalido(String msg){return new ResponseStatusException(HttpStatus.BAD_REQUEST,msg);}
 private Pokemon validar(Pokemon p){
  if(p.id()==null || p.id()<=0 || p.name()==null || p.name().isBlank() || p.stats()==null || p.types()==null) throw invalido("Dados invalidos");
  var s=p.stats(); for(int v:new int[]{s.hp(),s.attack(),s.defense(),s.specialAttack(),s.specialDefense(),s.speed()}) if(v<0 || v>255) throw invalido("Atributos entre 0 e 255");
  Map<Integer,PokemonType> validos=new LinkedHashMap<>();
  for(var t:p.types()) { if(t==null || t.id()==null) throw invalido("Tipo invalido"); var tipo=types.findById(t.id()).orElseThrow(()->invalido("Tipo inexistente")); if(tipo.id()!=0) validos.put(tipo.id(),tipo); }
  return new Pokemon(p.id(),p.name().trim(),s,new ArrayList<>(validos.values()));
 }
 public Pokemon cadastrar(Pokemon p){try{return repository.insert(validar(p));}catch(DuplicateKeyException e){throw new ResponseStatusException(HttpStatus.CONFLICT,"ID ja cadastrado");}}
 public Pokemon atualizar(Integer id,Pokemon p){buscar(id);return repository.save(validar(new Pokemon(id,p.name(),p.stats(),p.types())));}
 public void excluir(Integer id){buscar(id);repository.deleteById(id);}
}
