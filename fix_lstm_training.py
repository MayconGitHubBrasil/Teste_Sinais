# fix_lstm_training.py (CRIE ESTE ARQUIVO)
import sys
import os
import pandas as pd
import numpy as np
import glob

sys.path.append(os.path.join(os.path.dirname(__file__), 'modules'))

def forcar_retreinamento_lstm():
    """Forçar retreinamento do LSTM com dados extensos"""
    print("\n🔄 FORÇANDO RETREINAMENTO DO LSTM COM DADOS EXTENSOS...")
    
    from modules.advanced_models import AdvancedLSTMModel
    from modules.database_manager import DatabaseManager
    
    db = DatabaseManager()
    pares = ['EURUSD=X', 'GBPUSD=X', 'USDJPY=X']
    
    for par in pares:
        print(f"\n🎯 Treinando LSTM para {par}...")
        
        # Buscar dados extensos
        conn = db.get_connection()
        query = "SELECT * FROM precios_forex WHERE par = ? ORDER BY datetime"
        df = pd.read_sql_query(query, conn, params=(par,))
        conn.close()
        
        print(f"📊 Dados disponíveis: {len(df)} registros")
        
        if len(df) > 1000:
            lstm = AdvancedLSTMModel()
            
            # Verificar se modelo existe
            if lstm.load_model(par):
                print(f"📂 Modelo LSTM existente encontrado para {par}")
                # Testar predição atual
                test_dir, test_conf = lstm.predict(df.tail(100))
                print(f"🔍 Predição atual: {test_dir:.3f} (conf: {test_conf:.3f})")
                
                # Decidir se retreina baseado na performance
                if test_conf < 0.6:  # Confiança baixa, retreinar
                    print(f"🔄 Confiança baixa, forçando retreinamento...")
                    success = lstm.train(df, epochs=50)
                else:
                    print(f"✅ Modelo com boa confiança, mantendo atual")
                    success = True
            else:
                print(f"🆕 Treinando novo modelo LSTM...")
                success = lstm.train(df, epochs=50)
            
            if success:
                lstm.save_model(par)
                # Testar predição após treinamento
                final_dir, final_conf = lstm.predict(df.tail(100))
                print(f"✅ LSTM retreinado para {par}")
                print(f"🎯 Predição final: {final_dir:.3f} (conf: {final_conf:.3f})")
            else:
                print(f"❌ Falha no treinamento LSTM para {par}")
        else:
            print(f"❌ Dados insuficientes para {par}: {len(df)} registros")

def deletar_modelos_antigos():
    """Deletar modelos LSTM antigos para forçar novo treinamento"""
    print("🗑️  REMOVENDO MODELOS LSTM ANTIGOS...")
    
    # Deletar modelos LSTM
    lstm_files = glob.glob('models/lstm/*.h5')
    for f in lstm_files:
        try:
            os.remove(f)
            print(f"🗑️  Removido: {f}")
        except Exception as e:
            print(f"⚠️  Erro removendo {f}: {e}")
    
    # Deletar modelos temporários
    temp_files = glob.glob('models/lstm/temp_*.h5')
    for f in temp_files:
        try:
            os.remove(f)
            print(f"🗑️  Removido temporário: {f}")
        except Exception as e:
            print(f"⚠️  Erro removendo {f}: {e}")

if __name__ == "__main__":
    print("🔧 CORRIGINDO TREINAMENTO LSTM...")
    
    # Opção 1: Deletar tudo e recomeçar
    deletar_modelos_antigos()
    
    # Opção 2: Retreinar com dados atuais
    forcar_retreinamento_lstm()
    
    print("\n✅ CORREÇÃO APLICADA!")
    print("🎯 Agora execute: python main.py")