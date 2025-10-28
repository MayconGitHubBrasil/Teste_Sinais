# modules/technical_analyzer.py (VERSÃO AVANÇADA)
import pandas as pd
import numpy as np
import talib
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from modules.database_manager import DatabaseManager

class AdvancedTechnicalAnalyzer:
    def __init__(self):
        self.db = DatabaseManager()
        print("ANALISADOR TÉCNICO AVANÇADO INICIALIZADO")
    
    def calcular_indicadores_completos(self, dados):
        """Calcular 20+ indicadores técnicos"""
        close = dados['close'].values
        high = dados['high'].values
        low = dados['low'].values
        volume = dados['volume'].values if 'volume' in dados else np.zeros(len(close))
        
        # Garantir que temos dados suficientes
        if len(close) < 50:
            return self._indicadores_padrao(close[-1] if len(close) > 0 else 1.0)
        
        indicadores = {}
        
        try:
            # === TENDÊNCIA ===
            indicadores['SMA_20'] = talib.SMA(close, 20)[-1]
            indicadores['SMA_50'] = talib.SMA(close, 50)[-1]
            indicadores['SMA_200'] = talib.SMA(close, 200)[-1] if len(close) >= 200 else close[-1]
            indicadores['EMA_12'] = talib.EMA(close, 12)[-1]
            indicadores['EMA_26'] = talib.EMA(close, 26)[-1]
            indicadores['ADX'] = talib.ADX(high, low, close, 14)[-1]
            indicadores['ADXR'] = talib.ADXR(high, low, close, 14)[-1]
            
            # === MOMENTUM ===
            indicadores['RSI'] = talib.RSI(close, 14)[-1]
            indicadores['RSI_21'] = talib.RSI(close, 21)[-1]
            stoch_k, stoch_d = talib.STOCH(high, low, close)
            indicadores['STOCH_K'] = stoch_k[-1]
            indicadores['STOCH_D'] = stoch_d[-1]
            indicadores['WILLR'] = talib.WILLR(high, low, close, 14)[-1]
            indicadores['CCI'] = talib.CCI(high, low, close, 14)[-1]
            indicadores['ULTOSC'] = talib.ULTOSC(high, low, close)[-1]
            
            # === VOLATILIDADE ===
            indicadores['ATR'] = talib.ATR(high, low, close, 14)[-1]
            indicadores['NATR'] = talib.NATR(high, low, close, 14)[-1]
            indicadores['TRANGE'] = talib.TRANGE(high, low, close)[-1]
            
            # === VOLUME ===
            if np.any(volume) and not np.all(volume == 0):
                indicadores['OBV'] = talib.OBV(close, volume)[-1]
                indicadores['AD'] = talib.AD(high, low, close, volume)[-1]
                indicadores['ADOSC'] = talib.ADOSC(high, low, close, volume, fastperiod=3, slowperiod=10)[-1]
            else:
                indicadores['OBV'] = 0
                indicadores['AD'] = 0
                indicadores['ADOSC'] = 0
            
            # === CICLOS ===
            indicadores['HT_TRENDLINE'] = talib.HT_TRENDLINE(close)[-1]
            sine, leadsine = talib.HT_SINE(close)
            indicadores['SINE'] = sine[-1]
            indicadores['LEADSINE'] = leadsine[-1]
            
            # === PADRÕES CANDLESTICK ===
            open_data = dados['open'].values if 'open' in dados else close
            indicadores['CDLDOJI'] = talib.CDLDOJI(open_data, high, low, close)[-1]
            indicadores['CDLHAMMER'] = talib.CDLHAMMER(open_data, high, low, close)[-1]
            
            # === BANDAS E CANAIS ===
            bb_upper, bb_middle, bb_lower = talib.BBANDS(close, 20, 2, 2)
            indicadores['BB_UPPER'] = bb_upper[-1]
            indicadores['BB_MIDDLE'] = bb_middle[-1]
            indicadores['BB_LOWER'] = bb_lower[-1]
            indicadores['SAR'] = talib.SAR(high, low, acceleration=0.02, maximum=0.2)[-1]
            
        except Exception as e:
            print(f"ERRO CALCULO INDICADORES: {e}")
            return self._indicadores_padrao(close[-1] if len(close) > 0 else 1.0)
        
        return indicadores
    
    def _indicadores_padrao(self, preco):
        """Retornar indicadores padrão em caso de erro"""
        return {
            'SMA_20': preco, 'SMA_50': preco, 'SMA_200': preco,
            'EMA_12': preco, 'EMA_26': preco, 'ADX': 25, 'ADXR': 25,
            'RSI': 50, 'RSI_21': 50, 'STOCH_K': 50, 'STOCH_D': 50,
            'WILLR': -50, 'CCI': 0, 'ULTOSC': 50, 'ATR': 0.001,
            'NATR': 0.1, 'TRANGE': 0.001, 'OBV': 0, 'AD': 0, 'ADOSC': 0,
            'HT_TRENDLINE': preco, 'SINE': 0, 'LEADSINE': 0,
            'CDLDOJI': 0, 'CDLHAMMER': 0, 'BB_UPPER': preco * 1.02,
            'BB_MIDDLE': preco, 'BB_LOWER': preco * 0.98, 'SAR': preco
        }

    def analisar_tendencia_multi_timeframe(self, par):
        """Análise de tendência em múltiplos timeframes"""
        conn = self.db.get_connection()
        
        try:
            # Dados para diferentes timeframes
            timeframes = {
                'M15': 96,   # 4 dias em 15min
                'H1': 168,   # 7 dias em 1h
                'H4': 84,    # 14 dias em 4h
                'D1': 60     # 60 dias
            }
            
            analise_timeframes = {}
            
            for tf, limite in timeframes.items():
                query = f"""
                    SELECT datetime, open, high, low, close, volume
                    FROM precios_forex 
                    WHERE par = ? 
                    ORDER BY datetime DESC 
                    LIMIT ?
                """
                df = pd.read_sql_query(query, conn, params=(par, limite))
                
                if len(df) > 20:
                    df = df.sort_values('datetime')
                    indicadores = self.calcular_indicadores_completos(df)
                    
                    # Determinar tendência
                    tendencia = self.determinar_tendencia(indicadores)
                    forca_tendencia = self.calcular_forca_tendencia(indicadores)
                    
                    analise_timeframes[tf] = {
                        'tendencia': tendencia,
                        'forca': forca_tendencia,
                        'preco_atual': df['close'].iloc[-1],
                        'indicadores': indicadores
                    }
            
            return analise_timeframes
            
        except Exception as e:
            print(f"ERRO ANALISE TIMEFRAMES {par}: {e}")
            return {}
        finally:
            if conn:
                conn.close()
    
    def determinar_tendencia(self, indicadores):
        """Determinar direção da tendência baseado em múltiplos indicadores"""
        pontos_alta = 0
        pontos_baixa = 0
        
        # SMA
        if indicadores['SMA_20'] > indicadores['SMA_50']:
            pontos_alta += 2
        else:
            pontos_baixa += 2
        
        # EMA
        if indicadores['EMA_12'] > indicadores['EMA_26']:
            pontos_alta += 2
        else:
            pontos_baixa += 2
        
        # ADX - Força da tendência
        if indicadores['ADX'] > 25:
            if pontos_alta > pontos_baixa:
                pontos_alta += 3
            else:
                pontos_baixa += 3
        
        # RSI
        if indicadores['RSI'] > 50:
            pontos_alta += 1
        else:
            pontos_baixa += 1
        
        if pontos_alta > pontos_baixa + 2:
            return "ALTA"
        elif pontos_baixa > pontos_alta + 2:
            return "BAIXA"
        else:
            return "LATERAL"
    
    def calcular_forca_tendencia(self, indicadores):
        """Calcular força da tendência (0-100)"""
        forca = 0
        
        # ADX - principal indicador de força
        if indicadores['ADX'] > 50:
            forca += 40
        elif indicadores['ADX'] > 25:
            forca += 25
        elif indicadores['ADX'] > 20:
            forca += 15
        
        # Consistência entre médias
        if (indicadores['SMA_20'] > indicadores['SMA_50'] and 
            indicadores['EMA_12'] > indicadores['EMA_26']):
            forca += 20
        
        # RSI em território claro
        if indicadores['RSI'] > 70 or indicadores['RSI'] < 30:
            forca += 15
        
        # Volatilidade controlada
        if indicadores['ATR'] / indicadores['SMA_20'] < 0.02:  # Baixa volatilidade relativa
            forca += 10
        
        return min(forca, 100)
    
    def identificar_suportes_resistencias(self, dados):
        """Identificar níveis de suporte e resistência"""
        close = dados['close'].values
        
        if len(close) < 40:
            return {'suportes': [], 'resistencias': [], 'preco_atual': close[-1] if len(close) > 0 else 0}
        
        # Método simples: máximos e mínimos recentes
        window = 20
        suportes = []
        resistencias = []
        
        for i in range(window, len(close) - window):
            # Resistência: máximo local
            if close[i] == max(close[i-window:i+window]):
                resistencias.append(close[i])
            # Suporte: mínimo local
            if close[i] == min(close[i-window:i+window]):
                suportes.append(close[i])
        
        # Manter apenas os níveis mais fortes
        suportes_fortes = sorted(list(set(suportes)))[-3:] if suportes else []
        resistencias_fortes = sorted(list(set(resistencias)))[:3] if resistencias else []
        
        return {
            'suportes': suportes_fortes,
            'resistencias': resistencias_fortes,
            'preco_atual': close[-1]
        }
    
    def analisar_par_avancado(self, par):
        """Análise técnica avançada completa"""
        conn = self.db.get_connection()
        
        try:
            # Dados para análise
            query = """
                SELECT datetime, open, high, low, close, volume
                FROM precios_forex 
                WHERE par = ? 
                ORDER BY datetime DESC 
                LIMIT 200
            """
            df = pd.read_sql_query(query, conn, params=(par,))
            
            if len(df) < 50:
                return None
            
            df = df.sort_values('datetime')
            
            # Análise multi-timeframe
            analise_timeframes = self.analisar_tendencia_multi_timeframe(par)
            
            # Indicadores completos
            indicadores = self.calcular_indicadores_completos(df)
            
            # Suportes e resistências
            sr = self.identificar_suportes_resistencias(df)
            
            # Pontuação final
            pontuacao = self.calcular_pontuacao_completa(indicadores, analise_timeframes, sr)
            
            # Determinar sinal
            if pontuacao >= 70:
                sinal = "COMPRA_FORTE"
            elif pontuacao >= 60:
                sinal = "COMPRA"
            elif pontuacao <= 30:
                sinal = "VENDA_FORTE"
            elif pontuacao <= 40:
                sinal = "VENDA"
            else:
                sinal = "NEUTRO"
            
            resultado = {
                'par': par,
                'sinal': sinal,
                'pontuacao': pontuacao,
                'preco_atual': df['close'].iloc[-1],
                'tendencia_principal': analise_timeframes.get('H4', {}).get('tendencia', 'LATERAL'),
                'forca_tendencia': analise_timeframes.get('H4', {}).get('forca', 0),
                'suportes': sr['suportes'],
                'resistencias': sr['resistencias'],
                'indicadores_chave': {
                    'RSI': indicadores.get('RSI', 50),
                    'ADX': indicadores.get('ADX', 0),
                    'SMA_20': indicadores.get('SMA_20', 0),
                    'SMA_50': indicadores.get('SMA_50', 0),
                    'BB_UPPER': indicadores.get('BB_UPPER', 0),
                    'BB_LOWER': indicadores.get('BB_LOWER', 0)
                },
                'timestamp': pd.Timestamp.now()
            }
            
            return resultado
            
        except Exception as e:
            print(f"ERRO ANALISE AVANÇADA {par}: {e}")
            return None
        finally:
            if conn:
                conn.close()
    
    def calcular_pontuacao_completa(self, indicadores, analise_timeframes, sr):
        """Calcular pontuação completa (0-100)"""
        pontuacao = 50  # Base
        
        # === TENDÊNCIA (0-30 pontos) ===
        tendencia_h4 = analise_timeframes.get('H4', {}).get('tendencia', 'LATERAL')
        forca_h4 = analise_timeframes.get('H4', {}).get('forca', 0)
        
        if tendencia_h4 == "ALTA":
            pontuacao += 15
        elif tendencia_h4 == "BAIXA":
            pontuacao -= 15
        
        pontuacao += (forca_h4 - 50) * 0.3  # Ajuste por força
        
        # === MOMENTUM (0-25 pontos) ===
        rsi = indicadores.get('RSI', 50)
        if 30 < rsi < 70:  # Zona neutra
            pontuacao += 10
        elif rsi > 70:  # Sobrecomprado
            pontuacao -= 10
        elif rsi < 30:  # Sobrevendido
            pontuacao += 10
        
        stoch_k = indicadores.get('STOCH_K', 50)
        if stoch_k > 80:
            pontuacao -= 5
        elif stoch_k < 20:
            pontuacao += 5
        
        # === VOLATILIDADE (0-20 pontos) ===
        atr_relativo = indicadores.get('ATR', 0) / indicadores.get('SMA_20', 1)
        if atr_relativo < 0.01:  # Baixa volatilidade
            pontuacao += 10
        elif atr_relativo > 0.03:  # Alta volatilidade
            pontuacao -= 10
        
        # === SUPORTE/RESISTÊNCIA (0-25 pontos) ===
        preco_atual = sr['preco_atual']
        distancia_suporte = min([abs(preco_atual - s) for s in sr['suportes']]) if sr['suportes'] else 1
        distancia_resistencia = min([abs(preco_atual - r) for r in sr['resistencias']]) if sr['resistencias'] else 1
        
        if distancia_suporte < distancia_resistencia:
            pontuacao += 10  # Mais perto do suporte
        else:
            pontuacao -= 10  # Mais perto da resistência
        
        return max(0, min(100, int(pontuacao)))

