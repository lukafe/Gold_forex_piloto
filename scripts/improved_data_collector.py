#!/usr/bin/env python3
# scripts/improved_data_collector.py

import os
import sys
import warnings
import time
from typing import Optional, Dict, List
import json
from datetime import datetime, timedelta
warnings.filterwarnings('ignore')

try:
    import pandas as pd
    import yfinance as yf
    import numpy as np
    import requests
    from unidecode import unidecode
    import feedparser
    print("✅ Todos os imports carregados com sucesso")
except ImportError as e:
    print(f"❌ Erro de import: {e}")
    print("➡️ Execute: pip install pandas yfinance numpy requests unidecode feedparser")
    sys.exit(1)

class ImprovedGoldDataCollector:
    def __init__(self):
        self.news_sources = {
            'rss_feeds': [
                'https://feeds.finance.yahoo.com/rss/2.0/headline?s=GLD&region=US&lang=en-US',
                'https://www.marketwatch.com/rss/realtimeheadlines',
                'https://feeds.reuters.com/reuters/businessNews',
                'https://rss.cnn.com/rss/money_latest.rss'
            ],
            'free_apis': [
                'https://api.worldnewsapi.com/search-news',  # Free tier available
                'https://gnews.io/api/v4/search',  # Free tier available
            ]
        }
        
    def get_real_gold_data(self, years: int = 1) -> Optional[pd.DataFrame]:
        """
        Coleta dados reais do ouro usando múltiplas fontes.
        """
        print(f"🔍 Coletando {years} ano(s) de dados REAIS do ouro...")
        
        end_date = datetime.now()
        start_date = end_date - timedelta(days=years * 365)
        
        # Tentar múltiplos símbolos do ouro
        gold_symbols = ["GC=F", "GOLD", "GLD", "IAU"]
        gold_data = None
        
        for symbol in gold_symbols:
            try:
                print(f"  Tentando símbolo: {symbol}")
                ticker = yf.Ticker(symbol)
                data = ticker.history(start=start_date, end=end_date, interval="1d")
                
                if not data.empty and len(data) > 100:  # Mínimo de 100 dias
                    gold_data = data
                    print(f"  ✅ Dados obtidos com {symbol}: {len(data)} dias")
                    break
                else:
                    print(f"  ⚠️ {symbol} - dados insuficientes")
                    
            except Exception as e:
                print(f"  ❌ Erro em {symbol}: {e}")
                continue
        
        if gold_data is None:
            print("❌ Falha ao obter dados do ouro de qualquer fonte")
            return None
            
        # Limpar dados
        gold_data = gold_data.dropna(subset=['Close'])
        gold_data.index = pd.to_datetime(gold_data.index).date
        
        # Verificar se são dados reais (não futuros)
        today = datetime.now().date()
        future_dates = [date for date in gold_data.index if date > today]
        if future_dates:
            print(f"⚠️ Removendo {len(future_dates)} datas futuras")
            gold_data = gold_data[gold_data.index <= today]
        
        return gold_data
    
    def get_rss_news(self, days: int = 30) -> List[Dict]:
        """
        Coleta notícias de feeds RSS gratuitos.
        """
        print("📰 Coletando notícias de feeds RSS...")
        all_news = []
        
        for feed_url in self.news_sources['rss_feeds']:
            try:
                print(f"  Processando: {feed_url}")
                feed = feedparser.parse(feed_url)
                
                for entry in feed.entries[:10]:  # Limitar a 10 por feed
                    try:
                        # Extrair data
                        if hasattr(entry, 'published_parsed'):
                            pub_date = datetime(*entry.published_parsed[:6]).date()
                        else:
                            pub_date = datetime.now().date()
                        
                        # Filtrar por período
                        if (datetime.now().date() - pub_date).days <= days:
                            title = entry.title if hasattr(entry, 'title') else ""
                            summary = entry.summary if hasattr(entry, 'summary') else ""
                            
                            # Filtrar apenas notícias relacionadas ao ouro/economia
                            text = f"{title} {summary}".lower()
                            gold_keywords = ['gold', 'precious metals', 'fed', 'interest rates', 
                                           'inflation', 'dollar', 'economy', 'market']
                            
                            if any(keyword in text for keyword in gold_keywords):
                                all_news.append({
                                    'date': pub_date,
                                    'title': unidecode(title)[:200],
                                    'summary': unidecode(summary)[:300],
                                    'source': 'rss'
                                })
                                
                    except Exception as e:
                        continue
                        
                print(f"    ✅ Coletadas {len([n for n in all_news if n['source'] == 'rss'])} notícias")
                time.sleep(1)  # Rate limiting
                
            except Exception as e:
                print(f"    ❌ Erro no feed {feed_url}: {e}")
                continue
        
        return all_news
    
    def get_market_sentiment_indicators(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Cria indicadores de sentimento baseados em dados de mercado.
        """
        print("📊 Calculando indicadores de sentimento de mercado...")
        
        try:
            # VIX como proxy de medo/ganância
            if 'VIX' in df.columns:
                df['Fear_Greed_Index'] = np.where(
                    df['VIX'] > 25, -0.5,  # Alto VIX = medo (bom para ouro)
                    np.where(df['VIX'] < 15, -0.3, 0.0)  # Baixo VIX = complacência
                )
            
            # Relação ouro/dólar como sentimento
            if 'USD_Index' in df.columns:
                df['Gold_Dollar_Sentiment'] = -df['USD_Index'].pct_change() * 2  # Inverso do dólar
            
            # Momentum como sentimento
            if 'Price_Change_7d' in df.columns:
                df['Price_Momentum_Sentiment'] = np.where(
                    df['Price_Change_7d'] > 0.02, 0.3,  # Subida forte
                    np.where(df['Price_Change_7d'] < -0.02, -0.3, 0.0)  # Queda forte
                )
            
            # Volatilidade como incerteza
            if 'Volatility_20' in df.columns:
                vol_mean = df['Volatility_20'].mean()
                df['Uncertainty_Sentiment'] = np.where(
                    df['Volatility_20'] > vol_mean * 1.5, 0.2,  # Alta volatilidade = incerteza (bom para ouro)
                    0.0
                )
            
            print("✅ Indicadores de sentimento de mercado criados")
            
        except Exception as e:
            print(f"⚠️ Erro nos indicadores de sentimento: {e}")
        
        return df
    
    def calculate_enhanced_technical_indicators(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Calcula indicadores técnicos mais robustos.
        """
        print("📈 Calculando indicadores técnicos aprimorados...")
        
        try:
            # RSI mais suave
            def calculate_rsi(prices, window=14):
                delta = prices.diff()
                gain = (delta.where(delta > 0, 0)).rolling(window=window, min_periods=1).mean()
                loss = (-delta.where(delta < 0, 0)).rolling(window=window, min_periods=1).mean()
                rs = gain / (loss + 1e-10)
                return (100 - (100 / (1 + rs))).fillna(50)
            
            df['RSI_14'] = calculate_rsi(df['Close'])
            df['RSI_7'] = calculate_rsi(df['Close'], 7)  # RSI mais sensível
            
            # Médias móveis múltiplas
            for period in [5, 10, 20, 50]:
                df[f'SMA_{period}'] = df['Close'].rolling(window=period, min_periods=1).mean()
                df[f'EMA_{period}'] = df['Close'].ewm(span=period, min_periods=1).mean()
            
            # MACD melhorado
            df['EMA_12'] = df['Close'].ewm(span=12, min_periods=1).mean()
            df['EMA_26'] = df['Close'].ewm(span=26, min_periods=1).mean()
            df['MACD'] = df['EMA_12'] - df['EMA_26']
            df['MACD_Signal'] = df['MACD'].ewm(span=9, min_periods=1).mean()
            df['MACD_Histogram'] = df['MACD'] - df['MACD_Signal']
            
            # Bollinger Bands
            df['BB_Middle'] = df['SMA_20']
            bb_std = df['Close'].rolling(window=20, min_periods=1).std()
            df['BB_Upper'] = df['BB_Middle'] + (bb_std * 2)
            df['BB_Lower'] = df['BB_Middle'] - (bb_std * 2)
            df['BB_Position'] = (df['Close'] - df['BB_Lower']) / (df['BB_Upper'] - df['BB_Lower'])
            df['BB_Position'] = df['BB_Position'].fillna(0.5).clip(0, 1)
            
            # Indicadores de momentum
            df['Price_Change_1d'] = df['Close'].pct_change()
            df['Price_Change_3d'] = df['Close'].pct_change(3)
            df['Price_Change_7d'] = df['Close'].pct_change(7)
            df['Price_Change_21d'] = df['Close'].pct_change(21)
            
            # Volatilidade
            for period in [5, 10, 20]:
                df[f'Volatility_{period}'] = df['Close'].rolling(window=period, min_periods=1).std()
            
            # Volume indicators (se disponível)
            if 'Volume' in df.columns:
                df['Volume_SMA_20'] = df['Volume'].rolling(window=20, min_periods=1).mean()
                df['Volume_Ratio'] = df['Volume'] / df['Volume_SMA_20']
                df['Volume_Ratio'] = df['Volume_Ratio'].fillna(1.0)
            
            print(f"✅ Indicadores técnicos calculados: {len([c for c in df.columns if c not in ['Open', 'High', 'Low', 'Close', 'Volume']])} features")
            
        except Exception as e:
            print(f"⚠️ Erro nos indicadores técnicos: {e}")
        
        return df
    
    def collect_comprehensive_data(self, years: int = 1) -> Optional[pd.DataFrame]:
        """
        Pipeline principal de coleta de dados melhorado.
        """
        print("🚀 Iniciando coleta de dados REAL e abrangente...")
        print(f"📅 Data/Hora: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        
        try:
            # 1. Coletar dados reais do ouro
            print("\n" + "="*50)
            print("FASE 1: COLETA DE DADOS REAIS DO OURO")
            print("="*50)
            
            gold_data = self.get_real_gold_data(years)
            if gold_data is None:
                return None
            
            # 2. Adicionar indicadores técnicos
            print("\n" + "="*50)
            print("FASE 2: INDICADORES TÉCNICOS")
            print("="*50)
            
            gold_data = self.calculate_enhanced_technical_indicators(gold_data)
            
            # 3. Dados macro-econômicos
            print("\n" + "="*50)
            print("FASE 3: DADOS MACRO-ECONÔMICOS")
            print("="*50)
            
            macro_symbols = {
                'USD_Index': 'DX-Y.NYB',
                'SP500': '^GSPC',
                'VIX': '^VIX',
                'Treasury_10Y': '^TNX',
                'EURUSD': 'EURUSD=X',
                'Silver': 'SI=F',
                'Crude_Oil': 'CL=F',
                'Bitcoin': 'BTC-USD'  # Adicionar crypto como indicador moderno
            }
            
            for name, symbol in macro_symbols.items():
                try:
                    print(f"  Coletando {name}...")
                    ticker = yf.Ticker(symbol)
                    start_date = gold_data.index.min()
                    end_date = gold_data.index.max()
                    
                    data = ticker.history(start=pd.to_datetime(start_date), 
                                        end=pd.to_datetime(end_date) + timedelta(days=1))
                    
                    if not data.empty:
                        data.index = data.index.date
                        gold_data[name] = data['Close'].reindex(gold_data.index, method='ffill')
                        print(f"    ✅ {name} adicionado")
                    else:
                        gold_data[name] = np.nan
                        print(f"    ⚠️ {name} sem dados")
                        
                except Exception as e:
                    print(f"    ❌ Erro em {name}: {e}")
                    gold_data[name] = np.nan
            
            # 4. Indicadores de sentimento baseados em mercado
            print("\n" + "="*50)
            print("FASE 4: SENTIMENTO DE MERCADO")
            print("="*50)
            
            gold_data = self.get_market_sentiment_indicators(gold_data)
            
            # 5. Coletar notícias (como backup)
            print("\n" + "="*50)
            print("FASE 5: NOTÍCIAS (RSS)")
            print("="*50)
            
            news_data = self.get_rss_news(days=min(len(gold_data), 30))
            
            if news_data:
                # Processar notícias por data
                news_df = pd.DataFrame(news_data)
                daily_news = news_df.groupby('date')['title'].apply(
                    lambda x: ' | '.join(x.unique()[:3])
                ).to_dict()
                
                gold_data['headline'] = [
                    daily_news.get(date, "No News") for date in gold_data.index
                ]
                print(f"✅ Notícias adicionadas: {len([h for h in gold_data['headline'] if h != 'No News'])} dias com notícias")
            else:
                gold_data['headline'] = "No News"
                print("⚠️ Sem notícias disponíveis")
            
            # 6. Limpeza final
            print("\n" + "="*50)
            print("FASE 6: LIMPEZA E VALIDAÇÃO")
            print("="*50)
            
            # Remover linhas com dados críticos faltando
            before_clean = len(gold_data)
            gold_data = gold_data.dropna(subset=['Close'], how='any')
            after_clean = len(gold_data)
            
            if before_clean > after_clean:
                print(f"⚠️ Removidas {before_clean - after_clean} linhas com dados faltando")
            
            # Pegar dados mais recentes
            gold_data = gold_data.tail(min(120, len(gold_data)))  # Últimos 120 dias ou menos
            
            print(f"\n🎉 COLETA CONCLUÍDA!")
            print(f"📊 Dados finais: {len(gold_data)} dias")
            print(f"📈 Features: {len(gold_data.columns)} colunas")
            print(f"📅 Período: {gold_data.index.min()} a {gold_data.index.max()}")
            print(f"💰 Preço médio: ${gold_data['Close'].mean():.2f}")
            
            return gold_data
            
        except Exception as e:
            print(f"❌ Erro geral: {e}")
            import traceback
            traceback.print_exc()
            return None

def main():
    collector = ImprovedGoldDataCollector()
    
    # Criar diretório
    os.makedirs('data', exist_ok=True)
    
    # Coletar dados
    data = collector.collect_comprehensive_data(years=1)
    
    if data is not None:
        # Salvar dados
        data.to_csv('data/real_gold_data.csv')
        print(f"\n✅ Dados salvos em: data/real_gold_data.csv")
        
        # Mostrar amostra
        print("\n--- AMOSTRA DOS DADOS ---")
        sample_cols = ['Close', 'RSI_14', 'MACD', 'USD_Index', 'VIX', 'Fear_Greed_Index', 'headline']
        available_cols = [col for col in sample_cols if col in data.columns]
        print(data[available_cols].tail(3).to_string())
        
        return True
    else:
        print("\n❌ Falha na coleta de dados!")
        return False

if __name__ == "__main__":
    success = main()
    if success:
        print("\n✅ Coleta de dados REAL concluída com sucesso!")
    else:
        print("\n❌ Falha na coleta!")
        sys.exit(1) 