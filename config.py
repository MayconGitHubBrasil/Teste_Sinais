# config.py
import os
from pathlib import Path

print("🔧 CONFIGURAÇÃO DO FOREX ARENA")
print("=" * 40)

# Configurações globais
CONFIG = {
    "DB_PATH": "data/forex_arena.db",
    "CAPITAL_INICIAL": 10000,
    "RISCO_POR_OPERACAO": 0.02,
    "PARES_FOREX": ["EURUSD=X", "GBPUSD=X", "USDJPY=X"],
    "INTERVALO_ANALISE": 300,
    "MODO_DEMO": True
}

# Criar diretórios
Path("data").mkdir(exist_ok=True)
Path("logs").mkdir(exist_ok=True)
Path("modules").mkdir(exist_ok=True)

print("✅ Diretórios criados")
print("✅ Configuração carregada")