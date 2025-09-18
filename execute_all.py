#!/usr/bin/env python3
"""
GOLD VISION MVP - Executor Completo do Pipeline
Executa coleta de dados, análise de sentimento e treinamento do modelo
"""

import os
import sys

def execute_script(script_name, description):
    """Executa um script Python"""
    print(f"\n{'='*50}")
    print(f"🚀 EXECUTANDO: {description}")
    print(f"📄 Script: {script_name}")
    print('='*50)
    
    try:
        # Importar e executar o script
        script_path = f"scripts.{script_name.replace('.py', '')}"
        
        if script_name == "improved_data_collector.py":
            from scripts.improved_data_collector import main
            success = main()
        elif script_name == "improved_sentiment_analyzer.py":
            from scripts.improved_sentiment_analyzer import main
            success = main()
        elif script_name == "advanced_model_trainer.py":
            # Executar o model trainer
            exec(open(f"scripts/{script_name}").read())
            success = True
        else:
            success = False
        
        if success:
            print(f"✅ {description} - CONCLUÍDO!")
            return True
        else:
            print(f"❌ {description} - FALHOU!")
            return False
            
    except Exception as e:
        print(f"💥 ERRO em {description}: {e}")
        return False

def main():
    """Executa o pipeline completo"""
    print("🌟 GOLD VISION MVP - PIPELINE COMPLETO")
    print("="*50)
    
    # Verificar diretório
    if not os.path.exists("scripts"):
        print("❌ Diretório scripts não encontrado!")
        return False
    
    # Adicionar scripts ao path
    sys.path.append("scripts")
    
    # Pipeline de execução
    steps = [
        ("improved_data_collector.py", "COLETA DE DADOS APRIMORADA"),
        ("improved_sentiment_analyzer.py", "ANÁLISE DE SENTIMENTO"),
        ("advanced_model_trainer.py", "TREINAMENTO DO MODELO")
    ]
    
    results = []
    
    for script, description in steps:
        success = execute_script(script, description)
        results.append(success)
        
        if not success:
            print(f"\n🛑 PIPELINE INTERROMPIDO em: {description}")
            break
    
    # Relatório final
    print(f"\n{'='*50}")
    print("📊 RELATÓRIO FINAL")
    print('='*50)
    
    for i, (script, description) in enumerate(steps):
        if i < len(results):
            status = "✅" if results[i] else "❌"
            print(f"{status} {description}")
    
    # Verificar arquivos
    print(f"\n📁 ARQUIVOS GERADOS:")
    files_to_check = [
        "data/real_gold_data.csv",
        "data/final_gold_data_with_sentiment.csv", 
        "data/best_gold_model.pkl"
    ]
    
    for file_path in files_to_check:
        if os.path.exists(file_path):
            size = os.path.getsize(file_path) / 1024
            print(f"✅ {file_path} ({size:.1f} KB)")
        else:
            print(f"❌ {file_path}")
    
    if all(results):
        print(f"\n🎉 PIPELINE CONCLUÍDO COM SUCESSO!")
        return True
    else:
        print(f"\n⚠️ PIPELINE COM PROBLEMAS")
        return False

if __name__ == "__main__":
    try:
        success = main()
        if success:
            print("\n🏆 GOLD VISION MVP PRONTO!")
        else:
            print("\n🔧 VERIFIQUE OS ERROS ACIMA")
    except Exception as e:
        print(f"\n💥 Erro inesperado: {e}")
        import traceback
        traceback.print_exc() 