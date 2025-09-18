# scripts/prediction_output_fixed.py

import pandas as pd
import numpy as np
import pickle
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from datetime import datetime, timedelta
import warnings
warnings.filterwarnings('ignore')

def load_model_and_data():
    """Carrega o modelo treinado e os dados"""
    print("🔄 Carregando modelo e dados...")
    
    try:
        # Carregar modelo
        with open('data/best_gold_model.pkl', 'rb') as f:
            model = pickle.load(f)
        
        # Carregar dados com sentimento
        data = pd.read_csv('data/final_gold_data_with_sentiment.csv', index_col=0, parse_dates=True)
        
        # Carregar importância das features
        feature_importance = pd.read_csv('data/feature_importance.csv')
        
        print("✅ Dados carregados com sucesso!")
        return model, data, feature_importance
        
    except Exception as e:
        print(f"❌ Erro ao carregar dados: {e}")
        return None, None, None

def create_missing_features(df):
    """Cria features que podem estar faltando"""
    print("🔧 Criando features necessárias...")
    
    # Features de preço
    if 'Price_Change_1d' not in df.columns:
        df['Price_Change_1d'] = df['Close'].pct_change()
    
    # Features de volume
    if 'Volume_Ratio' not in df.columns and 'Volume' in df.columns:
        df['Volume_Ratio'] = df['Volume'] / df['Volume'].rolling(20).mean()
    
    if 'Volume_Price_Trend' not in df.columns:
        df['Volume_Price_Trend'] = df['Volume'] * df['Price_Change_1d']
    
    # Features de médias móveis
    if 'High_20' not in df.columns:
        df['High_20'] = df['High'].rolling(20).mean()
    
    # Features de treasury
    if 'Treasury_10Y_SMA_5' not in df.columns and 'Treasury_10Y' in df.columns:
        df['Treasury_10Y_SMA_5'] = df['Treasury_10Y'].rolling(5).mean()
    
    # Features de USD
    if 'USD_Index_Change' not in df.columns and 'USD_Index' in df.columns:
        df['USD_Index_Change'] = df['USD_Index'].pct_change()
    
    # Features de volume lagged
    for lag in [1, 2, 5]:
        col_name = f'Volume_Lag_{lag}'
        if col_name not in df.columns and 'Volume' in df.columns:
            df[col_name] = df['Volume'].shift(lag)
    
    # Features de volatilidade
    if 'Volatility_20' not in df.columns:
        df['Volatility_20'] = df['Close'].rolling(20).std()
    
    # Features de RSI
    if 'RSI_Overbought' not in df.columns and 'RSI_14' in df.columns:
        df['RSI_Overbought'] = (df['RSI_14'] > 70).astype(int)
    
    # Features de sentimento
    sentiment_cols = [col for col in df.columns if 'sentiment' in col.lower()]
    if sentiment_cols:
        if 'Avg_Sentiment' not in df.columns:
            df['Avg_Sentiment'] = df[sentiment_cols].mean(axis=1)
        if 'Positive_Sentiment_Count' not in df.columns:
            df['Positive_Sentiment_Count'] = (df[sentiment_cols] > 0).sum(axis=1)
        if 'Negative_Sentiment_Count' not in df.columns:
            df['Negative_Sentiment_Count'] = (df[sentiment_cols] < 0).sum(axis=1)
        
        # Features de sentimento lagged
        for lag in [1, 2, 3, 5]:
            col_name = f'Avg_Sentiment_Lag_{lag}'
            if col_name not in df.columns and 'Avg_Sentiment' in df.columns:
                df[col_name] = df['Avg_Sentiment'].shift(lag)
    
    # Feature temporal
    if 'Month' not in df.columns:
        df['Month'] = df.index.month
    
    return df

def prepare_features(data, feature_importance):
    """Prepara as features para predição usando as mesmas features do modelo treinado"""
    # Criar features que podem estar faltando
    data = create_missing_features(data)
    
    # Usar apenas as features que foram usadas no treinamento
    model_features = feature_importance['feature'].tolist()
    
    # Verificar quais features estão disponíveis nos dados
    available_features = []
    missing_features = []
    
    for feature in model_features:
        if feature in data.columns:
            available_features.append(feature)
        else:
            missing_features.append(feature)
    
    if missing_features:
        print(f"⚠️ Features ainda faltando: {missing_features}")
        # Preencher com zeros as features faltantes
        for feature in missing_features:
            data[feature] = 0
            available_features.append(feature)
    
    print(f"✅ Features preparadas: {len(available_features)}")
    
    # Selecionar apenas as features do modelo na ordem correta
    X = data[model_features].fillna(0)
    
    return X, model_features

