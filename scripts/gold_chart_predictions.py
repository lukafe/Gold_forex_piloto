# scripts/gold_chart_predictions.py

import pandas as pd
import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import plotly.express as px
from datetime import datetime, timedelta
import warnings
warnings.filterwarnings('ignore')

def load_data():
    """Carrega os dados necessários"""
    print("📊 Carregando dados para visualização...")
    
    try:
        # Carregar dados principais
        data = pd.read_csv('data/final_gold_data_with_sentiment.csv', index_col=0, parse_dates=True)
        feature_importance = pd.read_csv('data/feature_importance.csv')
        
        print("✅ Dados carregados com sucesso!")
        return data, feature_importance
        
    except Exception as e:
        print(f"❌ Erro ao carregar dados: {e}")
        return None, None

def calculate_predictions(data):
    """Calcula predições para 1 e 5 dias baseadas em tendências"""
    print("🔮 Calculando predições...")
    
    current_price = data['Close'].iloc[-1]
    
    # Análise de tendências
    returns_1d = data['Close'].pct_change()
    returns_5d = data['Close'].pct_change(5)
    
    # Volatilidade
    volatility_1d = returns_1d.std()
    volatility_5d = returns_5d.std()
    
    # Tendência recente (últimos 10 dias)
    recent_trend = data['Close'].tail(10).pct_change().mean()
    
    # Predições baseadas em análise técnica
    # 1 dia
    pred_1d_base = current_price * (1 + recent_trend)
    pred_1d_high = pred_1d_base * (1 + volatility_1d)
    pred_1d_low = pred_1d_base * (1 - volatility_1d)
    
    # 5 dias
    pred_5d_base = current_price * (1 + recent_trend * 5)
    pred_5d_high = pred_5d_base * (1 + volatility_5d)
    pred_5d_low = pred_5d_base * (1 - volatility_5d)
    
    # Cenários (conservador, moderado, otimista)
    scenarios_1d = {
        'Conservador': current_price * 0.995,  # -0.5%
        'Base': pred_1d_base,
        'Otimista': current_price * 1.015     # +1.5%
    }
    
    scenarios_5d = {
        'Conservador': current_price * 0.98,   # -2%
        'Base': pred_5d_base,
        'Otimista': current_price * 1.05      # +5%
    }
    
    return {
        'current_price': current_price,
        'pred_1d': {'base': pred_1d_base, 'high': pred_1d_high, 'low': pred_1d_low},
        'pred_5d': {'base': pred_5d_base, 'high': pred_5d_high, 'low': pred_5d_low},
        'scenarios_1d': scenarios_1d,
        'scenarios_5d': scenarios_5d,
        'volatility_1d': volatility_1d,
        'volatility_5d': volatility_5d
    }

def create_main_chart(data, predictions):
    """Cria o gráfico principal com histórico e predições"""
    
    # Últimos 30 dias para contexto
    recent_data = data.tail(30)
    
    # Datas futuras
    last_date = data.index[-1]
    date_1d = last_date + timedelta(days=1)
    date_5d = last_date + timedelta(days=5)
    
    # Criar subplot principal
    fig = make_subplots(
        rows=3, cols=2,
        subplot_titles=(
            'Preço do Ouro - Histórico e Predições',
            'Cenários de Predição',
            'Volatilidade e Risco',
            'Features Mais Importantes',
            'Volume vs Preço',
            'Análise de Sentimento'
        ),
        specs=[
            [{"colspan": 2}, None],
            [{"type": "bar"}, {"type": "bar"}],
            [{"type": "scatter"}, {"type": "scatter"}]
        ],
        vertical_spacing=0.08,
        horizontal_spacing=0.1
    )
    
    # 1. Gráfico principal - Histórico
    fig.add_trace(go.Candlestick(
        x=recent_data.index,
        open=recent_data['Open'],
        high=recent_data['High'],
        low=recent_data['Low'],
        close=recent_data['Close'],
        name="Preço Histórico",
        increasing_line_color='green',
        decreasing_line_color='red'
    ), row=1, col=1)
    
    # Predições 1 dia
    fig.add_trace(go.Scatter(
        x=[last_date, date_1d],
        y=[predictions['current_price'], predictions['pred_1d']['base']],
        mode='lines+markers',
        name='Predição 1 Dia',
        line=dict(color='blue', width=3, dash='dash'),
        marker=dict(size=10, color='blue')
    ), row=1, col=1)
    
    # Predições 5 dias
    fig.add_trace(go.Scatter(
        x=[last_date, date_5d],
        y=[predictions['current_price'], predictions['pred_5d']['base']],
        mode='lines+markers',
        name='Predição 5 Dias',
        line=dict(color='purple', width=3, dash='dot'),
        marker=dict(size=10, color='purple')
    ), row=1, col=1)
    
    # Área de incerteza para 1 dia
    fig.add_trace(go.Scatter(
        x=[date_1d, date_1d, date_1d],
        y=[predictions['pred_1d']['low'], predictions['pred_1d']['base'], predictions['pred_1d']['high']],
        mode='markers',
        name='Faixa 1 Dia',
        marker=dict(size=[8, 12, 8], color=['lightblue', 'blue', 'lightblue']),
        showlegend=False
    ), row=1, col=1)
    
    # Área de incerteza para 5 dias
    fig.add_trace(go.Scatter(
        x=[date_5d, date_5d, date_5d],
        y=[predictions['pred_5d']['low'], predictions['pred_5d']['base'], predictions['pred_5d']['high']],
        mode='markers',
        name='Faixa 5 Dias',
        marker=dict(size=[8, 12, 8], color=['plum', 'purple', 'plum']),
        showlegend=False
    ), row=1, col=1)
    
    return fig

