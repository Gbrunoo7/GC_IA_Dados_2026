from collections.abc import Generator
from pathlib import Path

from sqlmodel import Field, Relationship, Session, SQLModel, create_engine


DATABASE_PATH = Path(__file__).resolve().parent / "westeros.db"


class Casa(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    nome: str = Field(index=True, unique=True)
    lema: str = ""
    regiao: str = ""

    personagens: list["Personagem"] = Relationship(back_populates="casa")


class Personagem(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    nome: str = Field(index=True)
    casa_id: int = Field(foreign_key="casa.id")
    titulo: str | None = None
    idade: int = Field(default=0, ge=0)
    vivo: bool = True

    casa: Casa = Relationship(back_populates="personagens")


engine = create_engine(
    f"sqlite:///{DATABASE_PATH.as_posix()}",
    connect_args={"check_same_thread": False},
)


def criar_banco() -> None:
    SQLModel.metadata.create_all(engine)


def obter_sessao() -> Generator[Session, None, None]:
    with Session(engine) as session:
        yield session
