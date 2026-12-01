import logging
import csv
import io
import json
from typing import List
from fastapi import FastAPI, HTTPException, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, StreamingResponse
from pathlib import Path
import sqlite3

from schemas import SimulacaoInput
from optimizer import calcular_otimizacao
from database import init_db, salvar_simulacao, listar_simulacoes, DB_PATH

logging.basicConfig(
    filename="app.log",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

app = FastAPI(title="NavOpt - Otimização de Velocidade Naval", version="1.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("startup")
def startup():
    init_db()
    logging.info("Aplicação NavOpt iniciada.")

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
        logging.info(f"Simulação #{sim_id} concluída para '{entrada.rota_nome}' -> v* = {resultado['v_otimo']} nós")
        return {"id": sim_id, "resultado": resultado}
    except Exception as e:
        logging.error(f"Erro ao processar otimização: {str(e)}")
        raise HTTPException(status_code=500, detail="Erro interno ao processar o modelo matemático.")

@app.get("/api/historico")
def obter_historico():
    return {"historico": listar_simulacoes(limite=50)}

@app.get("/api/exportar/csv")
def exportar_csv():
    registros = listar_simulacoes(limite=1000)
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["id", "data_hora", "rota_nome", "v_otimo_nos", "custo_total_otimo_brl", "economia_percentual", "parametros_json"])
    for r in registros:
        writer.writerow([r["id"], r["data_hora"], r["rota_nome"], r["v_otimo"], r["custo_total_otimo"], r["economia_percentual"], r["parametros_json"]])
    output.seek(0)
    return StreamingResponse(
        iter([output.getvalue()]),
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=simulacoes_navopt.csv"}
    )

@app.post("/api/importar/json")
async def importar_json(arquivo: UploadFile = File(...)):
    try:
        conteudo = await arquivo.read()
        lista_cenarios = json.loads(conteudo.decode("utf-8"))
        if not isinstance(lista_cenarios, list):
            raise ValueError("O arquivo JSON deve conter uma lista de cenários.")
        
        processados = 0
        for item in lista_cenarios:
            entrada = SimulacaoInput(**item)
            resultado = calcular_otimizacao(entrada.model_dump())
            salvar_simulacao(entrada.rota_nome, entrada.model_dump(), resultado)
            processados += 1
            
        logging.info(f"Importação em lote concluída: {processados} cenários processados.")
        return {"mensagem": f"{processados} cenários importados e otimizados com sucesso."}
    except Exception as e:
        logging.error(f"Erro na importação JSON: {str(e)}")
        raise HTTPException(status_code=400, detail=f"Falha ao importar dados: {str(e)}")