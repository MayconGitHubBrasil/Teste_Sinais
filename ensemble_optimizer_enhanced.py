# modules/ensemble_optimizer_enhanced.py
import numpy as np
from datetime import datetime, timedelta

class EnsembleOptimizerEnhanced:
    def __init__(self):
        self.performance_tracking = {}
        self.fallback_usage = {}
        self.adaptive_thresholds = {}
    
    def analyze_ensemble_performance(self, par, ensemble_confidence, fallback_used, final_confidence, market_regime):
        """Analisa performance com contexto de regime"""
        if par not in self.performance_tracking:
            self.performance_tracking[par] = []
            self.fallback_usage[par] = 0
            self.adaptive_thresholds[par] = 0.4  # Default
        
        record = {
            'ensemble_confidence': ensemble_confidence,
            'fallback_used': fallback_used,
            'final_confidence': final_confidence,
            'market_regime': market_regime,
            'timestamp': datetime.now()
        }
        
        self.performance_tracking[par].append(record)
        
        if fallback_used:
            self.fallback_usage[par] += 1
        
        # Otimizar threshold baseado no regime
        self.optimize_threshold_by_regime(par, market_regime)
        
        # Manter histórico recente
        if len(self.performance_tracking[par]) > 50:
            self.performance_tracking[par] = self.performance_tracking[par][-50:]
    
    def optimize_threshold_by_regime(self, par, current_regime):
        """Ajusta threshold baseado no regime de mercado"""
        regime_thresholds = {
            'high_volatility': 0.35,  # Mais tolerante em alta volatilidade
            'trending': 0.45,         # Mais exigente em tendência
            'low_volatility': 0.40,   # Padrão
            'ranging': 0.35           # Mais tolerante em range
        }
        
        # Threshold baseado no regime
        base_threshold = regime_thresholds.get(current_regime, 0.4)
        
        # Ajuste baseado no histórico recente
        recent_data = [r for r in self.performance_tracking.get(par, []) 
                      if r['timestamp'] > datetime.now() - timedelta(hours=24)]
        
        if recent_data:
            fallback_rate = sum(1 for r in recent_data if r['fallback_used']) / len(recent_data)
            
            # Reduzir threshold se fallback muito frequente
            if fallback_rate > 0.7:
                base_threshold *= 0.8  # Reduz 20%
            elif fallback_rate < 0.3:
                base_threshold *= 1.1  # Aumenta 10%
        
        self.adaptive_thresholds[par] = max(0.2, min(0.6, base_threshold))
    
    def get_optimized_threshold(self, par):
        """Retorna threshold otimizado"""
        return self.adaptive_thresholds.get(par, 0.35)  # Default mais baixo
    
    def get_performance_report(self):
        """Relatório de performance do ensemble"""
        report = {}
        for par, history in self.performance_tracking.items():
            if history:
                fallback_rate = sum(1 for h in history if h['fallback_used']) / len(history)
                avg_ensemble_conf = np.mean([h['ensemble_confidence'] for h in history])
                avg_final_conf = np.mean([h['final_confidence'] for h in history])
                
                report[par] = {
                    'fallback_rate': fallback_rate,
                    'avg_ensemble_confidence': avg_ensemble_conf,
                    'avg_final_confidence': avg_final_conf,
                    'current_threshold': self.adaptive_thresholds.get(par, 0.4),
                    'total_samples': len(history)
                }
        
        return report