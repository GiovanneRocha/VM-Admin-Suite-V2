import plotly.graph_objects as go
import plotly.io as pio
import pandas as pd

def cashflow_figure(df: pd.DataFrame, title: str = 'Forecast de Caixa') -> str:
    fig = go.Figure()
    fig.add_trace(go.Bar(x=df['date'], y=df['inflow'], name='Entradas', marker_color='rgb(76,175,80)'))
    fig.add_trace(go.Bar(x=df['date'], y=-df['outflow'], name='Saídas', marker_color='rgb(244,67,54)'))
    fig.add_trace(go.Scatter(x=df['date'], y=df['cumulative'], name='Acumulado', mode='lines+markers', line=dict(color='rgb(4,84,148)')))
    fig.update_layout(barmode='relative', title=title, xaxis_title='Data', yaxis_title='Valor (R$)', template='plotly_white', legend=dict(orientation='h', yanchor='bottom', y=1.02, xanchor='right', x=1))
    # gera HTML incorporando plotly js
    html = pio.to_html(fig, include_plotlyjs='full', full_html=False)
    return html
