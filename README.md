# Calculadora Interactiva de Caudal y Flujo de Peso (Mecánica de Fluidos)

Esta aplicación web didáctica interactiva, desarrollada en Python utilizando Streamlit, resuelve de manera visual el clásico problema de Mecánica de Fluidos de estimar el caudal y el flujo de peso de agua al llenar un recipiente. está orientada especialmente a estudiantes de física de secundaria y universitarios.

## El Problema

Para determinar el flujo de agua a 20°C a través de una manguera, se observa que la manguera llena un bidón de 55 galones en 2 minutos y 37 segundos.
Se estima:
1. El flujo volumétrico (caudal $Q$) en $m^3/s$.
2. El flujo de peso ($W$) en $N/s$.

## Características de la Aplicación

- **Interfaz Moderna y Premium:** Diseño completamente responsivo estructurado en tonos azules con tipografía elegante y tarjetas métricas avanzadas.
- **Entradas Flexibles y Dinámicas:** Permite configurar y alternar volumen en galones, tiempo en minutos y segundos, temperatura, densidad del agua y gravedad con actualización inmediata. No requiere botón de calcular.
- **Validación Robusta de Datos:** Control en tiempo real para evitar ingresos erróneos de parámetros como tiempos nulos, volúmenes o densidades negativas y temperaturas incoherentes.
- **Ilustración Virtual del Sistema:** Diagrama en Plotly animado según las variables actuales que muestra la manguera, el chorro de agua y el porcentaje de llenado del bidón en tiempo real.
- **Solución Detallada LaTeX:** Desglose del procedimiento físico completo en cinco pasos matemáticos con sustitución numérica de variables en LaTeX.
- **Gráficos Didácticos Integrados:** 
  - Gráfica comparativa de las variables respecto a la base del problema.
  - Velocímetro/Tacómetro interactivo del Caudal ($Q$) optimizado para Plotly 6.
