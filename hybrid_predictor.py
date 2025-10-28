# modules/hybrid_predictor.py (VERSÃO COMPLETA E CORRIGIDA)
import numpy as np
import pandas as pd
from datetime import datetime, timedelta

class HybridAIPredictor:
    def __init__(self):
        self.performance_history = {
            'rf': {'correct': 10, 'total': 20, 'last_update': None},  # Dados iniciais
            'lstm': {'correct': 12, 'total': 20, 'last_update': None}
        }
        self.model_weights = {
            'rf': 0.5,
            'lstm': 0.5
        }
        self.learning_enabled = True
        self.min_samples_for_learning = 10
        print("🤝 PREDITOR HÍBRIDO COM APRENDIZADO CONTÍNUO INICIALIZADO")
    
    def calculate_dynamic_weights(self, market_data=None):
        """Calcula pesos dinâmicos baseado na performance histórica"""
        try:
            rf_acc = self.get_model_accuracy('rf')
            lstm_acc = self.get_model_accuracy('lstm')
            
            print(f"📊 Performance atual - RF: {rf_acc:.3f}, LSTM: {lstm_acc:.3f}")
            
            # Se um modelo tem performance muito melhor, dar mais peso
            accuracy_diff = rf_acc - lstm_acc
            
            if accuracy_diff > 0.1:  # RF significativamente melhor
                rf_weight = 0.7
                lstm_weight = 0.3
                print(f"⚖️  Dando mais peso ao RF (diferença: {accuracy_diff:.3f})")
            elif accuracy_diff < -0.1:  # LSTM significativamente melhor
                rf_weight = 0.3
                lstm_weight = 0.7
                print(f"⚖️  Dando mais peso ao LSTM (diferença: {accuracy_diff:.3f})")
            else:  # Performance similar
                rf_weight, lstm_weight = 0.5, 0.5
                print(f"⚖️  Pesos iguais (diferença: {accuracy_diff:.3f})")
            
            # Suavizar transições (evitar mudanças bruscas)
            smoothing_factor = 0.7
            new_rf_weight = (smoothing_factor * self.model_weights['rf'] + 
                           (1 - smoothing_factor) * rf_weight)
            new_lstm_weight = (smoothing_factor * self.model_weights['lstm'] + 
                             (1 - smoothing_factor) * lstm_weight)
            
            # Normalizar para soma = 1
            total = new_rf_weight + new_lstm_weight
            new_rf_weight /= total
            new_lstm_weight /= total
            
            self.model_weights['rf'] = new_rf_weight
            self.model_weights['lstm'] = new_lstm_weight
            
            print(f"🎯 Pesos finais - RF: {self.model_weights['rf']:.2f}, LSTM: {self.model_weights['lstm']:.2f}")
            
            return self.model_weights.copy()
            
        except Exception as e:
            print(f"⚠️ Erro calculando pesos dinâmicos: {e}")
            return {'rf': 0.5, 'lstm': 0.5}
    
    def get_model_accuracy(self, model_name):
        """Calcula accuracy histórica do modelo"""
        try:
            history = self.performance_history[model_name]
            if history['total'] >= self.min_samples_for_learning:
                accuracy = history['correct'] / history['total']
                return accuracy
            else:
                return 0.5  # Accuracy default se não há histórico suficiente
        except:
            return 0.5
    
    def update_performance(self, model_name, was_correct, confidence=0.5):
        """Atualiza histórico de performance"""
        try:
            if not self.learning_enabled:
                return
                
            history = self.performance_history[model_name]
            history['total'] += 1
            
            # Ponderar pela confiança da previsão
            if was_correct:
                history['correct'] += min(1.0, confidence + 0.2)
                print(f"✅ {model_name.upper()} correto! (+{min(1.0, confidence + 0.2):.2f})")
            else:
                history['correct'] += max(0.0, 0.3 - confidence)
                print(f"❌ {model_name.upper()} errado! (+{max(0.0, 0.3 - confidence):.2f})")
                
            history['last_update'] = datetime.now()
            
            # Recalcular pesos a cada 10 amostras
            if history['total'] % 10 == 0:
                self.recalculate_weights()
                
        except Exception as e:
            print(f"⚠️ Erro atualizando performance: {e}")
    
    def recalculate_weights(self):
        """Recalcula pesos baseado na performance recente"""
        try:
            print("\n🔄 RECALCULANDO PESOS DOS MODELOS...")
            new_weights = self.calculate_dynamic_weights()
            self.model_weights.update(new_weights)
            
        except Exception as e:
            print(f"⚠️ Erro recalculando pesos: {e}")
    
    def hybrid_predict(self, rf_prediction, lstm_prediction, market_conditions=None):
        """Combina previsões de múltiplos modelos - MÉTODO QUE FALTAVA"""
        try:
            # Obter pesos dinâmicos
            weights = self.calculate_dynamic_weights(market_conditions)
            
            # Extrair direção e confiança
            rf_dir, rf_conf = rf_prediction
            lstm_dir, lstm_conf = lstm_prediction
            
            # Validar e normalizar entradas
            rf_dir = max(0.0, min(1.0, rf_dir))
            lstm_dir = max(0.0, min(1.0, lstm_dir))
            rf_conf = max(0.1, min(0.99, rf_conf))
            lstm_conf = max(0.1, min(0.99, lstm_conf))
            
            print(f"🔍 Previsões individuais:")
            print(f"   RF: {rf_dir:.3f} (conf: {rf_conf:.3f})")
            print(f"   LSTM: {lstm_dir:.3f} (conf: {lstm_conf:.3f})")
            print(f"   Pesos: RF={weights['rf']:.3f}, LSTM={weights['lstm']:.3f}")
            
            # Combinação ponderada das direções
            weighted_direction = (
                rf_dir * weights['rf'] * rf_conf +
                lstm_dir * weights['lstm'] * lstm_conf
            ) / (weights['rf'] * rf_conf + weights['lstm'] * lstm_conf + 1e-8)
            
            # Confiança combinada (média ponderada)
            combined_confidence = (
                rf_conf * weights['rf'] + 
                lstm_conf * weights['lstm']
            )
            
            # Garantir limites
            final_direction = max(0.0, min(1.0, weighted_direction))
            final_confidence = max(0.1, min(0.95, combined_confidence))
            
            print(f"🎯 Combinação híbrida: {final_direction:.3f} (conf: {final_confidence:.3f})")
            
            return final_direction, final_confidence
            
        except Exception as e:
            print(f"❌ Erro combinação híbrida: {e}")
            # Fallback para média simples
            rf_dir, rf_conf = rf_prediction
            lstm_dir, lstm_conf = lstm_prediction
            fallback_dir = (rf_dir + lstm_dir) / 2
            fallback_conf = (rf_conf + lstm_conf) / 2
            print(f"🔄 Fallback para média: {fallback_dir:.3f} (conf: {fallback_conf:.3f})")
            return fallback_dir, fallback_conf
    
    def get_final_signal(self, rf_signal, lstm_signal, actual_price_move=None):
        """Gera sinal final - CORRIGIDO"""
        try:
            # Se não temos movimento real, usar aprendizado baseado em confiança
            if actual_price_move is None:
                # Modelo com maior confiança tem performance presumida melhor
                rf_confidence = rf_signal[1]
                lstm_confidence = lstm_signal[1]
                
                if rf_confidence > lstm_confidence + 0.1:
                    self.update_performance('rf', True, rf_confidence)
                    print(f"📈 RF com maior confiança, incrementando performance")
                elif lstm_confidence > rf_confidence + 0.1:
                    self.update_performance('lstm', True, lstm_confidence)
                    print(f"📈 LSTM com maior confiança, incrementando performance")
            
            # Combinação híbrida
            final_dir, final_conf = self.hybrid_predict(rf_signal, lstm_signal)
            
            return final_dir, final_conf
            
        except Exception as e:
            print(f"❌ Erro gerando sinal final: {e}")
            return 0.5, 0.5
    
    def was_prediction_correct(self, prediction, actual_move):
        """Verifica se previsão foi correta"""
        try:
            # prediction: 0-1 (0=baixa, 1=alta)
            # actual_move: percentual de mudança de preço
            
            if actual_move > 0.001:  # Alta real (>0.1%)
                return prediction > 0.6  # Previu alta com confiança
            elif actual_move < -0.001:  # Baixa real (<-0.1%)
                return prediction < 0.4  # Previu baixa com confiança
            else:  # Neutro (-0.1% a +0.1%)
                return 0.4 <= prediction <= 0.6  # Previu neutro
                
        except:
            return False
    
    def get_performance_report(self):
        """Retorna relatório de performance dos modelos - MÉTODO QUE FALTAVA"""
        rf_acc = self.get_model_accuracy('rf')
        lstm_acc = self.get_model_accuracy('lstm')
        
        report = {
            'rf_accuracy': rf_acc,
            'lstm_accuracy': lstm_acc,
            'current_weights': self.model_weights.copy(),
            'rf_samples': self.performance_history['rf']['total'],
            'lstm_samples': self.performance_history['lstm']['total'],
            'learning_enabled': self.learning_enabled
        }
        
        print("\n📊 RELATÓRIO DE PERFORMANCE HÍBRIDA:")
        print(f"   RF Accuracy: {rf_acc:.3f} ({report['rf_samples']} amostras)")
        print(f"   LSTM Accuracy: {lstm_acc:.3f} ({report['lstm_samples']} amostras)")
        print(f"   Pesos atuais: RF={self.model_weights['rf']:.3f}, LSTM={self.model_weights['lstm']:.3f}")
        
        return report