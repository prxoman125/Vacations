import streamlit as st
import sympy as sp
from sympy.parsing.sympy_parser import (
    parse_expr,
    standard_transformations,
    implicit_multiplication_application,
    convert_xor,
)

st.set_page_config(page_title="Evaluador de Fórmulas", page_icon="🧮")
st.title("🧮 Creador y Evaluador de Fórmulas Matemáticas")

# Entrada de texto para la fórmula
formula_texto = st.text_input(
    "Escribe tu fórmula matemática:",
    value="a*x^2 + b*x + c",
    help="Ejemplos: (x + y)^2, sqrt(a^2 + b^2), sin(x) + pi*r^2",
)

# Permite escribir multiplicación implícita (2x) y potencias con ^ (x^2)
transformaciones = standard_transformations + (
    implicit_multiplication_application,
    convert_xor,
)

if formula_texto.strip():
    try:
        # Interpretar el texto como expresión simbólica de SymPy
        expresion = parse_expr(formula_texto, transformations=transformaciones)

        # Mostrar la fórmula formateada con SymPy + LaTeX
        st.subheader("Fórmula actual")
        st.latex(sp.latex(expresion))

        # Detectar variables automáticamente y ordenarlas alfabéticamente
        variables = sorted(expresion.free_symbols, key=lambda s: s.name)
        valores = {}

        if variables:
            st.subheader("Asigna valores a las variables")
            columnas = st.columns(min(len(variables), 3))

            for i, var in enumerate(variables):
                with columnas[i % 3]:
                    val = st.number_input(
                        f"Valor de {var.name}:",
                        value=1.0,
                        step=0.5,
                        format="%.4f",
                        key=f"var_{var.name}",
                    )
                    # Convertir a entero si no tiene decimales para mantener resultados exactos
                    valores[var] = int(val) if val.is_integer() else val

        # Evaluar la expresión
        resultado_exacto = expresion.subs(valores)
        resultado_numerico = resultado_exacto.evalf()

        st.divider()
        st.subheader("Resultado")

        if resultado_numerico in (sp.zoo, sp.nan, sp.oo, -sp.oo):
            st.warning("El resultado es indefinido o tiende a infinito (revisa divisiones entre cero).")
            st.latex(sp.latex(resultado_numerico))
        else:
            col1, col2 = st.columns(2)
            with col1:
                st.markdown("**Forma exacta:**")
                st.latex(sp.latex(resultado_exacto))
            with col2:
                st.markdown("**Valor decimal:**")
                if resultado_numerico.is_number and resultado_numerico.is_real and resultado_numerico.is_finite:
                    st.metric(label="Total", value=f"{float(resultado_numerico):.6g}")
                else:
                    st.latex(sp.latex(resultado_numerico))

    except Exception as e:
        st.error(f"Error de sintaxis en la fórmula. Verifica los paréntesis u operadores. ({e})")
