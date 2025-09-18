#!/usr/bin/env python3
# scripts/advanced_model_trainer.py

import pandas as pd
import numpy as np
import xgboost as xgb
from sklearn.model_selection import train_test_split, TimeSeriesSplit, GridSearchCV
from sklearn.metrics import accuracy_score, classification_report, roc_auc_score, confusion_matrix
from sklearn.ensemble import RandomForestClassifier, VotingClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.feature_selection import SelectKBest, f_classif
import warnings
warnings.filterwarnings('ignore')

def advanced_feature_engineering(df):
    """
    Engenharia de features avançada para melhorar a performance do modelo.
    """
    print("🔧 Aplicando engenharia de features avançada...")
    
    # 1. Features de preço
    df['Price_Change'] = df['Close'].pct_change()
    df['Price_Change_2d'] = df['Close'].pct_change(2)
    df['Price_Change_5d'] = df['Close'].pct_change(5)
    
    # 2. Features de volatilidade
    df['High_Low_Ratio'] = df['High'] / df['Low']
    df['Open_Close_Ratio'] = df['Open'] / df['Close']
    
    # 3. Features de volume
    df['Volume_Price_Trend'] = df['Volume'] * df['Price_Change']
    df['Volume_MA_Ratio'] = df['Volume'] / df['Volume'].rolling(10).mean()
    
    # 4. Features de momentum
    df['Price_Position'] = (df['Close'] - df['Low']) / (df['High'] - df['Low'])
    
    # 5. Features de médias móveis cruzadas
    df['SMA_5_20_Ratio'] = df['SMA_5'] / df['SMA_20']
    df['SMA_20_50_Ratio'] = df['SMA_20'] / df['SMA_50']
    
    # 6. Features de indicadores técnicos
    df['MACD_Signal_Diff'] = df['MACD'] - df['MACD_Signal']
    df['RSI_Overbought'] = (df['RSI_14'] > 70).astype(int)
    df['RSI_Oversold'] = (df['RSI_14'] < 30).astype(int)
    
    # 7. Features de correlação com macro
    if 'USD_Index' in df.columns:
        df['Gold_USD_Correlation'] = df['Close'].rolling(20).corr(df['USD_Index'])
    
    if 'VIX' in df.columns:
        df['Gold_VIX_Correlation'] = df['Close'].rolling(20).corr(df['VIX'])
    
    # 8. Features de sentimento agregado
    sentiment_cols = [col for col in df.columns if 'sentiment' in col]
    if sentiment_cols:
        df['Avg_Sentiment'] = df[sentiment_cols].mean(axis=1)
        df['Sentiment_Volatility'] = df[sentiment_cols].std(axis=1).fillna(0)
        df['Positive_Sentiment_Count'] = (df[sentiment_cols] > 0).sum(axis=1)
        df['Negative_Sentiment_Count'] = (df[sentiment_cols] < 0).sum(axis=1)
    
    # 9. Features temporais
    df['Day_of_Week'] = df.index.dayofweek
    df['Month'] = df.index.month
    df['Is_Month_End'] = (df.index.day > 25).astype(int)
    
    # 10. Features lagged (valores passados)
    for lag in [1, 2, 3, 5]:
        df[f'Close_Lag_{lag}'] = df['Close'].shift(lag)
        df[f'Volume_Lag_{lag}'] = df['Volume'].shift(lag)
        if sentiment_cols:
            df[f'Avg_Sentiment_Lag_{lag}'] = df['Avg_Sentiment'].shift(lag)
    
    print(f"✅ Features criadas. Total de colunas: {len(df.columns)}")
    return df

def create_multiple_targets(df):
    """
    Cria múltiplos targets para diferentes horizontes de previsão.
    """
    print("🎯 Criando múltiplos targets...")
    
    # Target 1: Direção do próximo dia (principal)
    df['Target_1d'] = (df['Close'].shift(-1) > df['Close']).astype(int)
    
    # Target 2: Direção em 3 dias
    df['Target_3d'] = (df['Close'].shift(-3) > df['Close']).astype(int)
    
    # Target 3: Direção em 5 dias
    df['Target_5d'] = (df['Close'].shift(-5) > df['Close']).astype(int)
    
    # Target 4: Movimento significativo (>1%)
    df['Target_Significant'] = (abs(df['Close'].shift(-1) / df['Close'] - 1) > 0.01).astype(int)
    
    return df

def select_best_features(X, y, k=30):
    """
    Seleciona as melhores features usando métodos estatísticos.
    """
    print(f"🔍 Selecionando as {k} melhores features...")
    
    # Remove colunas com muitos NaN
    X_clean = X.dropna(axis=1, thresh=len(X)*0.7)
    
    # Seleciona features
    selector = SelectKBest(score_func=f_classif, k=min(k, X_clean.shape[1]))
    X_selected = selector.fit_transform(X_clean.fillna(0), y)
    
    selected_features = X_clean.columns[selector.get_support()].tolist()
    print(f"✅ Features selecionadas: {selected_features[:10]}...")  # Mostra apenas as primeiras 10
    
    return X_selected, selected_features

