# Conferência da Atividade 04

| Requisito | Implementação |
|---|---|
| Reutilizar React + Vite da Atividade 03 | `frontend/src` mantém o visual, pesquisa, filtros, atributos, detalhes, favoritos e treinadores |
| Usar o SQL fornecido | `Script_Pokedex.sql`, conferido com a fonte oficial em 26/11/2026; `scripts/importar_dados.py` lê as tabelas e relações |
| Spring Boot e Spring Web | `backend/pom.xml` e controllers REST |
| Spring Data MongoDB | Repositories de Pokémon, tipos e treinadores |
| Model, Repository, Service e Controller | Pacotes correspondentes em `backend/src/main/java/br/com/pokedex` |
| Coleção `pokemons` | Documentos com `_id`, `name`, seis atributos em `stats` e tipos incorporados |
| GET /api/pokemons | Lista ordenada por ID |
| GET /api/pokemons/{id} | Consulta os detalhes; retorna 404 para ID inexistente |
| POST /api/pokemons | Cadastro persistente, validação e conflito 409 para ID duplicado |
| PUT /api/pokemons/{id} | Atualização persistente mantendo o ID da rota |
| DELETE /api/pokemons/{id} | Exclusão persistente e resposta 204 |
| Cadastro, edição e exclusão na interface | Formulário e ações no modal de detalhes |
| Frontend consumindo API | `frontend/src/services/api.ts`; nenhum import do antigo JSON |
| Pesquisa e filtro | Pesquisa por nome/ID e filtro por tipo sobre os dados recebidos da API |
| Credenciais protegidas | `MONGODB_URI`, `.env.example` sem segredos e `.gitignore` |
| Banco funcionando em ambiente local | `compose.yaml` configura MongoDB real com volume persistente e importação inicial automática |
| Instruções de execução | `README.md` e `scripts/iniciar.ps1` |
| Treinadores persistidos (opcional) | Coleção `trainers`, endpoint e página de treinadores |
| Relações entre treinadores e Pokémon (opcional) | IDs importados do SQL; preserva inclusive repetições existentes na fonte |

## Dados e modelagem

A fonte oficial é [Script_Pokedex.sql do professor](https://github.com/joaopauloaramuni/desenvolvimento-e-integracao-de-aplicacoes-web/blob/main/ATIVIDADES/ATIVIDADE%2004%20-%20SQL%20vs%20NoSQL/Script_Pokedex.sql).

O conjunto inicial possui 151 Pokémon, 18 tipos (incluindo `Typeless`) e 12 treinadores. A ausência de relação de tipo, como no Mew da fonte, é representada por `types: []`. Não se substituem os atributos da fonte por valores de outras versões dos jogos. O SQLite em memória apenas interpreta o SQL; não armazena os dados usados pela aplicação.

As coleções `types` e `trainers` complementam `pokemons`. Os tipos dos Pokémon são documentos incorporados e as equipes dos treinadores contêm IDs. Favoritos permanecem locais, conforme a atividade anterior. `_pokedex_meta` registra a conclusão da carga inicial para que reiniciar os containers não restaure Pokémon excluídos.

## Verificação e entrega

`PokemonApiTest` verifica controllers, JSON e regras do service com repositórios simulados. Os testes Python verificam o SQL e a importação sem sobrescrita. `verificar_integracao.py` exige MongoDB real, passa pelos endpoints HTTP e consulta o banco diretamente para confirmar cadastro, edição e exclusão.

O workflow `.github/workflows/validar.yml` executa build/lint, testes e integração com um MongoDB real no GitHub Actions. O workflow precisa executar no GitHub para que seu resultado seja considerado aprovado.

O teste manual final deve verificar também o uso da interface e a persistência ao recarregar. Esses passos estão descritos no README. Os integrantes precisam realizar a participação em dupla e a entrega individual do link no Canvas; essas ações são pessoais e não são realizadas pelo código.
