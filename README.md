# Pokédex — Atividade 04

React + Vite + TypeScript → Spring Boot → MongoDB.

Integrantes: Kemily Eduardo da Luz e Letícia Xavier Abreu.

## Requisitos
Java 21+, Maven, Node compatível com Vite, Python 3 e MongoDB Atlas (ou MongoDB local).

## Executar no Windows
Na raiz, obtenha o SQL original do professor (o arquivo incluído foi reconstruído a partir do JSON da Atividade 03):

```powershell
powershell -ExecutionPolicy Bypass -File scripts/baixar_sql.ps1
```

Crie um cluster Atlas, usuário de banco e autorize seu IP. Copie a URI e configure no PowerShell:

```powershell
$env:MONGODB_URI="mongodb+srv://USUARIO:SENHA@HOST/pokedex"
python -m pip install pymongo dnspython
python scripts/importar_dados.py
cd backend
mvn spring-boot:run
```

Para MongoDB local, a URI padrão é mongodb://localhost:27017/pokedex. Não publique credenciais. A importação é inicial e não sobrescreve registros existentes; não repita após excluir Pokémon, pois pode reinseri-los.

Em outro terminal, na raiz:

```powershell
cd frontend
npm ci
npm run dev
```

Abra http://localhost:5173. API: http://localhost:8080/api/pokemons. Os lançadores mvnw incluídos usam o Maven instalado (não são o wrapper oficial).

## API
| Método | Caminho | Ação |
|---|---|---|
| GET | /api/pokemons | Listar |
| GET | /api/pokemons/{id} | Consultar |
| POST | /api/pokemons | Cadastrar |
| PUT | /api/pokemons/{id} | Editar |
| DELETE | /api/pokemons/{id} | Excluir |
| GET | /api/types | Tipos |
| GET | /api/trainers | Treinadores |

Os favoritos continuam no localStorage. Pesquisa e filtro são realizados sobre os dados da API. Treinadores e relações são importados no MongoDB; referências a Pokémon excluídos não são exibidas na lista de Pokémon do treinador.

## Validação antes da entrega
Execute npm run build e npm run lint no frontend e mvn clean test no backend. Teste os cinco endpoints, cadastro, edição e exclusão pela interface; recarregue e confirme persistência. As imagens em docs são da atividade anterior. Ambos os integrantes devem participar e enviar o link no Canvas.
