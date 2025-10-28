# modules/confidence_booster_enhanced.py
import numpy as np

class ConfidenceBoosterEnhanced:
    def __init__(self):
        self.confidence_history = {}
        self.regime_effectiveness = {}
    
    def boost_confidence_enhanced(self, par, direction, confidence, market_regime, fallback_used=False):
        """Boost de confiança mais inteligente"""
        boosted_confidence = confidence
        
        # Boost baseado no regime - MAIS AGRESSIVO
        regime_boosts = {
            'trending': 0.25,        # Maior boost em tendência
            'high_volatility': 0.10, # Boost moderado
            'low_volatility': 0.20,  # Boost bom
            'ranging': 0.15          # Boost decente
        }
        
        boosted_confidence += regime_boosts.get(market_regime, 0.10)
        
        # Boost por decisividade da direção - MAIS AGRESSIVO
        if direction > 0.7 or direction < 0.3:  # Sinal forte
            decisiveness_boost = min(0.25, abs(direction - 0.5) * 0.5)
            boosted_confidence += decisiveness_boost
        elif direction > 0.6 or direction < 0.4:  # Sinal moderado
            decisiveness_boost = min(0.15, abs(direction - 0.5) * 0.3)
            boosted_confidence += decisiveness_boost
        
        # Boost se não usou fallback (ensemble confiável)
        if not fallback_used and confidence > 0.3:
            boosted_confidence += 0.10
        
        # Boost por consistência histórica
        if par in self.confidence_history:
            recent_confidences = self.confidence_history[par][-5:]
            avg_recent = np.mean(recent_confidences)
            if confidence > avg_recent:
                boosted_confidence += 0.05
        
        # Limites realistas mas mais altos
        boosted_confidence = max(0.15, min(0.92, boosted_confidence))
        
        # Armazenar histórico
        if par not in self.confidence_history:
            self.confidence_history[par] = []
        self.confidence_history[par].append(boosted_confidence)
        
        # Manter histórico limitado
        if len(self.confidence_history[par]) > 20:
            self.confidence_history[par] = self.confidence_history[par][-20:]
        
        return boosted_confidence