def make_predictions(model, X, data):
    """Faz predições para os próximos dias"""
    print("📈 Gerando predições...")
    
    # Predições para dados históricos (probabilidades)
    historical_predictions = model.predict_proba(X)[:, 1]  # Probabilidade de subida
    
    # Converter probabilidades para preços estimados
    current_prices = data['Close'].values
    predicted_changes = (historical_predictions - 0.5) * 0.02  # Assumir mudança máxima de 2%
    historical_price_predictions = current_prices * (1 + predicted_changes)
    
    # Predições futuras (próximos 5 dias)
    future_predictions = []
    last_features = X.iloc[-1:].copy()
    last_price = data['Close'].iloc[-1]
    
    for i in range(5):
        pred_prob = model.predict_proba(last_features)[0, 1]
        pred_change = (pred_prob - 0.5) * 0.02
        pred_price = last_price * (1 + pred_change)
        future_predictions.append(pred_price)
        
        # Atualizar features para próxima predição
        if 'Price_Change_1d' in last_features.columns:
            last_features.iloc[0, last_features.columns.get_loc('Price_Change_1d')] = pred_change
        
        last_price = pred_price
    
    return historical_price_predictions, future_predictions

def calculate_metrics(actual_prices, predictions):
    """Calcula métricas de performance"""
    # Remover valores NaN
    mask = ~(np.isnan(actual_prices) | np.isnan(predictions))
    actual_clean = actual_prices[mask]
    pred_clean = predictions[mask]
    
    if len(actual_clean) == 0:
        return {}
    
    mae = np.mean(np.abs(actual_clean - pred_clean))
    mse = np.mean((actual_clean - pred_clean) ** 2)
    rmse = np.sqrt(mse)
    mape = np.mean(np.abs((actual_clean - pred_clean) / actual_clean)) * 100
    
    return {
        'MAE': mae,
        'MSE': mse, 
        'RMSE': rmse,
        'MAPE': mape
    }

def create_visualization(data, historical_predictions, future_predictions, feature_importance):
    """Cria visualização interativa dos resultados"""
    print("📊 Criando visualizações...")
    
    # Criar subplots
    fig = make_subplots(
        rows=3, cols=2,
        subplot_titles=('Preço do Ouro - Histórico vs Predições', 'Predições Futuras',
                       'Top 10 Features Mais Importantes', 'Distribuição de Erros',
                       'Sentimento de Mercado', 'Volume vs Preço'),
        specs=[[{"colspan": 2}, None],
               [{"type": "bar"}, {"type": "histogram"}],
               [{"type": "scatter"}, {"type": "scatter"}]],
        vertical_spacing=0.12,
        horizontal_spacing=0.1
    )
    
    # 1. Gráfico principal - Preço histórico vs predições
    fig.add_trace(go.Scatter(
        x=data.index,
        y=data['Close'],
        mode='lines',
        name='Preço Real',
        line=dict(color='gold', width=2)
    ), row=1, col=1)
    
    fig.add_trace(go.Scatter(
        x=data.index,
        y=historical_predictions,
        mode='lines',
        name='Predições Históricas',
        line=dict(color='blue', width=1, dash='dot')
    ), row=1, col=1)
    
    # Predições futuras
    future_dates = pd.date_range(start=data.index[-1] + timedelta(days=1), periods=5, freq='D')
    fig.add_trace(go.Scatter(
        x=future_dates,
        y=future_predictions,
        mode='lines+markers',
        name='Predições Futuras',
        line=dict(color='red', width=2),
        marker=dict(size=8)
    ), row=1, col=1)
    
    # 2. Top features importantes
    top_features = feature_importance.head(10)
    fig.add_trace(go.Bar(
        x=top_features['importance'],
        y=top_features['feature'],
        orientation='h',
        name='Importância',
        marker_color='lightblue'
    ), row=2, col=1)
    
    # 3. Distribuição de erros
    errors = data['Close'].values - historical_predictions
    fig.add_trace(go.Histogram(
        x=errors,
        nbinsx=20,
        name='Erros',
        marker_color='orange'
    ), row=2, col=2)
    
    # 4. Sentimento de mercado
    if 'Overall_Sentiment' in data.columns:
        fig.add_trace(go.Scatter(
            x=data.index,
            y=data['Overall_Sentiment'],
            mode='lines',
            name='Sentimento',
            line=dict(color='green')
        ), row=3, col=1)
    
    # 5. Volume vs Preço
    fig.add_trace(go.Scatter(
        x=data['Volume'],
        y=data['Close'],
        mode='markers',
        name='Volume vs Preço',
        marker=dict(color=data['Close'], colorscale='Viridis', size=6)
    ), row=3, col=2)
    
    # Layout
    fig.update_layout(
        title_text="🏆 GOLD VISION MVP - Resultados Finais",
        title_x=0.5,
        height=1000,
        showlegend=True,
        template="plotly_white"
    )
    
    return fig

