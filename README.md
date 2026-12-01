# 🚢 NavOpt — Sistema de Otimização de Velocidade Naval via Cálculo Diferencial

![Python](https://img.shields.io/badge/Python-3.10%2B-blue?logo=python)
![FastAPI](https://img.shields.io/badge/FastAPI-0.115%2B-009688?logo=fastapi)
![SymPy](https://img.shields.io/badge/SymPy-Symbolic_Math-3B5526)
![SQLite](https://img.shields.io/badge/SQLite-Persistence-003B57?logo=sqlite)
![License](https://img.shields.io/badge/License-MIT-green)

O **NavOpt** é uma aplicação full stack desenvolvida para apoiar a tomada de decisão na logística de transporte marítimo e fluvial. A partir de parâmetros operacionais da embarcação e da rota, o sistema modela simbolicamente a função de custo total da viagem, aplica os **critérios de primeira e segunda derivadas** (via **SymPy**) e recomenda a velocidade econômica ótima ($v^*$) que minimiza os gastos combinados de combustível e tempo de operação.

---

## 📋 Índice

- [Contexto e Fundamentação Científica](#-contexto-e-fundamentação-científica)
- [Modelagem Matemática](#-modelagem-matemática)
- [Reproduzindo os Experimentos com SymPy](#-reproduzindo-os-experimentos-com-sympy)
- [Importação e Exportação de Dados](#-importação-e-exportação-de-dados)
- [Requisitos, Instalação e Execução](#-requisitos-instalação-e-execução)
- [Estrutura de Arquivos e Banco de Dados](#-estrutura-de-arquivos-e-banco-de-dados)
- [Originalidade e Integridade Acadêmica](#-originalidade-e-integridade-acadêmica)
- [Licença](#-licença)

---

## 📚 Contexto e Fundamentação Científica

Na navegação comercial, operar embarcações na velocidade máxima de projeto eleva drasticamente o consumo de combustível devido à resistência hidrodinâmica (lei cúbica da propulsão). Por outro lado, navegar em velocidades excessivamente baixas (*slow steaming* extremo) prolonga o tempo de viagem e encarece custos fixos dependentes do tempo (tripulação, afretamento, seguro e manutenção).

Este projeto baseia-se na literatura clássica e contemporânea de Pesquisa Operacional aplicada ao transporte aquaviário:
* **Ronen, D. (1982).** *The effect of oil price on the optimal speed of ships.* Journal of the Operational Research Society, 33(11), 1035–1040.
* **Psaraftis, H. N., & Kontovas, C. A. (2013).** *Speed models for energy-efficient maritime transportation: A taxonomy and survey.* Transportation Research Part C: Emerging Technologies, 26, 331–351.

---

## 🧮 Modelagem Matemática

### Variável de Decisão e Domínio
* $v$: Velocidade média de navegação (em nós), restrita ao domínio operacional fechado $[v_{\min}, v_{\max}]$, com $v_{\min} > 0$.

### Função Objetivo e Derivadas
O custo total da viagem $C(v)$ é a soma do custo de combustível e do custo fixo temporal:

$$C(v) = k \cdot D \cdot P_c \cdot v^2 + \frac{C_f \cdot D}{v}$$

1. **Primeira Derivada (Condição Necessária de Otimalidade):**
   $$C'(v) = 2 \cdot k \cdot D \cdot P_c \cdot v - \frac{C_f \cdot D}{v^2} = 0 \implies v^* = \sqrt[3]{\frac{C_f}{2 \cdot k \cdot P_c}}$$

2. **Segunda Derivada (Condição Suficiente / Classificação):**
   $$C''(v) = 2 \cdot k \cdot D \cdot P_c + \frac{2 \cdot C_f \cdot D}{v^3}$$
   Como $k, D, P_c, C_f, v > 0$, verifica-se que **$C''(v) > 0$** em todo o domínio, garantindo que $C(v)$ é estritamente convexa e que $v^*$ é um **mínimo global único** (sujeito às fronteiras $v_{\min}$ e $v_{\max}$).

---

## 🔬 Reproduzindo os Experimentos com SymPy

Além da interface web, é possível reproduzir os três cenários de validação diretamente no terminal Python utilizando o motor simbólico `backend/optimizer.py`:

    cd backend
    python -c "
    from optimizer import calcular_otimizacao

    cenarios = [
        {'rota_nome': 'Belém - Santarém (Padrão)', 'distancia': 480, 'preco_combustivel': 5.80, 'consumo_ref': 180, 'velocidade_ref': 12, 'custo_fixo_hora': 850, 'v_min': 6, 'v_max': 14},
        {'rota_nome': 'Belém - Manaus (Diesel Alto)', 'distancia': 850, 'preco_combustivel': 7.10, 'consumo_ref': 210, 'velocidade_ref': 12, 'custo_fixo_hora': 900, 'v_min': 6, 'v_max': 14},
        {'rota_nome': 'Barcarena - Macapá (Urgente)', 'distancia': 310, 'preco_combustivel': 5.60, 'consumo_ref': 160, 'velocidade_ref': 11, 'custo_fixo_hora': 1800, 'v_min': 6, 'v_max': 13}
    ]

    for c in cenarios:
        res = calcular_otimizacao(c)
        print(f\"{c['rota_nome']} -> v* = {res['v_otimo']} nós | Custo Ótimo: R$ {res['custo_total_otimo']} | Economia: {res['economia_percentual']}% | C''(v*) = {res['valor_segunda_derivada']}\")
    "

---

## 🔄 Importação e Exportação de Dados

O sistema oferece persistência em SQLite (`data/otimizacao_rotas.db`) e suporte nativo para intercâmbio de dados:

### 1. Exportação de Histórico (`CSV`)
* **Pela Interface Web:** Clique no botão **⬇ Exportar Dados (CSV)** no cabeçalho superior.
* **Via API / Terminal:**

      curl -O -J "http://127.0.0.1:8000/api/exportar/csv"

### 2. Importação de Cenários em Lote (`JSON`)
* **Pela Interface Web:** Clique em **⬆ Importar Cenários (JSON)** e selecione um arquivo `.json` contendo uma lista de rotas.
* **Formato esperado do arquivo (`cenarios_teste.json`):**

      [
        {
          "rota_nome": "Santarém - Óbidos",
          "distancia": 75,
          "preco_combustivel": 6.10,
          "consumo_ref": 175,
          "velocidade_ref": 12,
          "custo_fixo_hora": 820,
          "v_min": 6,
          "v_max": 14
        }
      ]

* **Via API / Terminal:**

      curl -X POST "http://127.0.0.1:8000/api/importar/json" \
        -F "arquivo=@cenarios_teste.json"

---

## ⚙️ Requisitos, Instalação e Execução

1. **Instale as dependências (Python 3.10+):**

       cd backend
       pip install -r requirements.txt

2. **Inicie o servidor FastAPI:**

       uvicorn main:app --reload

3. **Acesse no navegador:**
   * **Interface Web (inclui a seção "Como a solução foi escolhida"):** `http://127.0.0.1:8000`
   * **Documentação Swagger UI:** `http://127.0.0.1:8000/docs`

---

## 📂 Estrutura de Arquivos e Banco de Dados

    otimizacao-velocidade-naval/
    ├── backend/
    │   ├── main.py              # API FastAPI, logs, importação JSON e exportação CSV
    │   ├── optimizer.py         # Motor matemático simbólico com SymPy e NumPy
    │   ├── database.py          # Persistência e consultas SQLite
    │   ├── schemas.py           # Validação de domínio com Pydantic
    │   └── requirements.txt     # Dependências do projeto
    ├── frontend/
    │   └── index.html           # Interface web + seção "Como a solução foi escolhida" + Chart.js
    ├── data/
    │   └── otimizacao_rotas.db  # Banco SQLite gerado automaticamente
    ├── app.log                  # Logs de execução e auditoria
    └── README.md                # Documentação completa

---

## 🎓 Originalidade e Integridade Acadêmica

Este projeto foi desenvolvido originalmente para a disciplina de Cálculo Diferencial, integrando modelagem matemática analítica e engenharia de software. Todo o código-fonte (`backend/` e `frontend/`), a calibração dos cenários operacionais e a implementação simbólica via SymPy foram estruturados especificamente para este estudo. As referências científicas utilizadas na formulação da lei cúbica de consumo e na função de custo operacional (Ronen, 1982; Psaraftis & Kontovas, 2013) estão devidamente citadas na documentação e no relatório técnico, respeitando integralmente as diretrizes de integridade acadêmica e direitos autorais.

---

## 📄 Licença

Este projeto está licenciado sob a **Licença MIT**.