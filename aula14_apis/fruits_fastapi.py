from fastapi import FastAPI, HTTPException
import requests
import uvicorn

# In progress

# Pra todo endpoint, tem que ter um def com um return, e o return tem que ser um dicionário, ou uma lista de dicionários

app = FastAPI(title="Fruits API", description="API para consultar informações de frutas")
fruits = [] # list in mem
juices = []



def get_fruit_by_name(nome: str):
    nome = nome.lower().strip()
    for fruit in fruits:
        if fruit['name'] == nome:
            return fruit

    resposta = requests.get(f"https://www.fruityvice.com/api/fruit/{nome.strip().lower()}", timeout=10)
    if resposta.status_code != 200:
        raise HTTPException(status_code=404, detail="Fruta não encontrada")
    return resposta.json()

def traduzir_fruta(fruta: dict):
    campos = {
        "name": "nome",
        "id": "id",
        "family": "familia",
        "order": "ordem",
        "genus": "genero",
        "nutritions": "nutrientes",
        "calories": "calorias",
        "fat": "gordura",
        "sugar": "acucar",
        "carbohydrates": "carboidratos",
        "protein": "proteinas",
    }

    fruta_traduzida = {}
    for campo, valor in fruta.items():
        campo_traduzido = campos.get(campo, campo)
        if campo == "nutritions" and isinstance(valor, dict):
            fruta_traduzida[campo_traduzido] = {
                campos.get(nome_nutriente, nome_nutriente): quantidade
                for nome_nutriente, quantidade in valor.items()
            }
        else:
            fruta_traduzida[campo_traduzido] = valor
    return fruta_traduzida

def calcular_nutrientes(frutas: list):
    if not isinstance(frutas, list) or not frutas:
        raise HTTPException(status_code=422, detail="Informe uma lista de frutas")
    if any(not isinstance(fruta, str) or not fruta.strip() for fruta in frutas):
        raise HTTPException(status_code=422, detail="Cada fruta deve ter um nome válido")

    frutas_normalizadas = [fruta.strip().lower() for fruta in frutas]
    total_calorias = 0
    total_acucar = 0
    for nome_fruta in frutas_normalizadas:
        fruta = get_fruit_by_name(nome_fruta)
        nutrientes = fruta.get("nutritions", {})
        calorias = nutrientes.get("calories")
        acucar = nutrientes.get("sugar")
        if not isinstance(calorias, (int, float)) or not isinstance(acucar, (int, float)):
            raise HTTPException(
                status_code=502,
                detail=f"Informações nutricionais indisponíveis para {nome_fruta}",
            )
        total_calorias += calorias
        total_acucar += acucar

    return frutas_normalizadas, total_calorias, total_acucar

#GET
@app.get("/")
def home():
    return {"message": "API FastAPI Rodando!"}

#GET - listar todas as frutas
@app.get("/fruit/all")
def get_all_fruits():
    resposta = requests.get("https://www.fruityvice.com/api/fruit/all", timeout=10)
    if resposta.status_code != 200:
        raise HTTPException(status_code=404, detail="Não foi possível buscar as frutas")
    resposta.raise_for_status()

    return [traduzir_fruta(fruta) for fruta in resposta.json()]


#GET - buscar nome, calorias e açúcar de uma fruta
@app.get("/fruit/{nome}")
def get_fruit(nome: str):
    fruta = get_fruit_by_name(nome)
    nutrientes = fruta.get("nutritions", {})
    return {
        "nome": fruta.get("name"),
        "calorias": nutrientes.get("calories"),
        "acucar": nutrientes.get("sugar"),
    }

# POST - cadastrar um suco
@app.post("/sucos", status_code=201)
@app.post("/suco", status_code=201)
def add_suco(suco: dict):
    nome = str(suco.get("nome", "")).strip()
    descricao = str(suco.get("descricao", "")).strip()

    if not nome:
        raise HTTPException(status_code=422, detail="O nome do suco é obrigatório")
    if not descricao:
        raise HTTPException(status_code=422, detail="A descrição do suco é obrigatória")
    frutas_normalizadas, total_calorias, total_acucar = calcular_nutrientes(
        suco.get("frutas")
    )

    novo_suco = {
        "id": max((suco["id"] for suco in juices), default=0) + 1,
        "nome": nome,
        "frutas": frutas_normalizadas,
        "descricao": descricao,
        "calorias": total_calorias,
        "acucar": total_acucar,
    }
    juices.append(novo_suco)
    return novo_suco


# PUT - atualizar as frutas e recalcular os nutrientes de um suco
@app.put("/sucos/{id}")
def update_suco(id: int, atualizacao: dict):
    suco_cadastrado = next((suco for suco in juices if suco["id"] == id), None)
    if suco_cadastrado is None:
        raise HTTPException(status_code=404, detail="Suco não encontrado")

    frutas_normalizadas, total_calorias, total_acucar = calcular_nutrientes(
        atualizacao.get("frutas")
    )
    suco_cadastrado.update(
        {
            "frutas": frutas_normalizadas,
            "calorias": total_calorias,
            "acucar": total_acucar,
        }
    )
    return suco_cadastrado


# GET - listar os sucos cadastrados
@app.get("/sucos")
@app.get("/suco")
def get_sucos():
    return juices

if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8000)

# uvicorn fruits_fastapi:app --reload