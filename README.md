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
- [Arquitetura do Sistema](#-arquitetura-do-sistema)
- [Requisitos e Instalação](#-requisitos-e-instalação)
- [Como Executar](#-como-executar)
- [Exemplos de Uso (API e Interface)](#-exemplos-de-uso-api-e-interface)
- [Estrutura de Arquivos e Banco de Dados](#-estrutura-de-arquivos-e-banco-de-dados)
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

### Parâmetros de Entrada
* $D$: Distância da rota (milhas náuticas — MN).
* $P_c$: Preço unitário do combustível (R$/L ou R$/t).
* $k$: Coeficiente específico de consumo da embarcação, calibrado a partir de um ponto de referência $(v_0, F_0)$ dado por $k = \frac{F_0}{v_0^3}$.
* $C_f$: Custo operacional fixo por hora de viagem (R$/h).

### Função Objetivo e Derivadas
O custo total da viagem $C(v)$ é a soma do custo de combustível (proporcional a $v^2$ na viagem total) e do custo fixo temporal (inversamente proporcional a $v$):

$$C(v) = k \cdot D \cdot P_c \cdot v^2 + \frac{C_f \cdot D}{v}$$

1. **Primeira Derivada (Condição Necessária de Otimalidade):**
   $$C'(v) = 2 \cdot k \cdot D \cdot P_c \cdot v - \frac{C_f \cdot D}{v^2} = 0 \implies v^* = \sqrt[3]{\frac{C_f}{2 \cdot k \cdot P_c}}$$

2. **Segunda Derivada (Condição Suficiente / Classificação):**
   $$C''(v) = 2 \cdot k \cdot D \cdot P_c + \frac{2 \cdot C_f \cdot D}{v^3}$$
   Como $k, D, P_c, C_f, v > 0$, verifica-se que **$C''(v) > 0$** em todo o domínio, garantindo que $C(v)$ é estritamente convexa e que $v^*$ é um **mínimo global único** (sujeito apenas às restrições de fronteira $v_{\min}$ e $v_{\max}$).

---

## 🏗️ Arquitetura do Sistema

* **Back-end:** Python com **FastAPI** (API RESTful e documentação OpenAPI/Swagger), **Pydantic** (validação de tipos e regras de domínio) e **SymPy** (diferenciação simbólica e resolução algébrica).
* **Banco de Dados:** **SQLite** (`data/otimizacao_rotas.db`) para persistência do histórico de simulações e recuperação de parâmetros em formato JSON.
* **Front-end:** Interface web responsiva em HTML5, Tailwind CSS e **Chart.js** para visualização interativa da curva de custo $C(v)$ e comparação de cenários.
* **Observabilidade:** Registro contínuo de eventos e exceções no arquivo `app.log`.

---

## ⚙️ Requisitos e Instalação

### Pré-requisitos
* **Python 3.10** ou superior instalado.
* Gerenciador de pacotes `pip`.

### Passo a Passo de Instalação

1. **Clone este repositório:**

       git clone https://github.com/seu-usuario/otimizacao-velocidade-naval.git
       cd otimizacao-velocidade-naval

2. **(Opcional, recomendado) Crie e ative um ambiente virtual:**

       python -m venv venv
       # No Windows:
       venv\Scripts\activate
       # No Linux/macOS:
       source venv/bin/activate

3. **Instale as dependências do back-end:**

       cd backend
       pip install -r requirements.txt

---

## 🚀 Como Executar

1. Dentro da pasta `backend/`, inicie o servidor Uvicorn:

       uvicorn main:app --reload

2. Acesse no navegador:
   * **Aplicação Web (Interface do Usuário):** `http://127.0.0.1:8000`
   * **Documentação Interativa da API (Swagger UI):** `http://127.0.0.1:8000/docs`

---

## 💡 Exemplos de Uso (API e Interface)

### 1. Pela Interface Web
Preencha os dados da rota (ex.: *Belém – Santarém*, $D = 480\text{ MN}$, Diesel a $\text{R\$ } 5,80/\text{L}$, Consumo de $180\text{ L/h}$ a $12\text{ nós}$, Custo fixo de $\text{R\$ } 850/\text{h}$) e clique em **Calcular Velocidade Ótima**. O sistema exibirá $v^* \approx 9,59\text{ nós}$, a economia percentual em relação à velocidade máxima e o gráfico da curva convexa.

### 2. Via Requisição HTTP (`POST /api/otimizar`)

    curl -X POST "http://127.0.0.1:8000/api/otimizar" \
      -H "Content-Type: application/json" \
      -d '{
        "rota_nome": "Belém - Manaus",
        "distancia": 850,
        "preco_combustivel": 7.10,
        "consumo_ref": 210,
        "velocidade_ref": 12,
        "custo_fixo_hora": 900,
        "v_min": 6,
        "v_max": 14
      }'

**Exemplo de Resposta JSON:**

    {
      "id": 1,
      "resultado": {
        "k_calibrado": 0.121528,
        "v_critico_irrestrito": 8.05,
        "v_otimo": 8.05,
        "status_fronteira": "Ponto interior (ótimo irrestrito)",
        "valor_segunda_derivada": 6437.33,
        "classificacao": "Mínimo Global (C''(v*) > 0)",
        "custo_total_otimo": 142581.42,
        "custo_velocidade_maxima": 198431.79,
        "economia_estimada": 55850.37,
        "economia_percentual": 28.15,
        "tempo_viagem_horas": 105.59
      }
    }

---

## 📂 Estrutura de Arquivos e Banco de Dados

### Estrutura de Diretórios

    otimizacao-velocidade-naval/
    ├── backend/
    │   ├── main.py              # Rotas FastAPI, logs e servidor de arquivos estáticos
    │   ├── optimizer.py         # Motor matemático simbólico com SymPy e NumPy
    │   ├── database.py          # Inicialização e consultas ao banco SQLite
    │   ├── schemas.py           # Validação de entrada e domínio com Pydantic
    │   └── requirements.txt     # Lista de dependências Python
    ├── frontend/
    │   └── index.html           # Interface web (Tailwind CSS + Chart.js)
    ├── data/
    │   └── otimizacao_rotas.db  # Banco SQLite (criado automaticamente na 1ª execução)
    ├── app.log                  # Arquivo de logs de operação e erros
    └── README.md                # Documentação do projeto

### Schema do Banco de Dados (`SQLite`)
O banco `data/otimizacao_rotas.db` possui a tabela `simulacoes`, criada automaticamente na inicialização:

| Coluna | Tipo | Descrição |
| :--- | :--- | :--- |
| `id` | `INTEGER PRIMARY KEY` | Identificador único autoincremental da simulação |
| `data_hora` | `TEXT` | Timestamp (`YYYY-MM-DD HH:MM:SS`) da execução |
| `rota_nome` | `TEXT` | Nome identificador da rota analisada |
| `parametros_json` | `TEXT` | Objeto JSON contendo todos os parâmetros de entrada |
| `v_otimo` | `REAL` | Velocidade ótima calculada ($v^*$) em nós |
| `custo_total_otimo` | `REAL` | Custo mínimo total da viagem em R$ |
| `economia_percentual` | `REAL` | Economia percentual obtida frente à velocidade máxima |

---

## 📄 Licença

Este projeto está licenciado sob a **Licença MIT** — consulte o arquivo `LICENSE` para mais detalhes.