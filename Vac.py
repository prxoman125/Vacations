import streamlit as st
import sympy as sp
from sympy.parsing.sympy_parser import (
    convert_xor,
    implicit_multiplication_application,
    parse_expr,
    standard_transformations,
)

# Configuración de la página
st.set_page_config(page_title="Creador de Fórmulas", page_icon=None)

# Estilos CSS: distancias compactas, espacio entre descripción y input, número del resultado más arriba y fórmula ligeramente más grande
st.markdown(
    """
    <style>
        .block-container {
            padding-top: 1.5rem;
            padding-bottom: 1.5rem;
        }
        div[data-testid="stVerticalBlock"] {
            gap: 0.35rem;
        }
        h1, h2, h3 {
            margin-top: 0.15rem !important;
            margin-bottom: 0.25rem !important;
        }
        p {
            margin-top: 0.15rem !important;
            margin-bottom: 0.85rem !important;
        }
        div[data-testid="stTextInput"] label {
            margin-top: 0.35rem !important;
        }
        div[data-testid="stTextInput"], div[data-testid="stNumberInput"] {
            margin-bottom: 0.2rem;
        }
        .katex-display, .katex {
            font-size: 1.22em !important;
        }
        div[data-testid="stAlert"] p {
            font-size: 1.6rem !important;
            text-align: center !important;
            margin-top: -0.35rem !important;
            margin-bottom: 0.05rem !important;
            line-height: 1.1 !important;
        }
        div[data-testid="stAlert"] strong {
            position: relative !important;
            top: -0.2rem !important;
        }
    </style>
    """,
    unsafe_allow_html=True,
)

st.title("Creador de Fórmulas Matemáticas")
st.write(
    "Escribe tu propia fórmula usando letras como variables. La app detectará"
    " las variables automáticamente para que les des el valor que quieras."
)

# Entrada de la fórmula por parte del usuario (vacía y sin ejemplo)
formula_texto = st.text_input(
    "Escribe tu fórmula aquí:",
    value="",
    placeholder="",
)

if formula_texto.strip():
  try:
    # Configurar las transformaciones para aceptar multiplicación implícita (2b -> 2*b)
    # y potencias con el símbolo ^ (x^2 -> x**2)
    transformaciones = standard_transformations + (
        implicit_multiplication_application,
        convert_xor,
    )

    tiene_igual = "=" in formula_texto

    if tiene_igual:
      partes = formula_texto.split("=")
      if len(partes) != 2 or not partes[0].strip() or not partes[1].strip():
        raise ValueError("Formato de igualdad inválido")

      expr_izq = parse_expr(partes[0].strip(), transformations=transformaciones)
      expr_der = parse_expr(partes[1].strip(), transformations=transformaciones)

      st.markdown("### Tu fórmula:")
      st.latex(f"{sp.latex(expr_izq)} = {sp.latex(expr_der)}")

      variables = sorted(
          list(expr_izq.free_symbols | expr_der.free_symbols),
          key=lambda s: s.name,
      )
    else:
      expresion = parse_expr(formula_texto, transformations=transformaciones)
      st.markdown("### Tu fórmula:")
      st.latex(sp.latex(expresion))

      variables = sorted(list(expresion.free_symbols), key=lambda s: s.name)

    if variables:
      st.markdown("### Asigna valores a tus variables:")
      valores = {}

      # Crear columnas para que se vea ordenado
      columnas = st.columns(min(len(variables), 3))

      for i, var in enumerate(variables):
        with columnas[i % 3]:
          # Crear un campo numérico para cada variable con paso de 0.1
          valores[var] = st.number_input(
              f"Valor para '{var}':",
              value=1.0,
              step=0.1,
              format="%.4f",
              key=f"input_{var}",
          )

      if tiene_igual:
        res_izq = float(expr_izq.subs(valores).evalf())
        res_der = float(expr_der.subs(valores).evalf())
        cumple = abs(res_izq - res_der) < 1e-6

        st.markdown("### Resultado:")
        st.success(f"**Izq: {res_izq:.4f}  |  Der: {res_der:.4f}**")
        if cumple:
          st.caption("Ambos lados coinciden con estos valores.")
        else:
          st.caption("Ambos lados son distintos con estos valores.")
      else:
        resultado = expresion.subs(valores).evalf()
        st.markdown("### Resultado:")
        st.success(f"**{resultado:.4f}**")

    else:
      if tiene_igual:
        res_izq = float(expr_izq.evalf())
        res_der = float(expr_der.evalf())
        cumple = abs(res_izq - res_der) < 1e-6

        st.markdown("### Resultado:")
        st.success(f"**Izq: {res_izq:.4f}  |  Der: {res_der:.4f}**")
        if cumple:
          st.caption("La igualdad se cumple.")
        else:
          st.caption("La igualdad no se cumple.")
      else:
        resultado = expresion.evalf()
        st.markdown("### Resultado:")
        st.success(f"**{resultado:.4f}**")

  except Exception:
    st.error(
        "No pude entender la fórmula. Revisa que esté bien escrita "
        "(por ejemplo: `2x + 3y`, `y = 2x + 3` o `x^2`)."
    )
