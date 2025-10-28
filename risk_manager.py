# modules/risk_manager.py (ATUALIZADO)
import pandas as pd
import numpy as np
import sqlite3
from datetime import datetime
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

class AdvancedRiskManager:
    def __init__(self, capital_inicial=10000):
        self.capital = capital_inicial
        self.capital_inicial = capital_inicial
        self.risco_por_trade = 0.02  # 2%
        self.drawdown_maximo = 0.15  # 15%
        
        # Limites
        self.limites = {
            'risco_por_trade': 0.02,
            'risco_diario': 0.05, 
            'exposicao_total': 0.30,
            'drawdown_maximo': 0.15
        }
    
    def calcular_posicionamento(self, confianca, volatilidade):
        """Calcular tamanho da posição baseado em risco"""
        # Tamanho base
        tamanho_base = self.capital * self.risco_por_trade
        
        # Ajustar por confiança
        ajuste_confianca = confianca * 0.5  # Até 50% extra
        
        # Ajustar por volatilidade (menor posição em alta volatilidade)
        ajuste_volatilidade = 1.0 / (1.0 + volatilidade * 10)
        
        tamanho_final = tamanho_base * (1 + ajuste_confianca) * ajuste_volatilidade
        
        # Limites
        tamanho_final = min(tamanho_final, self.capital * 0.05)  # Máximo 5%
        tamanho_final = max(tamanho_final, self.capital * 0.005)  # Mínimo 0.5%
        
        return tamanho_final
    
    def calcular_stop_loss_take_profit(self, preco_entrada, direcao, volatilidade):
        """Calcular níveis de Stop Loss e Take Profit"""
        # Baseado na volatilidade
        range_preco = volatilidade * preco_entrada
        
        if direcao == 'COMPRA':
            stop_loss = preco_entrada - (range_preco * 1.5)
            take_profit = preco_entrada + (range_preco * 2.0)
        else:  # VENDA
            stop_loss = preco_entrada + (range_preco * 1.5)
            take_profit = preco_entrada - (range_preco * 2.0)
        
        return stop_loss, take_profit
    
    def avaliar_risco_operacao(self, sinal, dados_mercado):
        """Avaliar risco de uma operação específica - CORRIGIDO"""
        pontuacao_risco = 100  # Começa com 100%
        
        # 1. Verificar volatilidade
        volatilidade = dados_mercado.get('volatilidade', 0.01)
        if volatilidade > 0.02:
            pontuacao_risco -= 20
        elif volatilidade > 0.015:
            pontuacao_risco -= 10
        
        # 2. Verificar confiança do sinal técnico
        confianca_tecnica = sinal.get('pontuacao', 50) / 100
        if confianca_tecnica < 0.6:
            pontuacao_risco -= 15
        elif confianca_tecnica > 0.8:
            pontuacao_risco += 10
        
        # 3. Verificar confiança da IA (NOVO)
        confianca_ia = sinal.get('confianca_ia', 0.5)
        if confianca_ia < 0.4:  # IA com baixa confiança
            pontuacao_risco -= 15
        elif confianca_ia > 0.7:  # IA com alta confiança
            pontuacao_risco += 10
        
        # 4. Verificar consistência entre análise técnica e IA (NOVO)
        direcao_tecnica = sinal.get('sinal', 'NEUTRO')
        direcao_ia = sinal.get('direcao_ia', 'NEUTRO')
        
        # Mapear direções para valores numéricos para comparação
        map_direcao = {'COMPRA': 1, 'COMPRA_FORTE': 1, 'VENDA': -1, 'VENDA_FORTE': -1, 'NEUTRO': 0, 'ALTA': 1, 'BAIXA': -1}
        
        dir_tecnica = map_direcao.get(direcao_tecnica, 0)
        dir_ia = map_direcao.get(direcao_ia, 0)
        
        if dir_tecnica != 0 and dir_ia != 0 and dir_tecnica != dir_ia:
            pontuacao_risco -= 20  # Penalidade alta por divergência
            print(f"⚠️  ALERTA: Divergência detectada - Técnica: {direcao_tecnica}, IA: {direcao_ia}")
        
        # 5. Verificar horário (evitar notícias)
        hora_atual = datetime.now().hour
        if hora_atual in [13, 14, 15]:  # Horário de notícias EUA
            pontuacao_risco -= 10
        
        # 6. Verificar força da tendência (NOVO)
        forca_tendencia = sinal.get('forca_tendencia', 50)
        if forca_tendencia < 30:
            pontuacao_risco -= 10  # Tendência fraca
        elif forca_tendencia > 70:
            pontuacao_risco += 5   # Tendência forte
        
        # CORREÇÃO CRÍTICA: Garantir que a pontuação não ultrapasse 100%
        pontuacao_risco = max(0, min(100, pontuacao_risco))
        
        return pontuacao_risco
    
    def calcular_posicionamento_avancado(self, sinal, volatilidade=0.01):
        """Calcular posicionamento considerando múltiplos fatores - NOVO"""
        # Fator de confiança técnica
        confianca_tecnica = sinal.get('pontuacao', 50) / 100
        
        # Fator de confiança da IA
        confianca_ia = sinal.get('confianca_ia', 0.5)
        
        # Fator de consistência
        direcao_tecnica = sinal.get('sinal', 'NEUTRO')
        direcao_ia = sinal.get('direcao_ia', 'NEUTRO')
        map_direcao = {'COMPRA': 1, 'COMPRA_FORTE': 1, 'VENDA': -1, 'VENDA_FORTE': -1, 'NEUTRO': 0, 'ALTA': 1, 'BAIXA': -1}
        consistencia = 1.0 if map_direcao.get(direcao_tecnica, 0) == map_direcao.get(direcao_ia, 0) else 0.5
        
        # Fator de força da tendência
        forca_tendencia = sinal.get('forca_tendencia', 50) / 100
        
        # Cálculo do tamanho base
        tamanho_base = self.capital * self.risco_por_trade
        
        # Ajuste composto considerando todos os fatores
        ajuste_total = (confianca_tecnica * 0.4 + 
                       confianca_ia * 0.3 + 
                       consistencia * 0.2 + 
                       forca_tendencia * 0.1)
        
        # Ajuste por volatilidade
        ajuste_volatilidade = 1.0 / (1.0 + volatilidade * 10)
        
        tamanho_final = tamanho_base * ajuste_total * ajuste_volatilidade
        
        # Limites de segurança
        tamanho_final = min(tamanho_final, self.capital * 0.05)   # Máximo 5%
        tamanho_final = max(tamanho_final, self.capital * 0.002)  # Mínimo 0.2%
        
        return tamanho_final
    
    def gerar_alerta_risco(self, nivel, mensagem):
        """Gerar alertas de risco"""
        alertas = {
            'CRITICO': '🔴',
            'ALTO': '🟠', 
            'MEDIO': '🟡',
            'BAIXO': '🟢'
        }
        
        emoji = alertas.get(nivel, '⚪')
        print(f"{emoji} ALERTA DE RISCO ({nivel}): {mensagem}")

if __name__ == "__main__":
    risk_mgr = AdvancedRiskManager()
    print("GESTOR DE RISCO INICIALIZADO")
    
    # Teste
    tamanho_pos = risk_mgr.calcular_posicionamento(0.75, 0.01)
    print(f"EXEMPLO: Tamanho posição para 75% confiança: ${tamanho_pos:.2f}")
    
    # Teste do novo método
    sinal_teste = {
        'sinal': 'COMPRA_FORTE',
        'pontuacao': 85,
        'direcao_ia': 'ALTA',
        'confianca_ia': 0.8,
        'forca_tendencia': 75
    }
    
    tamanho_avancado = risk_mgr.calcular_posicionamento_avancado(sinal_teste)
    print(f"EXEMPLO: Posicionamento avançado: ${tamanho_avancado:.2f}")