# modules/meta_analyzer.py
import pandas as pd
import numpy as np
from datetime import datetime

class MetaAnalyzer:
    def __init__(self):
        self.correlation_analysis = {}
        self.regime_effectiveness = {}
        self.historical_recommendations = []
    
    def analyze_correlation_patterns(self, resultados):
        """Analisa padrões de correlação entre os sinais - CORRIGIDO"""
        if len(resultados) < 2:
            return {
                'total_pares': len(resultados),
                'compras_fortes': 0,
                'vendas_fortes': 0,
                'consistencia_geral': 0,
                'tendencia_mercado': 'NEUTRA',
                'forca_tendencia': 0
            }
        
        # Extrair direções e confianças
        pares = [res['par'] for res in resultados]
        direcoes = [res.get('direcao_final', 0.5) for res in resultados]
        confiancas = [res.get('confianca_final', 0) for res in resultados]
        
        # Calcular consistência
        compras_fortes = sum(1 for d, c in zip(direcoes, confiancas) if d > 0.6 and c > 0.7)
        vendas_fortes = sum(1 for d, c in zip(direcoes, confiancas) if d < 0.4 and c > 0.7)
        compras_moderadas = sum(1 for d, c in zip(direcoes, confiancas) if d > 0.55 and c > 0.6)
        vendas_moderadas = sum(1 for d, c in zip(direcoes, confiancas) if d < 0.45 and c > 0.6)
        
        total_sinais_fortes = compras_fortes + vendas_fortes
        total_sinais = len(resultados)
        
        analise = {
            'total_pares': total_sinais,
            'compras_fortes': compras_fortes,
            'vendas_fortes': vendas_fortes,
            'compras_moderadas': compras_moderadas,
            'vendas_moderadas': vendas_moderadas,
            'total_sinais_fortes': total_sinais_fortes,
            'consistencia_geral': total_sinais_fortes / total_sinais if total_sinais > 0 else 0,
            'tendencia_mercado': 'ALTA' if compras_fortes > vendas_fortes else 'BAIXA' if vendas_fortes > compras_fortes else 'NEUTRA',
            'forca_tendencia': abs(compras_fortes - vendas_fortes) / total_sinais if total_sinais > 0 else 0
        }
        
        return analise
    
    def analyze_market_regimes(self, resultados):
        """Analisa regimes de mercado dos pares - CORRIGIDO"""
        if not resultados:
            return {}
        
        regimes = [res.get('regime_mercado', 'ranging') for res in resultados]
        regime_counts = {}
        
        for regime in regimes:
            regime_counts[regime] = regime_counts.get(regime, 0) + 1
        
        total_pares = len(regimes)
        regime_percentages = {regime: count/total_pares for regime, count in regime_counts.items()}
        
        # Determinar regime dominante
        regime_dominante = max(regime_counts.items(), key=lambda x: x[1])[0] if regime_counts else 'ranging'
        
        return {
            'regime_counts': regime_counts,
            'regime_percentages': regime_percentages,
            'regime_dominante': regime_dominante,
            'consistencia_regime': max(regime_percentages.values()) if regime_percentages else 0
        }
    
    def analyze_backtesting_performance(self, backtest_results):
        """Analisa performance do backtesting - CORRIGIDO"""
        if not backtest_results:
            return {}
        
        sharpes = [result.get('best_sharpe', 0) for result in backtest_results.values()]
        sharpes_positivos = [s for s in sharpes if s > 0]
        sharpes_negativos = [s for s in sharpes if s < 0]
        
        return {
            'total_estrategias': len(sharpes),
            'sharpes_positivos': len(sharpes_positivos),
            'sharpes_negativos': len(sharpes_negativos),
            'taxa_sucesso': len(sharpes_positivos) / len(sharpes) if sharpes else 0,
            'sharpe_medio': np.mean(sharpes) if sharpes else 0,
            'melhor_sharpe': max(sharpes) if sharpes else 0,
            'pior_sharpe': min(sharpes) if sharpes else 0
        }
    
    def generate_meta_recommendations(self, resultados, backtest_results):
        """Gera recomendações baseadas em meta-análise - CORRIGIDO"""
        recomendacoes = []
        
        if not resultados:
            recomendacoes.append("⚠️  NENHUM SINAL DISPONÍVEL - Aguardar próximas análises")
            return recomendacoes
        
        # Análise de correlação
        correl_analysis = self.analyze_correlation_patterns(resultados)
        
        # Análise de regime
        regime_analysis = self.analyze_market_regimes(resultados)
        
        # Análise de backtesting
        backtest_analysis = self.analyze_backtesting_performance(backtest_results)
        
        print(f"🔍 META-ANÁLISE: {correl_analysis['total_pares']} pares, "
              f"Consistência: {correl_analysis['consistencia_geral']:.1%}, "
              f"Regime: {regime_analysis['regime_dominante']}")
        
        # Recomendações baseadas em consistência
        if correl_analysis['consistencia_geral'] > 0.7:
            if correl_analysis['tendencia_mercado'] == 'ALTA':
                recomendacoes.append("🎯 ALTA CONVICÇÃO DE COMPRA - Posicionamento agressivo recomendado")
            elif correl_analysis['tendencia_mercado'] == 'BAIXA':
                recomendacoes.append("🎯 ALTA CONVICÇÃO DE VENDA - Posicionamento defensivo recomendado")
        elif correl_analysis['consistencia_geral'] > 0.5:
            recomendacoes.append("✅ CONVICÇÃO MODERADA - Posicionamento normal recomendado")
        else:
            recomendacoes.append("⚠️  BAIXA CONVICÇÃO - Reduzir tamanho das posições")
        
        # Recomendações baseadas em backtesting
        if backtest_analysis['taxa_sucesso'] > 0.6:
            recomendacoes.append("📈 BACKTESTING POSITIVO - Ambiente favorável para trading")
        elif backtest_analysis['taxa_sucesso'] < 0.3:
            recomendacoes.append("📉 BACKTESTING NEGATIVO - Reduzir exposição ao mercado")
        else:
            recomendacoes.append("📊 BACKTESTING NEUTRO - Manter estratégias conservadoras")
        
        # Recomendações baseadas em regime
        regime_dominante = regime_analysis['regime_dominante']
        if regime_dominante == 'trending':
            recomendacoes.append("🚀 MERCADO EM TENDÊNCIA - Estratégias trend-following favorecidas")
        elif regime_dominante == 'high_volatility':
            recomendacoes.append("⚡ ALTA VOLATILIDADE - Aumentar stops e reduzir alavancagem")
        elif regime_dominante == 'low_volatility':
            recomendacoes.append("🌊 BAIXA VOLATILIDADE - Estratégias de breakout podem performar melhor")
        elif regime_dominante == 'ranging':
            recomendacoes.append("🔄 MERCADO EM RANGE - Estratégias de mean reversion recomendadas")
        
        # Recomendações específicas baseadas em combinações
        if (correl_analysis['consistencia_geral'] > 0.6 and 
            backtest_analysis['taxa_sucesso'] > 0.5 and
            regime_dominante == 'trending'):
            recomendacoes.append("💎 CONFIGURAÇÃO IDEAL - Condições ótimas para trading")
        
        # Registrar recomendação histórica
        recomendacao_record = {
            'timestamp': datetime.now(),
            'total_pares': correl_analysis['total_pares'],
            'consistencia': correl_analysis['consistencia_geral'],
            'regime': regime_dominante,
            'taxa_sucesso_backtest': backtest_analysis['taxa_sucesso'],
            'recomendacoes': recomendacoes.copy()
        }
        self.historical_recommendations.append(recomendacao_record)
        
        # Manter apenas histórico recente
        if len(self.historical_recommendations) > 100:
            self.historical_recommendations = self.historical_recommendations[-100:]
        
        return recomendacoes
    
    def get_market_outlook(self, resultados, backtest_results):
        """Retorna outlook geral do mercado - NOVO MÉTODO"""
        if not resultados:
            return "INDEFINIDO"
        
        correl_analysis = self.analyze_correlation_patterns(resultados)
        regime_analysis = self.analyze_market_regimes(resultados)
        backtest_analysis = self.analyze_backtesting_performance(backtest_results)
        
        # Score composto
        score = 0
        
        # Componente de consistência (0-40 pontos)
        score += correl_analysis['consistencia_geral'] * 40
        
        # Componente de backtesting (0-30 pontos)
        score += backtest_analysis['taxa_sucesso'] * 30
        
        # Componente de regime (0-30 pontos)
        regime_scores = {
            'trending': 25,
            'low_volatility': 20,
            'ranging': 15,
            'high_volatility': 10
        }
        score += regime_scores.get(regime_analysis['regime_dominante'], 15)
        
        # Classificar outlook
        if score >= 70:
            return "MUITO OTIMISTA"
        elif score >= 55:
            return "OTIMISTA"
        elif score >= 45:
            return "NEUTRO"
        elif score >= 30:
            return "CAUTELOSO"
        else:
            return "PESSIMISTA"
    
    def get_historical_insights(self, window=20):
        """Retorna insights do histórico recente - NOVO MÉTODO"""
        if len(self.historical_recommendations) < window:
            return "Dados insuficientes para insights históricos"
        
        recent_data = self.historical_recommendations[-window:]
        
        # Calcular métricas históricas
        consistencias = [d['consistencia'] for d in recent_data]
        taxas_sucesso = [d['taxa_sucesso_backtest'] for d in recent_data]
        
        avg_consistencia = np.mean(consistencias)
        avg_taxa_sucesso = np.mean(taxas_sucesso)
        
        insights = []
        
        if avg_consistencia > 0.6:
            insights.append("📈 Consistência histórica alta")
        elif avg_consistencia < 0.4:
            insights.append("📉 Consistência histórica baixa")
        
        if avg_taxa_sucesso > 0.6:
            insights.append("✅ Backtesting historicamente positivo")
        elif avg_taxa_sucesso < 0.4:
            insights.append("❌ Backtesting historicamente desafiador")
        
        return " | ".join(insights) if insights else "Histórico dentro da normalidade"