import logging
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from pathlib import Path

from schemas import SimulacaoInput
from optimizer import calcular_otimizacao
from database import init_db, salvar_simulacao, listar_simulacoes

# Configuração de Logs
logging.basicConfig(
    filename="app.log",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

app = FastAPI(title="API de Otimização de Velocidade Naval", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("startup")
def startup():
    init_db()
    logging.info("Aplicação iniciada e banco SQLite verificado.")

@app.get("/")
def servir_frontend():
    html_path = Path(__file__).resolve().parent.parent / "frontend" / "index.html"
    return FileResponse(html_path)

@app.post("/api/otimizar")
def otimizar_rota(entrada: SimulacaoInput):
    try:
        dados_dict = entrada.model_dump()
        resultado = calcular_otimizacao(dados_dict)
        sim_id = salvar_simulacao(entrada.rota_nome, dados_dict, resultado)
        logging.info(f"Simulação #{sim_id} concluída para rota '{entrada.rota_nome}' -> v* = {resultado['v_otimo']} nós")
        return {"id": sim_id, "resultado": resultado}
    except Exception as e:
        logging.error(f"Erro ao processar otimização: {str(e)}")
        raise HTTPException(status_code=500, detail="Erro interno ao processar o modelo matemático.")

@app.get("/api/historico")
def obter_historico():
    return {"historico": listar_simulacoes()}