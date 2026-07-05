# pyrefly: ignore [missing-import]
import streamlit as st
# pyrefly: ignore [missing-import]
import numpy as np
# pyrefly: ignore [missing-import]
import plotly.graph_objects as go
# pyrefly: ignore [missing-import]
from plotly.subplots import make_subplots

# Configuración de página
st.set_page_config(
    page_title="Caudal y Flujo de Peso - Mecánica de Fluidos",
    page_icon="💧",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Estilos CSS personalizados para diseño académico y premium en tonos azules
st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;600;800&family=JetBrains+Mono:wght@400;700&display=swap');
    
    html, body, [class*="css"] {
        font-family: 'Outfit', sans-serif;
    }
    
    .stCodeBlock, code {
        font-family: 'JetBrains Mono', monospace !important;
    }
    
    h1, h2, h3 {
        color: #1E3A8A;
        font-weight: 600;
    }
    
    .main-title {
        background: linear-gradient(135deg, #1E3A8A 0%, #3B82F6 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-weight: 800;
        font-size: 2.4rem;
        margin-bottom: 0.2rem;
    }
    
    .subtitle {
        color: #475569;
        font-size: 1.05rem;
        margin-bottom: 1.5rem;
    }
    
    .card {
        background-color: #FFFFFF;
        padding: 1.2rem;
        border-radius: 14px;
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.05), 0 2px 4px -1px rgba(0, 0, 0, 0.03);
        border: 1.5px solid #E2E8F0;
        margin-bottom: 1rem;
        transition: transform 0.2s ease, box-shadow 0.2s ease;
        text-align: center;
    }
    
    .card:hover {
        transform: translateY(-2px);
        box-shadow: 0 10px 15px -3px rgba(0, 0, 0, 0.05), 0 4px 6px -4px rgba(0, 0, 0, 0.05);
        border-color: #3B82F6;
    }
    
    .card-title {
        color: #64748B;
        font-size: 0.8rem;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.05em;
        margin-bottom: 0.4rem;
    }
    
    .card-value {
        color: #0F172A;
        font-size: 1.7rem;
        font-weight: 700;
        line-height: 1.1;
    }
    
    .card-unit {
        color: #475569;
        font-size: 0.85rem;
        font-weight: 500;
        margin-left: 0.2rem;
    }
    
    .step-box {
        background-color: #F8FAFC;
        border-left: 5px solid #2563EB;
        padding: 1.1rem;
        border-radius: 0 12px 12px 0;
        margin-bottom: 1rem;
    }
    </style>
""", unsafe_allow_html=True)

# ----------------- Datos Iniciales (Base) -----------------
DEFAULT_VOL_GAL = 55.0
DEFAULT_TIME_MIN = 2
DEFAULT_TIME_SEC = 37
DEFAULT_TEMP_C = 20.0
DEFAULT_DENSITY = 998.0
DEFAULT_GRAVITY = 9.81

# ----------------- Funciones de Restablecimiento -----------------
def reset_to_defaults():
    st.session_state.vol_gal = DEFAULT_VOL_GAL
    st.session_state.time_min = DEFAULT_TIME_MIN
    st.session_state.time_sec = DEFAULT_TIME_SEC
    st.session_state.temp_c = DEFAULT_TEMP_C
    st.session_state.density = DEFAULT_DENSITY
    st.session_state.gravity = DEFAULT_GRAVITY

# Inicializar sesión
if 'vol_gal' not in st.session_state:
    reset_to_defaults()

# --- SIDEBAR: Parámetros del Problema ---
with st.sidebar:
    st.image("https://cdn-icons-png.flaticon.com/512/3100/3100140.png", width=65)
    st.markdown("### Parámetros de Entrada")
    st.markdown("Modifique los valores para recalcular automáticamente de forma dinámica.")
    
    st.markdown("---")
    
    # Campo Galones (permite valores negativos para demostración de validación)
    vol_gal = st.number_input(
        "Volumen (galones)",
        min_value=-50.0,
        value=st.session_state.vol_gal,
        step=5.0,
        key='vol_gal'
    )
    
    # Tiempo
    col_t1, col_t2 = st.columns(2)
    with col_t1:
        time_min = st.number_input(
            "Minutos",
            min_value=0,
            value=st.session_state.time_min,
            step=1,
            key='time_min'
        )
    with col_t2:
        time_sec = st.number_input(
            "Segundos",
            min_value=0,
            value=st.session_state.time_sec,
            step=1,
            key='time_sec'
        )
        
    temp_c = st.number_input(
        "Temperatura del agua (°C)",
        value=st.session_state.temp_c,
        step=1.0,
        key='temp_c'
    )
    
    density = st.number_input(
        "Densidad de agua (kg/m³)",
        min_value=-100.0,
        value=st.session_state.density,
        step=5.0,
        key='density'
    )
    
    gravity = st.number_input(
        "Gravedad (m/s²)",
        min_value=-5.0,
        value=st.session_state.gravity,
        step=0.1,
        key='gravity'
    )
    
    st.markdown("---")
    if st.sidebar.button("🔄 Restaurar Valores Originales", use_container_width=True, on_click=reset_to_defaults):
        st.toast("Valores restaurados a las condiciones estándar del problema.", icon="ℹ️")

# ----------------- Validación de Datos -----------------
validation_passed = True
errors = []

# Tiempo total
tot_seconds = time_min * 60 + time_sec
if tot_seconds <= 0:
    errors.append("El tiempo total de llenado debe ser estrictamente mayor que cero (minutos y segundos no pueden ser ambos cero).")
    validation_passed = False

if vol_gal < 0:
    errors.append("El volumen en galones no puede ser negativo.")
    validation_passed = False

if temp_c < 0.0 or temp_c > 100.0:
    errors.append("Temperatura del agua absurda. Para estar en fase líquida estándar, debe estar en el rango de 0°C a 100°C.")
    validation_passed = False

if density <= 0:
    errors.append("La densidad del agua debe ser un valor positivo y mayor que cero.")
    validation_passed = False

if gravity < 0:
    errors.append("La gravedad no puede ser una constante física negativa.")
    validation_passed = False

# ----------------- UI Principal -----------------
st.markdown("<div class='main-title'>Cálculo de Caudal y Flujos de Agua</div>", unsafe_allow_html=True)
st.markdown("<div class='subtitle'>Calculadora Interactiva de Flujo Volumétrico y Flujo de Peso, diseñada para estudiantes de Mecánica de Fluidos.</div>", unsafe_allow_html=True)

# Sección 1: Introducción Teórica
with st.expander("📖 ¿Qué es el Flujo Volumétrico y Flujo de Peso? (Concepto Teórico)", expanded=False):
    st.markdown("""
    En física e ingeniería, definir cómo se mueven los líquidos es fundamental:
    *   **Flujo Volumétrico ($Q$):** También conocido como caudal, es el volumen del fluido que pasa a través de una sección transversal por unidad de tiempo.
    *   **Flujo de Masa ($\\dot{m}$):** Mide la masa de fluido por unidad de tiempo que atraviesa una sección. Depende directamente de la densidad del fluido.
    *   **Flujo de Peso ($W$):** Es el peso del fluido que pasa en cada unidad de tiempo. En el campo académico, es crucial para calcular cargas mecánicas y transporte de fluidos.
    """)

# Verificar si pasa las validaciones antes de proceder
if not validation_passed:
    st.error("### ⚠️ Errores de Validación de Entrada")
    for err in errors:
        st.markdown(f"- {err}")
    st.info("Por favor, modifique los valores inválidos en la barra lateral izquierda para recalcular.")
    st.stop()

# ----------------- Cálculos Físicos -----------------
# a) Volumen m3
# 1 galon = 0.00378541 m3
V_m3 = vol_gal * 0.00378541
# b) Tiempo en s
t_s = tot_seconds
# c) Caudal Q (m3/s)
Q = V_m3 / t_s
# d) Flujo de masa kg/s
m_dot = density * Q
# e) Flujo de peso N/s
W = density * gravity * Q

# --- SECCIÓN 3: Visualización del problema (Hose and Drum Vector Graphics) ---
st.markdown("### 💧 Visualización Animada del Problema")

def draw_fluid_problem(vol_gal, time_min, time_sec, water_level_ratio):
    # Dibuja usando figuras de Plotly
    fig = go.Figure()
    
    overflowing = vol_gal > 55.0
    # Si revalsa, el nivel de agua visual se llena a tope (ratio = 1.0)
    visual_ratio = 1.0 if overflowing else min(max(water_level_ratio, 0.0), 1.0)
    
    # Alturas límites del bidón (y0 = 15, y_max_drum = 70. Altura = 55)
    y_base = 15
    y_height = 55
    y_water = y_base + (visual_ratio * y_height)
    
    # 1. Dibujar el agua adentro del bidón (Fondo azul traslúcido)
    if vol_gal > 0:
        fig.add_shape(
            type="rect",
            x0=48, y0=y_base, x1=82, y1=y_water,
            fillcolor="rgba(59, 130, 246, 0.55)",
            line=dict(width=0),
            layer="below"
        )
        
        # Ondulado en la superficie del agua
        wave_x = np.linspace(48, 82, 40)
        # Ondas sinusoidales
        wave_y = y_water + 1.2 * np.sin(wave_x * 0.7)
        fig.add_trace(go.Scatter(
            x=wave_x, y=wave_y,
            mode='lines',
            line=dict(color="rgba(37, 99, 235, 0.8)", width=3.5),
            showlegend=False,
            hoverinfo='skip'
        ))
        
    # 2. Dibujar el contorno del bidón (U-shape silueta de tanque industrial)
    fig.add_shape(
        type="path",
        path="M 46 72 L 46 15 C 46 12, 48 10, 52 10 L 78 10 C 82 10, 84 12, 84 15 L 84 72",
        line=dict(color="#475569", width=4.5),
        fillcolor="rgba(0,0,0,0)"
    )
    # Manijas del bidón (Círculos decorativos)
    fig.add_shape(
        type="circle",
        x0=42, y0=40, x1=46, y1=48,
        line=dict(color="#64748B", width=2)
    )
    fig.add_shape(
        type="circle",
        x0=84, y0=40, x1=88, y1=48,
        line=dict(color="#64748B", width=2)
    )
    
    # 3. Dibujar la manguera y boquilla (Top-Left corner)
    # Manguera verde curricular
    fig.add_shape(
        type="rect",
        x0=5, y0=78, x1=35, y1=84,
        fillcolor="#059669", # Esmeralda / Manguera verde
        line=dict(color="#047857", width=1.5)
    )
    # Boquilla metálica
    fig.add_shape(
        type="path",
        path="M 35 85 L 42 81 L 42 75 L 35 77 Z",
        fillcolor="#94A3B8",
        line=dict(color="#475569", width=1)
    )
    
    # 4. Caída del Agua / Chorro
    if vol_gal > 0:
        # Chorro parabólico del chorro curvándose al centro x=65, y=water_level
        x_stream = np.linspace(42, 65, 30)
        y_stream = 78 - (78 - y_water) * ((x_stream - 42) / (65 - 42))**1.8
        
        fig.add_trace(go.Scatter(
            x=x_stream, y=y_stream,
            mode='lines',
            line=dict(color="rgba(59, 130, 246, 0.75)", width=6.5, dash='dash'),
            showlegend=False,
            hoverinfo='skip'
        ))
        
        # Salpicaduras
        splash_x = [62, 65, 68, 65]
        splash_y = [y_water + 2, y_water + 4.5, y_water + 2, y_water]
        fig.add_trace(go.Scatter(
            x=splash_x, y=splash_y,
            mode='markers',
            marker=dict(color="#2563EB", size=7),
            showlegend=False,
            hoverinfo='skip'
        ))
        
    # Dibujar agua de desbordamiento (revalse) cayendo por fuera si revalsa
    if overflowing:
        # Chorro exterior izquierdo
        spill_l_x = np.linspace(46, 43, 20)
        spill_l_y = np.linspace(70, 15, 20) + 0.8 * np.sin(spill_l_x * 5.0)
        fig.add_trace(go.Scatter(
            x=spill_l_x, y=spill_l_y,
            mode='lines',
            line=dict(color="rgba(59, 130, 246, 0.7)", width=4, dash='solid'),
            showlegend=False,
            hoverinfo='skip'
        ))
        # Chorro exterior derecho
        spill_r_x = np.linspace(84, 87, 20)
        spill_r_y = np.linspace(70, 15, 20) + 0.8 * np.sin(spill_r_x * 5.0)
        fig.add_trace(go.Scatter(
            x=spill_r_x, y=spill_r_y,
            mode='lines',
            line=dict(color="rgba(59, 130, 246, 0.7)", width=4, dash='solid'),
            showlegend=False,
            hoverinfo='skip'
        ))
        
        # Etiqueta de desbordamiento en el centro del bidón
        fig.add_annotation(
            x=65, y=42,
            text="⚠️ <b>¡REVALSE!</b><br>Volumen > 55 gal",
            font=dict(color="#B91C1C", size=13, family="Outfit"),
            showarrow=False,
            align="center",
            bgcolor="rgba(254, 226, 226, 0.95)",
            bordercolor="#F87171",
            borderwidth=1.5,
            borderpad=6
        )
        
    # 5. Anotaciones de Datos Dinámicos sobre el bidón
    fig.add_annotation(
        x=65, y=90,
        text=f"⚖️ <b>Volumen:</b> {vol_gal:.1f} gal<br>⏳ <b>Tiempo:</b> {time_min} min {time_sec} s",
        showarrow=False,
        font=dict(size=14, color="#1E3A8A", family="Outfit"),
        align="center",
        bgcolor="rgba(239, 246, 255, 0.95)",
        bordercolor="#3B82F6",
        borderwidth=1.5,
        borderpad=8
    )
    
    fig.update_layout(
        xaxis=dict(range=[0, 100], showgrid=False, zeroline=False, showticklabels=False),
        yaxis=dict(range=[0, 105], showgrid=False, zeroline=False, showticklabels=False),
        plot_bgcolor="rgba(0,0,0,0)",
        paper_bgcolor="rgba(0,0,0,0)",
        margin=dict(l=10, r=10, t=10, b=10),
        height=380,
    )
    return fig

# Mostrar la ilustración en columnas
col_ill, col_inf = st.columns([3, 2])
with col_ill:
    # Nivel proporcional respecto a los 55 galones base del problema
    water_ratio = vol_gal / 55.0
    fig_problem = draw_fluid_problem(vol_gal, time_min, time_sec, water_ratio)
    st.plotly_chart(fig_problem, use_container_width=True)

with col_inf:
    st.markdown("#### 💡 Exposición Académica")
    st.write(
        "El diagrama dinámico representa un bidón recolectando agua desde una manguera de jardín. "
        "Al ajustar los controles en el panel lateral, el flujo y el agua vertida se adaptan de forma virtual."
    )
    if vol_gal > 55.0:
        st.error(
            f"⚠️ **¡Alerta de Revalse!**  \n"
            f"El volumen de agua configurado (**{vol_gal:.1f} gal**) supera la capacidad útil de **55 galones** "
            f"del bidón de referencia. El agua se está desbordando por los bordes como se observa en la animación. "
            f"Físicamente, a nivel didáctico, esto indica pérdidas de masa por derrame, indicando "
            f"que la manguera entrega más volumen del que el recipiente es capaz de colectar."
        )
    else:
        st.info(
            f"**Estado del Bidón:**  \n"
            f"El volumen configurado actual ({vol_gal:.1f} gal) es proporcional a un **{water_ratio*100:.1f}%** "
            f"de su capacidad de almacenamiento (55 galones)."
        )

# --- SECCIÓN 5: Resultados en Tarjetas Grandes ---
st.markdown("### 🏆 Resultados Clave")
col_res1, col_res2, col_res3, col_res4, col_res5 = st.columns(5)

# Crear diseño en tarjetas
with col_res1:
    st.markdown(f"""
        <div class="card">
            <div class="card-title">Volumen (V)</div>
            <div class="card-value">{V_m3:.4f}<span class="card-unit">m³</span></div>
            <div style="font-size:0.75rem; color:#64748B; margin-top:0.4rem;">{vol_gal:.1f} gal convertidos</div>
        </div>
    """, unsafe_allow_html=True)

with col_res2:
    st.markdown(f"""
        <div class="card">
            <div class="card-title">Tiempo Total (t)</div>
            <div class="card-value">{t_s:.1f}<span class="card-unit">s</span></div>
            <div style="font-size:0.75rem; color:#64748B; margin-top:0.4rem;">{time_min}min y {time_sec}s</div>
        </div>
    """, unsafe_allow_html=True)

with col_res3:
    st.markdown(f"""
        <div class="card">
            <div class="card-title">Caudal Volumétrico (Q)</div>
            <div class="card-value" style="color: #2563EB;">{Q:.6f}<span class="card-unit">m³/s</span></div>
            <div style="font-size:0.75rem; color:#64748B; margin-top:0.4rem;">Fórmula: V / t</div>
        </div>
    """, unsafe_allow_html=True)

with col_res4:
    st.markdown(f"""
        <div class="card">
            <div class="card-title">Flujo Másico (ṁ)</div>
            <div class="card-value">{m_dot:.4f}<span class="card-unit">kg/s</span></div>
            <div style="font-size:0.75rem; color:#64748B; margin-top:0.4rem;">Fórmula: ρ × Q</div>
        </div>
    """, unsafe_allow_html=True)

with col_res5:
    st.markdown(f"""
        <div class="card">
            <div class="card-title">Flujo de Peso (W)</div>
            <div class="card-value" style="color: #1E3A8A;">{W:.2f}<span class="card-unit">N/s</span></div>
            <div style="font-size:0.75rem; color:#64748B; margin-top:0.4rem;">Fórmula: ρ × g × Q</div>
        </div>
    """, unsafe_allow_html=True)

st.markdown("---")

# Secciones de Procedimiento y Visualización / Gráficas
col_calc, col_charts = st.columns([1, 1])

# --- SECCIÓN 4: Procedimiento paso a paso ---
with col_calc:
    st.markdown("### 📝 Procedimiento de Solución Paso a Paso")
    
    # Paso 1: Conversión de volumen
    st.markdown("<div class='step-box'>", unsafe_allow_html=True)
    st.markdown("**Paso 1: Conversión de Galones a Metros Cúbicos ($m^3$)**")
    st.markdown("La manguera descarga un determinado volumen en unidades de galón. Multiplicamos por la constante de conversión:")
    st.latex(rf"V = {vol_gal:.2f} \text{{ gal}} \times 0.00378541 \frac{{\text{{m}}^3}}{{\text{{gal}}}} = {V_m3:.5f} \text{{ m}}^3")
    st.markdown("</div>", unsafe_allow_html=True)
    
    # Paso 2: Conversión de tiempo
    st.markdown("<div class='step-box'>", unsafe_allow_html=True)
    st.markdown("**Paso 2: Conversión del Tiempo de Llenado a Segundos ($s$)**")
    st.markdown("Sumamos los minutos convertidos a segundos más los segundos residuales:")
    st.latex(rf"t = ({time_min} \text{{ min}} \times 60 \frac{{\text{{s}}}}{{\text{{min}}}}) + {time_sec} \text{{ s}} = {t_s:.1f} \text{{ s}}")
    st.markdown("</div>", unsafe_allow_html=True)
    
    # Paso 3: Flujo volumétrico
    st.markdown("<div class='step-box'>", unsafe_allow_html=True)
    st.markdown("**Paso 3: Cálculo del Caudal o Flujo Volumétrico ($Q$)**")
    st.latex(r"Q = \frac{V}{t}")
    st.markdown("Sustituyendo el volumen y tiempo convertidos:")
    st.latex(rf"Q = \frac{{{V_m3:.5f} \text{{ m}}^3}}{{{t_s:.1f} \text{{ s}}}} \approx {Q:.6f} \text{{ m}}^3/\text{{s}}")
    st.markdown("</div>", unsafe_allow_html=True)
    
    # Paso 4: Flujo de masa
    st.markdown("<div class='step-box'>", unsafe_allow_html=True)
    st.markdown("**Paso 4: Cálculo del Flujo Másico ($\\dot{m}$)**")
    st.latex(r"\dot{m} = \rho \times Q")
    st.markdown("Sustituyendo la densidad y el caudal calculado:")
    st.latex(rf"\dot{{m}} = {density:.1f} \text{{ kg/m}}^3 \times {Q:.6f} \text{{ m}}^3/\text{{s}} \approx {m_dot:.4f} \text{{ kg/s}}")
    st.markdown("</div>", unsafe_allow_html=True)
    
    # Paso 5: Flujo de peso
    st.markdown("<div class='step-box'>", unsafe_allow_html=True)
    st.markdown("**Paso 5: Cálculo del Flujo de Peso ($W$)**")
    st.latex(r"W = \rho \times g \times Q")
    st.markdown("Sustituyendo la densidad, la gravedad y el caudal:")
    st.latex(rf"W = {density:.1f} \text{{ kg/m}}^3 \times {gravity:.2f} \text{{ m/s}}^2 \times {Q:.6f} \text{{ m}}^3/\text{{s}} \approx {W:.2f} \text{{ N/s}}")
    st.markdown("</div>", unsafe_allow_html=True)

# --- SECCIÓN 6 & 7: Interpretación y Gráficas ---
with col_charts:
    st.markdown("###  Gráficas y Análisis Estadístico")
    
    # Sección 6: Interpretación Didáctica Directa
    st.markdown("#### 🔍 Interpretación Didáctica")
    st.info(
        f"💬 **Lectura física:**\n\n"
        f"- El **flujo volumétrico** indica que cada segundo atraviesan aproximadamente **{Q:.5f} m³** de agua por la manguera.\n\n"
        f"- El **flujo de peso** significa que cada segundo pasan aproximadamente **{W:.2f} N** de peso de agua."
    )
    
    # Gráfica 1: Comparación de Volumen, Tiempo, Caudal, Flujo de Peso
    # Valores de benchmark para escala comparativa por porcentaje
    V_bench = 55.0 * 0.00378541
    t_bench = 157.0
    Q_bench = V_bench / t_bench
    W_bench = 998.0 * 9.81 * Q_bench
    
    # Subplots para evitar mezclar magnitudes de diferente escala
    fig_comp = make_subplots(
        rows=2, cols=2,
        subplot_titles=(
            "Volumen (m³)",
            "Tiempo total (s)",
            "Caudal Q (m³/s)",
            "Flujo Peso W (N/s)"
        ),
        vertical_spacing=0.35,
        horizontal_spacing=0.2
    )
    
    # Bar trace 1: Volumen
    fig_comp.add_trace(go.Bar(
        x=["Actual", "Base (55gal)"], y=[V_m3, V_bench],
        marker_color=["#3B82F6", "#94A3B8"],
        name="Volumen", showlegend=False,
        text=[f"{V_m3:.4f}", f"{V_bench:.4f}"], textposition="auto"
    ), row=1, col=1)
    
    # Bar trace 2: Tiempo
    fig_comp.add_trace(go.Bar(
        x=["Actual", "Base (157s)"], y=[t_s, t_bench],
        marker_color=["#10B981", "#94A3B8"],
        name="Tiempo", showlegend=False,
        text=[f"{t_s:.1f}", f"{t_bench:.1f}"], textposition="auto"
    ), row=1, col=2)
    
    # Bar trace 3: Q
    fig_comp.add_trace(go.Bar(
        x=["Actual", "Base"], y=[Q, Q_bench],
        marker_color=["#8B5CF6", "#94A3B8"],
        name="Caudal", showlegend=False,
        text=[f"{Q:.5f}", f"{Q_bench:.5f}"], textposition="auto"
    ), row=2, col=1)
    
    # Bar trace 4: W
    fig_comp.add_trace(go.Bar(
        x=["Actual", "Base"], y=[W, W_bench],
        marker_color=["#EF4444", "#94A3B8"],
        name="Flujo Peso", showlegend=False,
        text=[f"{W:.1f}", f"{W_bench:.1f}"], textposition="auto"
    ), row=2, col=2)
    
    fig_comp.update_layout(
        height=380,
        margin=dict(l=20, r=20, t=30, b=20),
        plot_bgcolor="rgba(0,0,0,0)",
        paper_bgcolor="rgba(0,0,0,0)",
    )
    fig_comp.update_yaxes(gridcolor="#E2E8F0")
    
    st.plotly_chart(fig_comp, use_container_width=True)
    
    # Gráfica 2: Velocímetro / Gauge del flujo volumétrico Q
    max_g_range = max(0.005, Q * 1.5)
    
    fig_gauge = go.Figure(go.Indicator(
        mode="gauge+number",
        value=Q,
        domain={'x': [0, 1], 'y': [0, 1]},
        number={'valueformat': ".6f", 'suffix': " m³/s"},
        gauge={
            'axis': {'range': [0, max_g_range], 'tickwidth': 1, 'tickcolor': "#475569", 'tickformat': ".5f"},
            'bar': {'color': "#1D4ED8", 'thickness': 0.25}, # thickness para Plotly 6 compatible, evita error width
            'bgcolor': "white",
            'borderwidth': 1.5,
            'bordercolor': "#94A3B8",
            'steps': [
                {'range': [0, 0.0008], 'color': 'rgba(16, 185, 129, 0.12)'},
                {'range': [0.0008, 0.0025], 'color': 'rgba(245, 158, 11, 0.12)'},
                {'range': [0.0025, max_g_range], 'color': 'rgba(239, 68, 68, 0.12)'}
            ],
            'threshold': {
                'line': {'color': "red", 'width': 3.5},
                'thickness': 0.75,
                'value': Q
            }
        }
    ))
    
    fig_gauge.update_layout(
        height=260,
        margin=dict(l=20, r=20, t=40, b=10),
        paper_bgcolor="rgba(0,0,0,0)",
        title=dict(text="<b>Tacómetro de Caudal (Q)</b>", font=dict(size=14, color="#1E3A8A", family="Outfit"), x=0.5, y=0.9)
    )
    
    st.plotly_chart(fig_gauge, use_container_width=True)