def print_summary_report(data, metrics, future_predictions, feature_importance):
    """Imprime relatório resumido"""
    print("\n" + "="*60)
    print("🏆 GOLD VISION MVP - RELATÓRIO FINAL")
    print("="*60)
    
    print(f"\n📊 DADOS PROCESSADOS:")
    print(f"   • Período: {data.index[0].strftime('%Y-%m-%d')} a {data.index[-1].strftime('%Y-%m-%d')}")
    print(f"   • Total de dias: {len(data)}")
    print(f"   • Preço atual: ${data['Close'].iloc[-1]:.2f}")
    print(f"   • Preço mínimo: ${data['Close'].min():.2f}")
    print(f"   • Preço máximo: ${data['Close'].max():.2f}")
    
    print(f"\n📈 MÉTRICAS DO MODELO:")
    if metrics:
        print(f"   • MAE (Erro Médio Absoluto): ${metrics['MAE']:.2f}")
        print(f"   • RMSE (Raiz do Erro Quadrático): ${metrics['RMSE']:.2f}")
        print(f"   • MAPE (Erro Percentual): {metrics['MAPE']:.2f}%")
    
    print(f"\n🔮 PREDIÇÕES FUTURAS (próximos 5 dias):")
    future_dates = pd.date_range(start=data.index[-1] + timedelta(days=1), periods=5, freq='D')
    for i, (date, price) in enumerate(zip(future_dates, future_predictions)):
        trend = "📈" if i == 0 or price > future_predictions[i-1] else "📉"
        change = ((price - data['Close'].iloc[-1]) / data['Close'].iloc[-1]) * 100
        print(f"   • {date.strftime('%Y-%m-%d')}: ${price:.2f} ({change:+.2f}%) {trend}")
    
    print(f"\n⭐ TOP 5 FEATURES MAIS IMPORTANTES:")
    for i, row in feature_importance.head(5).iterrows():
        print(f"   • {row['feature']}: {row['importance']:.4f}")
    
    current_sentiment = data['Overall_Sentiment'].iloc[-1] if 'Overall_Sentiment' in data.columns else 0
    sentiment_label = "Positivo" if current_sentiment > 0.05 else "Negativo" if current_sentiment < -0.05 else "Neutro"
    
    print(f"\n💭 ANÁLISE DE SENTIMENTO:")
    print(f"   • Sentimento atual: {sentiment_label} ({current_sentiment:.4f})")
    
    print(f"\n📋 RECOMENDAÇÕES:")
    if future_predictions[0] > data['Close'].iloc[-1]:
        print("   • 🟢 Tendência de ALTA prevista para amanhã")
    else:
        print("   • 🔴 Tendência de BAIXA prevista para amanhã")
    
    volatility = data['Close'].pct_change().std() * 100
    if volatility > 2:
        print("   • ⚠️  Alta volatilidade detectada - cuidado com o risco")
    else:
        print("   • ✅ Volatilidade moderada")
    
    print("\n" + "="*60)

def main():
    """Função principal"""
    print("🚀 INICIANDO ANÁLISE FINAL DO GOLD VISION MVP...")
    print("="*60)
    
    # Carregar dados
    model, data, feature_importance = load_model_and_data()
    if model is None:
        return
    
    # Preparar features
    X, feature_cols = prepare_features(data, feature_importance)
    
    # Fazer predições
    historical_predictions, future_predictions = make_predictions(model, X, data)
    
    # Calcular métricas
    metrics = calculate_metrics(data['Close'].values, historical_predictions)
    
    # Criar visualização
    fig = create_visualization(data, historical_predictions, future_predictions, feature_importance)
    
    # Mostrar relatório
    print_summary_report(data, metrics, future_predictions, feature_importance)
    
    # Salvar resultados
    results_df = pd.DataFrame({
        'Date': data.index,
        'Actual_Price': data['Close'],
        'Predicted_Price': historical_predictions,
        'Error': data['Close'].values - historical_predictions
    })
    results_df.to_csv('data/prediction_results.csv')
    
    print(f"\n💾 Resultados salvos em: data/prediction_results.csv")
    print("🌐 Abrindo visualização interativa...")
    
    # Mostrar gráfico
    fig.show()
    
    print("\n✅ Análise concluída com sucesso!")

if __name__ == "__main__":
    main() 