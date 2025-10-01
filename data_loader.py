# data_loader.py

import pandas as pd
from config import DATA_PATH


def load_data():
    """
    Carga los datos del CSV, los limpia, estandariza y prepara para el análisis.
    """
    try:
        df = pd.read_csv(DATA_PATH, skiprows=1)

        # --- ¡NUEVO PASO DE ESTANDARIZACIÓN! ---
        # Convertimos todos los nombres de columnas a minúsculas.
        # Esto evita errores de KeyErrors como 'Open' vs 'open'.
        df.columns = [col.strip().lower() for col in df.columns]
        # --- FIN DEL NUEVO PASO ---

        # Ahora trabajamos con los nombres en minúsculas.
        df['unix'] = pd.to_numeric(df['unix'], errors='coerce')
        df.dropna(subset=['unix'], inplace=True)

        microsecond_mask = df['unix'] > 10 ** 14
        if microsecond_mask.any():
            count = microsecond_mask.sum()
            print(f"🔧 Normalizando {count} timestamps que parecen estar en microsegundos...")
            df.loc[microsecond_mask, 'unix'] = df.loc[microsecond_mask, 'unix'] / 1000

        df['unix'] = df['unix'].astype('int64')
        df['date'] = pd.to_datetime(df['unix'], unit='ms')

        df.set_index('date', inplace=True)

        if df.index.has_duplicates:
            duplicated_count = df.index.duplicated().sum()
            print(f"🔍 ¡Atención! Se encontraron {duplicated_count} fechas duplicadas. Se eliminarán.")
            df = df[~df.index.duplicated(keep='first')]

        df.sort_index(inplace=True)

        # Seleccionamos y renombramos las columnas usando los nombres ya en minúsculas.
        df = df[['open', 'high', 'low', 'close', 'volume usdt']].copy()
        df.rename(columns={'volume usdt': 'volume'}, inplace=True)

        print("✅ Datos cargados y procesados correctamente.")
        return df

    except FileNotFoundError:
        print(f"❌ Error: No se encontró el archivo en la ruta: {DATA_PATH}")
        return None
    except Exception as e:
        print(f"❌ Ocurrió un error inesperado al cargar los datos: {e}")
        return None