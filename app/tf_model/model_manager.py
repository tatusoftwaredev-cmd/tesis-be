import os
import joblib
import numpy as np
import tensorflow as tf
from tensorflow.keras import Sequential
from tensorflow.keras.layers import Dense, Dropout
from sklearn.preprocessing import StandardScaler

class ModelManager:
    def __init__(
        self,
        input_dim=12,
        model_path="ml/saved_model/order_predictor.keras",
        scaler_path="ml/saved_model/scaler.pkl"
    ):
        self.input_dim = input_dim
        self.model_path = model_path
        self.scaler_path = scaler_path
        self.scaler = StandardScaler()
        self.is_trained = False
        self.model = self._build_model(input_dim)

    def _build_model(self, input_dim):
        model = Sequential([
            Dense(64, input_dim=input_dim, activation="relu"),
            Dropout(0.2),
            Dense(32, activation="relu"),
            Dropout(0.1),
            Dense(16, activation="relu"),
            # Salida continua >= 0 (cantidad neta a pedir)
            Dense(1, activation="relu")
        ])

        model.compile(
            optimizer=tf.keras.optimizers.Adam(learning_rate=0.001),
            loss="huber",
            metrics=["mae"]  # Error Absoluto Medio (en unidades/kilos)
        )
        return model

    def train(self, X, y, sample_weights=None, epochs=50, batch_size=32):
        X_array = np.array(X, dtype=float)
        y_array = np.array(y, dtype=float)

        # Ajustamos el escalador a los datos de entrenamiento y transformamos X
        X_scaled = self.scaler.fit_transform(X_array)

        weights_array = np.array(sample_weights, dtype=float) if sample_weights is not None else None

        history = self.model.fit(
            X_scaled,
            y_array,
            sample_weight=weights_array,
            epochs=epochs,
            batch_size=batch_size,
            validation_split=0.15 if len(X_array) >= 20 else 0.0,
            verbose=1
        )
        self.is_trained = True
        return history

    def predict(self, features):
        if not self.is_trained:
            self.load()
            if not self.is_trained:
                raise RuntimeError("El modelo aún no ha sido entrenado ni cargado desde disco.")

        features_array = np.array(features, dtype=float)
        if features_array.ndim == 1:
            features_array = features_array.reshape(1, -1)

        features_scaled = self.scaler.transform(features_array)
        predictions = self.model.predict(features_scaled, verbose=0)
        return predictions.flatten()

    def save(self):
        os.makedirs(os.path.dirname(self.model_path), exist_ok=True)
        self.model.save(self.model_path)
        joblib.dump(self.scaler, self.scaler_path)

    def load(self):
        if os.path.exists(self.model_path) and os.path.exists(self.scaler_path):
            self.model = tf.keras.models.load_model(self.model_path)
            self.scaler = joblib.load(self.scaler_path)
            self.is_trained = True
            return True
        return False

    def summary(self):
        self.model.summary()
