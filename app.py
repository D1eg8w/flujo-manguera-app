# pyrefly: ignore [missing-import]
import streamlit as st
# pyrefly: ignore [missing-import]
import numpy as np
# pyrefly: ignore [missing-import]
import plotly.graph_objects as go

# Configuración de página
st.set_page_config(
    page_title="Calculadora Aerodinámica: Número de Mach",
    page_icon="✈️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Estilos CSS personalizados para diseño académico y premium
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
        color: #1E293B;
        font-weight: 600;
    }
    
    .main-title {
        background: linear-gradient(135deg, #1E3A8A 0%, #3B82F6 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-weight: 800;
        font-size: 2.8rem;
        margin-bottom: 0.5rem;
    }
    
    .subtitle {
        color: #64748B;
        font-size: 1.1rem;
        margin-bottom: 2rem;
    }
    
    .card {
        background-color: #FFFFFF;
        padding: 1.5rem;
        border-radius: 16px;
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.05), 0 2px 4px -1px rgba(0, 0, 0, 0.03);
        border: 1px solid #E2E8F0;
        margin-bottom: 1.5rem;
        transition: transform 0.2s ease, box-shadow 0.2s ease;
    }
    
    .card:hover {
        transform: translateY(-2px);
        box-shadow: 0 10px 15px -3px rgba(0, 0, 0, 0.05), 0 4px 6px -4px rgba(0, 0, 0, 0.05);
    }
    
    .card-title {
        color: #475569;
        font-size: 0.9rem;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.05em;
        margin-bottom: 0.5rem;
    }
    
    .card-value {
        color: #0F172A;
        font-size: 2rem;
        font-weight: 700;
        line-height: 1;
    }
    
    .card-unit {
        color: #64748B;
        font-size: 0.9rem;
        font-weight: 400;
        margin-left: 0.2rem;
    }
    
    /* Clasificaciones de flujo */
    .regime-sub { color: #2563EB; font-weight: bold; }
    .regime-trans { color: #D97706; font-weight: bold; }
    .regime-super { color: #DC2626; font-weight: bold; }
    .regime-hyper { color: #7F1D1D; font-weight: bold; }
    
    /* Step by step highlighting */
    .step-box {
        background-color: #F8FAFC;
        border-left: 4px solid #3B82F6;
        padding: 1.2rem;
        border-radius: 0 12px 12px 0;
        margin-bottom: 1rem;
    }
    </style>
""", unsafe_allow_html=True)

# ----------------- Datos Iniciales (Base) -----------------
DEFAULT_SPEED = 540.0
DEFAULT_SPEED_UNIT = "mi/h"
DEFAULT_ALTITUDE = 30000.0
DEFAULT_ALTITUDE_UNIT = "ft"
DEFAULT_T = 229.0
DEFAULT_k = 1.4
DEFAULT_R = 287.0

# ----------------- Funciones de Restablecimiento -----------------
def reset_inputs():
    st.session_state.speed = DEFAULT_SPEED
    st.session_state.speed_unit = DEFAULT_SPEED_UNIT
    st.session_state.altitude = DEFAULT_ALTITUDE
    st.session_state.altitude_unit = DEFAULT_ALTITUDE_UNIT
    st.session_state.temp = DEFAULT_T
    st.session_state.k = DEFAULT_k
    st.session_state.R = DEFAULT_R

# Inicializar estado si no está configurado
if 'speed' not in st.session_state:
    reset_inputs()

# ----------------- Diseño UI: Barra Lateral de Entradas -----------------
with st.sidebar:
    st.image("https://cdn-icons-png.flaticon.com/512/3125/3125713.png", width=70)
    st.markdown("### Parámetros de Simulación")
    st.markdown("Modifique los valores para recalcular automáticamente de forma dinámica.")
    
    st.markdown("---")
    
    # Velocidad
    speed = st.number_input(
        "Velocidad de la Aeronave",
        min_value=-1000.0, # Dejamos negativo a propósito para validar y demostrar control de errores
        step=10.0,
        key='speed'
    )
    speed_unit = st.selectbox(
        "Unidad de Velocidad",
        options=["mi/h", "km/h", "m/s"],
        key='speed_unit'
    )
    
    # Altura
    altitude = st.number_input(
        "Altitud de vuelo",
        min_value=-5000.0,
        step=500.0,
        key='altitude'
    )
    altitude_unit = st.selectbox(
        "Unidad de Altitud",
        options=["ft", "m"],
        key='altitude_unit'
    )
    
    st.markdown("---")
    st.markdown("##### Propiedades del Medio e Iniciales")
    
    # Temperatura T (K)
    temp = st.number_input(
        "Temperatura del Medio (T) [K]",
        min_value=-100.0,
        step=5.0,
        key='temp'
    )
    
    # Relación de calores específicos k (adimensional)
    k = st.number_input(
        "Relación de Calores Específicos (k)",
        min_value=-1.0,
        step=0.01,
        format="%.3f",
        key='k'
    )
    
    # Constante de gas R
    R = st.number_input(
        "Constante del Gas (R) [J/kg·K]",
        min_value=-50.0,
        step=1.0,
        key='R'
    )
    
    st.markdown("---")
    if st.button("🔄 Restaurar Datos Originales", use_container_width=True, on_click=reset_inputs):
        st.toast("Datos restaurados a las condiciones de diseño original.", icon="ℹ️")

# ----------------- Verificación de Errores e Inputs Vacíos -----------------
validation_passed = True
errors = []

if speed is None or speed < 0:
    errors.append("La velocidad de la aeronave debe ser un valor numérico no negativo.")
    validation_passed = False

if altitude is None or altitude < 0:
    errors.append("La altitud de vuelo no puede ser negativa en este modelo estándar de simulación.")
    validation_passed = False

if temp is None or temp <= 0:
    errors.append("La temperatura absoluta del gas debe ser una cantidad estrictamente mayor que cero (K).")
    validation_passed = False

if k is None or k <= 0:
    errors.append("La relación de calores específicos (k) debe ser un coeficiente estrictamente positivo.")
    validation_passed = False

if R is None or R <= 0:
    errors.append("La constante de gas individual (R) debe ser un parámetro físico positivo.")
    validation_passed = False


# ----------------- Visualización y Resultados -----------------

# Header Principal
st.markdown("<div class='main-title'>Simulador Aerodinámico de Número de Mach</div>", unsafe_allow_html=True)
st.markdown("<div class='subtitle'>Herramienta académica interactiva para el cálculo del número de Mach y análisis de régimenes de vuelo de aeronaves.</div>", unsafe_allow_html=True)

if not validation_passed:
    st.error("### ⚠️ Error de Validación de Datos")
    for err in errors:
        st.markdown(f"- {err}")
    st.info("Por favor, aumente los valores correspondientes en la barra de control de la izquierda.")
else:
    # ----------------- CÁLCULOS -----------------
    # 1. Conversión de velocidad a m/s
    if speed_unit == "mi/h":
        V_ms = speed * 0.44704
        conv_step = f"V_{{m/s}} = {speed:.2f} \\text{{ mi/h}} \\times 0.44704 = {V_ms:.2f} \\text{{ m/s}}"
    elif speed_unit == "km/h":
        V_ms = speed / 3.6
        conv_step = f"V_{{m/s}} = \\frac{{{speed:.2f} \\text{{ km/h}}}}{{3.6}} = {V_ms:.2f} \\text{{ m/s}}"
    else:
        V_ms = speed
        conv_step = f"V_{{m/s}} = {speed:.2f} \\text{{ m/s}} \\text{{ (Ya se encuentra en m/s)}}"
        
    # 2. Velocidad de sonido a
    a = np.sqrt(k * R * temp)
    
    # 3. Número de Mach
    if a > 0:
        Ma = V_ms / a
    else:
        Ma = 0.0

    # 4. Clasificación y régimenes
    if Ma < 0.8:
        regime = "Subsónico"
        regime_class = "regime-sub"
        regime_desc = "El flujo alrededor de la aeronave es completamente subsónico. Las ondas acústicas o perturbaciones de presión se propagan con fluidez en todas las direcciones más rápido que el propio avión, alertando al aire circundante."
        color_theme = "#2563EB"
    elif 0.8 <= Ma < 1.2:
        regime = "Transónico"
        regime_class = "regime-trans"
        regime_desc = "Flujo crítico donde coexisten campos de flujo locales subsónicos y supersónicos en la geometría del avión. A menudo se producen ondas de choque débiles locales, aumentando significativamente la resistencia al avance."
        color_theme = "#D97706"
    elif 1.2 <= Ma < 5:
        regime = "Supersónico"
        regime_class = "regime-super"
        regime_desc = "Toda la corriente es supersónica. La aeronave viaja más rápido que sus propias ondas sonoras, formando un cono de perturbación y ondas de choque tridimensionales (onda de proa) que definen el estampido sónico."
        color_theme = "#DC2626"
    else:
        regime = "Hipersónico"
        regime_class = "regime-hyper"
        regime_desc = "Velocidad extremadamente alta. La energía cinética disipada eleva la temperatura a tal punto que causa cambios químicos y disociación en el medio gaseoso. Los efectos térmicos dominan el diseño."
        color_theme = "#7F1D1D"

    # Mostrar tarjetas métricas principales
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.markdown(f"""
            <div class="card">
                <div class="card-title">Velocidad Aeronave</div>
                <div class="card-value">{V_ms:.2f}<span class="card-unit">m/s</span></div>
                <div style="font-size:0.8rem; color:#64748B; margin-top:0.4rem;">Equivale a {speed:.2f} {speed_unit}</div>
            </div>
        """, unsafe_allow_html=True)
    with col2:
        st.markdown(f"""
            <div class="card">
                <div class="card-title">Velocidad del Sonido (a)</div>
                <div class="card-value">{a:.2f}<span class="card-unit">m/s</span></div>
                <div style="font-size:0.8rem; color:#64748B; margin-top:0.4rem;">T = {temp:.1f} K, k = {k:.2f}</div>
            </div>
        """, unsafe_allow_html=True)
    with col3:
        st.markdown(f"""
            <div class="card">
                <div class="card-title">Número de Mach (Ma)</div>
                <div class="card-value" style="color: {color_theme};">{Ma:.2f}</div>
                <div style="font-size:0.8rem; color:#64748B; margin-top:0.4rem;">V_ms / a</div>
            </div>
        """, unsafe_allow_html=True)
    with col4:
        st.markdown(f"""
            <div class="card">
                <div class="card-title">Clasificación</div>
                <div class="card-value {regime_class}">{regime}</div>
                <div style="font-size:0.8rem; color:#64748B; margin-top:0.4rem;">Ma en rango del régimen</div>
            </div>
        """, unsafe_allow_html=True)

    # Contenedor de visualización
    st.markdown("### 📊 Gráficos y Visualización Dinámica")
    
    col_chart1, col_chart2 = st.columns(2)
    
    with col_chart1:
        # Velocidad de Aeronave vs Sonido
        fig_bar = go.Figure()
        fig_bar.add_trace(go.Bar(
            x=["Aeronave (V)", "Sonido (a)"],
            y=[V_ms, a],
            marker_color=["#3B82F6", "#64748B"],
            text=[f"{V_ms:.2f} m/s", f"{a:.2f} m/s"],
            textposition="auto",
            hovertemplate="%{x}: %{y:.2f} m/s<extra></extra>"
        ))
        fig_bar.update_layout(
            title="Comparativa de Velocidades (m/s)",
            plot_bgcolor="rgba(0,0,0,0)",
            paper_bgcolor="rgba(0,0,0,0)",
            yaxis=dict(title="Velocidad [m/s]", gridcolor="#F1F5F9"),
            xaxis=dict(gridcolor="rgba(0,0,0,0)"),
            margin=dict(l=40, r=40, t=40, b=40),
            height=320,
        )
        st.plotly_chart(fig_bar, use_container_width=True)

    with col_chart2:
        # Medidor / Tacómetro de Mach
        fig_gauge = go.Figure(go.Indicator(
            mode="gauge+number",
            value=Ma,
            domain={'x': [0, 1], 'y': [0, 1]},
            title={'text': "Indicador de Número de Mach", 'font': {'size': 18, 'family': 'Outfit'}},
            gauge={
                'axis': {'range': [0, 6.0], 'tickwidth': 1, 'tickcolor': "#475569"},
                'bar': {'color': color_theme, 'width': 3},
                'bgcolor': "white",
                'borderwidth': 1,
                'bordercolor': "#CBD5E1",
                'steps': [
                    {'range': [0.0, 0.8], 'color': 'rgba(37, 99, 235, 0.15)', 'name': 'Sub'},
                    {'range': [0.8, 1.2], 'color': 'rgba(217, 119, 6, 0.15)', 'name': 'Trans'},
                    {'range': [1.2, 5.0], 'color': 'rgba(220, 38, 38, 0.15)', 'name': 'Super'},
                    {'range': [5.0, 6.0], 'color': 'rgba(127, 29, 29, 0.25)', 'name': 'Hiper'}
                ],
                'threshold': {
                    'line': {'color': "black", 'width': 4},
                    'thickness': 0.75,
                    'value': Ma
                }
            }
        ))
        
        fig_gauge.update_layout(
            margin=dict(l=40, r=40, t=50, b=10),
            height=300,
            paper_bgcolor="rgba(0,0,0,0)",
        )
        st.plotly_chart(fig_gauge, use_container_width=True)

    st.markdown("---")

    # Layout de Procedimiento y Conclusiones en 2 Columnas
    col_proc, col_conc = st.columns([3, 2])
    
    with col_proc:
        st.markdown("### 📝 Procedimiento de Cálculo Paso a Paso")
        
        # 1. Conversión de velocidad
        st.markdown("<div class='step-box'>", unsafe_allow_html=True)
        st.markdown("**Paso 1: Conversión de velocidad de la aeronave**")
        st.markdown("Convertimos la velocidad a unidades fundamentales del Sistema Internacional ($m/s$).")
        st.latex(conv_step)
        st.markdown("</div>", unsafe_allow_html=True)
        
        # 2. Velocidad de sonido
        st.markdown("<div class='step-box'>", unsafe_allow_html=True)
        st.markdown("**Paso 2: Cálculo de la velocidad local del sonido**")
        st.markdown("La velocidad del sonido en un gas ideal viene dada en función del coeficiente adiabático, constante del gas y temperatura absoluta:")
        st.latex(r"a = \sqrt{k \cdot R \cdot T}")
        st.markdown("Reemplazando los valores en la ecuación:")
        st.latex(f"a = \\sqrt{{{k:.3f} \\times {R:.1f} \\text{{ J/kg}}\\cdot\\text{{K}} \\times {temp:.1f} \\text{{ K}}}}")
        st.latex(f"a = \\sqrt{{{k*R*temp:.3f}}} \\approx {a:.2f} \\text{{ m/s}}")
        st.markdown("</div>", unsafe_allow_html=True)
        
        # 3. Número de Mach
        st.markdown("<div class='step-box'>", unsafe_allow_html=True)
        st.markdown("**Paso 3: Determinación del Número de Mach**")
        st.markdown("El número de Mach ($Ma$) es la relación entre la velocidad de la aeronave y la velocidad del sonido en el medio:")
        st.latex(r"Ma = \frac{V_{m/s}}{a}")
        st.latex(f"Ma = \\frac{{{V_ms:.2f} \\text{{ m/s}}}}{{{a:.2f} \\text{{ m/s}}}} \\approx {Ma:.4f}")
        st.markdown("</div>", unsafe_allow_html=True)

    with col_conc:
        st.markdown("### 🔍 Conclusión Aerodinámica")
        st.info(f"""
        **Régimen Identificado:** **{regime}** (Ma = **{Ma:.2f}**)
        
        {regime_desc}
        """)
        
        st.markdown("##### Análisis Contextual")
        
        # Generar un párrafo deductivo y claro para el usuario
        altitude_text = f" a una altitud de **{altitude:,.1f} {altitude_unit}**" if altitude > 0 else " al nivel del mar"
        
        st.write(
            f"Bajo las condiciones físicas provistas, el vehículo aéreo vuela a una velocidad representativa "
            f"de **{V_ms:.1f} m/s** (~{speed:.1f} {speed_unit}){altitude_text}. "
            f"Dado que la temperatura ambiental es de **{temp:.1f} K** (-44.15 °C), el medio gaseoso propaga las perturbaciones "
            f"de presión locales a una velocidad de **{a:.1f} m/s**."
        )
        
        st.write(
            f"Al relacionar ambos términos se obtiene un número de Mach de **{Ma:.2f}**. "
            f"Este resultado califica el desempeño en rango de vuelo científico como **{regime}**."
        )
        
        st.write(
            "Este resultado es de vital importancia práctica en ingeniería aeroespacial para el "
            "correcto diseño de perfiles alares y la prevención de fallas estructurales por ondas de choque frontales."
        )
