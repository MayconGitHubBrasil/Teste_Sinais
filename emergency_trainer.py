# modules/emergency_trainer.py
import pandas as pd
import numpy as np
import os
import glob

class EmergencyTrainer:
    def __init__(self):
        self.min_confidence_threshold = 0.5
        self.retrain_attempts = {}
    
    def check_lstm_health(self, par, current_confidence):
        """Verifica se LSTM precisa de retreinamento de emergência"""
        if current_confidence < self.min_confidence_threshold:
            print(f"🚨 LSTM {par} com confiança baixa ({current_confidence:.3f}) - Verificando necessidade de retreinamento...")
            return True
        return False
    
    def emergency_retrain_lstm(self, par, df, lstm_model):
        """Retreinamento de emergência para LSTM"""
        if len(df) < 300:
            print(f"❌ Dados insuficientes para retreinamento de emergência: {len(df)}")
            return False
        
        print(f"🔄 INICIANDO RETREINAMENTO DE EMERGÊNCIA PARA {par}...")
        
        try:
            # Treinar com dados mais recentes
            success = lstm_model.train(df.tail(500), epochs=30, validation_split=0.3)
            
            if success:
                lstm_model.save_model(par)
                print(f"✅ Retreinamento de emergência concluído para {par}")
                
                # Testar nova confiança
                new_dir, new_conf = lstm_model.predict(df.tail(100))
                print(f"🎯 Nova previsão: {new_dir:.3f} (conf: {new_conf:.3f})")
                
                return True
            else:
                print(f"❌ Falha no retreinamento de emergência para {par}")
                return False
                
        except Exception as e:
            print(f"❌ Erro no retreinamento de emergência: {e}")
            return False
    
    def cleanup_corrupted_models(self):
        """Remove modelos corrompidos"""
        lstm_files = glob.glob('models/lstm/*.h5')
        corrupted_count = 0
        
        for model_file in lstm_files:
            try:
                # Tentar carregar para verificar se está corrompido
                import tensorflow as tf
                tf.keras.models.load_model(model_file)
            except:
                print(f"🗑️  Removendo modelo corrompido: {model_file}")
                os.remove(model_file)
                corrupted_count += 1
        
        if corrupted_count > 0:
            print(f"✅ Limpeza concluída: {corrupted_count} modelos corrompidos removidos")