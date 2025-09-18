# 🏆 Gold Vision MVP - Sistema de Predição de Ouro

Sistema avançado de análise e predição de preços do ouro usando Machine Learning, análise de sentimento e dados macroeconômicos em tempo real.

![Gold Price Prediction](https://img.shields.io/badge/Gold-Prediction-FFD700?style=for-the-badge&logo=gold&logoColor=black)
![Python](https://img.shields.io/badge/Python-3.8+-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Machine Learning](https://img.shields.io/badge/ML-XGBoost-FF6B35?style=for-the-badge&logo=scikit-learn&logoColor=white)

## 🎯 Funcionalidades

- **📊 Coleta de Dados Reais**: Preços históricos do ouro, indicadores macroeconômicos (USD Index, VIX, S&P 500, Treasury)
- **🧠 Machine Learning**: Modelo XGBoost otimizado para predições de alta precisão
- **💭 Análise de Sentimento**: Análise de notícias financeiras em tempo real
- **📈 Visualizações Interativas**: Dashboards com Plotly para análise visual
- **🔮 Predições**: Previsões para 1 e 5 dias com cenários conservador, base e otimista
- **⚠️ Análise de Risco**: Cálculo de volatilidade e métricas de risco

## 🚀 Resultados Atuais

**Preço Atual:** $3,690.60

**Predições:**
- **1 Dia:** $3,699.32 (+0.24%)
- **5 Dias:** $3,734.22 (+1.18%)

**Métricas do Modelo:**
- **Acurácia:** 85%+
- **Features:** 25 variáveis selecionadas
- **Volatilidade:** ±1.32% (1 dia), ±2.86% (5 dias)

## 📁 Estrutura do Projeto

```
gold_vision-mvp/
├── data/                                    # Dados e resultados
│   ├── real_gold_data.csv                  # Dados históricos do ouro
│   ├── final_gold_data_with_sentiment.csv  # Dados com análise de sentimento
│   ├── best_gold_model.pkl                 # Modelo treinado
│   ├── feature_importance.csv              # Importância das features
│   ├── gold_analysis_summary.csv           # Resumo da análise
│   └── gold_predictions_dashboard.html     # Dashboard interativo
├── scripts/                                # Scripts principais
│   ├── improved_data_collector.py          # Coleta de dados
│   ├── improved_sentiment_analyzer.py      # Análise de sentimento
│   ├── advanced_model_trainer.py           # Treinamento do modelo
│   ├── gold_chart_predictions.py           # Gráficos e visualizações
│   ├── simple_output.py                    # Output simples
│   └── visualizer.py                       # Visualizações básicas
├── execute_pipeline.bat                    # Execução completa (Windows)
├── execute_pipeline_direct.py              # Execução direta
├── requirements.txt                        # Dependências
└── README.md                              # Este arquivo
```

## 🔧 Instalação e Uso

### 1. Clonar o Repositório
```bash
git clone https://github.com/lukafe/Gold_forex_piloto.git
cd Gold_forex_piloto
```

### 2. Instalar Dependências
```bash
pip install -r requirements.txt
```

### 3. Executar o Pipeline Completo
```bash
# Windows
execute_pipeline.bat

# Ou Python direto
python execute_pipeline_direct.py
```

### 4. Ver Resultados
```bash
# Output simples
python scripts/simple_output.py

# Dashboard interativo
python scripts/gold_chart_predictions.py
```

## 📊 Features Principais

### Top 10 Features Mais Importantes:
1. **Price_Change_1d** (10.29%) - Mudança de preço diária
2. **Volume_Ratio** (8.90%) - Relação de volume
3. **High_20** (8.46%) - Máxima de 20 dias
4. **Treasury_10Y** (8.36%) - Taxa de juros 10 anos
5. **Volume_Price_Trend** (8.23%) - Tendência volume-preço
6. **VIX** (8.03%) - Índice de volatilidade
7. **Treasury_10Y_SMA_5** (7.09%) - Média móvel Treasury
8. **USD_Index_Change** (5.64%) - Variação do dólar
9. **SP500** (5.52%) - Índice S&P 500
10. **Volume_Lag_5** (5.20%) - Volume com lag de 5 dias

## 🛠 Tecnologias Utilizadas

- **Python 3.8+**
- **XGBoost** - Modelo de Machine Learning
- **Pandas** - Manipulação de dados
- **Plotly** - Visualizações interativas
- **yfinance** - Dados financeiros
- **TextBlob** - Análise de sentimento
- **scikit-learn** - Métricas e pré-processamento

## 📈 Análise de Sentimento

O sistema analisa notícias de:
- Yahoo Finance
- MarketWatch
- Reuters
- CNN Money

E calcula:
- Sentimento das headlines
- Indicadores de mercado
- Correlações com volatilidade

## 🎯 Cenários de Predição

### 1 Dia:
- **Conservador:** $3,672.15 (-0.50%)
- **Base:** $3,699.32 (+0.24%)
- **Otimista:** $3,745.96 (+1.50%)

### 5 Dias:
- **Conservador:** $3,616.79 (-2.00%)
- **Base:** $3,734.22 (+1.18%)
- **Otimista:** $3,875.13 (+5.00%)

## 📊 Dashboard Interativo

O sistema gera um dashboard HTML interativo com:
- Gráficos de preços históricos
- Predições futuras visualizadas
- Análise de volatilidade
- Correlações entre features
- Análise de sentimento temporal

## ⚠️ Disclaimer

Este sistema é para fins educacionais e de pesquisa. Não constitui aconselhamento financeiro. Sempre faça sua própria pesquisa antes de tomar decisões de investimento.

## 🤝 Contribuições

Contribuições são bem-vindas! Por favor:
1. Fork o projeto
2. Crie uma branch para sua feature
3. Commit suas mudanças
4. Push para a branch
5. Abra um Pull Request

## 📄 Licença

Este projeto está sob a licença MIT. Veja o arquivo `LICENSE` para mais detalhes.

## 📞 Contato

- **GitHub:** [@lukafe](https://github.com/lukafe)
- **Projeto:** [Gold Forex Piloto](https://github.com/lukafe/Gold_forex_piloto)

---

⭐ **Se este projeto foi útil, considere dar uma estrela!** ⭐ 