"""Verifica HTTP e persistência em MongoDB real; remove apenas o registro criado pelo teste."""
import json
import os
import secrets
import time
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from pymongo import MongoClient

API = os.environ.get('API_URL', 'http://localhost:8081/api').rstrip('/')


def request(path, method='GET', body=None):
    data = None if body is None else json.dumps(body).encode('utf-8')
    req = Request(API + path, data=data, method=method,
                  headers={} if data is None else {'Content-Type': 'application/json'})
    try:
        response = urlopen(req, timeout=10)
    except HTTPError as error:
        response = error
    with response:
        raw = response.read()
        return response.status, json.loads(raw) if raw else None


def verificar():
    for tentativa in range(30):
        try:
            status, pokemons = request('/pokemons')
            if status == 200:
                break
        except (URLError, TimeoutError, json.JSONDecodeError):
            pass
        time.sleep(2)
    else:
        raise RuntimeError('API não ficou disponível. Verifique os logs do backend e do MongoDB.')
    assert isinstance(pokemons, list) and pokemons, 'Importe o SQL antes de verificar a integração.'
    status, tipos = request('/types')
    assert status == 200 and tipos
    status, treinadores = request('/trainers')
    assert status == 200 and treinadores
    tipo = next(t for t in tipos if t['id'] != 0)
    with MongoClient(os.environ.get('MONGODB_URI', 'mongodb://localhost:27017/pokedex'),
                     serverSelectionTimeoutMS=10000) as client:
        banco = client.get_default_database('pokedex')
        client.admin.command('ping')
        pokemon_id = secrets.randbelow(1_000_000) + 1_000_000
        while banco.pokemons.find_one({'_id': pokemon_id}):
            pokemon_id = secrets.randbelow(1_000_000) + 1_000_000
        payload = {'id': pokemon_id, 'name': 'Teste de integração',
                   'stats': {'hp': 35, 'attack': 55, 'defense': 40,
                             'specialAttack': 50, 'specialDefense': 50, 'speed': 90},
                   'types': [tipo]}
        criado = False
        try:
            status, salvo = request('/pokemons', 'POST', payload)
            assert status == 201, (status, salvo)
            criado = True
            assert salvo['id'] == pokemon_id and salvo['types'][0]['name'] == tipo['name']
            documento = banco.pokemons.find_one({'_id': pokemon_id})
            assert documento and documento['name'] == payload['name'], 'POST não persistiu no MongoDB.'
            assert request(f'/pokemons/{pokemon_id}')[1]['stats']['hp'] == 35
            assert request('/pokemons', 'POST', payload)[0] == 409, 'ID duplicado deve retornar 409.'
            payload['name'] = 'Teste editado'
            payload['stats']['hp'] = 100
            status, atualizado = request(f'/pokemons/{pokemon_id}', 'PUT', payload)
            assert status == 200 and atualizado['name'] == 'Teste editado'
            assert banco.pokemons.find_one({'_id': pokemon_id})['stats']['hp'] == 100
            # Nova requisição consulta o dado persistido, sem reutilizar o resultado do PUT.
            assert request(f'/pokemons/{pokemon_id}')[1]['stats']['hp'] == 100
            payload['stats']['hp'] = -1
            assert request(f'/pokemons/{pokemon_id}', 'PUT', payload)[0] == 400
            assert banco.pokemons.find_one({'_id': pokemon_id})['stats']['hp'] == 100
            assert request(f'/pokemons/{pokemon_id}', 'DELETE')[0] == 204
            criado = False
            assert banco.pokemons.find_one({'_id': pokemon_id}) is None, 'DELETE não persistiu.'
            assert request(f'/pokemons/{pokemon_id}')[0] == 404
        finally:
            if criado:
                # O ID foi criado por este teste; não altera os dados da atividade.
                status, _ = request(f'/pokemons/{pokemon_id}', 'DELETE')
                if status != 204:
                    raise RuntimeError(f'Não foi possível remover o registro de teste {pokemon_id}.')
    print('OK: listagem, detalhes, tipos, treinadores, cadastro, edição, exclusão, validações e persistência no MongoDB real.')


if __name__ == '__main__':
    verificar()
