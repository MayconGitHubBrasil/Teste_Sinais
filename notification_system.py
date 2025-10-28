# modules/notification_system.py
import smtplib
import requests
import json
import time
from datetime import datetime
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

class NotificationManager:
    def __init__(self):
        self.notificacoes_enviadas = []
        print("SISTEMA DE NOTIFICAÇÕES INICIALIZADO")
    
    def enviar_notificacao_console(self, titulo, mensagem, nivel="INFO"):
        """Notificação simples no console"""
        timestamp = datetime.now().strftime('%H:%M:%S')
        
        cores = {
            "CRITICO": "🔴",
            "ALTO": "🟠", 
            "MEDIO": "🟡",
            "BAIXO": "🔵",
            "INFO": "ℹ️",
            "SUCESSO": "✅"
        }
        
        emoji = cores.get(nivel, "📢")
        print(f"{emoji} [{timestamp}] {nivel}: {titulo}")
        print(f"   📝 {mensagem}")
        print("   " + "-" * 50)
        
        # Registrar
        self.notificacoes_enviadas.append({
            'timestamp': timestamp,
            'nivel': nivel,
            'titulo': titulo,
            'mensagem': mensagem
        })
    
    def enviar_email(self, destinatario, assunto, mensagem, config_smtp=None):
        """Enviar notificação por email (simulação)"""
        print(f"📧 SIMULANDO EMAIL PARA: {destinatario}")
        print(f"   ASSUNTO: {assunto}")
        print(f"   MENSAGEM: {mensagem}")
        
        # Em produção, integrar com SMTP real
        if config_smtp:
            print("   ⚠️  Configuração SMTP fornecida - email seria enviado")
        else:
            print("   💡 Dica: Configure SMTP para envio real de emails")
        
        return True
    
    def enviar_telegram(self, mensagem, chat_id=None, bot_token=None):
        """Enviar notificação para Telegram (simulação)"""
        print(f"📱 SIMULANDO TELEGRAM:")
        print(f"   💬 {mensagem}")
        
        # Em produção, integrar com Bot API do Telegram
        if bot_token and chat_id:
            print("   ⚠️  Token e Chat ID fornecidos - mensagem seria enviada")
            # Código real seria:
            # url = f"https://api.telegram.org/bot{bot_token}/sendMessage"
            # payload = {'chat_id': chat_id, 'text': mensagem}
            # requests.post(url, json=payload)
        else:
            print("   💡 Dica: Configure Bot Token e Chat ID para Telegram real")
        
        return True
    
    def notificar_sinal_trading(self, sinal, canal="console"):
        """Notificar sinal de trading"""
        titulo = f"SINAL DE TRADING: {sinal['par']}"
        
        mensagem = f"""
🎯 {sinal['sinal']} {sinal['par']}
💰 Preço: ${sinal['preco_atual']:.5f}
📊 Pontuação: {sinal['pontuacao']}pts
🤖 IA: {sinal.get('direcao_ia', 'N/A')} ({sinal.get('confianca_ia', 0):.0%})
🛡️  Risco: {sinal.get('pontuacao_risco', 'N/A')}%
        """.strip()
        
        if canal == "console":
            self.enviar_notificacao_console(titulo, mensagem, "ALTO")
        elif canal == "email":
            self.enviar_email("trader@email.com", titulo, mensagem)
        elif canal == "telegram":
            self.enviar_telegram(f"{titulo}\n{mensagem}")
    
    def notificar_execucao_ordem(self, ordem, canal="console"):
        """Notificar execução de ordem"""
        titulo = f"ORDEM EXECUTADA: {ordem['tipo']} {ordem['par']}"
        
        mensagem = f"""
✅ Ordem {ordem['tipo']} executada
📈 Par: {ordem['par']}
💵 Preço: ${ordem['preco_executado']:.5f}
🔢 Quantidade: {ordem['quantidade']}
🆔 ID: {ordem['id']}
⏰ Horário: {ordem['timestamp']}
        """.strip()
        
        if canal == "console":
            self.enviar_notificacao_console(titulo, mensagem, "SUCESSO")
    
    def notificar_alerta_risco(self, mensagem, nivel="MEDIO", canal="console"):
        """Notificar alerta de risco"""
        titulo = f"ALERTA DE RISCO ({nivel})"
        
        if canal == "console":
            self.enviar_notificacao_console(titulo, mensagem, nivel)
    
    def relatorio_diario(self, metricas, canal="console"):
        """Enviar relatório diário"""
        titulo = "RELATÓRIO DIÁRIO FOREX ARENA"
        
        mensagem = f"""
📊 RELATÓRIO DO DIA - {datetime.now().strftime('%d/%m/%Y')}

💰 Capital: ${metricas.get('capital', 10000):.2f}
🎯 Sinais Gerados: {metricas.get('sinais_gerados', 0)}
🚀 Ordens Executadas: {metricas.get('ordens_executadas', 0)}
📈 Win Rate: {metricas.get('win_rate', 0):.1f}%
💸 Lucro/Prejuízo: ${metricas.get('pnl_diario', 0):.2f}
🛡️  Alertas de Risco: {metricas.get('alertas_risco', 0)}

⚡ Status: {metricas.get('status', 'OPERACIONAL')}
        """.strip()
        
        if canal == "console":
            self.enviar_notificacao_console(titulo, mensagem, "INFO")

