# 🚀 API Flask con Blueprints y Servicios

Este proyecto implementa una API en **Flask** organizada en capas:
- **Blueprints**: para separar las rutas en distintos módulos.
- **Services**: para manejar la lógica de negocio y las llamadas al modelo.
- **Model Manager**: para encapsular la creación, entrenamiento, guardado y carga del modelo.

---






## 📦 Instalación

1. ### Descargamos la carpeta del proyecto.
    ![](/images/c.png)
2. ### Crear y activar entorno virtual
   Primero creamos el entorno virtual:
     ```bash
     python -m venv venv
    ```
   Luego, lo activamos en Linux/MacOS:
    ```Linux/MacOS
    source venv/bin/activate
     ```
   O en Windows:
    ```Windows
    venv\Scripts\activate
     ```
3. ### Instalar dependencias
   Ahora, con el entorno virtual activo, ejecutamos:
   ```bash
   pip install -r requirements.txt
   ```
## ▶️ Ejecución en python VirtualEnv
   Dentro de nuestro entorno virtual, activamos Flask, para esto debemos encontrarnos dentro de la carpeta app:
   ```bash
      flask run
   ```

## Acceder desde Postman cargando la coleccion

1. ### Ingresar a [Postman](https://www.postman.com/es)
2. ### Creamos una cuenta o iniciamos sesión.
   ![](/images/a.png)
3. ### Seteamos nuestro WorkSpace.
   ![](/images/b.png)
4. ### Hacemos click en las opciones del panel izquierdo y seleccionamos "import".
   ![](/images/1.png)
5. ### Selecionamos la opcion "Select file".
   ![](/images/2.png)
6. ### Cargamos el archivo "AppV0.1" de la carpeta "pm_collection".
   ![](/images/3.png)
7. ### Aceptamos y tendremos la coleccion lista para usar.
   ![](/images/4.png)

## Endpoints:

1. **POST Predict:** Realiza una predicción. 
2. **POST Train:** Entrena el modelo por 10 epocas.
3. **GET Load Model:** Nos permite cargar el modelo desde disco.
4. **GET Summary:** Nos muestra la arquitectura del modelo.