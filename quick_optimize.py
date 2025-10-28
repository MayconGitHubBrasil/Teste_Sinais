# quick_optimize.py
import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), 'modules'))

def optimize_system():
    """Otimização rápida do sistema"""
    print("🔧 OTIMIZANDO SISTEMA FOREX ARENA...")
    
    # Forçar retreinamento dos modelos
    from emergency_trainer import EmergencyTrainer
    from database_manager import DatabaseManager
    from advanced_models import AdvancedLSTMModel
    
    emergency_trainer = EmergencyTrainer()
    db = DatabaseManager()
    
    pares = ['EURUSD=X', 'GBPUSD=X', 'USDJPY=X']
    
    for par in pares:
        print(f"\n🔄 Otimizando {par}...")
        
        # Buscar dados
        conn = db.get_connection()
        query = "SELECT * FROM precios_forex WHERE par = ? ORDER BY datetime"
        df = pd.read_sql_query(query, conn, params=(par,))
        conn.close()
        
        if len(df) > 1000:
            # Retreinar LSTM
            lstm = AdvancedLSTMModel()
            print(f"   📊 Dados disponíveis: {len(df)} registros")
            
            success = lstm.train(df, epochs=30)
            if success:
                lstm.save_model(par)
                print(f"   ✅ LSTM otimizado para {par}")
            else:
                print(f"   ⚠️  LSTM não otimizado para {par}")
        else:
            print(f"   ❌ Dados insuficientes: {len(df)}")
    
    print("\n🎯 SISTEMA OTIMIZADO COM SUCESSO!")
    print("💡 Execute python main.py para ver os resultados")

if __name__ == "__main__":
    optimize_system()