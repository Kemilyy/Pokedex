# Pokédex — Atividade 04

**React + Vite → Spring Boot REST → MongoDB**

Integrantes: Kemily Eduardo da Luz e Letícia Xavier Abreu.

A interface da Atividade 03 foi mantida e integrada à API: listagem, busca por nome/ID, filtro por tipo, detalhes, atributos, favoritos e treinadores. O botão de tema alterna entre os modos claro e escuro e guarda a preferência no navegador. O formulário permite cadastrar e editar; o modal de detalhes permite excluir. As operações de cadastro, edição e exclusão persistem no MongoDB.

## Executar tudo com Docker (recomendado)

Pré-requisitos: Docker Desktop iniciado, utilizando containers Linux, e conexão à internet na primeira compilação. Não é necessário instalar Java, Maven, Node, Python nem criar conta no Atlas para esta opção.

Na raiz do projeto:

```powershell
.\scripts\iniciar.ps1
```

Ou execute diretamente:

```powershell
docker compose up --build -d
```

- Frontend: http://localhost:5173
- API da Pokédex: http://localhost:8081/api/pokemons
- MongoDB local: `mongodb://localhost:27017/pokedex`

A API utiliza a porta **8081** para evitar conflito com outros projetos que utilizam 8080. O Compose espera o MongoDB ficar saudável, importa o SQL e inicia a aplicação. O serviço `importar` terminar com código 0 é o comportamento esperado.

Caso já exista um Vite rodando na porta 5173, encerre-o com Ctrl+C no respectivo terminal antes de iniciar o frontend pelo Docker. Se houver um MongoDB usando 27017, use a execução nativa abaixo com esse servidor ou ajuste o mapeamento de porta antes de iniciar o Compose.

Para manter o Vite que já está aberto e iniciar somente o banco, a importação e a API:

```powershell
.\scripts\iniciar.ps1 -SomenteAPI
```

Depois, recarregue o site. Se o Vite ainda estiver usando o proxy antigo, reinicie `npm run dev` no diretório `frontend`.

A carga inicial acontece uma vez por banco. Os documentos existentes não são sobrescritos, e reiniciar os serviços não restaura Pokémon excluídos. O volume `mongo-data` preserva os dados ao parar os containers.

Para verificar os serviços e logs:

```powershell
docker compose ps --all
docker compose logs --tail 100 backend importar mongo
```

Para parar preservando os dados:

```powershell
docker compose down
```

## Executar sem containers para frontend/backend

Pré-requisitos: Java 25+, Maven no PATH, Node 24, npm, Python 3 e MongoDB Atlas ou local em execução. Se desejar executar apenas o MongoDB do projeto em Docker:

```powershell
docker compose up -d mongo
```

Não inicie simultaneamente as duas opções completas nas mesmas portas.

### 1. Configurar o banco e importar os dados

Na raiz:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r scripts/requirements.txt
$env:MONGODB_URI="mongodb://localhost:27017/pokedex"
.\.venv\Scripts\python.exe scripts/importar_dados.py --initial-only
```

Se `python` não for reconhecido, use `py -3` para criar o ambiente virtual. Não é necessário ativar o ambiente para executar esses comandos.

Para utilizar Atlas, crie o usuário do banco, autorize seu IP e substitua a variável **antes de importar e iniciar o backend**:

```powershell
$env:MONGODB_URI="mongodb+srv://USUARIO:SENHA@HOST/pokedex"
```

Inclua o nome do banco na URI. Caracteres especiais da senha devem ser codificados na URI. Não publique credenciais. `.env.example` mostra apenas o formato; no modo nativo, configure a variável no PowerShell, pois o Spring Boot não carrega automaticamente esse arquivo.

Sem a variável, o padrão é `mongodb://localhost:27017/pokedex`. Tanto o importador quanto o backend devem utilizar a mesma URI. `--initial-only` preserva exclusões nas execuções seguintes. Executar o importador sem essa opção é uma recarga manual que pode reinserir os registros originais excluídos, mas não sobrescreve documentos existentes.

### 2. Iniciar o backend

No mesmo terminal em que foi configurada a URI:

```powershell
cd backend
mvn spring-boot:run
```

Aguarde a mensagem de inicialização do Spring Boot. Se abrir outro terminal, configure `MONGODB_URI` novamente. Os lançadores `mvnw` incluídos usam o Maven instalado; não substituem sua instalação.

### 3. Iniciar o frontend

Em outro terminal, na raiz:

```powershell
cd frontend
npm ci
npm run dev
```

Abra http://localhost:5173. O Vite encaminha `/api` para `http://localhost:8081`. Reinicie o Vite após alterar sua configuração de proxy. `npm run preview` utiliza o mesmo proxy. Para uma hospedagem separada, configure `VITE_API_URL` com a URL terminada em `/api` antes de compilar e autorize a origem correspondente no backend.

## Fonte de dados e modelagem

`Script_Pokedex.sql` corresponde ao arquivo oficial indicado no enunciado, conferido em 26/11/2026 desconsiderando espaços e quebras de linha. Contém 151 Pokémon, 18 tipos e 12 treinadores, com atributos, insígnias e relações.

