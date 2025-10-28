# modules/advanced_backtester_fixed.py
import pandas as pd
import numpy as np
from datetime import datetime, timedelta

class MultiStrategyBacktesterFixed:
    def __init__(self, capital=10000):
        self.capital = capital
        self.strategies = {}
        self.results = {}
    
    def add_strategy(self, name, strategy_function):
        self.strategies[name] = strategy_function
    
    def mean_reversion_strategy(self, df, lookback=20, z_threshold=2):
        """Estratégia de mean reversion"""
        signals = pd.DataFrame(index=df.index)
        signals['price'] = df['close']
        signals['sma'] = signals['price'].rolling(window=lookback).mean()
        signals['std'] = signals['price'].rolling(window=lookback).std()
        signals['z_score'] = (signals['price'] - signals['sma']) / signals['std']
        
        signals['position'] = 0
        signals.loc[signals['z_score'] < -z_threshold, 'position'] = 1  # Compra
        signals.loc[signals['z_score'] > z_threshold, 'position'] = -1  # Venda
        
        return signals['position']
    
    def momentum_strategy(self, df, short_window=10, long_window=30):
        """Estratégia de momentum com médias móveis"""
        signals = pd.DataFrame(index=df.index)
        signals['price'] = df['close']
        signals['short_mavg'] = signals['price'].rolling(window=short_window).mean()
        signals['long_mavg'] = signals['price'].rolling(window=long_window).mean()
        
        signals['position'] = 0
        signals.loc[signals['short_mavg'] > signals['long_mavg'], 'position'] = 1
        signals.loc[signals['short_mavg'] < signals['long_mavg'], 'position'] = -1
        
        return signals['position']
    
    def breakout_strategy(self, df, window=20):
        """Estratégia de breakout"""
        signals = pd.DataFrame(index=df.index)
        signals['price'] = df['close']
        signals['high'] = df['high'].rolling(window=window).max()
        signals['low'] = df['low'].rolling(window=window).min()
        
        signals['position'] = 0
        signals.loc[signals['price'] > signals['high'].shift(1), 'position'] = 1
        signals.loc[signals['price'] < signals['low'].shift(1), 'position'] = -1
        
        return signals['position']
    
    def calculate_strategy_returns(self, df, strategy_signal):
        """Calcula retornos de uma estratégia"""
        signals = strategy_signal(df)
        returns = df['close'].pct_change()
        strategy_returns = signals.shift(1) * returns
        
        return strategy_returns.dropna()
    
    def calculate_sharpe(self, returns, risk_free_rate=0.02):
        """Calcula Sharpe Ratio anualizado"""
        excess_returns = returns - risk_free_rate / 252
        if len(excess_returns) == 0 or excess_returns.std() == 0:
            return 0
        return np.sqrt(252) * excess_returns.mean() / excess_returns.std()
    
    def monte_carlo_simulation(self, returns, n_simulations=1000, days=63):
        """Simulação Monte Carlo para análise de risco - CORRIGIDA"""
        if len(returns) == 0:
            return {
                'expected_return': 0,
                'var_95': 0,
                'cvar_95': 0,
                'max_drawdown_simulated': 0
            }
        
        simulated_returns = []
        
        for _ in range(n_simulations):
            # Bootstrap sampling com replacement
            sample_returns = np.random.choice(returns.values, size=days, replace=True)
            cumulative_return = (1 + sample_returns).prod() - 1
            simulated_returns.append(cumulative_return)
        
        simulated_returns = np.array(simulated_returns)
        var_95 = np.percentile(simulated_returns, 5)  # 5% worst case
        
        # CORREÇÃO: Usar máscara booleana corretamente
        cvar_mask = simulated_returns <= var_95
        cvar_95 = simulated_returns[cvar_mask].mean() if np.any(cvar_mask) else var_95
        
        return {
            'expected_return': np.mean(simulated_returns),
            'var_95': var_95,
            'cvar_95': cvar_95,
            'max_drawdown_simulated': np.min(simulated_returns)
        }