# Mantemos compatibilidade com o sistema existente
class TechnicalAnalyzer(AdvancedTechnicalAnalyzer):
    def analisar_par(self, par):
        """Método legado para compatibilidade"""
        return self.analisar_par_avancado(par)
    
    def analisar_mercado(self):
        """Analisar todos os pares"""
        print("ANALISANDO MERCADO COM INDICADORES AVANÇADOS...")
        
        pares = ['EURUSD=X', 'GBPUSD=X', 'USDJPY=X', 'USDCHF=X', 'AUDUSD=X', 'USDCAD=X']
        resultados = []
        
        for par in pares:
            print(f"Analisando {par}...")
            resultado = self.analisar_par_avancado(par)
            if resultado:
                resultados.append(resultado)
        
        resultados.sort(key=lambda x: abs(x['pontuacao'] - 50), reverse=True)
        print("ANÁLISE AVANÇADA CONCLUÍDA")
        return resultados

if __name__ == "__main__":
    analyzer = AdvancedTechnicalAnalyzer()
    resultado = analyzer.analisar_par_avancado('EURUSD=X')
    
    if resultado:
        print(f"\n📊 ANÁLISE AVANÇADA - {resultado['par']}")
        print(f"🎯 Sinal: {resultado['sinal']} ({resultado['pontuacao']}pts)")
        print(f"📈 Tendência: {resultado['tendencia_principal']} (Força: {resultado['forca_tendencia']}%)")
        print(f"💰 Preço: ${resultado['preco_atual']:.5f}")
        print(f"🔽 Suportes: {[f'${s:.5f}' for s in resultado['suportes']]}")
        print(f"🔼 Resistências: {[f'${r:.5f}' for r in resultado['resistencias']]}")
        print(f"📊 RSI: {resultado['indicadores_chave']['RSI']:.1f}")
        print(f"📊 ADX: {resultado['indicadores_chave']['ADX']:.1f}")