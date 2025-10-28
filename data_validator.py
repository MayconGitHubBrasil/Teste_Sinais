# modules/data_validator.py
import pandas as pd
import numpy as np
from datetime import datetime

class ForexDataValidator:
    @staticmethod
    def validate_price_data(df):
        """Valida dados de preço com múltiplas verificações"""
        if df.empty:
            raise ValueError("DataFrame vazio")
        
        required_columns = ['open', 'high', 'low', 'close']
        missing_cols = [col for col in required_columns if col not in df.columns]
        if missing_cols:
            raise ValueError(f"Colunas faltando: {missing_cols}")
        
        # Verificar valores nulos
        if df[required_columns].isnull().any().any():
            raise ValueError("Dados contém valores nulos")
        
        # Verificar consistência de preços
        if not (df['low'] <= df['close']).all() or not (df['close'] <= df['high']).all():
            raise ValueError("Inconsistência nos preços: low <= close <= high")
        
        # Verificar gaps extremos (mais de 10%)
        price_changes = df['close'].pct_change().abs()
        extreme_moves = price_changes > 0.1
        if extreme_moves.any():
            print(f"⚠️  Alert: {extreme_moves.sum()} movimentos extremos detectados")
        
        # Verificar volume (se disponível)
        if 'volume' in df.columns:
            negative_volume = df['volume'] < 0
            if negative_volume.any():
                raise ValueError("Volume negativo detectado")
        
        return True
    
    @staticmethod
    def detect_outliers_iqr(df, column='close', multiplier=3):
        """Detecta outliers usando IQR method"""
        Q1 = df[column].quantile(0.25)
        Q3 = df[column].quantile(0.75)
        IQR = Q3 - Q1
        lower_bound = Q1 - multiplier * IQR
        upper_bound = Q3 + multiplier * IQR
        
        outliers = df[(df[column] < lower_bound) | (df[column] > upper_bound)]
        return outliers
    
    @staticmethod
    def clean_price_data(df):
        """Limpa e prepara dados para análise"""
        # Remover duplicatas
        df = df.drop_duplicates()
        
        # Ordenar por datetime
        if 'datetime' in df.columns:
            df = df.sort_values('datetime')
        
        # Forward fill para pequenos gaps
        df = df.ffill()
        
        return df