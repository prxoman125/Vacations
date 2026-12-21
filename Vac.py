import streamlit as st
import sympy as sp
from sympy.parsing.sympy_parser import (
    parse_expr,
    standard_transformations,
    implicit_multiplication_application,
    convert_xor,
)

st.set_page_config(page_title="Evaluador de Fórmulas", layout="wide")

if "formula_texto" not in st.session_state:
    st.session_state.formula_texto = "a*x^2 + b*x + c"
if "panel_izquierdo_abierto" not in st.session_state:
    st.session_state.panel_izquierdo_abierto = True

SIMBOLOS = [
    {"nombre": "Pi", "etiqueta": "pi", "snippet": "pi", "tags": "pi constante circulo"},
    {"nombre": "Euler (e)", "etiqueta": "E", "snippet": "E", "tags": "euler exponencial e numero"},
    {"nombre": "Exponente", "etiqueta": "^(n)", "snippet": "^(2)", "tags": "exponente potencia elevar ^"},
    {"nombre": "Raiz cuadrada", "etiqueta": "sqrt(x)", "snippet": "sqrt(x)", "tags": "raiz cuadrada radical sqrt"},
    {"nombre": "Sumatoria", "etiqueta": "Sum(k, (k, 1, n))", "snippet": "Sum(k, (k, 1, n))", "tags": "sumatoria suma sigma sum"},
    {"nombre": "Productoria", "etiqueta": "Product(k, (k, 1, n))", "snippet": "Product(k, (k, 1, n))", "tags": "productoria producto pi mayuscula"},
    {"nombre": "Seno", "etiqueta": "sin(x)", "snippet": "sin(x)", "tags": "seno trigonometria sin"},
    {"nombre": "Coseno", "etiqueta": "cos(x)", "snippet": "cos(x)", "tags": "coseno trigonometria cos"},
    {"nombre": "Tangente", "etiqueta": "tan(x)", "snippet": "tan(x)", "tags": "tangente trigonometria tan"},
    {"nombre": "Logaritmo natural", "etiqueta": "log(x)", "snippet": "log(x)", "tags": "logaritmo natural ln log"},
    {"nombre": "Exponencial", "etiqueta": "exp(x)", "snippet": "exp(x)", "tags": "exponencial e^x exp"},
    {"nombre": "Fraccion", "etiqueta": "(a)/(b)", "snippet": "(a)/(b)", "tags": "fraccion division cociente"},
]


def insertar_en_formula(snippet: str, objetivo: str, posicion: str) -> None:
    actual = st.session_state.formula_texto
    if posicion == "Delante del valor":
        if objetivo and objetivo in actual:
            idx = actual.find(objetivo)
            st.session_state.formula_texto = (
                actual[:idx] + snippet + "*" + actual[idx:]
                if snippet[-1:].isalnum() and actual[idx : idx + 1].isalnum()
                else actual[:idx] + snippet + actual[idx:]
            )
        else:
            st.session_state.formula_texto = f"{snippet} + {actual}" if actual.strip() else snippet
    elif posicion == "Detras del valor":
        if objetivo and objetivo in actual:
            idx = actual.find(objetivo) + len(objetivo)
            st.session_state.formula_texto = actual[:idx] + snippet + actual[idx:]
        else:
            st.session_state.formula_texto = f"{actual} + {snippet}" if actual.strip() else snippet
    else:
        st.session_state.formula_texto = f"{actual} + {snippet}" if actual.strip() else snippet


ancho_panel = "30vw" if st.session_state.panel_izquierdo_abierto else "0px"
padding_izquierdo = "calc(30vw + 1.5rem)" if st.session_state.panel_izquierdo_abierto else "3.5rem"

st.markdown(
    f"""
    <style>
        .block-container {{
            padding-top: 2.5rem;
            padding-bottom: 1.5rem;
            padding-left: {padding_izquierdo};
            max-width: 100%;
            transition: padding-left 0.2s ease;
        }}
        div[data-testid="stVerticalBlock"] {{
            gap: 0.75rem;
        }}
        h1, h2, h3 {{
            margin-top: 0.35rem !important;
            margin-bottom: 0.35rem !important;
            padding-top: 0 !important;
            padding-bottom: 0 !important;
        }}
        p {{
            margin-bottom: 0.35rem !important;
        }}
        .panel-izquierdo-fijo {{
            position: fixed;
            top: 0;
            left: 0;
            width: {ancho_panel};
            height: 100vh;
            background-color: #f8f9fa;
            border-right: 1px solid #d0d7de;
            z-index: 999;
            overflow: hidden;
            transition: width 0.2s ease;
        }}
        .panel-izquierdo-interior {{
            width: 30vw;
            height: 100%;
            padding: 1rem;
            overflow-y: auto;
            box-sizing: border-box;
        }}
        .boton-toggle-fijo {{
            position: fixed;
            top: 3.5rem;
            left: calc({ancho_panel} + 0.5rem);
            z-index: 1000;
            transition: left 0.2s ease;
        }}
    </style>
    """,
    unsafe_allow_html=True,
)

