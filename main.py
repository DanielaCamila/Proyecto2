# main.py (versión final del proyecto)

import pandas as pd
from data_loader import load_data
from indicator_calculator import add_indicators
from walk_forward import walk_forward_split
from optimizer import Optimizer
from backtester import Backtester
from reporting import plot_portfolio_value, generate_performance_report
from config import INITIAL_CASH


def main():
    print("🚀 ===================================================== 🚀")
    print("🚀 INICIANDO PROCESO COMPLETO DE WALK-FORWARD OPTIMIZATION 🚀")
    print("🚀 ===================================================== 🚀")

    market_data = load_data()
    if market_data is None:
        return  # Termina si no se pueden cargar los datos

    # --- 1. Definir la estructura del Walk-Forward ---
    train_hours = 6 * 30 * 24  # 6 meses
    test_hours = 1 * 30 * 24  # 1 mes
    step_hours = 1 * 30 * 24  # Avanza de 1 en 1 mes

    folds = walk_forward_split(market_data, train_hours, test_hours, step_hours)

    all_equity_curves = []  # Usaremos este nombre de variable unificado

    # --- 2. Bucle principal de Walk-Forward (UNIFICADO) ---
    for i, (train_df, test_df) in enumerate(folds):
        print(f"\n\n--- INICIANDO PLIEGUE (FOLD) #{i + 1} ---")

        # --- a) Optimizar en el set de entrenamiento ---
        print(f"🧠 Optimizando en período: {train_df.index.min()} -> {train_df.index.max()}")
        optimizer = Optimizer(train_df)
        best_params = optimizer.run_optimization(n_trials=50)

        # --- b) Verificar si la optimización fue exitosa ---
        if not best_params:
            print("🚫 No se encontraron parámetros rentables. Omitiendo prueba para este pliegue.")
            continue  # Pasa al siguiente pliegue

        # --- c) Probar en el set de prueba con los mejores parámetros ---
        print(f"⚙️  Probando en período: {test_df.index.min()} -> {test_df.index.max()}")

        test_data_indicators = add_indicators(test_df, **best_params)

        if not test_data_indicators.empty:
            test_backtester = Backtester(test_data_indicators, best_params)
            portfolio_series = test_backtester.run(return_value_series=True)

            if not portfolio_series.empty:
                all_equity_curves.append(portfolio_series)

    # --- 3. Consolidar y reportar los resultados finales ---
    if not all_equity_curves:
        print("❌ No se generaron resultados de prueba para reportar.")
        return

    print("\n\n--- ✅ PROCESO COMPLETADO ---")
    print("📊 Consolidando y generando reportes finales...")

    # Stitch (unir) las curvas de equity para que sean continuas
    for i in range(1, len(all_equity_curves)):
        # El valor inicial de esta curva
        start_value = all_equity_curves[i].iloc[0]
        # El valor final de la curva anterior
        previous_end_value = all_equity_curves[i - 1].iloc[-1]

        # Ajustamos la curva actual para que empiece donde terminó la anterior
        adjustment_factor = start_value / previous_end_value
        all_equity_curves[i] = all_equity_curves[i] / adjustment_factor

    final_portfolio_value = pd.concat(all_equity_curves)

    plot_portfolio_value(final_portfolio_value)
    generate_performance_report(final_portfolio_value)

    final_value = final_portfolio_value.iloc[-1]
    returns = (final_value - INITIAL_CASH) / INITIAL_CASH * 100

    print(f"\n--- 🏆 Resultados Finales Consolidados ---")
    print(f"Valor Inicial del Portafolio: ${INITIAL_CASH:,.2f}")
    print(f"Valor Final del Portafolio:   ${final_value:,.2f}")
    print(f"Retorno Total (Walk-Forward): {returns:.2f}%")
    print("\nConsulta 'equity_curve.png' y 'performance_report.html' para ver los detalles.")


if __name__ == "__main__":
    main()