def create_scenarios_chart(predictions):
    """Cria gráfico de cenários"""
    
    scenarios = ['Conservador', 'Base', 'Otimista']
    values_1d = [predictions['scenarios_1d'][s] for s in scenarios]
    values_5d = [predictions['scenarios_5d'][s] for s in scenarios]
    
    fig = go.Figure()
    
    fig.add_trace(go.Bar(
        name='1 Dia',
        x=scenarios,
        y=values_1d,
        marker_color=['red', 'orange', 'green'],
        text=[f'${v:.0f}' for v in values_1d],
        textposition='auto'
    ))
    
    fig.add_trace(go.Bar(
        name='5 Dias',
        x=scenarios,
        y=values_5d,
        marker_color=['darkred', 'darkorange', 'darkgreen'],
        text=[f'${v:.0f}' for v in values_5d],
        textposition='auto'
    ))
    
    fig.update_layout(
        title='Cenários de Predição - 1 vs 5 Dias',
        xaxis_title='Cenário',
        yaxis_title='Preço Previsto ($)',
        barmode='group'
    )
    
    return fig

def create_comprehensive_dashboard(data, feature_importance):
    """Cria dashboard completo"""
    print("📈 Criando dashboard completo...")
    
    predictions = calculate_predictions(data)
    
    # Criar figura principal com subplots
    fig = make_subplots(
        rows=4, cols=2,
        subplot_titles=(
            'Preço do Ouro - Últimos 30 Dias + Predições',
            'Predições: 1 Dia vs 5 Dias',
            'Cenários Conservador vs Otimista',
            'Top 8 Features Mais Importantes',
            'Análise de Volatilidade',
            'Distribuição de Retornos',
            'Volume vs Preço (Últimos 30 dias)',
            'Tendência de Sentimento'
        ),
        specs=[
            [{"colspan": 2}, None],
            [{"type": "bar"}, {"type": "bar"}],
            [{"type": "bar"}, {"type": "histogram"}],
            [{"type": "scatter"}, {"type": "scatter"}]
        ],
        vertical_spacing=0.06,
        horizontal_spacing=0.1
    )
    
    # 1. Gráfico principal com predições
    recent_data = data.tail(30)
    last_date = data.index[-1]
    
    # Preço histórico (linha)
    fig.add_trace(go.Scatter(
        x=recent_data.index,
        y=recent_data['Close'],
        mode='lines',
        name='Preço Histórico',
        line=dict(color='gold', width=3)
    ), row=1, col=1)
    
    # Predições futuras
    future_dates = pd.date_range(start=last_date + timedelta(days=1), periods=5, freq='D')
    
    # Criar predições para cada dia
    pred_values = []
    current = predictions['current_price']
    daily_change = (predictions['pred_5d']['base'] / current) ** (1/5) - 1
    
    for i in range(5):
        pred_values.append(current * (1 + daily_change) ** (i + 1))
    
    fig.add_trace(go.Scatter(
        x=future_dates,
        y=pred_values,
        mode='lines+markers',
        name='Predições 5 Dias',
        line=dict(color='red', width=3, dash='dash'),
        marker=dict(size=8, color='red')
    ), row=1, col=1)
    
    # Destacar predição de 1 dia
    fig.add_trace(go.Scatter(
        x=[future_dates[0]],
        y=[pred_values[0]],
        mode='markers',
        name='Predição 1 Dia',
        marker=dict(size=15, color='blue', symbol='star')
    ), row=1, col=1)
    
    # 2. Comparação 1 dia vs 5 dias
    comparison_data = {
        'Período': ['1 Dia', '5 Dias'],
        'Predição': [pred_values[0], pred_values[4]],
        'Variação (%)': [
            ((pred_values[0] / current) - 1) * 100,
            ((pred_values[4] / current) - 1) * 100
        ]
    }
    
    fig.add_trace(go.Bar(
        x=comparison_data['Período'],
        y=comparison_data['Predição'],
        name='Preço Previsto',
        text=[f'${v:.0f}' for v in comparison_data['Predição']],
        textposition='auto',
        marker_color=['blue', 'purple']
    ), row=2, col=1)
    
    # 3. Cenários
    scenarios = ['Conservador', 'Base', 'Otimista']
    scenario_1d = [predictions['scenarios_1d'][s] for s in scenarios]
    scenario_5d = [predictions['scenarios_5d'][s] for s in scenarios]
    
    fig.add_trace(go.Bar(
        x=scenarios,
        y=scenario_1d,
        name='1 Dia',
        marker_color=['red', 'orange', 'green'],
        text=[f'${v:.0f}' for v in scenario_1d],
        textposition='auto'
    ), row=2, col=2)
    
    # 4. Top features
    top_features = feature_importance.head(8)
    fig.add_trace(go.Bar(
        x=top_features['importance'],
        y=top_features['feature'],
        orientation='h',
        name='Importância',
        marker_color='lightblue'
    ), row=3, col=1)
    
    # 5. Distribuição de retornos
    returns = data['Close'].pct_change().dropna() * 100
    fig.add_trace(go.Histogram(
        x=returns,
        nbinsx=20,
        name='Retornos Diários (%)',
        marker_color='orange'
    ), row=3, col=2)
    
    # 6. Volume vs Preço
    recent_30 = data.tail(30)
    fig.add_trace(go.Scatter(
        x=recent_30['Volume'],
        y=recent_30['Close'],
        mode='markers',
        name='Volume vs Preço',
        marker=dict(
            size=8,
            color=recent_30['Close'],
            colorscale='Viridis',
            showscale=True
        )
    ), row=4, col=1)
    
    # 7. Sentimento
    if 'Overall_Sentiment' in data.columns:
        sentiment_recent = data['Overall_Sentiment'].tail(30)
        fig.add_trace(go.Scatter(
            x=sentiment_recent.index,
            y=sentiment_recent,
            mode='lines',
            name='Sentimento',
            line=dict(color='green', width=2)
        ), row=4, col=2)
    
    # Layout
    fig.update_layout(
        title_text="🏆 GOLD VISION MVP - Dashboard de Predições",
        title_x=0.5,
        height=1200,
        showlegend=True,
        template="plotly_white"
    )
    
    # Adicionar anotações com valores-chave
    current_price = predictions['current_price']
    pred_1d = pred_values[0]
    pred_5d = pred_values[4]
    
    fig.add_annotation(
        x=0.02, y=0.98,
        xref="paper", yref="paper",
        text=f"<b>Preço Atual: ${current_price:.2f}</b><br>"
             f"<b>Predição 1 Dia: ${pred_1d:.2f}</b> ({((pred_1d/current_price-1)*100):+.2f}%)<br>"
             f"<b>Predição 5 Dias: ${pred_5d:.2f}</b> ({((pred_5d/current_price-1)*100):+.2f}%)",
        showarrow=False,
        font=dict(size=12, color="black"),
        align="left",
        bgcolor="rgba(255,255,255,0.8)",
        bordercolor="black",
        borderwidth=1
    )
    
    return fig, predictions

