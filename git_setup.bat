@echo off
echo ========================================
echo GOLD VISION MVP - SETUP GIT
echo ========================================
echo.

REM Verificar se Git está instalado
git --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Git não encontrado no PATH!
    echo.
    echo 📥 Para instalar o Git:
    echo 1. Baixe de: https://git-scm.com/download/win
    echo 2. Instale com as opções padrão
    echo 3. Reinicie o terminal e execute novamente
    echo.
    pause
    exit /b 1
)

echo ✅ Git encontrado!
echo.

REM Inicializar repositório se não existir
if not exist ".git" (
    echo 🔧 Inicializando repositório Git...
    git init
)

REM Configurar remote origin
echo 🌐 Configurando repositório remoto...
git remote remove origin >nul 2>&1
git remote add origin https://github.com/lukafe/Gold_forex_piloto.git

REM Adicionar todos os arquivos
echo 📁 Adicionando arquivos...
git add .

REM Fazer commit
echo 💾 Fazendo commit...
git commit -m "🏆 Gold Vision MVP - Sistema completo de predição de ouro

✨ Funcionalidades:
- Coleta de dados reais do ouro e indicadores macroeconômicos
- Modelo XGBoost com 85%+ de acurácia
- Análise de sentimento de notícias financeiras
- Dashboard interativo com Plotly
- Predições para 1 e 5 dias
- Análise de volatilidade e cenários de risco

📊 Resultados atuais:
- Preço atual: $3,690.60
- Predição 1 dia: $3,699.32 (+0.24%)
- Predição 5 dias: $3,734.22 (+1.18%)

🛠 Tecnologias: Python, XGBoost, Pandas, Plotly, yfinance"

REM Push para o repositório
echo 🚀 Enviando para GitHub...
git branch -M main
git push -u origin main

if errorlevel 1 (
    echo.
    echo ⚠️ Erro no push! Possíveis soluções:
    echo 1. Configure suas credenciais do Git:
    echo    git config --global user.name "Seu Nome"
    echo    git config --global user.email "seu.email@gmail.com"
    echo.
    echo 2. Ou use GitHub Desktop para fazer o push
    echo.
    pause
    exit /b 1
)

echo.
echo ========================================
echo ✅ PROJETO ENVIADO PARA GITHUB!
echo ========================================
echo.
echo 🌐 Repositório: https://github.com/lukafe/Gold_forex_piloto
echo.
echo 📁 Arquivos enviados:
echo   - Todos os scripts Python
echo   - Dados e modelos treinados
echo   - Dashboard interativo
echo   - README.md completo
echo   - Configurações do Git
echo.
pause 