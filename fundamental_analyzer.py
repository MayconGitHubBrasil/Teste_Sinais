# modules/fundamental_analyzer.py
import pandas as pd
import numpy as np
import requests
import json
from datetime import datetime, timedelta
import time
import warnings
warnings.filterwarnings('ignore')

class FundamentalAnalyzer:
    def __init__(self):
        self.economic_calendar = {}
        self.sentiment_data = {}
        print("📊 ANALISADOR FUNDAMENTALISTA INICIALIZADO")
    
    def get_economic_calendar(self, days=7):
        """Obtém calendário econômico (simulado - em produção usar API real)"""
        print("📅 Coletando calendário econômico...")
        
        # Simulação - em produção integrar com API como:
        # - Forex Factory Calendar API
        # - Alpha Vantage
        # - FRED API
        
        today = datetime.now()
        events = []
        
        # Eventos econômicos importantes
        important_events = [
            {
                'date': today + timedelta(days=1),
                'country': 'USD',
                'event': 'Non-Farm Payrolls',
                'impact': 'high',
                'previous': 250,
                'forecast': 200
            },
            {
                'date': today + timedelta(days=2),
                'country': 'EUR',
                'event': 'CPI Inflation',
                'impact': 'high',
                'previous': 2.4,
                'forecast': 2.2
            },
            {
                'date': today + timedelta(days=3),
                'country': 'USD',
                'event': 'FED Interest Rate Decision',
                'impact': 'high',
                'previous': 5.5,
                'forecast': 5.5
            },
            {
                'date': today,
                'country': 'GBP',
                'event': 'GDP Growth Rate',
                'impact': 'medium',
                'previous': 0.2,
                'forecast': 0.3
            }
        ]
        
        for event in important_events:
            if event['date'].date() <= (today + timedelta(days=days)).date():
                events.append(event)
        
        self.economic_calendar = events
        print(f"✅ {len(events)} eventos econômicos coletados")
        return events
    
    def analyze_event_impact(self, event, currency_pair):
        """Analisa impacto de evento econômico no par de moedas"""
        base_currency = currency_pair[:3]
        quote_currency = currency_pair[3:6]
        
        impact_score = 0
        
        # Impacto base
        if event['impact'] == 'high':
            impact_score += 3
        elif event['impact'] == 'medium':
            impact_score += 2
        else:
            impact_score += 1
        
        # Relevância para o par
        if event['country'] in [base_currency, quote_currency]:
            impact_score *= 2
        
        # Timing (quão próximo está o evento)
        days_until_event = (event['date'].date() - datetime.now().date()).days
        if days_until_event <= 1:
            impact_score *= 1.5
        elif days_until_event <= 3:
            impact_score *= 1.2
        
        return impact_score
    
    def get_market_sentiment(self):
        """Obtém sentimento do mercado (simulado)"""
        print("😊 Analisando sentimento do mercado...")
        
        # Em produção, integrar com:
        # - Twitter API para análise de sentimento
        # - News API
        # - Fear & Greed Index
        
        sentiment_data = {
            'overall_sentiment': 0.6,  # 0-1 scale
            'risk_appetite': 0.7,
            'usd_sentiment': 0.4,
            'eur_sentiment': 0.6,
            'gbp_sentiment': 0.5,
            'jpy_sentiment': 0.3,
            'safe_haven_demand': 0.4
        }
        
        self.sentiment_data = sentiment_data
        return sentiment_data
    
    def get_interest_rate_differential(self, currency_pair):
        """Calcula diferencial de taxa de juros (simulado)"""
        # Em produção, obter dados reais de:
        # - Bancos centrais
        # - FRED API
        # - Investing.com
        
        rate_differentials = {
            'EURUSD': -0.5,    # EUR rate - USD rate
            'GBPUSD': 0.2,
            'USDJPY': 4.0,
            'USDCHF': 4.2,
            'AUDUSD': -1.0,
            'USDCAD': 3.8
        }
        
        pair_key = currency_pair.replace('=X', '')
        return rate_differentials.get(pair_key, 0.0)
    
    def get_correlation_analysis(self, df, currency_pair):
        """Análise de correlação com outros ativos"""
        print(f"🔗 Analisando correlações para {currency_pair}...")
        
        # Em produção, calcular correlações reais com:
        # - Índices (S&P 500, DXY)
        # - Commodities (Ouro, Petróleo)
        # - Outros pares
        
        correlations = {
            'dxy_correlation': -0.6,  # Correlação com Dollar Index
            'gold_correlation': 0.3,
            'sp500_correlation': 0.4,
            'vix_correlation': -0.5
        }
        
        return correlations
    
    def generate_fundamental_score(self, currency_pair, df):
        """Gera pontuação fundamentalista consolidada"""
        print(f"📈 Gerando score fundamentalista para {currency_pair}...")
        
        total_score = 50  # Base neutra
        
        try:
            # 1. Eventos Econômicos
            events = self.get_economic_calendar()
            event_impact = 0
            for event in events:
                impact = self.analyze_event_impact(event, currency_pair)
                event_impact += impact
            
            # Normalizar impacto de eventos
            event_score = min(event_impact * 5, 20)  # Máximo 20 pontos
            if event_score > 10:
                total_score += (event_score - 10)
            
            # 2. Sentimento do Mercado
            sentiment = self.get_market_sentiment()
            sentiment_score = (sentiment['overall_sentiment'] - 0.5) * 20
            total_score += sentiment_score
            
            # 3. Diferencial de Juros
            rate_diff = self.get_interest_rate_differential(currency_pair)
            rate_score = rate_diff * 2  # 1% diff = 2 pontos
            total_score += rate_score
            
            # 4. Análise de Correlação
            correlations = self.get_correlation_analysis(df, currency_pair)
            correlation_score = (correlations.get('dxy_correlation', 0) * -10)
            total_score += correlation_score
            
            # Garantir limites
            total_score = max(0, min(100, total_score))
            
            print(f"✅ Score fundamentalista: {total_score:.1f}/100")
            
            return {
                'fundamental_score': total_score,
                'event_impact': event_score,
                'sentiment_score': sentiment_score,
                'rate_score': rate_score,
                'correlation_score': correlation_score,
                'events_count': len(events)
            }
            
        except Exception as e:
            print(f"❌ Erro análise fundamentalista: {e}")
            return {'fundamental_score': 50, 'events_count': 0}

