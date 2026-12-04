# API de personagens de Westeros

API REST construída com FastAPI, Pydantic e SQLModel. Os dados são armazenados
em SQLite, e a documentação interativa do Swagger permite executar as rotas.

## Código e dependências

- [api.py](./api.py): aplicação FastAPI e endpoints.
- [banco.py](./banco.py): modelos SQLModel, engine e sessões SQLite.
- [logica.py](./logica.py): validação dos dados de entrada e saída.
- [requirements.txt](./requirements.txt): dependências do projeto.

## Instalar e executar

Na raiz do repositório, instale as dependências e inicie a API:

```powershell
python -m pip install -r aula15_crud_westeros/requirements.txt
python -m uvicorn aula15_crud_westeros.api:app --reload
```

O SQLite cria o arquivo `aula15_crud_westeros/westeros.db`, ao lado deste
README, independentemente do diretório de onde a API for iniciada. Com a API
em funcionamento, abra <http://127.0.0.1:8000/docs> para testar os endpoints
pelo Swagger.

## Endpoints

| Método | Endpoint | Ação |
| --- | --- | --- |
| `GET` | `/` | Verificar se a API está em funcionamento |
| `POST` | `/personagens` | Cadastrar personagem |
| `GET` | `/personagens?offset=0&limit=100` | Listar personagens com paginação |
| `GET` | `/personagens/{personagem_id}` | Consultar personagem |
| `PUT` | `/personagens/{personagem_id}` | Atualizar personagem |
| `DELETE` | `/personagens/{personagem_id}` | Remover personagem |
| `POST` | `/casas` | Cadastrar casa |
| `GET` | `/casas` | Listar casas |
| `GET` | `/casas/{casa_id}` | Consultar casa |
| `PUT` | `/casas/{casa_id}` | Atualizar casa |
| `DELETE` | `/casas/{casa_id}` | Remover casa sem personagens vinculados |

O corpo de personagem usa o nome da casa no campo `casa`. Se ela ainda não
existir, será criada automaticamente; para preencher lema e região, cadastre-a
antes em `POST /casas` ou atualize-a depois.

## Capturas do Swagger

Rotas disponíveis na documentação interativa:

![Lista de rotas no Swagger](./docs_screenshots/rotas-swagger.png)

Cadastro de uma casa com resposta `201 Created`:

![POST /casas realizado no Swagger](./docs_screenshots/post-casa-sucesso.png)

Consulta da lista de personagens com resposta `200 OK`:

![GET /personagens realizado no Swagger](./docs_screenshots/get-personagens-sucesso.png)

## Testes automatizados

```powershell
python -m pytest aula15_crud_westeros/tests
```
