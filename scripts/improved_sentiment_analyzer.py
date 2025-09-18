#!/usr/bin/env python3
# scripts/improved_sentiment_analyzer.py

import os
import time
import pandas as pd
import numpy as np
from textblob import TextBlob
import re
from datetime import datetime
from typing import Dict, List, Optional

class ImprovedSentimentAnalyzer:
    def __init__(self):
        # Dicionários de palavras específicas para ouro
        self.gold_bullish_keywords = {
            # Política monetária (bom para ouro)
            r'\b(rate cut|cut rates|lower rates|dovish|easy money)\b': 0.4,
            r'\b(qe|quantitative easing|money printing)\b': 0.3,
            r'\b(inflation|inflationary pressure|rising prices)\b': 0.3,
            
            # Crise/Incerteza (bom para ouro)
            r'\b(crisis|recession|uncertainty|volatility)\b': 0.3,
            r'\b(war|conflict|geopolitical|tension)\b': 0.25,
            r'\b(safe haven|flight to safety|hedge)\b': 0.4,
            
            # Dólar fraco (bom para ouro)
            r'\b(dollar weakness|weak dollar|dollar falls|dollar decline)\b': 0.4,
            r'\b(currency debasement|devaluation)\b': 0.3,
            
            # Ouro direto
            r'\b(gold (rally|surge|rise|gain|up|higher|strength))\b': 0.5,
            r'\b(precious metals (demand|rally))\b': 0.3,
            r'\b(central bank (buying|purchases) gold)\b': 0.4,
        }
        
        self.gold_bearish_keywords = {
            # Política monetária (ruim para ouro)
            r'\b(rate hike|raise rates|higher rates|hawkish|tight money)\b': -0.4,
            r'\b(taper|tapering|reduce stimulus)\b': -0.3,
            r'\b(deflation|deflationary|falling prices)\b': -0.2,
            
            # Dólar forte (ruim para ouro)
            r'\b(dollar strength|strong dollar|dollar rise|dollar rally)\b': -0.4,
            r'\b(dxy (up|higher|strength))\b': -0.3,
            
            # Sentimento de risco
            r'\b(risk on|risk appetite|optimism)\b': -0.2,
            r'\b(economic growth|recovery|expansion)\b': -0.15,
            
            # Ouro direto
            r'\b(gold (fall|drop|decline|down|lower|weakness))\b': -0.5,
            r'\b(gold (sell|selling pressure))\b': -0.3,
        }
    
    def analyze_text_with_rules(self, text: str) -> float:
        """
        Análise baseada em regras específicas para ouro.
        """
        if not text or text == "No News":
            return 0.0
        
        text_lower = text.lower()
        score = 0.0
        
        # Aplicar padrões bullish
        for pattern, weight in self.gold_bullish_keywords.items():
            matches = len(re.findall(pattern, text_lower))
            score += matches * weight
        
        # Aplicar padrões bearish
        for pattern, weight in self.gold_bearish_keywords.items():
            matches = len(re.findall(pattern, text_lower))
            score += matches * weight
        
        # Normalizar score
        return max(-1.0, min(1.0, score))
    
    def analyze_with_textblob(self, text: str) -> float:
        """
        Análise com TextBlob ajustada para contexto de ouro.
        """
        if not text or text == "No News":
            return 0.0
        
        try:
            blob = TextBlob(text)
            sentiment = blob.sentiment.polarity
            
            # Ajustar para contexto de ouro
            # Notícias "negativas" sobre economia podem ser boas para ouro
            uncertainty_words = ['crisis', 'uncertainty', 'volatility', 'recession', 
                               'inflation', 'war', 'conflict']
            uncertainty_count = sum(1 for word in uncertainty_words 
                                  if word.lower() in text.lower())
            
            # Se há incerteza, ajustar sentimento positivamente para ouro
            if uncertainty_count > 0:
                uncertainty_boost = min(uncertainty_count * 0.15, 0.5)
                sentiment = sentiment * 0.6 + uncertainty_boost
            
            return max(-1.0, min(1.0, sentiment))
            
        except Exception:
            return 0.0
    
    def create_market_sentiment_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Cria features de sentimento baseadas nos dados de mercado.
        """
        print("📊 Criando features de sentimento de mercado...")
        
        try:
            # 1. VIX-based sentiment (medo/ganância)
            if 'VIX' in df.columns:
                df['VIX_Sentiment'] = np.where(
                    df['VIX'] > 25, 0.3,  # Alto VIX = medo = bom para ouro
                    np.where(df['VIX'] < 15, -0.2, 0.0)  # Baixo VIX = complacência
                )
                
                # VIX momentum
                df['VIX_Change_Sentiment'] = np.where(
                    df['VIX'].pct_change() > 0.1, 0.2,  # VIX subindo = nervosismo
                    np.where(df['VIX'].pct_change() < -0.1, -0.2, 0.0)
                )
            
            # 2. Dólar sentiment
            if 'USD_Index' in df.columns:
                df['Dollar_Sentiment'] = -df['USD_Index'].pct_change() * 3  # Inverso do dólar
                df['Dollar_Sentiment'] = df['Dollar_Sentiment'].clip(-0.5, 0.5)
            
            # 3. Momentum sentiment (preço do ouro)
            df['Price_Momentum_Sentiment'] = np.where(
                df['Price_Change_7d'] > 0.03, 0.3,  # Subida forte = bullish
                np.where(df['Price_Change_7d'] < -0.03, -0.3, 0.0)  # Queda forte = bearish
            )
            
            # 4. Volatilidade como incerteza
            if 'Volatility_20' in df.columns:
                vol_percentile = df['Volatility_20'].rolling(60, min_periods=20).rank(pct=True)
                df['Volatility_Sentiment'] = np.where(
                    vol_percentile > 0.8, 0.2,  # Alta volatilidade = incerteza = bom para ouro
                    np.where(vol_percentile < 0.2, -0.1, 0.0)
                )
            
            # 5. Bonds sentiment (Treasury yields)
            if 'Treasury_10Y' in df.columns:
                df['Bonds_Sentiment'] = -df['Treasury_10Y'].pct_change() * 2  # Yields baixos = bom para ouro
                df['Bonds_Sentiment'] = df['Bonds_Sentiment'].clip(-0.3, 0.3)
            
            # 6. Crypto sentiment (Bitcoin como risk-on proxy)
            if 'Bitcoin' in df.columns:
                btc_change = df['Bitcoin'].pct_change()
                df['Crypto_Sentiment'] = np.where(
                    btc_change > 0.05, -0.1,  # Bitcoin up = risk-on = bad for gold
                    np.where(btc_change < -0.05, 0.1, 0.0)  # Bitcoin down = risk-off = good for gold
                )
            
            # 7. Composite market sentiment
            sentiment_cols = [col for col in df.columns if col.endswith('_Sentiment')]
            if sentiment_cols:
                df['Market_Sentiment_Composite'] = df[sentiment_cols].mean(axis=1)
            
            print(f"✅ Criadas {len(sentiment_cols)} features de sentimento de mercado")
            
        except Exception as e:
            print(f"⚠️ Erro ao criar features de sentimento: {e}")
        
        return df
    
    def analyze_headlines_sentiment(self, headlines: str) -> Dict[str, float]:
        """
        Análise completa de sentimento para headlines.
        """
        if not headlines or headlines == "No News":
            return {
                'rule_sentiment': 0.0,
                'textblob_sentiment': 0.0,
                'composite_sentiment': 0.0
            }
        
        # Múltiplos métodos
        rule_score = self.analyze_text_with_rules(headlines)
        textblob_score = self.analyze_with_textblob(headlines)
        
        # Média ponderada (regras têm peso maior para ouro)
        composite = (rule_score * 0.7) + (textblob_score * 0.3)
        
        return {
            'rule_sentiment': rule_score,
            'textblob_sentiment': textblob_score,
            'composite_sentiment': composite
        }
    
    def process_sentiment_data(self, input_file: str = "data/real_gold_data.csv",
                              output_file: str = "data/final_gold_data_with_sentiment.csv"):
        """
        Processa dados com análise de sentimento completa.
        """
        print("🧠 Iniciando análise de sentimento aprimorada...")
        
        try:
            df = pd.read_csv(input_file, index_col=0, parse_dates=True)
            print(f"📊 Dados carregados: {len(df)} linhas, {len(df.columns)} colunas")
        except FileNotFoundError:
            print(f"❌ Arquivo não encontrado: {input_file}")
            print("➡️ Execute primeiro o improved_data_collector.py")
            return False
        
        # 1. Criar features de sentimento de mercado
        df = self.create_market_sentiment_features(df)
        
        # 2. Analisar headlines se disponíveis
        if 'headline' in df.columns:
            print("📰 Analisando sentimento das headlines...")
            
            for index, row in df.iterrows():
                if pd.notna(row['headline']):
                    sentiment_scores = self.analyze_headlines_sentiment(row['headline'])
                    
                    # Adicionar scores ao DataFrame
                    for key, value in sentiment_scores.items():
                        df.at[index, f'headline_{key}'] = value
                else:
                    # Preencher com zeros se não há headline
                    df.at[index, 'headline_rule_sentiment'] = 0.0
                    df.at[index, 'headline_textblob_sentiment'] = 0.0
                    df.at[index, 'headline_composite_sentiment'] = 0.0
            
            print("✅ Análise de headlines concluída")
        
        # 3. Criar features de sentimento combinadas
        print("🔄 Criando features de sentimento combinadas...")
        
        # Combinar todos os sentimentos
        all_sentiment_cols = [col for col in df.columns if 'sentiment' in col.lower()]
        if all_sentiment_cols:
            df['Overall_Sentiment'] = df[all_sentiment_cols].mean(axis=1)
            
            # Sentimento categórico
            df['Sentiment_Category'] = pd.cut(df['Overall_Sentiment'], 
                                            bins=[-1, -0.1, 0.1, 1], 
                                            labels=['Bearish', 'Neutral', 'Bullish'])
        
        # 4. Estatísticas de qualidade
        print("\n📈 ESTATÍSTICAS DE SENTIMENTO:")
        if 'Overall_Sentiment' in df.columns:
            sentiment_stats = df['Overall_Sentiment'].describe()
            print(f"   Média: {sentiment_stats['mean']:.3f}")
            print(f"   Desvio: {sentiment_stats['std']:.3f}")
            print(f"   Min/Max: {sentiment_stats['min']:.3f} / {sentiment_stats['max']:.3f}")
            
            # Distribuição
            if 'Sentiment_Category' in df.columns:
                sentiment_dist = df['Sentiment_Category'].value_counts()
                print(f"   Distribuição: {sentiment_dist.to_dict()}")
        
        # Contar features não-zero
        non_zero_sentiment = 0
        for col in all_sentiment_cols:
            non_zero_count = (df[col] != 0).sum()
            if non_zero_count > 0:
                non_zero_sentiment += 1
                print(f"   {col}: {non_zero_count}/{len(df)} valores não-zero")
        
        # 5. Salvar dados
        df.to_csv(output_file)
        
        print(f"\n✅✅✅ Análise completa!")
        print(f"📁 Dados salvos: {output_file}")
        print(f"📊 Features totais: {len(df.columns)}")
        print(f"📈 Features de sentimento: {len(all_sentiment_cols)}")
        
        # Mostrar amostra
        print("\n--- AMOSTRA DOS DADOS COM SENTIMENTO ---")
        sample_cols = ['Close', 'Overall_Sentiment', 'Market_Sentiment_Composite', 
                      'headline_composite_sentiment', 'Sentiment_Category']
        available_cols = [col for col in sample_cols if col in df.columns]
        print(df[available_cols].tail(5).to_string())
        
        return True

def main():
    """
    Função principal.
    """
    analyzer = ImprovedSentimentAnalyzer()
    
    # Verificar se arquivo de entrada existe
    input_file = "data/real_gold_data.csv"
    if not os.path.exists(input_file):
        print(f"❌ Arquivo {input_file} não encontrado!")
        print("➡️ Execute primeiro: python scripts/improved_data_collector.py")
        return False
    
    # Processar sentimento
    success = analyzer.process_sentiment_data(
        input_file=input_file,
        output_file="data/final_gold_data_with_sentiment.csv"
    )
    
    return success

if __name__ == "__main__":
    success = main()
    if success:
        print("\n🎉 Análise de sentimento concluída com sucesso!")
        print("➡️ Próximo passo: treinar modelo com os dados de qualidade")
    else:
        print("\n❌ Falha na análise de sentimento!") 