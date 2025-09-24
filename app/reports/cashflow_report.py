import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from io import BytesIO
import fitz

def plot_cashflow(df, primary_color='#045494') -> bytes:
    fig, ax = plt.subplots(figsize=(8, 4))
    ax.plot(df['date'], df['cumulative'], color=primary_color, marker='o')
    ax.bar(df['date'], df['inflow'], color='#4caf50', alpha=0.6, label='Entradas')
    ax.bar(df['date'], -df['outflow'], color='#f44336', alpha=0.6, label='Saídas')
    ax.legend()
    ax.set_title('Forecast de Caixa (Cumulativo)')
    ax.set_xlabel('Data')
    ax.set_ylabel('Valor (R$)')
    fig.autofmt_xdate()
    buf = BytesIO()
    fig.savefig(buf, format='png', bbox_inches='tight')
    plt.close(fig)
    buf.seek(0)
    return buf.read()

# PDF função permanece igual à v1 (omitida aqui por brevidade)
