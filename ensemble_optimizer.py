# modules/ensemble_optimizer.py
import numpy as np

class EnsembleOptimizer:
    def __init__(self):
        self.performance_tracking = {}
        self.fallback_usage = {}
    
    def analyze_ensemble_performance(self, par, ensemble_confidence, fallback_used, final_confidence):
        """Analisa performance do ensemble vs fallback"""
        if par not in self.performance_tracking:
            self.performance_tracking[par] = []
            self.fallback_usage[par] = 0
        
        self.performance_tracking[par].append({
            'ensemble_confidence': ensemble_confidence,
            'fallback_used': fallback_used,
            'final_confidence': final_confidence,
            'timestamp': np.datetime64('now')
        })
        
        if fallback_used:
            self.fallback_usage[par] += 1
        
        # Manter apenas histórico recente
        if len(self.performance_tracking[par]) > 50:
            self.performance_tracking[par] = self.performance_tracking[par][-50:]
    
    def should_adjust_ensemble_threshold(self, par):
        """Decide se deve ajustar threshold do ensemble"""
        if par not in self.performance_tracking or len(self.performance_tracking[par]) < 10:
            return False
        
        recent_data = self.performance_tracking[par][-10:]
        fallback_rate = sum(1 for x in recent_data if x['fallback_used']) / len(recent_data)
        
        # Se fallback usado em mais de 60% dos casos, ajustar threshold
        return fallback_rate > 0.6
    
    def get_optimized_threshold(self, par, current_threshold=0.4):
        """Retorna threshold otimizado"""
        if self.should_adjust_ensemble_threshold(par):
            # Reduzir threshold para usar menos fallback
            new_threshold = max(0.2, current_threshold - 0.1)
            print(f"🔧 Ajustando threshold do ensemble {par}: {current_threshold} → {new_threshold}")
            return new_threshold
        return current_threshold