O importador usa SQLite em memória apenas para interpretar esse SQL e grava os documentos no MongoDB. Não utiliza MySQL nem banco relacional em execução. Coleções:

- `pokemons`: ID, nome, seis atributos em `stats` e tipos incorporados.
- `types`: catálogo de tipos.
- `trainers`: nome, insígnias e IDs dos Pokémon.
- `_pokedex_meta`: marcador de conclusão da carga inicial.

A ausência de um tipo na fonte é representada por uma lista vazia. As relações repetidas nas equipes dos treinadores são preservadas conforme o SQL. Pokémon excluídos deixam de aparecer nas equipes e na contagem exibida. Favoritos permanecem no navegador, conforme a atividade anterior.

Para obter novamente a fonte oficial, quando necessário:

```powershell
.\scripts\baixar_sql.ps1
```

Não é necessário baixá-la para executar o projeto, pois o arquivo já está incluído.

## API

| Método | Caminho | Ação |
|---|---|---|
| GET | /api/pokemons | Lista ordenada por ID |
| GET | /api/pokemons/{id} | Consulta detalhes |
| POST | /api/pokemons | Cadastra (201) |
| PUT | /api/pokemons/{id} | Atualiza |
| DELETE | /api/pokemons/{id} | Exclui (204) |
| GET | /api/types | Lista tipos |
| GET | /api/trainers | Lista treinadores |

Exemplo de POST ou PUT (`5` corresponde a Electric no SQL):

```json
{
  "id": 152,
  "name": "Exemplo",
  "stats": {
    "hp": 35, "attack": 55, "defense": 40,
    "specialAttack": 50, "specialDefense": 50, "speed": 90
  },
  "types": [{"id": 5, "name": "Electric"}]
}
```

O backend usa os tipos registrados no banco pelos IDs enviados. O ID deve ser positivo, o nome deve estar preenchido e os seis atributos são obrigatórios, com valores entre 0 e 255. Tipos podem ser uma lista vazia. A atualização mantém o ID da rota. Dados inválidos retornam 400; registros inexistentes, 404; ID duplicado, 409; banco indisponível, 503. Os erros incluem uma mensagem em `detail`.

## Testes

No `frontend`:

```powershell
npm test
npm run lint
npm run build
```

No `backend`:

```powershell
mvn test
mvn verify
```

Na raiz, após instalar as dependências Python:

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s scripts -p "test_*.py"
```

Os testes Java verificam os endpoints e as regras do service com repositórios simulados. Os testes Python verificam dados, banco de destino, preservação de registros e conclusão da carga inicial.

Para verificar **API e MongoDB real** com o projeto já iniciado pelo Compose:

```powershell
docker compose --profile test run --rm verificar
```

Ou, com a aplicação nativa iniciada e a mesma `MONGODB_URI` configurada:

```powershell
.\.venv\Scripts\python.exe scripts/verificar_integracao.py
```

Esse teste usa um ID aleatório livre, cria um registro, confirma diretamente o documento no MongoDB, edita, consulta novamente, verifica validações e exclui seu próprio registro. Não remove os dados da atividade.

O workflow `.github/workflows/validar.yml` executa lint/build, testes e integração com MongoDB real a cada push/PR. Seu resultado depende da execução no GitHub; adicionar o arquivo não significa que o workflow já passou.

### Conferência manual da interface

1. Abra a Pokédex e confira a lista.
2. Pesquise por nome e ID; combine com o filtro por tipo.
3. Abra os detalhes e confira os seis atributos.
4. Cadastre um Pokémon com ID livre, atributos e tipos.
5. Recarregue a página e procure o cadastro.
6. Edite o nome/atributos, recarregue e confira.
7. Favorite, abra Favoritos e confira após recarregar.
8. Exclua o cadastro, recarregue e confirme sua ausência.
9. Confira a página de treinadores e suas equipes.
10. No Compose, pare e inicie novamente; confirme que as alterações continuam salvas.

## Problemas de execução

- **API indisponível:** o frontend abriu, mas a API não respondeu corretamente. Confirme o backend em **8081**, o MongoDB e os logs. Clique em **Tentar novamente** após corrigir a conexão.
- **Outro projeto em 8080:** não altera a Pokédex, cuja API utiliza 8081. Não direcione o proxy para o backend de outro projeto.
- **MongoDB indisponível/503:** confira servidor, URI, credenciais e autorização do IP no Atlas.
- **Lista vazia:** confirme a importação no mesmo banco utilizado pelo backend.
- **Porta 5173 ocupada:** encerre a instância anterior do frontend antes de iniciar outra.
- **Erro ao apagar `target` com `mvn clean`:** encerre processos que usam a pasta; `mvn test` não precisa removê-la.
- **Erro de cache Maven:** confirme acesso à internet para baixar dependências e permissões de escrita em `.m2`.

O mapeamento dos requisitos está em `docs/requisitos-atividade04.md`. As imagens antigas em `docs` pertencem à Atividade 03. Ambos os integrantes devem participar do desenvolvimento e entregar individualmente o link do repositório no Canvas.
