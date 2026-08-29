# Modelagem Preditiva de Acidentes Rodoviários com Séries Temporais (SARIMAX)
## Projeto de Trabalho de Conclusão de Curso (TCC) — Além da Caixa Preta

---

## 1. Visão Geral e Contexto Acadêmico

Este repositório contém a infraestrutura completa de **Engenharia de Dados (ETL)**, **SGBD Relacional (PostgreSQL)** e **Extração de Séries Temporais** para o projeto de TCC cujo objetivo é desenvolver e validar um modelo preditivo interpretável (*White-Box*) baseado em **SARIMAX** (*Seasonal Autoregressive Integrated Moving Average with Exogenous Variables*) para estimar a contagem diária de acidentes em rodovias federais brasileiras sob jurisdição da **Polícia Rodoviária Federal (PRF)**.

O modelo integra de forma auditável **duas variáveis exógenas ($X_t$)**:
1. **Precipitação Pluviométrica Diária ($X_{\text{chuva}}$)**: Medições horárias do **INMET (Instituto Nacional de Meteorologia)** cruzadas espacial e temporalmente com o local e horário exatos de cada sinistro.
2. **Feriados Nacionais e Feriados Prolongados ($X_{\text{feriado}}$ e $X_{\text{feriado\_prolongado}}$)**: Captura de fluxos atípicos e picos de deslocamento intermunicipal/interestadual.

---

## 2. Estrutura do Projeto

```text
├── data/                                 # Armazenamento estruturado de dados brutos
│   ├── prf/
│   │   ├── zip/                          # Arquivos .zip oficiais da PRF (datatran2007.zip a 2026.zip)
│   │   └── csv/                          # CSVs descompactados da PRF
│   └── inmet/
│       └── csv/                          # CSVs das 671 estações meteorológicas históricas do INMET
│
├── src/                                  # Pipeline de scripts modulares e ordenados
│   ├── config.py                         # Configurações centralizadas (banco de dados e caminhos dinâmicos)
│   ├── 01_extrair_zips_prf.py            # Passo 1: Descompactação automatizada da PRF
│   ├── 02_importar_acidentes_prf.py      # Passo 2: Carga de acidentes (2007-2026) com schema dinâmico
│   ├── 03_renomear_estacoes_inmet.py     # Passo 3: Padronização dos nomes dos CSVs do INMET
│   ├── 04_popular_estacoes_inmet.py      # Passo 4: Extração de coordenadas e carga de inmet_cities
│   ├── 05_enriquecer_precipitacao.py     # Passo 5: Cruzamento geoespacial (LATERAL) e temporal de chuva
│   ├── 06_popular_feriados.py            # Passo 6: Geração de feriados via biblioteca holidays
│   ├── carregar_serie_temporal.py        # Módulo canônico de extração de séries com binning dinâmico
│   └── experimento_spatial_binning.py    # Protocolo experimental paralelo (5km, 20km, 50km)
│
├── .env.example                          # Modelo de configuração de variáveis de ambiente
├── requirements.txt                      # Dependências Python do projeto (ETL + SARIMAX)
├── resultado_spatial_binning.md          # Relatório experimental gerado com métricas e análises
└── README.md                             # Documentação técnica e metodológica completa
```

---

## 3. Instalação e Ambiente Virtual (Pré-requisitos)

### 3.1. Requisitos de Sistema
* **Python**: Versão 3.10 ou superior.
* **PostgreSQL**: Instância ativa com a base de dados `prf-accidents-database` criada.
  * As credenciais de conexão e parâmetros de acesso ao banco de dados podem ser configurados no arquivo `.env` (baseado no `.env.example`) ou diretamente em `src/config.py`.

### 3.2. Configuração do Ambiente Python

```bash
# 1. Clonar o repositório
git clone https://github.com/seu-usuario/seu-repositorio.git
cd seu-repositorio

# 2. Criar o arquivo de variáveis de ambiente a partir do modelo
cp .env.example .env

# 3. Criar o ambiente virtual (venv)
python -m venv .venv

# 4. Ativar o ambiente virtual
# No Windows (PowerShell):
.\.venv\Scripts\Activate.ps1
# No Windows (Prompt de Comando):
.\.venv\Scripts\activate.bat
# No Linux/macOS:
source .venv/bin/activate

# 5. Atualizar o gerenciador de pacotes e instalar as dependências
pip install --upgrade pip
pip install -r requirements.txt
```

