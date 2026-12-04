# Fruits API

API desenvolvida com FastAPI para consultar frutas na API Fruityvice e cadastrar/listar sucos em memória. O suco soma as calorias e o açúcar das frutas informadas, considerando 100 g de cada fruta.

## Requisitos

- Python 3.9 ou superior
- Acesso à internet para consultar os dados nutricionais no Fruityvice

## Instalação e execução

No PowerShell, abra esta pasta e execute:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
uvicorn fruits_fastapi:app --reload
```

A API ficará disponível em `http://127.0.0.1:8000`. A interface interativa do Swagger fica em `http://127.0.0.1:8000/docs`.

## Endpoints

| Método | Rota | Descrição |
|---|---|---|
| GET | `/` | Verifica se a API está em execução. |
| GET | `/fruit/all` | Lista as frutas disponíveis, com campos traduzidos para português. |
| GET | `/fruit/{nome}` | Consulta nome, calorias e açúcar de uma fruta. |
| POST | `/sucos` | Cadastra um suco. A rota `/suco` também é aceita. |
| GET | `/sucos` | Lista os sucos cadastrados. A rota `/suco` também é aceita. |
| PUT | `/sucos/{id}` | Atualiza as frutas de um suco e recalcula calorias e açúcar. |

Os sucos ficam armazenados somente em memória e são removidos quando a aplicação é reiniciada.

## Exemplos de testes no Swagger

1. Inicie a aplicação e abra `http://127.0.0.1:8000/docs`.
2. Expanda `GET /fruit/all`, clique em **Try it out** e depois em **Execute**. A resposta esperada é `200` com uma lista de frutas.
3. Expanda `GET /fruit/{nome}`, informe `banana` no campo `nome` e clique em **Execute**. A resposta esperada é `200`, com os campos `nome`, `calorias` e `acucar`.
4. Expanda `POST /sucos`, clique em **Try it out** e envie este corpo:

   ```json
   {
     "nome": "Tropical",
     "frutas": ["banana", "manga"],
     "descricao": "Doce e refrescante"
   }
   ```

   A resposta esperada é `201` e contém o suco cadastrado, com `calorias` e `acucar` iguais à soma dos valores retornados pelo Fruityvice para cada fruta (100 g de cada).
5. Execute `GET /sucos`. A resposta esperada é `200` e inclui o suco criado no passo anterior.
6. Expanda `PUT /sucos/{id}`, informe o `id` do suco criado e envie, por exemplo:

   ```json
   {
     "frutas": ["uva", "manga"]
   }
   ```

   A resposta esperada é `200`, com as frutas atualizadas e os totais nutricionais recalculados. O nome e a descrição do suco permanecem iguais.
7. Para verificar o tratamento de erro, envie um `POST /sucos` com uma fruta inexistente. A resposta esperada é `404` com a mensagem `Fruta não encontrada`.

Os valores nutricionais dependem da resposta atual do serviço Fruityvice.
