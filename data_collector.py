# modules/data_collector.py (ATUALIZADO)
import yfinance as yf
import pandas as pd
import time
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from modules.database_manager import DatabaseManager

class DataCollector:
    def __init__(self):
        self.db = DatabaseManager()
        self.pares = ['EURUSD=X', 'GBPUSD=X', 'USDJPY=X', 'USDCHF=X', 'AUDUSD=X', 'USDCAD=X']
    
    def coletar_dados_historicos_extensos(self, par, periodo="6mo", intervalo="1h"):
        """Coletar dados históricos extensos"""
        print(f"📊 Coletando dados extensos para {par} ({periodo}, {intervalo})...")
        
        try:
            ticker = yf.Ticker(par)
            dados = ticker.history(period=periodo, interval=intervalo)
            
            if not dados.empty:
                registros_adicionados = 0
                for index, row in dados.iterrows():
                    datetime_str = index.strftime('%Y-%m-%d %H:%M:%S')
                    try:
                        self.db.salvar_precos(par, pd.DataFrame([row]).rename(index={index: datetime_str}))
                        registros_adicionados += 1
                    except:
                        continue
                
                print(f"✅ {par}: {registros_adicionados} registros adicionados")
                return registros_adicionados
            else:
                print(f"⚠️ Sem dados para {par}")
                return 0
                
        except Exception as e:
            print(f"❌ Erro coletando {par}: {e}")
            return 0
    
    def coletar_dados_tempo_real(self):
        """Coletar dados em tempo real"""
        print("🔄 COLETANDO DADOS EM TEMPO REAL...")
        
        for par in self.pares:
            try:
                ticker = yf.Ticker(par)
                dados = ticker.history(period="1d", interval="1m")
                
                if not dados.empty:
                    # Pegar apenas os últimos 5 registros
                    dados_recentes = dados.tail(5)
                    self.db.salvar_precos(par, dados_recentes)
                    
                    ultimo_preco = dados_recentes['Close'].iloc[-1]
                    print(f"💹 {par}: ${ultimo_preco:.5f}")
                else:
                    print(f"⚠️ Sem dados: {par}")
                
                # Pequena pausa entre requisições
                time.sleep(0.5)
                
            except Exception as e:
                print(f"❌ Erro {par}: {e}")
        
        print("✅ COLETA TEMPO REAL CONCLUÍDA")
        return True

if __name__ == "__main__":
    collector = DataCollector()
    collector.coletar_dados_tempo_real()
    print("✅ DATA COLLECTOR TESTADO!")