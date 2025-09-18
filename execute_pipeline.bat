@echo off
echo ========================================
echo GOLD VISION MVP - PIPELINE EXECUTION
echo ========================================
echo.

cd /d "C:\Users\Lucas\OneDrive\Desktop\gold_vision-mvp"

echo [1/4] Executando Data Collector Aprimorado...
python scripts\improved_data_collector.py
if errorlevel 1 (
    echo ERRO: Data Collector falhou!
    pause
    exit /b 1
)
echo ✅ Data Collector concluído!
echo.

echo [2/4] Executando Sentiment Analyzer Aprimorado...
python scripts\improved_sentiment_analyzer.py
if errorlevel 1 (
    echo ERRO: Sentiment Analyzer falhou!
    pause
    exit /b 1
)
echo ✅ Sentiment Analyzer concluído!
echo.

echo [3/4] Executando Treinamento do Modelo...
python scripts\advanced_model_trainer.py
if errorlevel 1 (
    echo ERRO: Model Trainer falhou!
    pause
    exit /b 1
)
echo ✅ Model Trainer concluído!
echo.

echo [4/4] Verificando arquivos gerados...
if exist "data\real_gold_data.csv" (
    echo ✅ real_gold_data.csv
) else (
    echo ❌ real_gold_data.csv não encontrado
)

if exist "data\final_gold_data_with_sentiment.csv" (
    echo ✅ final_gold_data_with_sentiment.csv
) else (
    echo ❌ final_gold_data_with_sentiment.csv não encontrado
)

if exist "data\best_gold_model.pkl" (
    echo ✅ best_gold_model.pkl
) else (
    echo ❌ best_gold_model.pkl não encontrado
)

echo.
echo ========================================
echo 🎉 PIPELINE CONCLUÍDO COM SUCESSO!
echo ========================================
echo.
echo Arquivos prontos para uso:
dir data\*.csv /B 2>nul
dir data\*.pkl /B 2>nul
echo.
pause 