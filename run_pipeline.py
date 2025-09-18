#!/usr/bin/env python3
# run_pipeline.py - Pipeline completo de coleta de dados e treinamento

import os
import sys
import subprocess
from datetime import datetime

def run_script(script_path, description):
    """
    Executa um script Python e retorna o resultado.
    """
    print(f"\n{'='*60}")
    print(f"🚀 EXECUTANDO: {description}")
    print(f"📁 Script: {script_path}")
    print(f"⏰ Hora: {datetime.now().strftime('%H:%M:%S')}")
    print('='*60)
    
    try:
        # Executar script
        result = subprocess.run([sys.executable, script_path], 
                              capture_output=True, 
                              text=True, 
                              timeout=300)  # 5 minutos timeout
        
        # Mostrar output
        if result.stdout:
            print("📤 OUTPUT:")
            print(result.stdout)
        
        if result.stderr:
            print("⚠️ WARNINGS/ERRORS:")
            print(result.stderr)
        
        if result.returncode == 0:
            print(f"✅ {description} - CONCLUÍDO COM SUCESSO!")
            return True
        else:
            print(f"❌ {description} - FALHOU (código: {result.returncode})")
            return False
            
    except subprocess.TimeoutExpired:
        print(f"⏰ {description} - TIMEOUT (mais de 5 minutos)")
        return False
    except Exception as e:
        print(f"💥 {description} - ERRO INESPERADO: {e}")
        return False

def main():
    """
    Executa o pipeline completo.
    """
    print("🌟 INICIANDO PIPELINE COMPLETO GOLD VISION MVP")
    print(f"📅 Data: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"📁 Diretório: {os.getcwd()}")
    
    # Verificar se estamos no diretório correto
    if not os.path.exists('scripts'):
        print("❌ Diretório 'scripts' não encontrado!")
        print("➡️ Execute este script no diretório raiz do projeto")
        return False
    
    # Pipeline de execução
    pipeline_steps = [
        ("scripts/improved_data_collector.py", "COLETA DE DADOS APRIMORADA"),
        ("scripts/improved_sentiment_analyzer.py", "ANÁLISE DE SENTIMENTO APRIMORADA"),
        ("scripts/advanced_model_trainer.py", "TREINAMENTO DO MODELO")
    ]
    
    results = []
    
    for script_path, description in pipeline_steps:
        if not os.path.exists(script_path):
            print(f"❌ Script não encontrado: {script_path}")
            results.append(False)
            continue
        
        success = run_script(script_path, description)
        results.append(success)
        
        if not success:
            print(f"\n🛑 PIPELINE INTERROMPIDO - Falha em: {description}")
            break
    
    # Relatório final
    print(f"\n{'='*60}")
    print("📊 RELATÓRIO FINAL DO PIPELINE")
    print('='*60)
    
    for i, (script_path, description) in enumerate(pipeline_steps):
        if i < len(results):
            status = "✅ SUCESSO" if results[i] else "❌ FALHA"
            print(f"{status} - {description}")
        else:
            print(f"⏭️ PULADO - {description}")
    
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
    all_success = all(results[:len([r for r in results if r is not None])])
    if all_success and len(results) == len(pipeline_steps):
        print(f"\n🎉 PIPELINE CONCLUÍDO COM SUCESSO!")
        print("➡️ Todos os dados foram coletados e o modelo foi treinado")
        return True
    else:
        print(f"\n⚠️ PIPELINE CONCLUÍDO COM PROBLEMAS")
        print("➡️ Verifique os logs acima para detalhes")
        return False

if __name__ == "__main__":
    try:
        success = main()
        if success:
            print("\n🏆 GOLD VISION MVP - PRONTO PARA USO!")
        else:
            print("\n🔧 GOLD VISION MVP - REQUER ATENÇÃO")
            sys.exit(1)
    except KeyboardInterrupt:
        print("\n\n⛔ Pipeline interrompido pelo usuário")
        sys.exit(1)
    except Exception as e:
        print(f"\n💥 Erro inesperado no pipeline: {e}")
        sys.exit(1) 