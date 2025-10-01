# reporting.py

import matplotlib.pyplot as plt
import quantstats as qs


def plot_portfolio_value(portfolio_value):
    """
    Crea y guarda un gráfico del valor del portafolio a lo largo del tiempo.
    """
    print("🎨 Generando gráfico del valor del portafolio...")
    plt.figure(figsize=(12, 6))
    plt.plot(portfolio_value)
    plt.title('Valor del Portafolio a lo largo del Tiempo (Equity Curve)')
    plt.xlabel('Fecha')
    plt.ylabel('Valor del Portafolio (USD)')
    plt.grid(True)
    plt.savefig('equity_curve.png')  # Guarda el gráfico como un archivo de imagen
    plt.close()  # Cierra la figura para liberar memoria
    print("✅ Gráfico 'equity_curve.png' guardado.")


def generate_performance_report(portfolio_value):
    """
    Calcula las métricas de rendimiento y genera un reporte completo en HTML.
    """
    print("📝 Generando reporte de rendimiento...")

    # Quantstats necesita los retornos, no el valor absoluto. Los calculamos.
    returns = portfolio_value.pct_change()

    # Generamos el reporte completo y lo guardamos como un archivo HTML.
    # Este reporte incluye Sharpe, Sortino, Calmar, Max Drawdown y mucho más.
    qs.reports.html(returns, output='performance_report.html', title='Reporte de Desempeño BTC Strategy')

    print("✅ Reporte 'performance_report.html' guardado.")