def train_ensemble_model(X_train, X_test, y_train, y_test, selected_features):
    """
    Treina um ensemble de modelos para melhor performance.
    """
    print("🤖 Treinando ensemble de modelos...")
    
    # Modelo 1: XGBoost otimizado
    xgb_params = {
        'max_depth': [3, 4, 5],
        'learning_rate': [0.01, 0.1, 0.2],
        'n_estimators': [100, 200],
        'subsample': [0.8, 0.9]
    }
    
    xgb_model = xgb.XGBClassifier(
        objective='binary:logistic',
        eval_metric='logloss',
        use_label_encoder=False,
        random_state=42
    )
    
    # Grid search para XGBoost
    xgb_grid = GridSearchCV(xgb_model, xgb_params, cv=3, scoring='roc_auc', n_jobs=-1)
    xgb_grid.fit(X_train, y_train)
    best_xgb = xgb_grid.best_estimator_
    
    # Modelo 2: Random Forest otimizado
    rf_model = RandomForestClassifier(
        n_estimators=200,
        max_depth=10,
        min_samples_split=5,
        min_samples_leaf=2,
        random_state=42,
        n_jobs=-1
    )
    rf_model.fit(X_train, y_train)
    
    # Ensemble (Voting Classifier)
    ensemble = VotingClassifier(
        estimators=[('xgb', best_xgb), ('rf', rf_model)],
        voting='soft'
    )
    ensemble.fit(X_train, y_train)
    
    # Avaliação
    models = {
        'XGBoost': best_xgb,
        'Random Forest': rf_model,
        'Ensemble': ensemble
    }
    
    results = {}
    for name, model in models.items():
        y_pred = model.predict(X_test)
        y_pred_proba = model.predict_proba(X_test)[:, 1]
        
        accuracy = accuracy_score(y_test, y_pred)
        auc = roc_auc_score(y_test, y_pred_proba)
        
        results[name] = {
            'model': model,
            'accuracy': accuracy,
            'auc': auc,
            'predictions': y_pred,
            'probabilities': y_pred_proba
        }
        
        print(f"\n--- {name} ---")
        print(f"🎯 Acurácia: {accuracy:.3f}")
        print(f"📊 AUC-ROC: {auc:.3f}")
    
    # Retorna o melhor modelo
    best_model_name = max(results.keys(), key=lambda x: results[x]['auc'])
    print(f"\n🏆 Melhor modelo: {best_model_name}")
    
    return results, best_model_name

def feature_importance_analysis(model, feature_names):
    """
    Analisa a importância das features.
    """
    print("\n📊 Análise de importância das features:")
    
    if hasattr(model, 'feature_importances_'):
        importance_df = pd.DataFrame({
            'feature': feature_names,
            'importance': model.feature_importances_
        }).sort_values('importance', ascending=False)
        
        print(importance_df.head(15))
        return importance_df
    else:
        print("⚠️ Modelo não suporta análise de importância")
        return None

def advanced_model_training(filepath="data/final_enhanced_data.csv"):
    """
    Pipeline completo de treinamento avançado.
    """
    print("🚀 Iniciando treinamento avançado do modelo...")
    
    try:
        df = pd.read_csv(filepath, index_col=0, parse_dates=True)
    except FileNotFoundError:
        print(f"❌ Arquivo não encontrado: {filepath}")
        print("➡️ Execute primeiro enhanced_sentiment_analyzer.py")
        return
    
    print(f"📊 Dados carregados: {len(df)} linhas, {len(df.columns)} colunas")
    
    # Feature engineering
    df = advanced_feature_engineering(df)
    
    # Criar targets
    df = create_multiple_targets(df)
    
    # Remover linhas com NaN no target
    df_clean = df.dropna(subset=['Target_1d'])
    
    # Preparar features (excluir colunas não numéricas e targets)
    exclude_cols = ['Target_1d', 'Target_3d', 'Target_5d', 'Target_Significant']
    feature_cols = [col for col in df_clean.columns if col not in exclude_cols]
    
    # Filtrar apenas colunas numéricas
    numeric_cols = df_clean[feature_cols].select_dtypes(include=[np.number]).columns.tolist()
    
    X = df_clean[numeric_cols]
    y = df_clean['Target_1d']
    
    print(f"🔧 Features disponíveis: {len(numeric_cols)}")
    
    # Seleção de features
    X_selected, selected_features = select_best_features(X, y, k=25)
    
    # Divisão temporal dos dados (importante para séries temporais)
    split_idx = int(len(X_selected) * 0.8)
    X_train, X_test = X_selected[:split_idx], X_selected[split_idx:]
    y_train, y_test = y.iloc[:split_idx], y.iloc[split_idx:]
    
    print(f"📊 Divisão dos dados:")
    print(f"   Treino: {len(X_train)} amostras")
    print(f"   Teste: {len(X_test)} amostras")
    
    # Treinar modelos
    results, best_model_name = train_ensemble_model(X_train, X_test, y_train, y_test, selected_features)
    
    # Análise de importância
    best_model = results[best_model_name]['model']
    importance_df = feature_importance_analysis(best_model, selected_features)
    
    # Relatório final
    print(f"\n{'='*50}")
    print("📊 RELATÓRIO FINAL")
    print(f"{'='*50}")
    
    best_results = results[best_model_name]
    print(f"🏆 Melhor Modelo: {best_model_name}")
    print(f"🎯 Acurácia Final: {best_results['accuracy']:.3f}")
    print(f"📊 AUC-ROC Final: {best_results['auc']:.3f}")
    
    # Matriz de confusão
    cm = confusion_matrix(y_test, best_results['predictions'])
    print(f"\n📋 Matriz de Confusão:")
    print(f"   Verdadeiros Negativos: {cm[0,0]}")
    print(f"   Falsos Positivos: {cm[0,1]}")
    print(f"   Falsos Negativos: {cm[1,0]}")
    print(f"   Verdadeiros Positivos: {cm[1,1]}")
    
    # Salvar modelo e resultados
    import joblib
    joblib.dump(best_model, 'data/best_gold_model.pkl')
    
    if importance_df is not None:
        importance_df.to_csv('data/feature_importance.csv', index=False)
    
    print(f"\n✅ Modelo salvo em: data/best_gold_model.pkl")
    print(f"✅ Importância das features salva em: data/feature_importance.csv")

if __name__ == "__main__":
    advanced_model_training() 