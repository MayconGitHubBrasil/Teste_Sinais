# modules/dynamic_ensemble_enhanced.py
import numpy as np
import pandas as pd

class DynamicEnsembleEnhanced:
    def __init__(self):
        self.models = {}
        self.model_weights = {}
        self.market_regimes = ['high_volatility', 'low_volatility', 'trending', 'ranging']
        self.current_regime = None
        self.regime_history = []
    
    def detect_market_regime_enhanced(self, df, window=50):
        """Detecta regime com mais precisão"""
        if len(df) < window:
            return 'ranging'
            
        returns = df['close'].pct_change().dropna()
        
        if len(returns) < window:
            return 'ranging'
        
        # Características do regime
        volatility = returns.rolling(window).std().iloc[-1]
        trend_strength = abs(df['close'].pct_change(window).iloc[-1])
        
        # ADX para força da tendência
        high = df['high'].values.astype(np.float64)
        low = df['low'].values.astype(np.float64)
        close = df['close'].values.astype(np.float64)
        
        try:
            import talib
            adx = talib.ADX(high, low, close, timeperiod=14)
            adx_current = adx[-1] if not np.isnan(adx[-1]) else 0
        except:
            adx_current = 0
        
        # Classificar regime com thresholds mais realistas
        if volatility > returns.std() * 2.0:  # Mais sensível
            regime = 'high_volatility'
        elif adx_current > 25 and trend_strength > 0.03:  # Tendência clara
            regime = 'trending'
        elif adx_current < 20 and volatility < returns.std() * 0.8:  # Mercado calmo
            regime = 'low_volatility'
        else:
            regime = 'ranging'
        
        self.current_regime = regime
        self.regime_history.append(regime)
        
        return regime
    
    def calculate_regime_weights_enhanced(self, regime):
        """Pesos mais agressivos para evitar neutralidade"""
        regime_weights = {
            'high_volatility': {'random_forest': 0.6, 'xgboost': 0.2, 'lstm': 0.2},
            'low_volatility': {'random_forest': 0.3, 'xgboost': 0.5, 'lstm': 0.2},
            'trending': {'random_forest': 0.2, 'xgboost': 0.3, 'lstm': 0.5},
            'ranging': {'random_forest': 0.4, 'xgboost': 0.4, 'lstm': 0.2}
        }
        
        return regime_weights.get(regime, {'random_forest': 0.4, 'xgboost': 0.4, 'lstm': 0.2})
    
    def dynamic_predict_enhanced(self, df, model_predictions):
        """Previsão mais decisiva - CORRIGIDA"""
        regime = self.detect_market_regime_enhanced(df)
        weights = self.calculate_regime_weights_enhanced(regime)
        
        # Combinação ponderada com bias para decisão
        weighted_prediction = 0
        total_confidence = 0
        
        for model_name, prediction in model_predictions.items():
            if model_name in weights:
                direction, confidence = prediction
                weight = weights[model_name]
                
                # Transformar direção para -1 a 1 (mais decisivo)
                decisive_direction = (direction - 0.5) * 2
                
                weighted_prediction += decisive_direction * weight * confidence
                total_confidence += weight * confidence
        
        if total_confidence > 0:
            # Converter de volta para 0-1 com viés mais decisivo
            final_decisive = weighted_prediction / total_confidence
            final_direction = (final_decisive + 1) / 2
            
            # Aumentar confiança baseado na decisividade
            decisiveness = abs(final_decisive)
            final_confidence = min(0.95, total_confidence * (1 + decisiveness))
        else:
            final_direction = 0.5
            final_confidence = 0.3
        
        # Forçar decisão se confiança for alta
        if final_confidence > 0.6:
            if final_direction > 0.55:
                final_direction = min(0.8, final_direction + 0.1)
            elif final_direction < 0.45:
                final_direction = max(0.2, final_direction - 0.1)
        
        print(f"🎯 Ensemble Dinâmico Aprimorado - Regime: {regime}")
        print(f"   Pesos: {weights}")
        print(f"   Direção Final: {final_direction:.3f}, Confiança: {final_confidence:.3f}")
        
        return final_direction, final_confidence