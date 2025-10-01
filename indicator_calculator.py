# indicator_calculator.py

import pandas_ta as ta


def add_indicators(df, macd_fast, macd_slow, macd_signal, rsi_len):
    """
    Añade los indicadores técnicos necesarios al DataFrame.

    Args:
        df (pd.DataFrame): DataFrame con los datos de precios (OHLCV).
        macd_fast (int): Período para la EMA rápida del MACD.
        macd_slow (int): Período para la EMA lenta del MACD.
        macd_signal (int): Período para la línea de señal del MACD.
        rsi_len (int): Período para el RSI.

    Returns:
        pd.DataFrame: DataFrame con las columnas de los indicadores añadidas.
    """
    df_copy = df.copy()

    # Calcula solo los indicadores que la estrategia actual está utilizando
    try:
        df_copy.ta.macd(fast=macd_fast, slow=macd_slow, signal=macd_signal, append=True)
        df_copy.ta.rsi(length=rsi_len, append=True)

        # Elimina las filas con valores NaN que se generan al inicio del cálculo de los indicadores
        df_copy.dropna(inplace=True)

    except Exception as e:
        print(f"Error al calcular indicadores: {e}")
        # Devuelve un DataFrame vacío si algo sale mal para evitar que el backtest falle
        return pd.DataFrame()

    return df_copy