from fastapi import FastAPI, HTTPException, Request, Form
from pydantic import BaseModel
from fastapi.templating import Jinja2Templates
from fastapi.responses import RedirectResponse

from database import (
    listar_clientes,
    buscar_cliente_por_id,
    inserir_cliente,
    atualizar_cliente,
    remover_cliente,
    cliente_mais_antigo
)

app = FastAPI(title="API de Clientes - FastAPI")
templates = Jinja2Templates(directory="templates")


class Cliente(BaseModel):
    nome: str
    idade: int
    tempo_cadastro: int
    usuario: str
    senha: str


class AtualizacaoCliente(BaseModel):
    campo: str
    valor: str


@app.get("/")
def verificar_servidor():
    return {"status": "Servidor ativo"}


@app.get("/clientes")
def rota_listar_clientes():
    return listar_clientes()


@app.get("/clientes/mais-antigo")
def rota_cliente_mais_antigo():
    cliente = cliente_mais_antigo()

    if cliente is None:
        raise HTTPException(status_code=404, detail="Nenhum cliente encontrado")

    return cliente


@app.get("/clientes/{id_cliente}")
def rota_buscar_cliente(id_cliente: int):
    cliente = buscar_cliente_por_id(id_cliente)

    if cliente is None:
        raise HTTPException(status_code=404, detail="Cliente não encontrado")

    return cliente


@app.post("/clientes", status_code=201)
def rota_inserir_cliente(cliente: Cliente):
    novo_cliente = inserir_cliente(cliente.dict())
    return {
        "mensagem": "Cliente inserido com sucesso",
        "cliente": novo_cliente
    }


@app.patch("/clientes/{id_cliente}")
def rota_atualizar_cliente(id_cliente: int, dados: AtualizacaoCliente):
    cliente_atualizado = atualizar_cliente(
        id_cliente,
        dados.campo,
        dados.valor
    )

    if cliente_atualizado is None:
        raise HTTPException(
            status_code=404,
            detail="Cliente ou campo inválido"
        )

    return {
        "mensagem": "Cliente atualizado com sucesso",
        "cliente": cliente_atualizado
    }


@app.delete("/clientes/{id_cliente}")
def rota_remover_cliente(id_cliente: int):
    sucesso = remover_cliente(id_cliente)

    if not sucesso:
        raise HTTPException(
            status_code=404,
            detail="Cliente não encontrado"
        )

    return {"mensagem": "Cliente removido com sucesso"}


@app.get("/interface")
def interface_web(request: Request):
    return templates.TemplateResponse(
        "index.html",
        {
            "request": request,
            "clientes": listar_clientes(),
            "cliente_antigo": cliente_mais_antigo()
        }
    )


@app.post("/interface/cadastrar")
def cadastrar_cliente_web(
    nome: str = Form(...),
    idade: int = Form(...),
    tempo_cadastro: int = Form(...),
    usuario: str = Form(...),
    senha: str = Form(...)
):
    inserir_cliente({
        "nome": nome,
        "idade": idade,
        "tempo_cadastro": tempo_cadastro,
        "usuario": usuario,
        "senha": senha
    })

    return RedirectResponse(url="/interface", status_code=303)


@app.post("/interface/atualizar")
def atualizar_cliente_web(
    id_cliente: int = Form(...),
    campo: str = Form(...),
    valor: str = Form(...)
):
    atualizar_cliente(id_cliente, campo, valor)
    return RedirectResponse("/interface", status_code=303)


@app.post("/interface/remover")
def remover_cliente_web(id_cliente: int = Form(...)):
    remover_cliente(id_cliente)
    return RedirectResponse("/interface", status_code=303)