class NewsSentimentAnalyzer:
    """Analisador de sentimento de notícias"""
    
    def __init__(self):
        self.news_data = []
        print("📰 ANALISADOR DE SENTIMENTO DE NOTÍCIAS INICIALIZADO")
    
    def collect_news(self, currency_pair):
        """Coleta notícias relevantes (simulado)"""
        print(f"📖 Coletando notícias para {currency_pair}...")
        
        # Em produção, integrar com:
        # - NewsAPI
        # - Twitter API  
        # - Reddit API
        # - Bloomberg/Reuters feeds
        
        sample_news = [
            {
                'title': f"Central Bank maintains interest rates for {currency_pair[:3]}",
                'sentiment': 0.6,
                'impact': 'medium',
                'source': 'simulated',
                'timestamp': datetime.now()
            },
            {
                'title': f"Economic growth surprises for {currency_pair[3:6]}",
                'sentiment': 0.7,
                'impact': 'high',
                'source': 'simulated',
                'timestamp': datetime.now() - timedelta(hours=2)
            }
        ]
        
        self.news_data = sample_news
        return sample_news
    
    def analyze_news_sentiment(self, currency_pair):
        """Analisa sentimento agregado das notícias"""
        news_items = self.collect_news(currency_pair)
        
        if not news_items:
            return 0.5  # Neutro
        
        total_sentiment = sum(news['sentiment'] for news in news_items)
        avg_sentiment = total_sentiment / len(news_items)
        
        print(f"📊 Sentimento médio das notícias: {avg_sentiment:.2f}")
        return avg_sentiment