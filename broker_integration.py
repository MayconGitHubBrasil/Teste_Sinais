# modules/broker_integration.py
import requests
import time
import json
import sys
import os
from datetime import datetime

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

class BrokerManager:
    def __init__(self, modo_demo=True):
        self.modo_demo = modo_demo
        self.connected = False
        self.orders = []
        print("BROKER MANAGER INICIALIZADO (MODO DEMO)" if modo_demo else "BROKER MANAGER INICIALIZADO")
    
    def conectar(self):
        """Simular conexão com broker"""
        print("CONECTANDO COM BROKER...")
        time.sleep(1)
        self.connected = True
        print("✅ CONEXÃO ESTABELECIDA")
        return True
    
    def executar_ordem(self, ordem):
        """Executar ordem de trading"""
        if not self.connected:
            self.conectar()
        
        print(f"📤 EXECUTANDO ORDEM: {ordem['tipo']} {ordem['par']} {ordem['quantidade']} unidades")
        
        # Simular execução
        time.sleep(0.5)
        
        # Em modo demo, simular execução
        if self.modo_demo:
            resultado = {
                'id': f"DEMO_{int(time.time())}",
                'par': ordem['par'],
                'tipo': ordem['tipo'],
                'quantidade': ordem['quantidade'],
                'preco_executado': ordem.get('preco_limite', self.simular_preco_atual(ordem['par'])),
                'status': 'EXECUTADA',
                'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                'modo': 'DEMO'
            }
            
            self.orders.append(resultado)
            print(f"✅ ORDEM EXECUTADA: {resultado['id']}")
            return resultado
        else:
            # Em produção, integrar com API real
            print("⚠️  MODO REAL - INTEGRAR COM API DE BROKER")
            return None
    
    def simular_preco_atual(self, par):
        """Simular preço atual para modo demo"""
        precos_base = {
            'EURUSD=X': 1.16320,
            'GBPUSD=X': 1.33136,
            'USDJPY=X': 152.81000
        }
        return precos_base.get(par, 1.00000)
    
    def fechar_ordem(self, ordem_id, quantidade=None):
        """Fechar ordem existente"""
        print(f"📥 FECHANDO ORDEM: {ordem_id}")
        
        # Encontrar ordem
        ordem = next((o for o in self.orders if o['id'] == ordem_id and o['status'] == 'EXECUTADA'), None)
        
        if ordem:
            # Simular fechamento
            time.sleep(0.3)
            
            preco_fechamento = self.simular_preco_atual(ordem['par'])
            
            # Calcular P&L
            if ordem['tipo'] == 'COMPRA':
                pnl = (preco_fechamento - ordem['preco_executado']) * ordem['quantidade']
            else:  # VENDA
                pnl = (ordem['preco_executado'] - preco_fechamento) * ordem['quantidade']
            
            resultado_fechamento = {
                'ordem_id': ordem_id,
                'preco_fechamento': preco_fechamento,
                'pnl': pnl,
                'timestamp_fechamento': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            }
            
            print(f"✅ ORDEM FECHADA: P&L = ${pnl:.2f}")
            return resultado_fechamento
        else:
            print("❌ ORDEM NÃO ENCONTRADA")
            return None
    
    def get_ordens_abertas(self):
        """Obter ordens em aberto"""
        return [o for o in self.orders if o['status'] == 'EXECUTADA']
    
    def get_historico_ordens(self):
        """Obter histórico de ordens"""
        return self.orders

class TradingExecutor:
    """Executor de trading que integra análise com execução"""
    
    def __init__(self):
        self.broker = BrokerManager(modo_demo=True)
        print("TRADING EXECUTOR INICIALIZADO")
    
    def executar_sinais(self, sinais_aprovados):
        """Executar sinais aprovados pelo sistema"""
        if not sinais_aprovados:
            print("NENHUM SINAL PARA EXECUTAR")
            return []
        
        print(f"🎯 EXECUTANDO {len(sinais_aprovados)} SINAIS...")
        
        ordens_executadas = []
        
        for sinal in sinais_aprovados:
            # Criar ordem baseada no sinal
            ordem = {
                'par': sinal['par'],
                'tipo': sinal['sinal'],
                'quantidade': sinal.get('tamanho_posicao', 1000),  # Unidades
                'preco_limite': sinal['preco_atual'],
                'stop_loss': sinal.get('stop_loss'),
                'take_profit': sinal.get('take_profit')
            }
            
            # Executar ordem
            resultado = self.broker.executar_ordem(ordem)
            if resultado:
                ordens_executadas.append(resultado)
                
                # Registrar no log
                print(f"✅ {sinal['par']}: {sinal['sinal']} executado a ${resultado['preco_executado']:.5f}")
        
        print(f"📊 {len(ordens_executadas)} ORDENS EXECUTADAS COM SUCESSO")
        return ordens_executadas

if __name__ == "__main__":
    # Teste do broker
    broker = BrokerManager()
    broker.conectar()
    
    # Teste de ordem
    ordem_teste = {
        'par': 'EURUSD=X',
        'tipo': 'COMPRA',
        'quantidade': 1000,
        'preco_limite': 1.16320
    }
    
    resultado = broker.executar_ordem(ordem_teste)
    print("RESULTADO:", resultado)