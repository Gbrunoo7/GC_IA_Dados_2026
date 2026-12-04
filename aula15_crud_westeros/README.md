# API de personagens e casas de Westeros

API REST para gerenciar personagens e casas de Westeros. Foi desenvolvida com
FastAPI, Pydantic e SQLModel, com persistência em SQLite e documentação
interativa gerada pelo Swagger.

## Funcionalidades

- CRUD de personagens e casas.
- Associação de personagens a casas; ao cadastrar personagem, uma casa ainda
  inexistente é criada automaticamente.
- Validação de dados e respostas HTTP apropriadas para registros inexistentes,
  duplicados ou relacionados.
- Listagem paginada de personagens.

O banco incluído neste projeto contém atualmente **14 casas e 27 personagens**
(incluindo Arya Stark).

## Estrutura

- `api.py`: aplicação FastAPI e rotas.
- `banco.py`: modelos SQLModel, engine e sessões SQLite.
- `logica.py`: modelos Pydantic e validações de entrada e saída.
- `westeros.db`: banco de dados SQLite.
- `requirements.txt`: dependências da aplicação e dos testes.
- `tests/`: testes automatizados da API.
- `docs_screenshots/`: capturas da documentação Swagger.

## Instalação e execução

Na raiz do repositório, instale as dependências e inicie a API:

```powershell
python -m pip install -r aula15_crud_westeros/requirements.txt
python -m uvicorn aula15_crud_westeros.api:app --reload
```

Por padrão, a API fica em <http://127.0.0.1:8000>. Se essa porta já estiver
ocupada, escolha outra, por exemplo:

```powershell
python -m uvicorn aula15_crud_westeros.api:app --reload --port 8001
```

Nesta execução, a porta `8000` estava ocupada; as capturas do Swagger foram
feitas usando `8001`.

O arquivo `aula15_crud_westeros/westeros.db` é criado ao lado de `banco.py`,
independentemente do diretório de execução. Com a API em execução, acesse
`/docs` na porta escolhida (por exemplo, <http://127.0.0.1:8000/docs>) para
explorar e testar as rotas.

## Endpoints

| Método | Endpoint | Descrição |
| --- | --- | --- |
| `GET` | `/` | Verifica se a API está em funcionamento |
| `POST` | `/personagens` | Cadastra um personagem |
| `GET` | `/personagens` | Lista personagens; aceita `offset` e `limit` |
| `GET` | `/personagens/{personagem_id}` | Consulta um personagem |
| `PUT` | `/personagens/{personagem_id}` | Atualiza um personagem |
| `DELETE` | `/personagens/{personagem_id}` | Remove um personagem |
| `POST` | `/casas` | Cadastra uma casa |
| `GET` | `/casas` | Lista casas |
| `GET` | `/casas/{casa_id}` | Consulta uma casa |
| `PUT` | `/casas/{casa_id}` | Atualiza uma casa |
| `DELETE` | `/casas/{casa_id}` | Remove uma casa sem personagens vinculados |

### Paginação de personagens

`GET /personagens` retorna os registros em ordem de identificador. Os parâmetros
são `offset` (padrão `0`, mínimo `0`) e `limit` (padrão `100`, entre `1` e
`100`). Por exemplo, `/personagens?offset=0&limit=20` retorna a primeira página.

### Dados e validações

O corpo de personagem usa `casa` com o nome da casa. Se ela não existir, será
criada com lema e região vazios; para informar esses dados, cadastre-a antes
por `POST /casas` ou atualize-a por `PUT /casas/{casa_id}`. Nome e casa do
personagem não podem ficar vazios, e idade deve ser maior ou igual a zero.

Casas exigem nome, lema e região; o nome não pode ficar vazio e deve ser único.
A API retorna `404` para identificadores inexistentes, `409` para nomes de casa
duplicados ou tentativa de remover uma casa que ainda tenha personagens, e
`422` para dados inválidos.

## Capturas do Swagger

Visão geral das rotas disponíveis:

![Rotas da API no Swagger](./docs_screenshots/rotas-swagger.png)

Consulta das casas cadastradas (resposta `200 OK`):

![GET /casas no Swagger](./docs_screenshots/get-casas-sucesso.png)

Consulta dos personagens cadastrados (resposta `200 OK`):

![GET /personagens no Swagger](./docs_screenshots/get-personagens-resposta.png)

## Testes

Na raiz do repositório, execute:

```powershell
python -m pytest aula15_crud_westeros/tests
```
