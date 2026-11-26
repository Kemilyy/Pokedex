import os
import sys
import unittest
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

from importar_dados import MARCADOR, carregar, importar


def preparar_banco(client):
    banco = client.get_default_database.return_value
    colecoes = {nome: MagicMock() for nome in ('pokemons', 'types', 'trainers', '_pokedex_meta')}
    banco.__getitem__.side_effect = colecoes.__getitem__
    return banco


class ImportacaoTest(unittest.TestCase):
    def test_sql_contem_pokemons_tipos_e_relacoes_validas(self):
        dados = carregar()
        pokemons = {p['_id'] for p in dados['pokemons']}
        tipos = {t['_id'] for t in dados['types']}
        self.assertEqual(151, len(pokemons))
        self.assertEqual(18, len(tipos))
        self.assertEqual(12, len(dados['trainers']))
        for pokemon in dados['pokemons']:
            self.assertEqual(6, len(pokemon['stats']))
            for tipo in pokemon['types']:
                self.assertIn(tipo['_id'], tipos)
                self.assertNotEqual(0, tipo['_id'])
        for trainer in dados['trainers']:
            self.assertTrue(set(trainer['pokemonIds']).issubset(pokemons))

    def test_importacao_respeita_banco_da_uri_e_preserva_registros_existentes(self):
        client = MagicMock()
        factory = MagicMock()
        factory.return_value.__enter__.return_value = client
        banco = preparar_banco(client)
        with patch.dict(sys.modules, {'pymongo': SimpleNamespace(MongoClient=factory)}), patch.dict(os.environ, {
            'MONGODB_URI': 'mongodb://localhost:27017/outro_banco'
        }), patch('builtins.print'):
            importar(os.environ['MONGODB_URI'])
        factory.assert_called_once_with('mongodb://localhost:27017/outro_banco', serverSelectionTimeoutMS=10000)
        client.get_default_database.assert_called_once_with('pokedex')
        client.__getitem__.assert_not_called()
        for nome, documentos in carregar().items():
            collection = banco[nome]
            for doc in documentos:
                collection.update_one.assert_any_call({'_id': doc['_id']}, {'$setOnInsert': doc}, upsert=True)

    def test_inicio_automatico_nao_reinsere_pokemons_excluidos(self):
        client = MagicMock()
        factory = MagicMock()
        factory.return_value.__enter__.return_value = client
        banco = preparar_banco(client)
        banco['_pokedex_meta'].find_one.return_value = {'_id': MARCADOR}
        with patch.dict(sys.modules, {'pymongo': SimpleNamespace(MongoClient=factory)}), patch('builtins.print'):
            importar('mongodb://localhost:27017/pokedex', somente_inicial=True)
        for nome in ('pokemons', 'types', 'trainers'):
            banco[nome].update_one.assert_not_called()

    def test_marcador_so_e_gravado_depois_da_importacao_completa(self):
        client = MagicMock()
        factory = MagicMock()
        factory.return_value.__enter__.return_value = client
        banco = preparar_banco(client)
        banco['_pokedex_meta'].find_one.return_value = None
        banco['pokemons'].update_one.side_effect = RuntimeError('interrupção')
        with patch.dict(sys.modules, {'pymongo': SimpleNamespace(MongoClient=factory)}), self.assertRaises(RuntimeError):
            importar('mongodb://localhost:27017/pokedex', somente_inicial=True)
        banco['_pokedex_meta'].update_one.assert_not_called()


if __name__ == '__main__':
    unittest.main()
