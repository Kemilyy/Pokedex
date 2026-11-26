"""Adapta o SQL da atividade para documentos e importa no MongoDB."""
import argparse
import hashlib
import os
import sqlite3
from contextlib import closing
from datetime import datetime, timezone
from pathlib import Path

SQL_PATH = Path(__file__).resolve().parents[1] / 'Script_Pokedex.sql'
MARCADOR = 'atividade04-sql-v1'


def carregar(caminho=SQL_PATH):
    sql = Path(caminho).read_text(encoding='utf-8-sig')
    with closing(sqlite3.connect(':memory:')) as conn:
        conn.row_factory = sqlite3.Row
        conn.executescript(sql)
        tipos = [{'_id': t['ID_Type'], 'name': t['Type']}
                 for t in conn.execute('SELECT * FROM Types ORDER BY ID_Type')]
        pokemons = []
        for p in conn.execute('SELECT * FROM Pokemon ORDER BY ID_Pokemon'):
            relacoes = conn.execute(
                'SELECT t.ID_Type, t.Type FROM Rel_Pokemon_Type r '
                'JOIN Types t ON r.ID_Type=t.ID_Type WHERE r.ID_Pokemon=? ORDER BY r.rowid',
                (p['ID_Pokemon'],))
            stats = dict(zip(
                ['hp', 'attack', 'defense', 'specialAttack', 'specialDefense', 'speed'],
                [p[k] for k in ['HP', 'Attack', 'Defense', 'Special_Attack', 'Special_Defense', 'Speed']]))
            pokemons.append({
                '_id': p['ID_Pokemon'], 'name': p['Pokemon'], 'stats': stats,
                'types': [{'_id': t['ID_Type'], 'name': t['Type']}
                          for t in relacoes if t['ID_Type'] != 0]})
        trainers = []
        for t in conn.execute('SELECT * FROM Trainers ORDER BY ID_Trainer'):
            pokemon_ids = [p[0] for p in conn.execute(
                'SELECT ID_Pokemon FROM Rel_Trainer_Pokemon WHERE ID_Trainer=? ORDER BY rowid',
                (t['ID_Trainer'],))]
            trainers.append({'_id': t['ID_Trainer'], 'name': t['Trainer'],
                             'badges': t['Badges'], 'pokemonIds': pokemon_ids})
    return {'pokemons': pokemons, 'types': tipos, 'trainers': trainers}


def importar(uri, somente_inicial=False):
    from pymongo import MongoClient

    dados = carregar()
    with MongoClient(uri, serverSelectionTimeoutMS=10000) as client:
        client.admin.command('ping')
        banco = client.get_default_database('pokedex')
        if somente_inicial and banco['_pokedex_meta'].find_one({'_id': MARCADOR}):
            print('Dados já importados. Cadastros, edições e exclusões foram preservados.')
            return
        for nome, documentos in dados.items():
            novos = 0
            for doc in documentos:
                resultado = banco[nome].update_one(
                    {'_id': doc['_id']}, {'$setOnInsert': doc}, upsert=True)
                novos += resultado.upserted_id is not None
            print(f'{nome}: {novos} inseridos; {len(documentos)} registros verificados')
        banco['_pokedex_meta'].update_one({'_id': MARCADOR}, {'$set': {
            'completedAt': datetime.now(timezone.utc),
            'sourceSha256': hashlib.sha256(SQL_PATH.read_bytes()).hexdigest(),
        }}, upsert=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--initial-only', action='store_true',
                        help='Importa apenas na primeira execução, preservando exclusões nos próximos inícios.')
    args = parser.parse_args()
    try:
        from pymongo.errors import PyMongoError
    except ImportError:
        raise SystemExit('Instale as dependências: python -m pip install -r scripts/requirements.txt')
    try:
        importar(os.environ.get('MONGODB_URI', 'mongodb://localhost:27017/pokedex'), args.initial_only)
    except (OSError, sqlite3.Error):
        raise SystemExit('Não foi possível ler o Script_Pokedex.sql. Verifique o arquivo original da atividade.')
    except PyMongoError:
        raise SystemExit('Não foi possível importar os dados. Verifique MONGODB_URI, o MongoDB e a liberação de acesso ao banco.')


if __name__ == '__main__':
    main()