# Boton flotante para abrir/cerrar la barra izquierda del 30%
st.markdown('<div class="boton-toggle-fijo">', unsafe_allow_html=True)
texto_toggle = "Cerrar simbolos" if st.session_state.panel_izquierdo_abierto else "Simbolos (30%)"
if st.button(texto_toggle, key="btn_toggle_panel"):
    st.session_state.panel_izquierdo_abierto = not st.session_state.panel_izquierdo_abierto
    st.rerun()
st.markdown("</div>", unsafe_allow_html=True)

st.title("Creador y Evaluador de Formulas")

formula_texto = st.text_input(
    "Escribe tu formula matematica:",
    key="formula_texto",
    help="Ejemplos: (x + y)^2, sqrt(a^2 + b^2), sin(x) + pi*r^2",
)

transformaciones = standard_transformations + (
    implicit_multiplication_application,
    convert_xor,
)

if formula_texto.strip():
    try:
        expresion = parse_expr(formula_texto, transformations=transformaciones)

        st.markdown("**Formula actual**")
        st.latex(sp.latex(expresion))

        variables = sorted(expresion.free_symbols, key=lambda s: s.name)
        valores = {}

        if variables:
            st.markdown("**Valores de las variables**")
            columnas = st.columns(min(len(variables), 3))

            for i, var in enumerate(variables):
                with columnas[i % 3]:
                    val = st.number_input(
                        f"{var.name}:",
                        value=1.0,
                        step=0.5,
                        format="%.4f",
                        key=f"var_{var.name}",
                    )
                    valores[var] = int(val) if val.is_integer() else val

        resultado_exacto = expresion.subs(valores)

        st.markdown("**Resultado**")
        if resultado_exacto in (sp.zoo, sp.nan, sp.oo, -sp.oo):
            st.warning("El resultado es indefinido o tiende a infinito.")
        st.latex(sp.latex(resultado_exacto))

    except Exception as e:
        st.error(f"Error de sintaxis en la formula. Verifica los parentesis u operadores. ({e})")

# Barra desplegable izquierda de exactamente 30vw
if st.session_state.panel_izquierdo_abierto:
    st.markdown('<div class="panel-izquierdo-fijo"><div class="panel-izquierdo-interior">', unsafe_allow_html=True)
    st.markdown("**Biblioteca de simbolos**")

    busqueda = st.text_input(
        "Buscar simbolo:",
        placeholder="pi, sumatoria, productoria, raiz, exponente...",
        key="buscar_simbolo",
    ).strip().lower()

    posicion_insercion = st.radio(
        "Insertar respecto al valor:",
        options=["Delante del valor", "Detras del valor", "Al final"],
        horizontal=True,
        key="posicion_insercion",
    )

    valor_objetivo = st.text_input(
        "Valor o fragmento de referencia:",
        placeholder="Ej: x, a, y, 2",
        key="valor_objetivo",
    ).strip()

    simbolos_filtrados = [
        s
        for s in SIMBOLOS
        if not busqueda
        or busqueda in s["nombre"].lower()
        or busqueda in s["etiqueta"].lower()
        or busqueda in s["tags"].lower()
    ]

    if not simbolos_filtrados:
        st.info("No se encontraron simbolos con ese filtro.")
    else:
        for s in simbolos_filtrados:
            col_btn, col_info = st.columns([1.3, 1.7])
            with col_btn:
                if st.button(s["etiqueta"], key=f"sim_{s['nombre']}", use_container_width=True):
                    insertar_en_formula(s["snippet"], valor_objetivo, posicion_insercion)
                    st.rerun()
            with col_info:
                st.caption(s["nombre"])

    st.markdown("</div></div>", unsafe_allow_html=True)
