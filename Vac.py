import streamlit as st
import sympy as sp
from sympy.parsing.sympy_parser import (
    parse_expr,
    standard_transformations,
    implicit_multiplication_application,
    convert_xor,
)

st.set_page_config(page_title="Evaluador de Fórmulas", layout="centered")

# CSS para reducir el espacio vertical entre elementos
st.markdown(
    """
    <style>
        .block-container {
            padding-top: 2rem;
            padding-bottom: 1rem;
        }
        div[data-testid="stVerticalBlock"] {
            gap: 0.4rem;
        }
        h1, h2, h3 {
            margin-top: 0.2rem !important;
            margin-bottom: 0.2rem !important;
            padding-top: 0 !important;
            padding-bottom: 0 !important;
        }
        p {
            margin-bottom: 0.2rem !important;
        }
    </style>
    """,
    unsafe_allow_html=True,
)

st.title("Creador y Evaluador de Fórmulas")

formula_texto = st.text_input(
    "Escribe tu fórmula matemática:",
    value="a*x^2 + b*x + c",
    help="Ejemplos: (x + y)^2, sqrt(a^2 + b^2), sin(x) + pi*r^2",
)

transformaciones = standard_transformations + (
    implicit_multiplication_application,
    convert_xor,
)

if formula_texto.strip():
    try:
        expresion = parse_expr(formula_texto, transformations=transformaciones)

        st.markdown("**Fórmula actual**")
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
        st.error(f"Error de sintaxis en la fórmula. Verifica los paréntesis u operadores. ({e})")
