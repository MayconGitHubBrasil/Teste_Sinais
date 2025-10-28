# test_hibrido.py (CRIE ESTE ARQUIVO PARA TESTE RÁPIDO)
import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), 'modules'))

def testar_sistema_hibrido():
    print("🧪 TESTANDO SISTEMA HÍBRIDO...")
    
    try:
        # Testar import dos novos módulos
        from advanced_models import AdvancedLSTMModel
        from hybrid_predictor import HybridAIPredictor
        
        print("✅ Módulos híbridos importados com sucesso!")
        
        # Testar criação dos objetos
        lstm = AdvancedLSTMModel()
        hybrid = HybridAIPredictor()
        
        print("✅ Objetos híbridos criados com sucesso!")
        
        # Testar predição básica
        rf_signal = (0.7, 0.8)  # ALTA com 80% confiança
        lstm_signal = (0.3, 0.6)  # BAIXA com 60% confiança
        
        final_dir, final_conf = hybrid.get_final_signal(rf_signal, lstm_signal)
        print(f"🎯 Combinação híbrida: Direção={final_dir:.3f}, Confiança={final_conf:.3f}")
        
        return True
        
    except ImportError as e:
        print(f"❌ Erro import: {e}")
        return False
    except Exception as e:
        print(f"❌ Erro geral: {e}")
        return False

if __name__ == "__main__":
    success = testar_sistema_hibrido()
    if success:
        print("\n🎉 SISTEMA HÍBRIDO PRONTO PARA USO!")
    else:
        print("\n⚠️  Instale TensorFlow: pip install tensorflow")
        