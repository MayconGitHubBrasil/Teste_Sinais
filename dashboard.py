# dashboard.py
import dash
from dash import html, dcc, Input, Output
import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
import sqlite3
from datetime import datetime, timedelta
import sys
import os

sys.path.append(os.path.join(os.path.dirname(__file__), 'modules'))
from data_collector import DataCollector
from technical_analyzer import TechnicalAnalyzer

# Criar app Dash
app = dash.Dash(__name__)

# Layout do dashboard
app.layout = html.Div([
    html.H1("FOREX ARENA - DASHBOARD", 
            style={'textAlign': 'center', 'color': '#2E86AB', 'marginBottom': '20px'}),
    
    # Métricas em tempo real
    html.Div([
        html.Div([
            html.H3("CAPITAL"),
            html.Div("$10,000", id="metric-capital", 
                    style={'fontSize': '24px', 'fontWeight': 'bold', 'color': '#00cc66'})
        ], className='metric-card'),
        
        html.Div([
            html.H3("SINAIS HOJE"),
            html.Div("3", id="metric-sinais",
                    style={'fontSize': '24px', 'fontWeight': 'bold', 'color': '#ff9966'})
        ], className='metric-card'),
        
        html.Div([
            html.H3("STATUS"),
            html.Div("ONLINE", id="metric-status",
                    style={'fontSize': '24px', 'fontWeight': 'bold', 'color': '#00cc66'})
        ], className='metric-card'),
    ], style={'display': 'flex', 'justifyContent': 'space-around', 'marginBottom': '30px'}),
    
    # Gráfico de preços
    html.Div([
        dcc.Graph(id='grafico-precos')
    ], style={'marginBottom': '20px'}),
    
    # Tabela de sinais
    html.Div([
        html.H3("SINAIS DE TRADING", style={'textAlign': 'center'}),
        html.Div(id="tabela-sinais")
    ], style={'marginBottom': '20px'}),
    
    # Controles
    html.Div([
        html.Button("ATUALIZAR DADOS", id="botao-atualizar", n_clicks=0,
                   style={'padding': '10px 20px', 'fontSize': '16px', 'margin': '10px'}),
        html.Button("GERAR SINAIS", id="botao-analisar", n_clicks=0,
                   style={'padding': '10px 20px', 'fontSize': '16px', 'margin': '10px'}),
        dcc.Interval(id='interval-atualizacao', interval=30000)  # Atualizar a cada 30s
    ], style={'textAlign': 'center'}),
    
    # Log de atividades
    html.Div([
        html.H3("LOG DO SISTEMA"),
        html.Div(id="log-atividades", 
                style={'height': '150px', 'overflowY': 'scroll', 'border': '1px solid #ddd', 
                       'padding': '10px', 'backgroundColor': '#f9f9f9'})
    ])
])

# Estilos CSS
app.index_string = '''
<!DOCTYPE html>
<html>
    <head>
        {%metas%}
        <title>Forex Arena Dashboard</title>
        {%css%}
        <style>
            body { font-family: Arial, sans-serif; margin: 20px; background-color: #f5f5f5; }
            .metric-card { 
                background: white; padding: 20px; border-radius: 8px; 
                text-align: center; box-shadow: 0 2px 4px rgba(0,0,0,0.1);
                border-left: 4px solid #2E86AB;
            }
            .sinal-compra { color: #00cc66; font-weight: bold; }
            .sinal-venda { color: #ff4444; font-weight: bold; }
            table { width: 100%; border-collapse: collapse; margin-top: 10px; }
            th, td { padding: 12px; text-align: left; border-bottom: 1px solid #ddd; }
            th { background-color: #2E86AB; color: white; }
        </style>
    </head>
    <body>
        {%app_entry%}
        <footer>
            {%config%}
            {%scripts%}
            {%renderer%}
        </footer>
    </body>
</html>
'''

