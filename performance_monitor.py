# modules/performance_monitor.py
import pandas as pd
import numpy as np
from datetime import datetime, timedelta

class PerformanceMonitor:
    def __init__(self):
        self.metrics_history = []
        self.alert_thresholds = {
            'sharpe_ratio': 1.5,
            'max_drawdown': 0.10,
            'win_rate': 0.55,
            'profit_factor': 1.3
        }
    
    def calculate_comprehensive_metrics(self, returns, trades=None):
        """Calcula métricas abrangentes de performance"""
        if len(returns) == 0:
            return {}
        
        # Métricas básicas
        total_return = (1 + returns).prod() - 1
        annual_return = (1 + total_return) ** (252/len(returns)) - 1
        volatility = returns.std() * np.sqrt(252)
        sharpe = annual_return / volatility if volatility > 0 else 0
        
        # Drawdown
        cumulative = (1 + returns).cumprod()
        running_max = cumulative.expanding().max()
        drawdown = (cumulative - running_max) / running_max
        max_drawdown = drawdown.min()
        
        # Métricas avançadas
        downside_returns = returns[returns < 0]
        sortino = annual_return / (downside_returns.std() * np.sqrt(252)) if len(downside_returns) > 0 else 0
        
        # Calmar Ratio
        calmar = annual_return / abs(max_drawdown) if max_drawdown != 0 else 0
        
        # VaR e CVaR
        var_95 = returns.quantile(0.05)
        cvar_95 = returns[returns <= var_95].mean()
        
        metrics = {
            'timestamp': datetime.now(),
            'total_return': total_return,
            'annual_return': annual_return,
            'volatility': volatility,
            'sharpe_ratio': sharpe,
            'sortino_ratio': sortino,
            'calmar_ratio': calmar,
            'max_drawdown': max_drawdown,
            'var_95': var_95,
            'cvar_95': cvar_95,
            'win_rate': len(returns[returns > 0]) / len(returns) if len(returns) > 0 else 0,
            'profit_factor': -returns[returns > 0].sum() / returns[returns < 0].sum() if returns[returns < 0].sum() != 0 else 0
        }
        
        self.metrics_history.append(metrics)
        return metrics
    
    def check_alert_conditions(self, metrics):
        """Verifica condições de alerta baseado nas métricas"""
        alerts = []
        
        for metric, threshold in self.alert_thresholds.items():
            if metric in metrics:
                if metric in ['sharpe_ratio', 'win_rate', 'profit_factor']:
                    if metrics[metric] < threshold:
                        alerts.append(f"ALERTA: {metric} = {metrics[metric]:.3f} < {threshold}")
                elif metric == 'max_drawdown':
                    if abs(metrics[metric]) > threshold:
                        alerts.append(f"ALERTA: {metric} = {metrics[metric]:.3f} > {threshold}")
        
        return alerts