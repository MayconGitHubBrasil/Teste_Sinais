# modules/meta_risk_manager.py
import numpy as np
import pandas as pd
from scipy import stats

class MetaRiskManager:
    def __init__(self):
        self.portfolio_correlations = {}
        self.market_regimes = {}
    
    def calculate_value_at_risk(self, returns, confidence=0.95):
        """Calcula Value at Risk usando métodos paramétricos e históricos"""
        # Método paramétrico (normal)
        var_parametric = returns.std() * stats.norm.ppf(confidence)
        
        # Método histórico
        var_historical = -np.percentile(returns, (1 - confidence) * 100)
        
        return {
            'parametric_var': var_parametric,
            'historical_var': var_historical,
            'confidence_level': confidence
        }
    
    def analyze_correlation_risk(self, price_data):
        """Analisa risco de correlação entre pares"""
        correlations = price_data.pct_change().corr()
        
        # Identificar correlações extremas
        high_correlation = correlations[correlations > 0.8].count().sum() / 2
        negative_correlation = correlations[correlations < -0.5].count().sum() / 2
        
        risk_score = 0
        if high_correlation > 3:  # Muitos pares altamente correlacionados
            risk_score += 30
        if negative_correlation > 2:  # Muitas correlações negativas fortes
            risk_score += 20
        
        return {
            'correlation_matrix': correlations,
            'high_correlation_pairs': high_correlation,
            'negative_correlation_pairs': negative_correlation,
            'correlation_risk_score': risk_score
        }
    
    def detect_black_swan_risk(self, returns, lookback=252):
        """Detecta risco de eventos extremos (Black Swan)"""
        if len(returns) < lookback:
            lookback = len(returns)
        
        recent_returns = returns[-lookback:]
        
        # Kurtosis (fat tails)
        kurt = stats.kurtosis(recent_returns)
        
        # Extreme moves
        extreme_down = (recent_returns < recent_returns.quantile(0.01)).sum()
        extreme_up = (recent_returns > recent_returns.quantile(0.99)).sum()
        
        # Volatility clustering
        vol_clustering = recent_returns.rolling(10).std().autocorr()
        
        black_swan_risk = 0
        if kurt > 3:  # Fat tails
            black_swan_risk += 25
        if extreme_down > lookback * 0.02:  # Muitos movimentos extremos
            black_swan_risk += 25
        if abs(vol_clustering) > 0.3:  # Forte clustering de volatilidade
            black_swan_risk += 20
        
        return {
            'kurtosis': kurt,
            'extreme_down_moves': extreme_down,
            'extreme_up_moves': extreme_up,
            'volatility_clustering': vol_clustering,
            'black_swan_risk_score': black_swan_risk
        }