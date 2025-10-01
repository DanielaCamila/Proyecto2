# backtester.py

import pandas as pd
import numpy as np
from config import INITIAL_CASH, COMMISSION_FEE


class Backtester:
    def __init__(self, data, params):
        self.data = data
        self.params = params  # Parámetros de esta prueba específica
        self.cash = INITIAL_CASH
        self.commission = COMMISSION_FEE
        self.position_value = 0
        self.portfolio_history = []
        self.trades = []

    def _get_calmar_ratio(self, returns):
        """Calcula el Calmar Ratio a partir de una serie de retornos."""
        if len(returns) < 1:
            return 0

        cumulative_returns = (1 + returns).cumprod()
        peak = cumulative_returns.cummax()
        drawdown = (cumulative_returns - peak) / peak
        max_drawdown = drawdown.min()

        if max_drawdown >= 0:
            return 0  # Si no hay drawdown, el ratio no es meaningful o es infinito

        # Para datos horarios, asumimos 24/7 (crypto)
        annualized_return = returns.mean() * (24 * 365)
        return annualized_return / abs(max_drawdown)

    def _check_signals(self, row):
        """
        Verifica las señales de trading para una fila de datos dada.
        Usa una estrategia de "consenso": se necesitan al menos 2 de 3 indicadores
        apuntando en la misma dirección para generar una señal.
        """
        p = self.params
        try:
            # Construimos los nombres de las columnas dinámicamente
            macd_col = f'MACDh_{p["macd_fast"]}_{p["macd_slow"]}_{p["macd_signal"]}'
            rsi_col = f'RSI_{p["rsi_len"]}'

            # Generamos las señales individuales
            signals = {
                'macd': 1 if row[macd_col] > 0 else -1,
                'rsi': 1 if row[rsi_col] < 30 else (-1 if row[rsi_col] > 70 else 0)
            }
            # Nota: EMA cross no se incluye para simplificar la lógica inicial
            # se puede agregar después si es necesario.

            # Votación de señales
            buy_votes = sum(1 for val in signals.values() if val == 1)
            sell_votes = sum(1 for val in signals.values() if val == -1)

            if buy_votes >= 2: return 1  # Señal de Compra
            if sell_votes >= 2: return -1  # Señal de Venta
            return 0  # Mantener

        except KeyError as e:
            print(f"Error de clave al buscar indicador: {e}. Asegúrate que los indicadores se calculan correctamente.")
            return 0

    def run(self, return_value_series=False):
        """
        Ejecuta el backtest completo. Itera sobre los datos, aplica la lógica
        de trading y calcula el rendimiento.
        """
        in_position = False

        # Iteramos sobre cada fila (vela) en nuestros datos
        for i, row in self.data.iterrows():

            signal = self._check_signals(row)

            # --- LÓGICA DE TRADING ---
            if signal == 1 and not in_position:  # Señal de Compra
                buy_price = row['open']
                quantity = (self.cash * (1 - self.commission)) / buy_price
                self.cash -= quantity * buy_price * (1 + self.commission)
                self.position_value = quantity * buy_price
                in_position = True
                self.trades.append({'date': i, 'type': 'buy', 'price': buy_price, 'quantity': quantity})

            elif signal == -1 and in_position:  # Señal de Venta
                sell_price = row['open']
                self.cash += self.position_value * (1 - self.commission)
                self.position_value = 0
                in_position = False
                self.trades.append(
                    {'date': i, 'type': 'sell', 'price': sell_price, 'quantity': self.trades[-1]['quantity']})

            # Actualizamos el valor del portafolio en cada vela
            if in_position:
                self.position_value = self.trades[-1]['quantity'] * row['close']

            current_portfolio_value = self.cash + self.position_value
            self.portfolio_history.append(current_portfolio_value)

        # --- CÁLCULO DE RESULTADOS ---
        if not self.portfolio_history:
            return pd.Series() if return_value_series else 0.0

        portfolio_df = pd.DataFrame({'value': self.portfolio_history}, index=self.data.index)

        if return_value_series:
            return portfolio_df['value']
        else:
            returns = portfolio_df['value'].pct_change().dropna()
            return self._get_calmar_ratio(returns)