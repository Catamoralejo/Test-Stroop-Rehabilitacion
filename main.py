import customtkinter as ctk
import time
import json
import os
from datetime import datetime
import random

# Configuración básica de la ventana (Alto contraste)
ctk.set_appearance_mode("dark")  
ctk.set_default_color_theme("blue")

class StroopTest(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Test de Stroop - Evaluación Cognitiva")
        self.geometry("800x600")

        # --- SEGURIDAD Y MÉTRICAS DE CONTROL ---
        # Interceptar el botón "X" de cerrar ventana
        self.protocol("WM_DELETE_WINDOW", self.cerrar_ventana_seguro)
        self.test_terminado = False

        # Variables para el plus de minimización (Detección de distracciones)
        self.conteo_minimizaciones = 0
        self.tiempo_total_minimizado = 0
        self.inicio_minimizado = None

        # Detectar cuando se minimiza (<Unmap>) y cuando vuelve (<Map>)
        self.bind("<Unmap>", self.al_minimizar)
        self.bind("<Map>", self.al_restaurar)
        # ---------------------------------------

        # Variables del paciente y métricas del TP
        self.id_paciente = "ANON_001"
        self.intentos_totales = 20 
        self.tipos_ensayo = ["congruente"] * 6 + ["incongruente"] * 14
        random.shuffle(self.tipos_ensayo)
        self.intento_actual = 0
        self.resultados_intentos = []
        self.tiempo_inicio = 0
        self.color_correcto = ""

        # Diccionario: Nombre de la palabra -> Color de la tinta
        self.colores = {"ROJO": "red", "VERDE": "green", "AZUL": "blue"}
        self.nombres_colores = list(self.colores.keys())

        # Interfaz gráfica: Textos
        self.label_instrucciones = ctk.CTkLabel(self, text="Selecciona el COLOR de la tinta, no la palabra.", font=("Arial", 24))
        self.label_instrucciones.pack(pady=40)

        # Esta es la palabra que va a cambiar de color
        self.label_palabra = ctk.CTkLabel(self, text="PREPARADO", font=("Arial", 80, "bold"))
        self.label_palabra.pack(pady=40)

        # Contenedor para los botones de respuesta
        self.frame_botones = ctk.CTkFrame(self, fg_color="transparent")
        self.frame_botones.pack(pady=20)

        # Generar los botones accesibles
        for nombre_color in self.nombres_colores:
            btn = ctk.CTkButton(
                self.frame_botones, 
                text=nombre_color, 
                font=("Arial", 24, "bold"),
                width=180, height=80,
                command=lambda c=self.colores[nombre_color]: self.registrar_respuesta(c)
            )
            btn.pack(side="left", padx=15)
        
        # Ocultamos los botones hasta que empiece el test
        self.frame_botones.pack_forget()

        self.boton_iniciar = ctk.CTkButton(self, text="Iniciar Test", font=("Arial", 24), height=60, command=self.siguiente_intento)
        self.boton_iniciar.pack(pady=40)
    
    def siguiente_intento(self):
        self.boton_iniciar.pack_forget() # Ocultar el botón de iniciar
        self.frame_botones.pack(pady=20) # Mostrar botones de colores

        if self.intento_actual < self.intentos_totales:
            self.tipo_ensayo = self.tipos_ensayo[self.intento_actual]
            palabra = random.choice(self.nombres_colores)
            if self.tipo_ensayo == "congruente":
                color_tinta = self.colores[palabra] 
            else:
                colores_posibles = [c for c in self.colores.values() if c != self.colores[palabra]]
                color_tinta = random.choice(colores_posibles)          


            self.color_correcto = color_tinta

            # Mostrar la palabra en pantalla con el color de tinta elegido
            self.label_palabra.configure(text=palabra, text_color=color_tinta)
            
            # Iniciar el cronómetro
            self.tiempo_inicio = time.time()
        else:
            self.finalizar_test()

    def registrar_respuesta(self, color_seleccionado):
        if self.tiempo_inicio == 0: return # Evitar clics falsos antes de empezar

        # Calcular tiempo de reacción en milisegundos
        tiempo_reaccion_ms = int((time.time() - self.tiempo_inicio) * 1000)
        
        # Verificar si acertó
        exito = "exito" if color_seleccionado == self.color_correcto else "fallo"

        # Guardar el registro de este intento
        self.resultados_intentos.append({
            "intento": self.intento_actual + 1,
            "resultado": exito,
            "latencia_ms": tiempo_reaccion_ms ,
            "tipo": self.tipo_ensayo
        })

        self.intento_actual += 1
        self.siguiente_intento()

    def finalizar_test(self):
        self.label_palabra.configure(text="Test Finalizado", text_color="white")
        self.frame_botones.pack_forget()
        self.guardar_json()

    def guardar_json(self):
        # 1. Crear carpeta results si no existe (uso de rutas relativas)
        if not os.path.exists("results"):
            os.makedirs("results")

        # 2. Calcular el tiempo promedio
        latencias = [i["latencia_ms"] for i in self.resultados_intentos if i["resultado"] == "exito"]
        promedio = sum(latencias) / len(latencias) if latencias else 0

        # 3. Estructurar el JSON
        datos = {
            "id_paciente": self.id_paciente,
            "fecha": datetime.now().strftime("%Y-%m-%d"),
            "modulo": "Stroop - Inhibición",
            "metrica_principal": "Tiempo de Reacción",
            "valor_promedio": round(promedio, 2),
            "unidad": "ms",
            "veces_minimizado": self.conteo_minimizaciones,
            "tiempo_distraccion_total_ms": round(self.tiempo_total_minimizado * 1000, 2),
            "intentos": self.resultados_intentos
        }

        # 4. Guardar archivo
        ruta_archivo = os.path.join("results", f"resultado_{self.id_paciente}.json")
        with open(ruta_archivo, "w", encoding="utf-8") as f:
            json.dump(datos, f, indent=4, ensure_ascii=False)

        self.label_instrucciones.configure(text=f"Datos guardados exitosamente en la carpeta /results")
        # Le avisamos al programa que el guardado oficial ya se hizo
        self.test_terminado = True 
    def cerrar_ventana_seguro(self):
        # Ahora solo hace el salvataje si hay intentos Y el test NO ha terminado
        if len(self.resultados_intentos) > 0 and not self.test_terminado:
            print("Cierre forzado: Guardando datos parciales...")
            self.guardar_json()
        
        self.destroy()
    def al_minimizar(self, event):
        # Solo contamos si el test NO terminó y la ventana se está iconizando (minimizando)
        if not self.test_terminado and self.state() == "iconic":
            if self.inicio_minimizado is None: # Evita doble conteo
                self.inicio_minimizado = time.time()
                self.conteo_minimizaciones += 1
                print(f"Minimización {self.conteo_minimizaciones} detectada.")

    def al_restaurar(self, event):
        # Solo procesamos si la ventana vuelve a estado normal
        if self.state() == "normal" and self.inicio_minimizado is not None:
            tiempo_fuera = time.time() - self.inicio_minimizado
            self.tiempo_total_minimizado += tiempo_fuera
            self.inicio_minimizado = None
            print(f"Restaurada. Tiempo fuera: {round(tiempo_fuera, 2)} seg.")
if __name__ == "__main__":
    app = StroopTest()
    app.mainloop()  