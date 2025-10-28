# modules/confidence_booster.py
import numpy as np
import pandas as pd

class ConfidenceBooster:
    def __init__(self):
        self.confidence_history = {}
        self.performance_tracking = {}
    
    def boost_confidence(self, par, direction, confidence, market_regime):
        """Aumenta a confiança baseado em fatores contextuais"""
        boosted_confidence = confidence
        
        # Boost por regime de mercado
        regime_boosts = {
            'trending': 0.15,
            'high_volatility': -0.10,  # Reduz confiança em alta volatilidade
            'low_volatility': 0.10,
            'ranging': 0.05
        }
        
        boosted_confidence += regime_boosts.get(market_regime, 0)
        
        # Boost por força do sinal
        if direction > 0.7 or direction < 0.3:  # Sinal forte
            boosted_confidence += 0.10
        elif 0.4 < direction < 0.6:  # Sinal fraco
            boosted_confidence -= 0.05
        
        # Boost por consistência histórica
        if par in self.confidence_history:
            recent_confidences = self.confidence_history[par][-5:]  # Últimas 5
            avg_recent_confidence = np.mean(recent_confidences)
            if confidence > avg_recent_confidence:
                boosted_confidence += 0.05
        
        # Limites de confiança
        boosted_confidence = max(0.1, min(0.95, boosted_confidence))
        
        # Armazenar histórico
        if par not in self.confidence_history:
            self.confidence_history[par] = []
        self.confidence_history[par].append(boosted_confidence)
        
        # Manter apenas histórico recente
        if len(self.confidence_history[par]) > 20:
            self.confidence_history[par] = self.confidence_history[par][-20:]
        
        return boosted_confidence
    
    def should_use_fallback(self, confidence, market_regime):
        """Decide se deve usar fallback baseado na confiança e regime"""
        min_confidence_thresholds = {
            'high_volatility': 0.5,  # Exige mais confiança em alta volatilidade
            'trending': 0.4,
            'low_volatility': 0.3,
            'ranging': 0.35
        }
        
        threshold = min_confidence_thresholds.get(market_regime, 0.4)
        return confidence < threshold