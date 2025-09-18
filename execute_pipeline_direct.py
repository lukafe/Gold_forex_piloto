#!/usr/bin/env python3
"""
Execução direta do pipeline Gold Vision MVP
"""

import os
import sys
from datetime import datetime

def step1_data_collection():
    """Executa a coleta de dados"""
    print("🚀 PASSO 1: COLETA DE DADOS APRIMORADA")
    print("="*50)
    
    try:
        # Importar e executar o data collector
        sys.path.insert(0, 'scripts')
        
        # Código do improved_data_collector.py
        import warnings
        import time
        from typing import Optional, Dict, List
        import json
        from datetime import datetime, timedelta
        warnings.filterwarnings('ignore')

        import pandas as pd
        import yfinance as yf
        import numpy as np
        import requests
        from unidecode import unidecode
        import feedparser
        
        # Executar a classe ImprovedGoldDataCollector
        from improved_data_collector import ImprovedGoldDataCollector
        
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
            
            print("\n✅ PASSO 1 CONCLUÍDO!")
            return True
        else:
            print("\n❌ PASSO 1 FALHOU!")
            return False
            
    except Exception as e:
        print(f"❌ Erro no Passo 1: {e}")
        import traceback
        traceback.print_exc()
        return False

def step2_sentiment_analysis():
    """Executa a análise de sentimento"""
    print("\n🚀 PASSO 2: ANÁLISE DE SENTIMENTO APRIMORADA")
    print("="*50)
    
    try:
        # Importar e executar o sentiment analyzer
        from improved_sentiment_analyzer import ImprovedSentimentAnalyzer
        
        analyzer = ImprovedSentimentAnalyzer()
        
        # Verificar se arquivo de entrada existe
        input_file = "data/real_gold_data.csv"
        if not os.path.exists(input_file):
            print(f"❌ Arquivo {input_file} não encontrado!")
            return False
        
        # Processar sentimento
        success = analyzer.process_sentiment_data(
            input_file=input_file,
            output_file="data/final_gold_data_with_sentiment.csv"
        )
        
        if success:
            print("\n✅ PASSO 2 CONCLUÍDO!")
            return True
        else:
            print("\n❌ PASSO 2 FALHOU!")
            return False
            
    except Exception as e:
        print(f"❌ Erro no Passo 2: {e}")
        import traceback
        traceback.print_exc()
        return False

