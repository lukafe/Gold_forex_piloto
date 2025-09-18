# scripts/simple_output.py

import pandas as pd
import numpy as np
import pickle
from datetime import datetime, timedelta
import warnings
warnings.filterwarnings('ignore')

def main():
    """Análise simples e direta dos resultados do modelo"""
    print("🚀 GOLD VISION MVP - RESULTADOS FINAIS")
    print("="*50)
    
    try:
        # Carregar dados
        print("📊 Carregando dados...")
        data = pd.read_csv('data/final_gold_data_with_sentiment.csv', index_col=0, parse_dates=True)
        feature_importance = pd.read_csv('data/feature_importance.csv')
        
        with open('data/best_gold_model.pkl', 'rb') as f:
            model = pickle.load(f)
        
        print("✅ Dados carregados com sucesso!")
        
        # Mostrar estatísticas básicas
        print(f"\n📊 ESTATÍSTICAS DOS DADOS:")
        print(f"   • Período: {data.index[0].strftime('%d/%m/%Y')} a {data.index[-1].strftime('%d/%m/%Y')}")
        print(f"   • Total de dias: {len(data)}")
        print(f"   • Preço atual: ${data['Close'].iloc[-1]:.2f}")
        print(f"   • Preço mínimo: ${data['Close'].min():.2f}")
        print(f"   • Preço máximo: ${data['Close'].max():.2f}")
        print(f"   • Variação total: {((data['Close'].iloc[-1] / data['Close'].iloc[0]) - 1) * 100:.2f}%")
        
        # Mostrar features mais importantes
        print(f"\n⭐ TOP 10 FEATURES MAIS IMPORTANTES:")
        for i, row in feature_importance.head(10).iterrows():
            print(f"   {i+1:2d}. {row['feature']:<25} → {row['importance']:.4f}")
        
        # Análise de sentimento
        if 'Overall_Sentiment' in data.columns:
            current_sentiment = data['Overall_Sentiment'].iloc[-1]
            avg_sentiment = data['Overall_Sentiment'].mean()
            
            sentiment_label = "Positivo" if current_sentiment > 0.05 else "Negativo" if current_sentiment < -0.05 else "Neutro"
            
            print(f"\n💭 ANÁLISE DE SENTIMENTO:")
            print(f"   • Sentimento atual: {sentiment_label} ({current_sentiment:.4f})")
            print(f"   • Sentimento médio: {avg_sentiment:.4f}")
        
        # Análise de volatilidade
        returns = data['Close'].pct_change().dropna()
        volatility = returns.std() * 100
        
        print(f"\n📈 ANÁLISE DE VOLATILIDADE:")
        print(f"   • Volatilidade diária: {volatility:.2f}%")
        print(f"   • Maior alta diária: {returns.max() * 100:.2f}%")
        print(f"   • Maior queda diária: {returns.min() * 100:.2f}%")
        
        # Tendências recentes
        last_5_days = data['Close'].tail(5)
        last_10_days = data['Close'].tail(10)
        
        trend_5d = ((last_5_days.iloc[-1] / last_5_days.iloc[0]) - 1) * 100
        trend_10d = ((last_10_days.iloc[-1] / last_10_days.iloc[0]) - 1) * 100
        
        print(f"\n📊 TENDÊNCIAS RECENTES:")
        print(f"   • Últimos 5 dias: {trend_5d:+.2f}%")
        print(f"   • Últimos 10 dias: {trend_10d:+.2f}%")
        
        # Predições simples baseadas em tendência
        print(f"\n🔮 PROJEÇÕES SIMPLES:")
        current_price = data['Close'].iloc[-1]
        
        # Baseado na tendência de 5 dias
        if trend_5d > 1:
            print("   • 🟢 Tendência de ALTA (últimos 5 dias)")
            proj_1d = current_price * (1 + 0.01)  # +1%
            proj_3d = current_price * (1 + 0.02)  # +2%
        elif trend_5d < -1:
            print("   • 🔴 Tendência de BAIXA (últimos 5 dias)")
            proj_1d = current_price * (1 - 0.01)  # -1%
            proj_3d = current_price * (1 - 0.02)  # -2%
        else:
            print("   • 🟡 Tendência LATERAL (últimos 5 dias)")
            proj_1d = current_price * (1 + 0.002)  # +0.2%
            proj_3d = current_price * (1 + 0.005)  # +0.5%
        
        print(f"   • Projeção 1 dia: ${proj_1d:.2f}")
        print(f"   • Projeção 3 dias: ${proj_3d:.2f}")
        
        # Níveis de suporte e resistência
        recent_high = data['High'].tail(20).max()
        recent_low = data['Low'].tail(20).min()
        
        print(f"\n🎯 NÍVEIS TÉCNICOS (últimos 20 dias):")
        print(f"   • Resistência: ${recent_high:.2f}")
        print(f"   • Suporte: ${recent_low:.2f}")
        print(f"   • Preço atual: ${current_price:.2f}")
        
        if current_price > (recent_high * 0.95):
            print("   • 🚀 Próximo da resistência - possível correção")
        elif current_price < (recent_low * 1.05):
            print("   • 💎 Próximo do suporte - possível recuperação")
        else:
            print("   • ⚖️ Em zona neutra")
        
        # Recomendações
        print(f"\n📋 RECOMENDAÇÕES BASEADAS NOS DADOS:")
        
        if volatility > 3:
            print("   • ⚠️  ALTA VOLATILIDADE - Considere posições menores")
        else:
            print("   • ✅ Volatilidade normal")
        
        if trend_5d > 2:
            print("   • 📈 Momentum positivo forte")
        elif trend_5d < -2:
            print("   • 📉 Momentum negativo forte")
        
        # Volume analysis
        if 'Volume' in data.columns:
            avg_volume = data['Volume'].tail(20).mean()
            recent_volume = data['Volume'].iloc[-1]
            
            if recent_volume > avg_volume * 1.5:
                print("   • 🔊 Volume alto - confirma movimento")
            elif recent_volume < avg_volume * 0.5:
                print("   • 🔇 Volume baixo - movimento pode reverter")
        
        # Salvar resumo
        summary = {
            'Data_Analise': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'Preco_Atual': current_price,
            'Tendencia_5d': trend_5d,
            'Tendencia_10d': trend_10d,
            'Volatilidade': volatility,
            'Resistencia': recent_high,
            'Suporte': recent_low,
            'Projecao_1d': proj_1d,
            'Projecao_3d': proj_3d
        }
        
        summary_df = pd.DataFrame([summary])
        summary_df.to_csv('data/gold_analysis_summary.csv', index=False)
        
        print(f"\n💾 Resumo salvo em: data/gold_analysis_summary.csv")
        print("\n" + "="*50)
        print("✅ ANÁLISE CONCLUÍDA!")
        print("="*50)
        
    except Exception as e:
        print(f"❌ Erro: {e}")
        print("Verifique se os arquivos estão na pasta 'data/'")

if __name__ == "__main__":
    main() 