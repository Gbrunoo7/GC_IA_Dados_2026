from contextlib import asynccontextmanager
from collections.abc import AsyncGenerator

from fastapi import Depends, FastAPI, HTTPException, Query, Response, status
from sqlmodel import Session, select

from aula15_crud_westeros.banco import Casa, Personagem, criar_banco, obter_sessao
from aula15_crud_westeros.logica import (
    CasaInput,
    CasaRead,
    PersonagemInput,
    PersonagemRead,
)


@asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncGenerator[None, None]:
    criar_banco()
    yield


app = FastAPI(
    title="Personagens de Westeros",
    description="API para cadastrar e consultar personagens e casas de Westeros.",
    lifespan=lifespan,
)


def representar_personagem(personagem: Personagem, casa: Casa) -> PersonagemRead:
    if personagem.id is None:
        raise RuntimeError("Personagem sem identificador após persistência")
    return PersonagemRead(
        id=personagem.id,
        nome=personagem.nome,
        casa=casa.nome,
        titulo=personagem.titulo,
        idade=personagem.idade,
        vivo=personagem.vivo,
    )


def obter_casa_por_nome(session: Session, nome: str) -> Casa:
    casa = session.exec(select(Casa).where(Casa.nome == nome)).first()
    if casa is None:
        casa = Casa(nome=nome)
        session.add(casa)
        session.flush()
    if casa.id is None:
        raise RuntimeError("Casa sem identificador após persistência")
    return casa


def buscar_personagem(session: Session, personagem_id: int) -> Personagem:
    personagem = session.get(Personagem, personagem_id)
    if personagem is None:
        raise HTTPException(status_code=404, detail="Personagem não encontrado")
    return personagem


@app.get("/", tags=["geral"])
def inicio() -> dict[str, str]:
    return {"mensagem": "API de Westeros em funcionamento"}


@app.post(
    "/personagens",
    response_model=PersonagemRead,
    status_code=status.HTTP_201_CREATED,
    tags=["personagens"],
)
def criar_personagem(
    dados: PersonagemInput,
    session: Session = Depends(obter_sessao),
) -> PersonagemRead:
    casa = obter_casa_por_nome(session, dados.casa)
    personagem = Personagem(
        nome=dados.nome,
        casa_id=casa.id,
        titulo=dados.titulo,
        idade=dados.idade,
        vivo=dados.vivo,
    )
    session.add(personagem)
    session.commit()
    session.refresh(personagem)
    return representar_personagem(personagem, casa)


@app.get(
    "/personagens",
    response_model=list[PersonagemRead],
    tags=["personagens"],
)
def listar_personagens(
    offset: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=100),
    session: Session = Depends(obter_sessao),
) -> list[PersonagemRead]:
    personagens = session.exec(
        select(Personagem).order_by(Personagem.id).offset(offset).limit(limit)
    ).all()
    resultados = []
    for personagem in personagens:
        casa = session.get(Casa, personagem.casa_id)
        if casa is None:
            raise HTTPException(
                status_code=500, detail="Casa do personagem não encontrada"
            )
        resultados.append(representar_personagem(personagem, casa))
    return resultados


@app.get(
    "/personagens/{personagem_id}",
    response_model=PersonagemRead,
    tags=["personagens"],
)
def consultar_personagem(
    personagem_id: int,
    session: Session = Depends(obter_sessao),
) -> PersonagemRead:
    personagem = buscar_personagem(session, personagem_id)
    casa = session.get(Casa, personagem.casa_id)
    if casa is None:
        raise HTTPException(status_code=500, detail="Casa do personagem não encontrada")
    return representar_personagem(personagem, casa)


@app.put(
    "/personagens/{personagem_id}",
    response_model=PersonagemRead,
    tags=["personagens"],
)
def atualizar_personagem(
    personagem_id: int,
    dados: PersonagemInput,
    session: Session = Depends(obter_sessao),
) -> PersonagemRead:
    personagem = buscar_personagem(session, personagem_id)
    casa = obter_casa_por_nome(session, dados.casa)
    personagem.nome = dados.nome
    personagem.casa_id = casa.id
    personagem.titulo = dados.titulo
    personagem.idade = dados.idade
    personagem.vivo = dados.vivo
    session.add(personagem)
    session.commit()
    session.refresh(personagem)
    return representar_personagem(personagem, casa)


@app.delete(
    "/personagens/{personagem_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    tags=["personagens"],
)
def remover_personagem(
    personagem_id: int,
    session: Session = Depends(obter_sessao),
) -> Response:
    personagem = buscar_personagem(session, personagem_id)
    session.delete(personagem)
    session.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@app.post(
    "/casas",
    response_model=CasaRead,
    status_code=status.HTTP_201_CREATED,
    tags=["casas"],
)
def criar_casa(
    dados: CasaInput,
    session: Session = Depends(obter_sessao),
) -> Casa:
    casa_existente = session.exec(
        select(Casa).where(Casa.nome == dados.nome)
    ).first()
    if casa_existente is not None:
        raise HTTPException(status_code=409, detail="Casa já cadastrada")

    casa = Casa(nome=dados.nome, lema=dados.lema, regiao=dados.regiao)
    session.add(casa)
    session.commit()
    session.refresh(casa)
    return casa


@app.get("/casas", response_model=list[CasaRead], tags=["casas"])
def listar_casas(session: Session = Depends(obter_sessao)) -> list[Casa]:
    return session.exec(select(Casa).order_by(Casa.id)).all()


@app.get("/casas/{casa_id}", response_model=CasaRead, tags=["casas"])
def consultar_casa(casa_id: int, session: Session = Depends(obter_sessao)) -> Casa:
    casa = session.get(Casa, casa_id)
    if casa is None:
        raise HTTPException(status_code=404, detail="Casa não encontrada")
    return casa


@app.put("/casas/{casa_id}", response_model=CasaRead, tags=["casas"])
def atualizar_casa(
    casa_id: int,
    dados: CasaInput,
    session: Session = Depends(obter_sessao),
) -> Casa:
    casa = session.get(Casa, casa_id)
    if casa is None:
        raise HTTPException(status_code=404, detail="Casa não encontrada")
    casa_com_mesmo_nome = session.exec(
        select(Casa).where(Casa.nome == dados.nome, Casa.id != casa_id)
    ).first()
    if casa_com_mesmo_nome is not None:
        raise HTTPException(status_code=409, detail="Já existe uma casa com esse nome")

    casa.nome = dados.nome
    casa.lema = dados.lema
    casa.regiao = dados.regiao
    session.add(casa)
    session.commit()
    session.refresh(casa)
    return casa


@app.delete(
    "/casas/{casa_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    tags=["casas"],
)
def remover_casa(
    casa_id: int,
    session: Session = Depends(obter_sessao),
) -> Response:
    casa = session.get(Casa, casa_id)
    if casa is None:
        raise HTTPException(status_code=404, detail="Casa não encontrada")
    personagem = session.exec(
        select(Personagem).where(Personagem.casa_id == casa_id)
    ).first()
    if personagem is not None:
        raise HTTPException(
            status_code=409,
            detail="Não é possível remover uma casa que possui personagens",
        )
    session.delete(casa)
    session.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)