def step3_model_training():
    """Executa o treinamento do modelo"""
    print("\n🚀 PASSO 3: TREINAMENTO DO MODELO")
    print("="*50)
    
    try:
        # Verificar se arquivo existe
        input_file = "data/final_gold_data_with_sentiment.csv"
        if not os.path.exists(input_file):
            print(f"❌ Arquivo {input_file} não encontrado!")
            return False
        
        # Executar código do model trainer
        import pandas as pd
        import numpy as np
        from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
        from sklearn.model_selection import train_test_split, GridSearchCV
        from sklearn.metrics import mean_squared_error, r2_score, mean_absolute_error
        from sklearn.preprocessing import StandardScaler
        import joblib
        import warnings
        warnings.filterwarnings('ignore')
        
        print("📊 Carregando dados...")
        df = pd.read_csv(input_file, index_col=0, parse_dates=True)
        print(f"✅ Dados carregados: {len(df)} linhas, {len(df.columns)} colunas")
        
        # Preparar features
        feature_cols = [col for col in df.columns if col not in ['Close', 'Open', 'High', 'Low', 'Volume', 'Dividends', 'Stock Splits', 'headline', 'Sentiment_Category']]
        
        X = df[feature_cols].fillna(0)
        y = df['Close']
        
        print(f"📈 Features selecionadas: {len(feature_cols)}")
        
        # Dividir dados
        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, shuffle=False)
        
        print(f"🔄 Treinamento: {len(X_train)} amostras")
        print(f"🔄 Teste: {len(X_test)} amostras")
        
        # Treinar modelo
        print("🤖 Treinando Random Forest...")
        rf_model = RandomForestRegressor(
            n_estimators=100,
            max_depth=10,
            min_samples_split=5,
            min_samples_leaf=2,
            random_state=42,
            n_jobs=-1
        )
        
        rf_model.fit(X_train, y_train)
        
        # Avaliar modelo
        y_pred = rf_model.predict(X_test)
        
        mse = mean_squared_error(y_test, y_pred)
        rmse = np.sqrt(mse)
        mae = mean_absolute_error(y_test, y_pred)
        r2 = r2_score(y_test, y_pred)
        
        print(f"\n📊 MÉTRICAS DO MODELO:")
        print(f"   RMSE: ${rmse:.2f}")
        print(f"   MAE: ${mae:.2f}")
        print(f"   R²: {r2:.4f}")
        
        # Salvar modelo
        joblib.dump(rf_model, 'data/best_gold_model.pkl')
        print("✅ Modelo salvo: data/best_gold_model.pkl")
        
        # Importância das features
        feature_importance = pd.DataFrame({
            'feature': feature_cols,
            'importance': rf_model.feature_importances_
        }).sort_values('importance', ascending=False)
        
        feature_importance.to_csv('data/feature_importance.csv', index=False)
        print("✅ Importância salva: data/feature_importance.csv")
        
        print(f"\n📈 TOP 10 FEATURES MAIS IMPORTANTES:")
        for idx, row in feature_importance.head(10).iterrows():
            print(f"   {row['feature']}: {row['importance']:.4f}")
        
        print("\n✅ PASSO 3 CONCLUÍDO!")
        return True
        
    except Exception as e:
        print(f"❌ Erro no Passo 3: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """Executa o pipeline completo"""
    print("🌟 GOLD VISION MVP - PIPELINE COMPLETO")
    print(f"📅 {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("="*60)
    
    # Executar passos
    steps = [
        ("Coleta de Dados", step1_data_collection),
        ("Análise de Sentimento", step2_sentiment_analysis), 
        ("Treinamento do Modelo", step3_model_training)
    ]
    
    results = []
    
    for step_name, step_func in steps:
        print(f"\n🔄 Iniciando: {step_name}")
        success = step_func()
        results.append(success)
        
        if not success:
            print(f"\n🛑 PIPELINE INTERROMPIDO em: {step_name}")
            break
        
        print(f"✅ {step_name} concluído!")
    
    # Relatório final
    print(f"\n{'='*60}")
    print("📊 RELATÓRIO FINAL DO PIPELINE")
    print('='*60)
    
    for i, (step_name, _) in enumerate(steps):
        if i < len(results):
            status = "✅ SUCESSO" if results[i] else "❌ FALHA"
            print(f"{status} - {step_name}")
        else:
            print(f"⏭️ PULADO - {step_name}")
    
    # Verificar arquivos gerados
    print(f"\n📁 ARQUIVOS GERADOS:")
    expected_files = [
        "data/real_gold_data.csv",
        "data/final_gold_data_with_sentiment.csv",
        "data/best_gold_model.pkl",
        "data/feature_importance.csv"
    ]
    
    for file_path in expected_files:
        if os.path.exists(file_path):
            size = os.path.getsize(file_path) / 1024  # KB
            print(f"✅ {file_path} ({size:.1f} KB)")
        else:
            print(f"❌ {file_path} - NÃO ENCONTRADO")
    
    # Resultado final
    if all(results) and len(results) == len(steps):
        print(f"\n🎉 PIPELINE CONCLUÍDO COM SUCESSO!")
        print("🏆 GOLD VISION MVP PRONTO PARA USO!")
        return True
    else:
        print(f"\n⚠️ PIPELINE CONCLUÍDO COM PROBLEMAS")
        print("🔧 Verifique os logs acima para detalhes")
        return False

if __name__ == "__main__":
    try:
        success = main()
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n\n⛔ Pipeline interrompido pelo usuário")
        sys.exit(1)
    except Exception as e:
        print(f"\n💥 Erro inesperado no pipeline: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1) 