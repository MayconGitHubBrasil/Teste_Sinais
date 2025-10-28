# modules/fallback_predictor.py
import pandas as pd
import numpy as np
import talib

class FallbackPredictor:
    def __init__(self):
        self.fallback_methods = ['technical_momentum', 'price_action', 'volatility_breakout']
    
    def technical_momentum_fallback(self, df):
        """Fallback baseado em momentum técnico"""
        if len(df) < 20:
            return 0.5, 0.5
        
        close = df['close'].values.astype(np.float64)
        
        # RSI
        rsi = talib.RSI(close, 14)
        current_rsi = rsi[-1] if not np.isnan(rsi[-1]) else 50
        
        # MACD
        macd, macd_signal, _ = talib.MACD(close)
        macd_current = macd[-1] if not np.isnan(macd[-1]) else 0
        
        # Médias móveis
        sma_20 = talib.SMA(close, 20)[-1]
        sma_50 = talib.SMA(close, 50)[-1]
        
        # Lógica de decisão
        score = 0
        
        # RSI
        if current_rsi > 60:
            score += 1
        elif current_rsi < 40:
            score -= 1
        
        # MACD
        if macd_current > 0:
            score += 1
        else:
            score -= 1
        
        # Médias
        if sma_20 > sma_50:
            score += 1
        else:
            score -= 1
        
        # Converter para direção 0-1
        direction = 0.5 + (score * 0.15)
        direction = max(0.2, min(0.8, direction))
        
        # Confiança baseada na consistência
        consistency = abs(score) / 3.0
        confidence = 0.4 + (consistency * 0.3)
        
        return direction, confidence
    
    def get_fallback_prediction(self, df, method='technical_momentum'):
        """Obtém previsão de fallback"""
        if method == 'technical_momentum':
            return self.technical_momentum_fallback(df)
        else:
            return 0.5, 0.5