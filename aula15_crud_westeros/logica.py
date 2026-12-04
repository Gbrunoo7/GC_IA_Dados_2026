from pydantic import BaseModel, ConfigDict, Field, field_validator


class PersonagemInput(BaseModel):
    nome: str
    casa: str
    titulo: str | None = None
    idade: int = Field(default=0, ge=0)
    vivo: bool = True

    @field_validator("nome", "casa")
    @classmethod
    def texto_obrigatorio(cls, valor: str) -> str:
        valor = valor.strip()
        if not valor:
            raise ValueError("Este campo não pode ficar vazio")
        return valor


class PersonagemRead(BaseModel):
    id: int
    nome: str
    casa: str
    titulo: str | None
    idade: int
    vivo: bool


class CasaInput(BaseModel):
    nome: str
    lema: str
    regiao: str

    @field_validator("nome")
    @classmethod
    def nome_obrigatorio(cls, valor: str) -> str:
        valor = valor.strip()
        if not valor:
            raise ValueError("O nome da casa é obrigatório")
        return valor

    @field_validator("lema", "regiao")
    @classmethod
    def remover_espacos(cls, valor: str) -> str:
        return valor.strip()


class CasaRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    nome: str
    lema: str
    regiao: str