# Callbacks para interatividade
@app.callback(
    [Output('grafico-precos', 'figure'),
     Output('tabela-sinais', 'children'),
     Output('log-atividades', 'children'),
     Output('metric-sinais', 'children')],
    [Input('botao-atualizar', 'n_clicks'),
     Input('botao-analisar', 'n_clicks'),
     Input('interval-atualizacao', 'n_intervals')]
)
def atualizar_dashboard(n_atualizar, n_analisar, n_interval):
    """Atualizar todo o dashboard"""
    log_entries = []
    
    try:
        # Coletar dados do banco
        conn = sqlite3.connect('data/forex_arena.db')
        
        # Gráfico de preços
        fig = criar_grafico_precos(conn)
        
        # Tabela de sinais
        tabela = criar_tabela_sinais(conn)
        
        # Log de atividades
        log_entries.append(f"{datetime.now().strftime('%H:%M:%S')} - Dashboard atualizado")
        
        # Contar sinais hoje
        hoje = datetime.now().strftime('%Y-%m-%d')
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM sinais WHERE date(datetime) = ?", (hoje,))
        total_sinais = cursor.fetchone()[0]
        
        conn.close()
        
        return fig, tabela, html.Div([html.P(entry) for entry in log_entries]), str(total_sinais)
        
    except Exception as e:
        error_msg = f"ERRO: {str(e)}"
        log_entries.append(error_msg)
        return go.Figure(), html.Div("Erro ao carregar dados"), html.Div([html.P(error_msg)]), "0"

def criar_grafico_precos(conn):
    """Criar gráfico de preços"""
    try:
        # Buscar últimos preços de EURUSD
        query = """
        SELECT datetime, close 
        FROM precios_forex 
        WHERE par = 'EURUSD=X' 
        ORDER BY datetime DESC 
        LIMIT 50
        """
        df = pd.read_sql_query(query, conn)
        
        if df.empty:
            return go.Figure()
        
        df = df.sort_values('datetime')
        
        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=df['datetime'], 
            y=df['close'],
            mode='lines',
            name='EUR/USD',
            line=dict(color='#2E86AB', width=2)
        ))
        
        fig.update_layout(
            title='EUR/USD - Preços Recentes',
            xaxis_title='Data/Hora',
            yaxis_title='Preço',
            template='plotly_white'
        )
        
        return fig
        
    except Exception as e:
        print(f"Erro no gráfico: {e}")
        return go.Figure()

def criar_tabela_sinais(conn):
    """Criar tabela de sinais"""
    try:
        query = """
        SELECT par, sinal, pontuacao, preco_atual, datetime 
        FROM sinais 
        ORDER BY datetime DESC 
        LIMIT 10
        """
        df = pd.read_sql_query(query, conn)
        
        if df.empty:
            return html.Div("Nenhum sinal encontrado")
        
        # Criar tabela
        rows = []
        for _, row in df.iterrows():
            cor_classe = "sinal-compra" if row['sinal'] == 'COMPRA' else "sinal-venda"
            rows.append(html.Tr([
                html.Td(row['par']),
                html.Td(row['sinal'], className=cor_classe),
                html.Td(f"{row['pontuacao']}"),
                html.Td(f"${row['preco_atual']:.5f}"),
                html.Td(row['datetime'][:16])  # Mostrar apenas data/hora
            ]))
        
        tabela = html.Table([
            html.Thead(html.Tr([
                html.Th("Par"),
                html.Th("Sinal"),
                html.Th("Pontuação"),
                html.Th("Preço"),
                html.Th("Data/Hora")
            ])),
            html.Tbody(rows)
        ])
        
        return tabela
        
    except Exception as e:
        return html.Div(f"Erro na tabela: {e}")

if __name__ == '__main__':
    print("INICIANDO DASHBOARD FOREX ARENA...")
    print("Disponível em: http://127.0.0.1:8050")
    print("Dashboard atualizando a cada 30 segundos")
    print("Pressione Ctrl+C para parar")
    
    # LINHA CORRIGIDA - usar app.run() em vez de app.run_server()
    app.run(debug=True, host='127.0.0.1', port=8050)