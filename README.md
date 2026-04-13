# Evaluación Neuropsicológica - Test de Stroop

Este proyecto implementa una versión digital del **Test de Stroop** para medir la interferencia cognitiva y la inhibición, desarrollado en Python con la librería `customtkinter`.

## ¿Qué mide este test?

El Test de Stroop evalúa la **inhibición cognitiva**: la capacidad del cerebro de ignorar información automática (leer una palabra) para enfocarse en una tarea deliberada (identificar el color de la tinta).

Se distinguen dos tipos de ensayos:
- **Congruente:** la palabra y el color de la tinta coinciden (ej: ROJO escrito en rojo). Son más fáciles porque el cerebro no entra en conflicto.
- **Incongruente:** la palabra y el color no coinciden (ej: ROJO escrito en azul). Son más difíciles porque el cerebro tiene que inhibir la lectura automática para responder correctamente.

La diferencia de tiempo de reacción entre ambos tipos es lo que se conoce como **el efecto Stroop**, y es el dato clínico más valioso del test.

## Características
- **Interfaz Accesible:** Botones grandes y tipografía clara para pacientes.
- **Robustez:** Sistema de guardado de emergencia si se cierra la ventana accidentalmente.
- **Plus Clínico:** Registro automático de distracciones (veces que el paciente minimizó la ventana y tiempo total fuera del test).
- **Persistencia:** Los resultados se guardan en formato JSON dentro de la carpeta `/results`.
- **Proporción controlada:** El test usa 20 ensayos con una proporción de 70% incongruentes y 30% congruentes, distribuidos al azar, siguiendo estándares de la literatura científica.

## Instalación y Ejecución
1. Crear un entorno virtual: `python -m venv .venv`
2. Activar el entorno e instalar dependencias: `pip install -r requirements.txt`
3. Ejecutar el programa: `python main.py`

## Formato de Datos
Los resultados incluyen:
- ID del paciente y fecha.
- Latencia (tiempo de reacción) por cada intento.
- Tipo de ensayo por cada intento (`congruente` o `incongruente`).
- Valor promedio de latencia.
- Contador de minimizaciones y tiempo de distracción acumulado.

