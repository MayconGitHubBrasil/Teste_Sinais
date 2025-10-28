# modules/backtester.py
import pandas as pd
import numpy as np
import sqlite3
from datetime import datetime, timedelta
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from modules.database_manager import DatabaseManager

class AdvancedBacktester:
    def __init__(self, capital_inicial=10000):
        self.capital_inicial = capital_inicial
        self.db = DatabaseManager()
        print("BACKTESTER INICIALIZADO")
    
    def backtestar_estrategia_media_moveis(self, par, periodo_testes=30):
        """Backtesting da estratégia de médias móveis"""
        print(f"BACKTEST: {par} ({periodo_testes} dias)")
        
        conn = self.db.get_connection()
        
        try:
            # Buscar dados históricos
            query = f"""
                SELECT datetime, open, high, low, close 
                FROM precios_forex 
                WHERE par = '{par}' 
                ORDER BY datetime 
            """
            df = pd.read_sql_query(query, conn)
            
            if len(df) < 100:
                print("DADOS INSUFICIENTES PARA BACKTEST")
                return None
            
            # Estratégia: Cruzamento de médias
            df['SMA_10'] = df['close'].rolling(10).mean()
            df['SMA_20'] = df['close'].rolling(20).mean()
            df['Sinal'] = np.where(df['SMA_10'] > df['SMA_20'], 'COMPRA', 'VENDA')
            
            # Simular operações
            capital = self.capital_inicial
            operacoes = []
            posicao_aberta = None
            
            for i in range(20, len(df)):
                data_atual = df.iloc[i]
                sinal_atual = data_atual['Sinal']
                preco_atual = data_atual['close']
                
                if posicao_aberta is None:
                    # Abrir posição quando sinal mudar
                    if i > 20 and sinal_atual != df.iloc[i-1]['Sinal']:
                        posicao_aberta = {
                            'tipo': sinal_atual,
                            'preco_entrada': preco_atual,
                            'data_entrada': data_atual['datetime'],
                            'tamanho': capital * 0.02  # 2% do capital
                        }
                
                else:
                    # Fechar posição quando sinal mudar
                    if sinal_atual != posicao_aberta['tipo']:
                        if posicao_aberta['tipo'] == 'COMPRA':
                            lucro = (preco_atual - posicao_aberta['preco_entrada']) * posicao_aberta['tamanho']
                        else:  # VENDA
                            lucro = (posicao_aberta['preco_entrada'] - preco_atual) * posicao_aberta['tamanho']
                        
                        operacao = {
                            'par': par,
                            'tipo': posicao_aberta['tipo'],
                            'entrada': posicao_aberta['preco_entrada'],
                            'saida': preco_atual,
                            'lucro': lucro,
                            'data_entrada': posicao_aberta['data_entrada'],
                            'data_saida': data_atual['datetime']
                        }
                        operacoes.append(operacao)
                        
                        capital += lucro
                        posicao_aberta = None
            
            # Calcular métricas
            if operacoes:
                lucro_total = sum(op['lucro'] for op in operacoes)
                operacoes_lucrativas = [op for op in operacoes if op['lucro'] > 0]
                win_rate = len(operacoes_lucrativas) / len(operacoes) * 100
                
                resultado = {
                    'par': par,
                    'operacoes_totais': len(operacoes),
                    'operacoes_lucrativas': len(operacoes_lucrativas),
                    'win_rate': win_rate,
                    'lucro_total': lucro_total,
                    'retorno_percentual': (lucro_total / self.capital_inicial) * 100,
                    'capital_final': capital
                }
                
                return resultado
            else:
                print("NENHUMA OPERACAO REALIZADA NO BACKTEST")
                return None
                
        except Exception as e:
            print(f"ERRO BACKTEST {par}: {e}")
            return None
        finally:
            conn.close()
    
    def executar_backtest_completo(self):
        """Executar backtest para todos os pares"""
        print("EXECUTANDO BACKTEST COMPLETO...")
        
        pares = ['EURUSD=X', 'GBPUSD=X', 'USDJPY=X']
        resultados = []
        
        for par in pares:
            resultado = self.backtestar_estrategia_media_moveis(par)
            if resultado:
                resultados.append(resultado)
        
        # Relatório final
        if resultados:
            print("\n📊 RELATÓRIO DE BACKTEST")
            print("=" * 40)
            
            for res in resultados:
                print(f"\n{res['par']}:")
                print(f"  Operações: {res['operacoes_totais']} ({res['operacoes_lucrativas']} lucrativas)")
                print(f"  Win Rate: {res['win_rate']:.1f}%")
                print(f"  Lucro Total: ${res['lucro_total']:.2f}")
                print(f"  Retorno: {res['retorno_percentual']:.1f}%")
                print(f"  Capital Final: ${res['capital_final']:.2f}")
            
            # Estatísticas consolidadas
            lucro_total_geral = sum(r['lucro_total'] for r in resultados)
            win_rate_medio = np.mean([r['win_rate'] for r in resultados])
            
            print(f"\n📈 ESTATÍSTICAS GERAIS:")
            print(f"  Lucro Total: ${lucro_total_geral:.2f}")
            print(f"  Win Rate Médio: {win_rate_medio:.1f}%")
            print(f"  Retorno sobre Capital: {(lucro_total_geral / self.capital_inicial) * 100:.1f}%")
        
        return resultados

if __name__ == "__main__":
    backtester = AdvancedBacktester()
    backtester.executar_backtest_completo()