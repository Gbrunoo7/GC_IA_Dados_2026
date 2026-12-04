import pytest
from fastapi.testclient import TestClient
from sqlalchemy.pool import StaticPool
from sqlmodel import SQLModel, Session, create_engine

from aula15_crud_westeros.api import app
from aula15_crud_westeros.banco import obter_sessao


@pytest.fixture
def client(monkeypatch):
    monkeypatch.setattr("aula15_crud_westeros.api.criar_banco", lambda: None)
    test_engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    SQLModel.metadata.create_all(test_engine)

    def obter_sessao_teste():
        with Session(test_engine) as session:
            yield session

    app.dependency_overrides[obter_sessao] = obter_sessao_teste
    try:
        with TestClient(app) as test_client:
            yield test_client
    finally:
        app.dependency_overrides.pop(obter_sessao, None)
        test_engine.dispose()


def test_crud_personagem_e_paginacao(client):
    primeiro = client.post(
        "/personagens",
        json={
            "nome": "Arya Stark",
            "casa": "Stark",
            "titulo": "Ninguém",
            "idade": 18,
            "vivo": True,
        },
    )
    segundo = client.post(
        "/personagens",
        json={"nome": "Sansa Stark", "casa": "Stark", "idade": 20},
    )
    assert primeiro.status_code == 201
    assert primeiro.json()["casa"] == "Stark"
    assert segundo.status_code == 201

    pagina = client.get("/personagens?offset=1&limit=1")
    assert [personagem["nome"] for personagem in pagina.json()] == ["Sansa Stark"]

    personagem_id = primeiro.json()["id"]
    atualizado = client.put(
        f"/personagens/{personagem_id}",
        json={"nome": "Arya Stark", "casa": "Stark", "idade": 19, "vivo": True},
    )
    assert atualizado.status_code == 200
    assert atualizado.json()["idade"] == 19
    assert client.get(f"/personagens/{personagem_id}").status_code == 200
    assert client.delete(f"/personagens/{personagem_id}").status_code == 204
    assert client.get(f"/personagens/{personagem_id}").status_code == 404


@pytest.mark.parametrize(
    "payload",
    [
        {"casa": "Stark", "idade": 18},
        {"nome": "Arya Stark", "idade": 18},
        {"nome": "Arya Stark", "casa": "Stark", "idade": -1},
        {"nome": "   ", "casa": "Stark"},
    ],
)
def test_validacao_de_personagem_retorna_422(client, payload):
    assert client.post("/personagens", json=payload).status_code == 422


def test_crud_casa_e_bloqueio_de_remocao_com_personagens(client):
    criada = client.post(
        "/casas",
        json={"nome": "Stark", "lema": "O inverno está chegando", "regiao": "Norte"},
    )
    assert criada.status_code == 201
    casa_id = criada.json()["id"]
    assert client.get(f"/casas/{casa_id}").json()["regiao"] == "Norte"
    assert client.put(
        f"/casas/{casa_id}",
        json={"nome": "Stark", "lema": "O inverno está chegando", "regiao": "Norte"},
    ).status_code == 200
    assert client.post(
        "/personagens",
        json={"nome": "Arya Stark", "casa": "Stark"},
    ).status_code == 201
    assert client.delete(f"/casas/{casa_id}").status_code == 409
    assert client.get("/casas").json()[0]["nome"] == "Stark"

    outra_casa = client.post(
        "/casas",
        json={
            "nome": "Tully",
            "lema": "Família, dever, honra",
            "regiao": "Terras Fluviais",
        },
    )
    assert outra_casa.status_code == 201
    assert client.delete(f"/casas/{outra_casa.json()['id']}").status_code == 204


def test_inicio_e_validacao_de_casa(client):
    assert client.get("/").status_code == 200
    assert client.get("/docs").status_code == 200
    assert client.get("/openapi.json").status_code == 200
    resposta = client.post(
        "/casas",
        json={"nome": "  ", "lema": "O inverno está chegando", "regiao": "Norte"},
    )
    assert resposta.status_code == 422
