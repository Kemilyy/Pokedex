import os
import sqlite3
from pathlib import Path

def carregar():
    sql = (Path(__file__).resolve().parents[1] / 'Script_Pokedex.sql').read_text(encoding='utf-8-sig')
    with sqlite3.connect(':memory:') as conn:
        conn.row_factory = sqlite3.Row
        conn.executescript(sql)
        tipos = [{'_id': t['ID_Type'], 'name': t['Type']} for t in conn.execute('SELECT * FROM Types')]
        pokemons = []
        for p in conn.execute('SELECT * FROM Pokemon'):
            rel = conn.execute('SELECT t.ID_Type, t.Type FROM Rel_Pokemon_Type r JOIN Types t ON r.ID_Type=t.ID_Type WHERE r.ID_Pokemon=? ORDER BY r.rowid', (p['ID_Pokemon'],))
            pokemons.append({'_id': p['ID_Pokemon'], 'name': p['Pokemon'], 'stats': dict(zip(['hp','attack','defense','specialAttack','specialDefense','speed'], [p[k] for k in ['HP','Attack','Defense','Special_Attack','Special_Defense','Speed']])), 'types': [{'_id': t['ID_Type'], 'name': t['Type']} for t in rel if t['ID_Type'] != 0]})
        trainers = [{'_id': t['ID_Trainer'], 'name': t['Trainer'], 'badges': t['Badges'], 'pokemonIds': [p[0] for p in conn.execute('SELECT ID_Pokemon FROM Rel_Trainer_Pokemon WHERE ID_Trainer=? ORDER BY rowid', (t['ID_Trainer'],))]} for t in conn.execute('SELECT * FROM Trainers')]
    return {'pokemons':pokemons, 'types':tipos, 'trainers':trainers}

if __name__ == '__main__':
    from pymongo import MongoClient
    with MongoClient(os.environ.get('MONGODB_URI', 'mongodb://localhost:27017/pokedex'), serverSelectionTimeoutMS=10000) as client:
        client.admin.command('ping')
        for nome, documentos in carregar().items():
            for doc in documentos:
                client['pokedex'][nome].update_one({'_id':doc['_id']}, {'$setOnInsert':doc}, upsert=True)
            print(f'{nome}: {len(documentos)} registros processados')