class AlertManager:
    """Gerenciador de alertas automáticos"""
    
    def __init__(self):
        self.notifier = NotificationManager()
        self.alertas_configurados = []
        print("GERENCIADOR DE ALERTAS INICIALIZADO")
    
    def configurar_alerta_preco(self, par, preco_alvo, direcao, canal="console"):
        """Configurar alerta de preço"""
        alerta = {
            'tipo': 'PRECO',
            'par': par,
            'preco_alvo': preco_alvo,
            'direcao': direcao,  # 'ACIMA' ou 'ABAIXO'
            'canal': canal,
            'ativo': True
        }
        
        self.alertas_configurados.append(alerta)
        print(f"🔔 ALERTA CONFIGURADO: {par} {direcao} ${preco_alvo:.5f}")
    
    def verificar_alertas(self, dados_mercado):
        """Verificar todos os alertas configurados"""
        for alerta in self.alertas_configurados:
            if alerta['ativo'] and alerta['tipo'] == 'PRECO':
                par = alerta['par']
                preco_atual = dados_mercado.get(par)
                
                if preco_atual:
                    if alerta['direcao'] == 'ACIMA' and preco_atual >= alerta['preco_alvo']:
                        mensagem = f"{par} atingiu ${preco_atual:.5f} (alvo: ${alerta['preco_alvo']:.5f})"
                        self.notifier.enviar_notificacao_console("ALERTA DE PREÇO", mensagem, "ALTO")
                        alerta['ativo'] = False  # Desativar após trigger
                    
                    elif alerta['direcao'] == 'ABAIXO' and preco_atual <= alerta['preco_alvo']:
                        mensagem = f"{par} caiu para ${preco_atual:.5f} (alvo: ${alerta['preco_alvo']:.5f})"
                        self.notifier.enviar_notificacao_console("ALERTA DE PREÇO", mensagem, "ALTO")
                        alerta['ativo'] = False

if __name__ == "__main__":
    # Teste do sistema de notificações
    notifier = NotificationManager()
    
    # Teste de notificação de sinal
    sinal_teste = {
        'par': 'EURUSD=X',
        'sinal': 'COMPRA',
        'preco_atual': 1.16320,
        'pontuacao': 75,
        'direcao_ia': 'ALTA',
        'confianca_ia': 0.82,
        'pontuacao_risco': 85
    }
    
    print("🔔 TESTANDO SISTEMA DE NOTIFICAÇÕES...")
    print("=" * 50)
    
    notifier.notificar_sinal_trading(sinal_teste)
    
    # Teste de notificação de ordem
    ordem_teste = {
        'par': 'EURUSD=X',
        'tipo': 'COMPRA',
        'preco_executado': 1.16320,
        'quantidade': 1000,
        'id': 'DEMO_123456',
        'timestamp': '2024-01-26 10:30:00'
    }
    
    notifier.notificar_execucao_ordem(ordem_teste)
    
    # Teste de relatório diário
    metricas_teste = {
        'capital': 10404.98,
        'sinais_gerados': 8,
        'ordens_executadas': 3,
        'win_rate': 66.7,
        'pnl_diario': 404.30,
        'alertas_risco': 2,
        'status': 'OPERACIONAL'
    }
    
    notifier.relatorio_diario(metricas_teste)
    
    print(f"\n📋 TOTAL: {len(notifier.notificacoes_enviadas)} notificações enviadas")