### 3.3. Pacotes Incluídos no `requirements.txt`:
* **Engenharia de Dados e Banco de Dados**: `pandas`, `SQLAlchemy`, `psycopg2-binary`, `holidays`.
* **Séries Temporais e Modelagem Estatística**: `statsmodels`, `pmdarima`, `numpy`, `scipy`, `matplotlib`, `seaborn`.

---

## 4. Obtenção e Fontes Oficiais dos Dados Brutos

> **Nota de Comodidade**: Para facilitar a reprodução imediata do projeto sem a necessidade de download manual de arquivos externos, os arquivos `.csv` necessários já se encontram organizados na estrutura de pastas em `data/`. Os links abaixo são fornecidos para **rastreabilidade científica, auditoria e referência oficial**.

### 4.1. Dados de Sinistros Rodoviários (Polícia Rodoviária Federal — PRF)
* **Fonte Oficial**: [Portal de Dados Abertos da PRF](https://www.gov.br/prf/pt-br/acesso-a-informacao/dados-abertos/dados-abertos-da-prf) e [Portal Brasileiro de Dados Abertos (dados.gov.br)](https://dados.gov.br/dados/conjuntos-dados/acidentes-autos).
* **Conjunto de Dados**: *Acidentes - Agrupados por ocorrência* (séries anuais de 2007 a 2026).
* **Estrutura no Repositório**:
  * Os arquivos `.zip` oficiais brutos situam-se em `data/prf/zip/`.
  * Os arquivos `.csv` descompactados situam-se em `data/prf/csv/`.

### 4.2. Dados Meteorológicos Históricos (Instituto Nacional de Meteorologia — INMET)
* **Fonte Oficial**: [Portal de Dados Históricos do INMET](https://portal.inmet.gov.br/dadoshistoricos) e Banco de Dados Meteorológicos para Ensino e Pesquisa (BDMEP).
* **Conjunto de Dados**: Séries horárias históricas das 671 estações meteorológicas automáticas e convencionais do território brasileiro.
* **Estrutura no Repositório**:
  * Os arquivos das estações meteorológicas já se encontram armazenados e prontos em `data/inmet/csv/`.

### 4.3. Dados de Feriados Nacionais e Feriados Prolongados
* **Origem**: Gerados automaticamente e em estrita conformidade com a legislação federal brasileira via biblioteca Python `holidays` (populados pelo script `src/06_popular_feriados.py`).

---

## 5. Pipeline de Engenharia de Dados (ETL)

O pipeline de dados foi concebido em **fases sequenciais numeradas** para garantir total reprodutibilidade:

```
+-----------------------------------------------------------------------------------------------+
|                                    FONTES DE DADOS BRUTOS                                     |
|                                                                                               |
|   +--------------------------------+     +--------------------------------+     +---------+   |
|   |    Bases PRF (2007-2026)       |     |      Estações INMET            |     | Feriados|   |
|   |  - 20 Arquivos Compactados     |     |  - 671 CSVs de Estações        |     |  Nac.   |   |
|   |  - Formato: .zip / .csv        |     |  - Metadados de Coordenadas    |     | (2007-  |   |
|   |                                |     |                                |     |  2026)  |   |
|   +---------------+----------------+     +---------------+----------------+     +----+----+   |
+-------------------|--------------------------------------|---------------------------|--------+
                    |                                      |                           |
                    v (01_extrair_zips_prf.py)             v (03_renomear_estacoes)    |
   +--------------------------------+     +--------------------------------+           |
   |   CSVs Descompactados (PRF)    |     | CSVs Renomeados / Padronizados |           |
   +----------------+---------------+     +----------------+---------------+           |
                    |                                      |                           |
                    v (02_importar_acidentes_prf.py)       v (04_popular_estacoes_inmet)
+-------------------|--------------------------------------|---------------------------|--------+
|                   |                    POSTGRESQL        |                           v        |
|                   v                   (SGBD LOCAL)       v                   +---------------+|
|          +-----------------+                   +--------------------+        |feriados_      ||
|          |  prf_accidents  |                   |    inmet_cities    |        |  nacionais    ||
|          +--------+--------+                   +---------+----------+        +-------+-------+|
|                   |                                      |                           |        |
+-------------------|--------------------------------------|---------------------------|--------+
                    |                                      |                           |
                    +-------------------+------------------+                           |
                                        |                                              |
                                        v (05_enriquecer_precipitacao.py)              |
                    +--------------------------------------+                           |
                    |  1. Cruzamento Espacial (LATERAL)    |                           |
                    |  2. Alinhamento Temporal (Horário)   |                           |
                    |  3. Carga em Lote (Temp Table)       |                           |
                    +-------------------+------------------+                           |
                                        |                                              |
                                        v                                              |
                    +------------------------------------------------------------------+----+
                    |  CONSULTA SQL DE EXTRAÇÃO DE SÉRIE TEMPORAL COM BINNING DINÂMICO      |
                    |  - Discretização: FLOOR(km / bin_size) * bin_size                     |
                    |  - Preenchimento de Zeros (Zero-Padding com generate_series)          |
                    |  - Enriquecimento com Chuva e Feriados Prolongados                    |
                    +-----------------------------------+-----------------------------------+
                                                        |
                                                        v
                                    +---------------------------------------+
                                    | Série Temporal Agregada ($Y_t, X_t$)  |
                                    | Pronta para Modelagem no SARIMAX      |
                                    +---------------------------------------+
```

### Instruções de Execução Passo a Passo:

```bash
# 1. Descompactar arquivos brutos da PRF
python src/01_extrair_zips_prf.py

# 2. Carregar acidentes no PostgreSQL (prf_accidents) com adaptação de schema
python src/02_importar_acidentes_prf.py

# 3. Higienizar e renomear arquivos CSV das estações meteorológicas
python src/03_renomear_estacoes_inmet.py

# 4. Criar e popular tabela de estações meteorológicas (inmet_cities)
python src/04_popular_estacoes_inmet.py

# 5. Executar cruzamento geoespacial/temporal e gravar dados de chuva
python src/05_enriquecer_precipitacao.py

# 6. Popular tabela de feriados nacionais e prolongados (feriados_nacionais) via biblioteca holidays
python src/06_popular_feriados.py
```

---

## 6. Delimitação Amostral: As 10 Rodovias Críticas (Corte $\ge$ 15.000)

O banco de dados relacional armazena o histórico consolidado de todas as rodovias federais (601.711 acidentes enriquecidos com clima entre 2017 e 2026). Para a modelagem preditiva via SARIMAX e avaliação da resolução espacial ótima, adota-se um **recorte amostral focado nas 10 rodovias de maior volume**:

* **Critério de Seleção**: Rodovias federais com $\ge$ 15.000 acidentes com dados climáticos válidos.
* **Cobertura**: As 10 rodovias somam **363.901 acidentes**, correspondendo a **mais de 60%** de todo o volume nacional catalogado.

| Posição | Rodovia | Total de Acidentes com Dados Climáticos (2017–2026) | Estados Principais de Cobertura |
| :---: | :---: | :---: | :--- |
| **1º** | **BR-101** | 99.267 | SC, ES, RJ, BA, RN, PE |
| **2º** | **BR-116** | 88.644 | SP, RJ, MG, PR, RS, BA |
| **3º** | **BR-381** | 30.836 | MG, SP |
| **4º** | **BR-040** | 28.300 | MG, RJ, GO, DF |
| **5º** | **BR-153** | 24.818 | GO, SP, PR, RS, TO |
| **6º** | **BR-364** | 20.172 | RO, MT, AC, GO |
| **7º** | **BR-163** | 18.856 | MT, MS, PR, PA |
| **8º** | **BR-277** | 18.568 | PR (100% no Paraná) |
| **9º** | **BR-376** | 17.740 | PR, MS, SC |
| **10º** | **BR-262** | 16.700 | MG, ES, MS |

> **Nota Técnica**: A quilometragem oficial da PRF reinicia a contagem a cada unidade federativa. Portanto, a chave primária de discretização espacial e extração da série temporal é composta pela tupla **`(BR, UF, Trecho)`**.

---

## 7. Delimitação da Janela Temporal Experimental (2020 a 2024 = 1.827 dias)

Embora o SGBD contenha dados desde 2007, a modelagem estatística preditiva adota estritamente a janela de **5 anos completos (01/01/2020 a 31/12/2024 = 1.827 dias)**.

### 7.1. Volume Amostral no Período

| Ano | Dias no Ano | Sinistros no Brasil (Total) | Sinistros nas 10 Rodovias Críticas | % Representada |
| :---: | :---: | :---: | :---: | :---: |
| **2020** | 366 *(bissexto)* | 63.585 | 37.718 | 59,32% |
| **2021** | 365 | 64.567 | 39.016 | 60,43% |
| **2022** | 365 | 64.606 | 38.658 | 59,84% |
| **2023** | 365 | 67.766 | 41.235 | 60,85% |
| **2024** | 366 *(bissexto)* | 73.156 | 44.289 | 60,54% |
| **Total (5 anos)** | **1.827 dias** | **333.680** | **200.916** | **60,21%** |

### 7.2. Justificativas Metodológicas para a Exclusão dos Demais Anos

1. **2007–2016 (Ausência de GPS)**: A PRF só passou a catalogar coordenadas de latitude/longitude em 2017, inviabilizando o cruzamento geoespacial euclidiano com as estações do INMET.
2. **2017 $\to$ 2018 (*Structural Break* e e-DAT)**: Queda abrupta de 22,6% nos registros devido à implantação da Declaração Eletrônica de Acidente de Trânsito para sinistros sem vítimas, gerando quebra estrutural de mensuração.
3. **2018 (Greve dos Caminhoneiros)**: Choque exógeno extremo de 21 a 31 de maio de 2018 (*Additive Outlier* severo) que distorce parâmetros de médias móveis ($MA$) e sazonalidade.
4. **2019 (Instabilidade Fiscalizatória)**: Apagão e litígio judicial sobre radares federais, gerando descontinuidade nos padrões de velocidade e severidade.
5. **2025 (Degradação do INMET)**: 29,2% das estações oficiais do INMET entraram em estado de pane/desativação; além disso, incluir 2025 quebraria a simetria de anos civis fechados no split holdout (gerando 4,8 anos de treino e 1,2 de teste).
6. **2026 (Truncamento Temporal Parcial)**: Cobertura parcial apenas até abril/2026, gerando forte viés sazonal (apenas verão/outono).

### 7.3. Partição *Holdout* (80% / 20%)
* **Conjunto de Treinamento (80% $\approx$ 1.461 dias $\rightarrow$ 01/01/2020 a 31/12/2023)**: 4 anos civis completos (> 208 ciclos semanais $s=7$).
* **Conjunto de Teste (20% = 366 dias $\rightarrow$ 01/01/2024 a 31/12/2024)**: 1 ano civil completo (366 dias), permitindo avaliar o modelo em todas as 4 estações e todos os feriados.

---

## 8. Discretização Espacial Dinâmica (*Spatial Binning*)

Dado um ponto quilométrico contínuo $km \in \mathbb{R}^+$ e uma resolução espacial desejada $B \in \mathbb{R}^+$ (tamanho do *bin* em km), os limites do trecho são calculados por:

$$km_{ini} = \left\lfloor \frac{km}{B} \right\rfloor \times B \quad \text{e} \quad km_{fim} = km_{ini} + B$$

### Resoluções Analisadas:
* **Alta Resolução ($B = 5\text{ km}$)**: Precisão tática máxima para despacho de viaturas operacionais; alta esparsidade de zeros.
* **Média Resolução ($B = 20\text{ km}$)**: Equilíbrio estatístico-operacional adequado para delegacias/postos da PRF.
* **Baixa Resolução ($B = 50\text{ km}$)**: Visão macro regional com baixa esparsidade.

---

## 9. Extração Canônica da Série Temporal em Python

O módulo `src/carregar_serie_temporal.py` disponibiliza a função pronta para carregar séries discretizadas com *zero-filling*:

```python
from src.carregar_serie_temporal import carregar_serie_trecho

# Exemplo: Carregar série temporal diária da BR-277/PR (km 0 a 20) com resolução de 20 km
df_serie = carregar_serie_trecho(
    rodovia='277',
    uf='PR',
    km_inicio=0.0,
    bin_size_km=20.0,
    data_inicio='2020-01-01',
    data_fim='2024-12-31'
)

# Retorna DataFrame com índice diário (freq='D') contendo:
# y_acidentes, x_chuva, x_feriado, x_feriado_prolongado
print(df_serie.head())
```

---

## 10. Especificação Matemática do Modelo SARIMAX

O modelo preditivo ajustado para cada trecho possui a formulação algébrica:

$$\Phi_p(B) \tilde{\Phi}_P(B^s) (1 - B)^d (1 - B^s)^D \left( Y_t - \sum_{k=1}^{m} \beta_k X_{k,t} \right) = c + \Theta_q(B) \tilde{\Theta}_Q(B^s) \varepsilon_t$$

onde $s = 7$ (sazonalidade semanal) e as variáveis exógenas são $X_t = [X_{\text{chuva}}, X_{\text{feriado}}, X_{\text{feriado\_prolongado}}]^T$.

### 10.1. Estratégia de Ajuste de Hiperparâmetros (Stepwise)
* Algoritmo canônico de Hyndman e Khandakar (2008) via `pmdarima.auto_arima`.
* Teste Dickey-Fuller Aumentado (**ADF**) para determinar a ordem de diferenciação não-sazonal $d$.
* Teste **OCSB** para determinar a ordem de diferenciação sazonal $D$.

### 10.2. Critério de Otimização: AICc (AIC Corrigido para Amostras Finitas)

$$\text{AICc} = \text{AIC} + \frac{2k(k + 1)}{N - k - 1} = 2k - 2\ln(\hat{L}) + \frac{2k(k + 1)}{N - k - 1}$$

* O AICc penaliza o sobreajuste (*overfitting*) em séries temporais locais com volume restrito de observações, convergindo para o AIC clássico quando $N \to \infty$.

### 10.3. Diagnóstico dos Resíduos e Métricas de Avaliação
* **Teste de Ljung-Box**: Avaliação de ruído branco nos resíduos ($H_0$: resíduos independentes e identicamente distribuídos, $p\text{-valor} > 0{,}05$).
* **Métricas**: MAE (*Mean Absolute Error*), RMSE (*Root Mean Squared Error*), Taxa de Esparsidade (% Zeros) e Teste de significância de Wald/z para coeficientes $\beta$.

---

## 11. Execução do Experimento de Discretização Espacial (*Spatial Binning*)

Para reproduzir o protocolo experimental comparando as resoluções de **5 km**, **20 km** e **50 km** em paralelo através das 10 rodovias críticas:

```bash
python src/experimento_spatial_binning.py
```

### 11.1. Desenho Experimental e Amostragem de Corredores

No experimento de *spatial binning*, o algoritmo seleciona e avalia os **principais corredores críticos de alta densidade de acidentes em cada uma das 10 rodovias federais** (totalizando mais de duas centenas de séries temporais pareadas). A decisão de avaliar corredores representativos em vez de rodar a totalidade de todos os quilômetros da malha federal fundamenta-se em quatro premissas metodológicas transparentes:

1. **Pareamento Geográfico Estrito (Controle Experimental)**:
   * Para comparar cientificamente as resoluções de 5 km, 20 km e 50 km de forma justa e desprovida de viés, as três escalas precisam ser testadas **exatamente sobre o mesmo solo físico** (mesmo fluxo viário, mesma topografia e mesmo regime climático). Avaliar blocos de 50 km decompostos hierarquicamente em subtrechos de 20 km e 5 km garante que o experimento meça puramente o efeito da resolução espacial, sem interferência de variáveis espaciais de confusão.
2. **Prevenção de Séries Temporais Degeneradas (Trechos Desertos)**:
   * As 10 rodovias federais somam mais de 25.000 km, atravessando áreas rurais desabitadas e reservas florestais. Em trechos isolados de 5 km, ocorrem frequentemente apenas 1 ou 2 sinistros em 5 anos (1.825 dias com contagem zero). Séries estocasticamente degeneradas (variância quase nula) causam não-convergência da matriz Hessiana nos estimadores SARIMAX ou geram modelos triviais $(0,0,0)$ sem capacidade explicativa.
3. **Eliminação do Viés de Mascaramento de Erro (Falsos Acertos)**:
   * Incluir milhares de trechos rurais desertos inflaria artificialmente a acurácia média (com $\text{MAE} \to 0$), pois o modelo preveria zero diariamente e acertaria por ausência de tráfego. Focar nos corredores com sinistralidade real testa o modelo onde o problema de segurança pública efetivamente ocorre e onde a PRF demanda apoio à tomada de decisão.
4. **Representatividade e Poder Estatístico Amostral**:
   * A amostra de centenas de modelos ajustados e auditados em 1.827 dias diários (mais de 430.000 previsões geradas fora da amostra) provê suporte amostral amplo e irrefutável para determinar a resolução espacial ótima (**20 km**). Uma vez definida a resolução vencedora, a malha de 20 km pode ser expandida para todos os trechos ativos do país na etapa de modelagem final do TCC.

### 11.2. Arquivos e Resultados Gerados

* `resultado_spatial_binning.md`: Relatório analítico completo contendo tabelas consolidadas, análises de exógenas (chuva e feriados), estudos de caso (BR-101, BR-116, BR-277, BR-381) e conclusões metodológicas.
* `data/resultado_experimento_binning.csv`: Base de dados tabulares estruturada com todas as métricas por trecho, ordens SARIMAX, coeficientes exógenos ($\beta$) e diagnósticos de Ljung-Box.

