import sympy as sp
import numpy as np

def calcular_otimizacao(dados: dict) -> dict:
    # 1. Calibração do coeficiente hidrodinâmico k = F0 / v0^3
    k_val = dados["consumo_ref"] / (dados["velocidade_ref"] ** 3)
    D_val = dados["distancia"]
    Pc_val = dados["preco_combustivel"]
    Cf_val = dados["custo_fixo_hora"]
    v_min = dados["v_min"]
    v_max = dados["v_max"]

    # 2. Definição simbólica no SymPy
    v = sp.Symbol('v', positive=True, real=True)
    
    # Função Objetivo: C(v) = k * D * Pc * v^2 + (Cf * D) / v
    C_expr = k_val * D_val * Pc_val * (v**2) + (Cf_val * D_val) / v
    
    # Primeira e Segunda Derivadas Simbólicas
    dC_expr = sp.diff(C_expr, v)
    d2C_expr = sp.diff(dC_expr, v)

    # 3. Encontrar pontos críticos resolvendo C'(v) = 0
    pontos_criticos = sp.solve(dC_expr, v)
    v_critico = float(pontos_criticos[0])  # Como v > 0 e real, há única raiz real positiva

    # 4. Avaliação de fronteira (Restrição de Domínio [v_min, v_max])
    status_fronteira = "Ponto interior (ótimo irrestrito)"
    v_otimo = v_critico
    if v_critico < v_min:
        v_otimo = v_min
        status_fronteira = "Ajustado ao limite inferior (v_min)"
    elif v_critico > v_max:
        v_otimo = v_max
        status_fronteira = "Ajustado ao limite superior (v_max)"

    # 5. Teste da Segunda Derivada no ponto ótimo
    valor_d2C = float(d2C_expr.subs(v, v_otimo))
    classificacao = "Mínimo Global (C''(v*) > 0)" if valor_d2C > 0 else "Não conclusivo"

    # 6. Métricas de desempenho no ponto ótimo vs velocidade máxima (referência comum)
    custo_otimo = float(C_expr.subs(v, v_otimo))
    custo_vmax = float(C_expr.subs(v, v_max))
    economia_absoluta = custo_vmax - custo_otimo
    economia_percentual = (economia_absoluta / custo_vmax) * 100
    tempo_otimo_horas = D_val / v_otimo

    # 7. Geração de pontos para o gráfico no front-end
    grid_v = np.linspace(v_min * 0.85, v_max * 1.1, 40)
    f_num = sp.lambdify(v, C_expr, 'numpy')
    curva = [{"v": round(float(vel), 2), "custo": round(float(f_num(vel)), 2)} for vel in grid_v]

    return {
        "k_calibrado": round(k_val, 6),
        "expressao_funcao": str(C_expr),
        "expressao_derivada_1": str(dC_expr),
        "expressao_derivada_2": str(d2C_expr),
        "v_critico_irrestrito": round(v_critico, 2),
        "v_otimo": round(v_otimo, 2),
        "status_fronteira": status_fronteira,
        "valor_segunda_derivada": round(valor_d2C, 2),
        "classificacao": classificacao,
        "custo_total_otimo": round(custo_otimo, 2),
        "custo_velocidade_maxima": round(custo_vmax, 2),
        "economia_estimada": round(economia_absoluta, 2),
        "economia_percentual": round(economia_percentual, 2),
        "tempo_viagem_horas": round(tempo_otimo_horas, 2),
        "curva_grafico": curva
    }