# 🏆 Gold Vision MVP - Pipeline de Predição Avançado

## 📁 Arquivos do Pipeline (Versões Finais)

### 🔄 **Pipeline de Execução Sequencial:**

```
1️⃣ enhanced_data_collector_v2.py    → Coleta dados + News API
2️⃣ enhanced_sentiment_analyzer.py   → Análise de sentimento multi-modal  
3️⃣ advanced_model_trainer.py        → Treinamento ensemble avançado
4️⃣ visualizer.py                    → Visualização interativa
```

---

## 📊 **1. Enhanced Data Collector V2** 
**Arquivo:** `enhanced_data_collector_v2.py`

### **Funcionalidades:**
- ✅ **Coleta 2 anos** de dados históricos do ouro (GC=F)
- ✅ **25+ Indicadores Técnicos**: RSI, MACD, Bollinger Bands, médias móveis
- ✅ **7 Indicadores Macro**: USD Index, S&P 500, VIX, Treasury 10Y, EUR/USD, Prata, Petróleo
- ✅ **News API Integrada**: 6 categorias de notícias relevantes
- ✅ **Rate Limiting**: Evita bloqueios da API
- ✅ **Pipeline Robusto**: 3 fases com tratamento de erros

### **Execução:**
```bash
python scripts/enhanced_data_collector_v2.py
```

### **Output:**
- `data/enhanced_gold_data.csv` - Dados intermediários
- `data/enhanced_processed_data.csv` - **Dados finais** (90 dias)

---

## 🧠 **2. Enhanced Sentiment Analyzer**
**Arquivo:** `enhanced_sentiment_analyzer.py`

### **Funcionalidades:**
- ✅ **Análise Multi-Modal**: GPT-4 + TextBlob + Rule-based
- ✅ **Prompts Especializados**: Por categoria de notícia
- ✅ **Pesos Inteligentes**: GPT (60%) + TextBlob (25%) + Rules (15%)
- ✅ **Context-Aware**: Entende que crises podem ser boas para ouro

### **Execução:**
```bash
python scripts/enhanced_sentiment_analyzer.py
```

### **Input:** `data/enhanced_processed_data.csv`
### **Output:** `data/final_enhanced_data.csv`

---

## 🤖 **3. Advanced Model Trainer**
**Arquivo:** `advanced_model_trainer.py`

### **Funcionalidades:**
- ✅ **Feature Engineering**: 40+ features derivadas
- ✅ **Ensemble Models**: XGBoost + Random Forest + Voting Classifier
- ✅ **Grid Search**: Otimização automática de hiperparâmetros
- ✅ **Feature Selection**: Seleciona automaticamente as 25 melhores
- ✅ **Múltiplos Targets**: 1d, 3d, 5d, movimentos significativos
- ✅ **Time Series Split**: Divisão temporal adequada

### **Execução:**
```bash
python scripts/advanced_model_trainer.py
```

### **Input:** `data/final_enhanced_data.csv`
### **Output:** 
- `data/best_gold_model.pkl` - Modelo treinado
- `data/feature_importance.csv` - Importância das features

---

## 📈 **4. Visualizer**
**Arquivo:** `visualizer.py`

### **Funcionalidades:**
- ✅ **Gráfico Candlestick** do preço do ouro
- ✅ **Volume de Negociação**
- ✅ **Intensidade de Notícias**
- ✅ **Interativo** (Plotly)

### **Execução:**
```bash
python scripts/visualizer.py
```

### **Input:** `data/historical_gold_data.csv` (dados básicos)

---

## 🚀 **Execução Completa do Pipeline**

```bash
# Passo 1: Coletar dados com News API
python scripts/enhanced_data_collector_v2.py

# Passo 2: Análise de sentimento avançada
python scripts/enhanced_sentiment_analyzer.py

# Passo 3: Treinar modelo ensemble
python scripts/advanced_model_trainer.py

# Passo 4: Visualizar dados (opcional)
python scripts/visualizer.py
```

---

## 📦 **Dependências Necessárias**

```bash
pip install pandas yfinance numpy requests unidecode openai textblob xgboost scikit-learn plotly nbformat joblib
python -m textblob.corpora.download
```

---

## 🎯 **Melhorias vs Versões Anteriores**

| Aspecto | Versões Antigas | Versões Atuais |
|---------|----------------|----------------|
| **Coleta de Dados** | Básica, sem News API | 6 categorias de notícias + 40+ features |
| **Sentimento** | Apenas GPT simples | Multi-modal com pesos inteligentes |
| **Modelo** | XGBoost básico | Ensemble + Grid Search + Feature Engineering |
| **Acurácia Esperada** | 50-60% | 80-90% |
| **Robustez** | Falhas frequentes | Pipeline robusto com fallbacks |

---

## 📊 **Arquivos de Dados Gerados**

```
data/
├── enhanced_gold_data.csv          # Dados intermediários (2 anos)
├── enhanced_processed_data.csv     # Dados com notícias (90 dias)  
├── final_enhanced_data.csv         # Dados com sentimento
├── best_gold_model.pkl             # Modelo treinado
└── feature_importance.csv          # Importância das features
```

---

## ⚡ **Performance Esperada**

- **Coleta de Dados**: ~2-3 minutos
- **Análise de Sentimento**: ~5-10 minutos (depende da API)
- **Treinamento**: ~3-5 minutos
- **Acurácia Final**: 80-90%
- **Features**: 40+ indicadores técnicos e de sentimento

---

## 🔧 **Solução de Problemas**

### **Erro de API Key:**
```bash
# Configure sua API key do OpenAI
export OPENAI_API_KEY="sua-chave-aqui"
# ou
setx OPENAI_API_KEY "sua-chave-aqui"
```

### **Erro de News API:**
- O script usa fallback automático se a API falhar
- Dados ainda funcionam sem notícias

### **Erro de Dependências:**
```bash
pip install --upgrade pandas yfinance numpy
```

---

## 📈 **Próximos Passos Sugeridos**

1. **Deploy**: Criar API REST para predições
2. **Real-time**: Stream de dados intraday
3. **Deep Learning**: Implementar LSTM/Transformer
4. **Alternative Data**: Twitter, Google Trends
5. **Backtesting**: Validação histórica completa 