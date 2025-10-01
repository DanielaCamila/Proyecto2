# walk_forward.py

import pandas as pd


def walk_forward_split(data, train_window_size, test_window_size, step_size):
    """
    Generador para crear divisiones de datos para Walk-Forward Analysis.

    Args:
        data (pd.DataFrame): El conjunto de datos completo.
        train_window_size (int): El número de días/periodos para el conjunto de entrenamiento.
        test_window_size (int): El número de días/periodos para el conjunto de prueba.
        step_size (int): El número de días/periodos para deslizar la ventana.

    Yields:
        tuple: Una tupla conteniendo (train_data, test_data) para cada pliegue (fold).
    """
    start_index = 0
    data_len = len(data)

    while start_index + train_window_size + test_window_size <= data_len:
        train_end = start_index + train_window_size
        test_end = train_end + test_window_size

        train_data = data.iloc[start_index:train_end]
        test_data = data.iloc[train_end:test_end]

        yield train_data, test_data

        start_index += step_size