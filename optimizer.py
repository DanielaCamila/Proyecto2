# optimizer.py

import optuna
from backtester import Backtester
from indicator_calculator import add_indicators


class Optimizer:
    def __init__(self, data):
        self.data = data

    def objective(self, trial):
        # Generamos los parámetros para esta prueba
        params = {
            'macd_fast': trial.suggest_int('macd_fast', 5, 50),
            'macd_slow': trial.suggest_int('macd_slow', 51, 200),
            'macd_signal': trial.suggest_int('macd_signal', 5, 20),
            'rsi_len': trial.suggest_int('rsi_len', 7, 30)
        }

        # --- LÍNEA CORREGIDA AQUÍ ---
        # Verificamos que el MACD rápido sea menor que el lento
        if params['macd_fast'] >= params['macd_slow']:
            return -1.0  # Penalización por combinación inválida

        # Calculamos los indicadores con los parámetros de esta prueba
        data_with_indicators = add_indicators(self.data, **params)

        # Ejecutamos el backtest
        backtester = Backtester(data_with_indicators, params)
        calmar_ratio = backtester.run()

        return calmar_ratio

    def run_optimization(self, n_trials=50):
        # ... (el resto de esta función no cambia)
        study = optuna.create_study(direction='maximize')
        study.optimize(self.objective, n_trials=n_trials, show_progress_bar=True)

        # Manejo por si no se encontraron resultados válidos
        if study.best_value <= 0:
            print("⚠️ No se encontró una combinación de parámetros rentable.")
            # Devolvemos un diccionario vacío o parámetros por defecto
            return {}

        print(f"✅ Optimización completada.")
        print(f"Mejor rendimiento (Calmar Ratio): {study.best_value:.4f}")
        print("Mejores parámetros encontrados:")
        for key, value in study.best_params.items():
            print(f"  {key}: {value}")

        return study.best_params