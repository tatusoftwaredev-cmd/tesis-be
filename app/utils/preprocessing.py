import numpy as np

def preparar_datos(data: dict):
    # convertir dict a vector numpy
    return np.array([list(data.values())])