def print_predictions_summary(predictions):
    """Imprime resumo das predições"""
    current = predictions['current_price']
    pred_1d = predictions['pred_1d']['base']
    pred_5d = predictions['pred_5d']['base']
    
    print("\n" + "="*60)
    print("🎯 RESUMO DAS PREDIÇÕES")
    print("="*60)
    
    print(f"\n📊 PREÇO ATUAL: ${current:.2f}")
    
    print(f"\n🔮 PREDIÇÕES:")
    print(f"   • 1 Dia:  ${pred_1d:.2f} ({((pred_1d/current-1)*100):+.2f}%)")
    print(f"   • 5 Dias: ${pred_5d:.2f} ({((pred_5d/current-1)*100):+.2f}%)")
    
    print(f"\n📈 CENÁRIOS 1 DIA:")
    for scenario, value in predictions['scenarios_1d'].items():
        change = ((value/current-1)*100)
        print(f"   • {scenario:<12}: ${value:.2f} ({change:+.2f}%)")
    
    print(f"\n📈 CENÁRIOS 5 DIAS:")
    for scenario, value in predictions['scenarios_5d'].items():
        change = ((value/current-1)*100)
        print(f"   • {scenario:<12}: ${value:.2f} ({change:+.2f}%)")
    
    print(f"\n⚠️  RISCO/VOLATILIDADE:")
    print(f"   • Volatilidade 1 dia: ±{predictions['volatility_1d']*100:.2f}%")
    print(f"   • Volatilidade 5 dias: ±{predictions['volatility_5d']*100:.2f}%")
    
    print("\n" + "="*60)

def main():
    """Função principal"""
    print("🚀 CRIANDO GRÁFICOS DE PREDIÇÃO DO OURO...")
    print("="*50)
    
    # Carregar dados
    data, feature_importance = load_data()
    if data is None:
        return
    
    # Criar dashboard completo
    fig, predictions = create_comprehensive_dashboard(data, feature_importance)
    
    # Mostrar resumo
    print_predictions_summary(predictions)
    
    # Salvar gráfico
    fig.write_html('data/gold_predictions_dashboard.html')
    print(f"\n💾 Dashboard salvo em: data/gold_predictions_dashboard.html")
    
    # Mostrar gráfico
    print("🌐 Abrindo dashboard interativo...")
    fig.show()
    
    print("\n✅ Gráficos criados com sucesso!")

if __name__ == "__main__":
    main() 