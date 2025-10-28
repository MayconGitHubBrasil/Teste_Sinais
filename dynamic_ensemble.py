# modules/dynamic_ensemble.py
import numpy as np
import pandas as pd
from sklearn.ensemble import VotingClassifier
from sklearn.metrics import accuracy_score

class DynamicEnsemble:
    def __init__(self):
        self.models = {}
        self.model_weights = {}
        self.market_regimes = ['high_volatility', 'low_volatility', 'trending', 'ranging']
        self.current_regime = None
    
    def detect_market_regime(self, df, window=50):
        """Detecta o regime atual do mercado"""
        returns = df['close'].pct_change().dropna()
        
        # Características do regime
        volatility = returns.rolling(window).std().iloc[-1]
        trend_strength = abs(df['close'].pct_change(window).iloc[-1])
        autocorrelation = returns.autocorr()
        
        # Classificar regime
        if volatility > returns.std() * 1.5:
            regime = 'high_volatility'
        elif trend_strength > 0.05:
            regime = 'trending'
        elif abs(autocorrelation) < 0.1:
            regime = 'ranging'
        else:
            regime = 'low_volatility'
        
        self.current_regime = regime
        return regime
    
    def calculate_regime_weights(self, regime):
        """Calcula pesos dos modelos baseado no regime"""
        regime_weights = {
            'high_volatility': {'random_forest': 0.4, 'xgboost': 0.3, 'lstm': 0.3},
            'low_volatility': {'random_forest': 0.3, 'xgboost': 0.4, 'lstm': 0.3},
            'trending': {'random_forest': 0.2, 'xgboost': 0.3, 'lstm': 0.5},
            'ranging': {'random_forest': 0.5, 'xgboost': 0.3, 'lstm': 0.2}
        }
        
        return regime_weights.get(regime, {'random_forest': 0.33, 'xgboost': 0.33, 'lstm': 0.34})
    
    def dynamic_predict(self, df, model_predictions):
        """Previsão dinâmica baseada no regime"""
        regime = self.detect_market_regime(df)
        weights = self.calculate_regime_weights(regime)
        
        # Combinação ponderada
        weighted_prediction = 0
        total_weight = 0
        
        for model_name, prediction in model_predictions.items():
            if model_name in weights:
                direction, confidence = prediction
                weight = weights[model_name]
                weighted_prediction += direction * weight * confidence
                total_weight += weight * confidence
        
        if total_weight > 0:
            final_direction = weighted_prediction / total_weight
            final_confidence = min(0.95, total_weight)  # Cap confidence
        else:
            final_direction = 0.5
            final_confidence = 0.3
        
        print(f"🎯 Ensemble Dinâmico - Regime: {regime}")
        print(f"   Pesos: {weights}")
        print(f"   Direção Final: {final_direction:.3f}, Confiança: {final_confidence:.3f}")
        
        return final_direction, final_confidence