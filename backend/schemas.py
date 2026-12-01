from pydantic import BaseModel, Field, model_validator

class SimulacaoInput(BaseModel):
    rota_nome: str = Field(..., min_length=2, example="Belém - Santarém")
    distancia: float = Field(..., gt=0, description="Distância em milhas náuticas (MN)")
    preco_combustivel: float = Field(..., gt=0, description="Preço por tonelada ou litro (R$)")
    consumo_ref: float = Field(..., gt=0, description="Consumo horário na velocidade de referência")
    velocidade_ref: float = Field(..., gt=0, description="Velocidade de referência (nós)")
    custo_fixo_hora: float = Field(..., gt=0, description="Custo operacional fixo por hora (R$/h)")
    v_min: float = Field(..., gt=0, description="Velocidade mínima operacional (nós)")
    v_max: float = Field(..., gt=0, description="Velocidade máxima operacional (nós)")

    @model_validator(mode='after')
    def validar_intervalo_velocidade(self):
        if self.v_min >= self.v_max:
            raise ValueError("A velocidade mínima (v_min) deve ser estritamente menor que a máxima (v_max).")
        return self