import streamlit as st
import sympy as sp
from sympy.parsing.sympy_parser import (
    parse_expr,
    standard_transformations,
    implicit_multiplication_application,
    convert_xor,
)

st.set_page_config(page_title="Evaluador de Formulas", layout="wide")

if "formula_texto" not in st.session_state:
    st.session_state.formula_texto = "a*x^2 + b*x + c"
if "formula_pendiente" not in st.session_state:
    st.session_state.formula_pendiente = None
if "panel_izquierdo_abierto" not in st.session_state:
    st.session_state.panel_izquierdo_abierto = True

# Aplicar cambio pendiente antes de crear el widget text_input
if st.session_state.formula_pendiente is not None:
    st.session_state.formula_texto = st.session_state.formula_pendiente
    st.session_state.formula_pendiente = None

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


def preparar_insercion(snippet: str, objetivo: str, posicion: str) -> None:
    actual = st.session_state.formula_texto
    if posicion == "Delante del valor":
        if objetivo and objetivo in actual:
            idx = actual.find(objetivo)
            conector = "*" if snippet[-1:].isalnum() and actual[idx : idx + 1].isalnum() else ""
            st.session_state.formula_pendiente = actual[:idx] + snippet + conector + actual[idx:]
        else:
            st.session_state.formula_pendiente = f"{snippet} + {actual}" if actual.strip() else snippet
    elif posicion == "Detras del valor":
        if objetivo and objetivo in actual:
            idx = actual.find(objetivo) + len(objetivo)
            st.session_state.formula_pendiente = actual[:idx] + snippet + actual[idx:]
        else:
            st.session_state.formula_pendiente = f"{actual} + {snippet}" if actual.strip() else snippet
    else:
        st.session_state.formula_pendiente = f"{actual} + {snippet}" if actual.strip() else snippet


st.markdown(
    """
    <style>
        .block-container {
            padding-top: 2rem;
            padding-bottom: 1.5rem;
            max-width: 100%;
        }
        div[data-testid="stVerticalBlock"] {
            gap: 0.75rem;
        }
        h1, h2, h3 {
            margin-top: 0.35rem !important;
            margin-bottom: 0.35rem !important;
            padding-top: 0 !important;
            padding-bottom: 0 !important;
        }
        p {
            margin-bottom: 0.35rem !important;
        }
    </style>
    """,
    unsafe_allow_html=True,
)

# Proporcion 30% izquierda (3 de 10 columnas) cuando esta abierto
if st.session_state.panel_izquierdo_abierto:
    col_izq, col_der = st.columns([3, 7], gap="medium")
else:
    col_izq, col_der = None, st.container()

if col_izq is not None:
    with col_izq:
        if st.button("Ocultar panel izquierdo", key="btn_ocultar_izq", use_container_width=True):
            st.session_state.panel_izquierdo_abierto = False
            st.rerun()

        st.markdown("**Biblioteca de simbolos**")
        busqueda = st.text_input(
            "Buscar simbolo:",
            placeholder="pi, sumatoria, productoria, raiz...",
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
                c_btn, c_txt = st.columns([1.4, 1.6])
                with c_btn:
                    st.button(
                        s["etiqueta"],
                        key=f"sim_{s['nombre']}",
                        use_container_width=True,
                        on_click=preparar_insercion,
                        args=(s["snippet"], valor_objetivo, posicion_insercion),
                    )
                with c_txt:
                    st.caption(s["nombre"])

with col_der:
    if not st.session_state.panel_izquierdo_abierto:
        if st.button("Abrir panel izquierdo", key="btn_abrir_izq"):
            st.session_state.panel_izquierdo_abierto = True
            st.rerun()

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
