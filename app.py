import streamlit as st
from io import BytesIO
from datetime import datetime
import json
from xml.sax.saxutils import escape

from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.enums import TA_CENTER


# =========================
# CONFIGURACIÓN GENERAL
# =========================

st.set_page_config(
    page_title="Encuesta Panadería Cristy",
    page_icon="🥐",
    layout="centered"
)

st.title("Encuesta para App Panadería Cristy")

st.write(
    "Esta encuesta sirve para entender cómo funciona la panadería y diseñar una app útil "
    "para pedidos, producción, inventario, maquinaria, ventas y organización diaria."
)

st.info(
    "No es necesario responder perfecto. Puedes poner aproximados. "
    "Lo importante es entender cómo trabaja actualmente la panadería."
)


# =========================
# PREGUNTAS DE LA ENCUESTA
# =========================

SECCIONES = {
    "1. Información general del negocio": [
        {"id": "nombre_negocio", "pregunta": "Nombre del negocio", "tipo": "texto_corto"},
        {"id": "persona_responde", "pregunta": "Nombre de la persona que responde", "tipo": "texto_corto"},
        {
            "id": "descripcion_negocio",
            "pregunta": "Describe brevemente cómo funciona la panadería actualmente.",
            "tipo": "texto_largo"
        },
        {
            "id": "dias_trabajo",
            "pregunta": "¿Qué días trabaja normalmente la panadería?",
            "tipo": "seleccion_multiple",
            "opciones": ["Lunes", "Martes", "Miércoles", "Jueves", "Viernes", "Sábado", "Domingo"]
        },
        {"id": "horario_trabajo", "pregunta": "¿Cuál es el horario normal de trabajo o producción?", "tipo": "texto_corto"},
        {
            "id": "mayor_carga_trabajo",
            "pregunta": "¿Qué días suelen ser los más pesados o con más pedidos?",
            "tipo": "texto_largo"
        },
        {
            "id": "principal_objetivo_app",
            "pregunta": "¿Qué sería lo más importante que la app te ayude a resolver?",
            "tipo": "texto_largo"
        },
    ],

    "2. Productos y catálogo": [
        {"id": "productos_actuales", "pregunta": "¿Qué productos vendes actualmente?", "tipo": "texto_largo"},
        {"id": "productos_mas_vendidos", "pregunta": "¿Cuáles son los productos más vendidos?", "tipo": "texto_largo"},
        {"id": "productos_temporada", "pregunta": "¿Qué productos vendes solo por temporada?", "tipo": "texto_largo"},
        {"id": "sabores_variantes", "pregunta": "¿Qué sabores o variantes tiene cada producto?", "tipo": "texto_largo"},
        {
            "id": "precios_productos",
            "pregunta": "Escribe el precio de venta de cada producto.",
            "tipo": "texto_largo",
            "ayuda": "Ejemplo: Panqué de nuez — $180"
        },
        {
            "id": "unidad_venta",
            "pregunta": "¿Cada producto se vende por pieza, paquete, charola, kilo o pedido especial?",
            "tipo": "texto_largo"
        },
        {
            "id": "productos_personalizables",
            "pregunta": "¿Qué se puede personalizar en los productos?",
            "tipo": "seleccion_multiple",
            "opciones": [
                "Sabor", "Tamaño", "Decoración", "Rebanado", "Empaque",
                "Mensaje personalizado", "Fecha/hora especial", "Otro"
            ]
        },
        {"id": "productos_rebanables", "pregunta": "¿Qué productos se pueden rebanar?", "tipo": "texto_largo"},
        {"id": "productos_pedido_especial", "pregunta": "¿Qué productos consideras pedido especial?", "tipo": "texto_largo"},
    ],

    "3. Pedidos y clientes": [
        {
            "id": "canales_pedidos",
            "pregunta": "¿Cómo recibes pedidos actualmente?",
            "tipo": "seleccion_multiple",
            "opciones": ["WhatsApp", "Llamada", "Instagram", "Facebook", "En persona", "Recomendación", "Otro"]
        },
        {
            "id": "datos_pedido",
            "pregunta": "¿Qué datos anotas cuando alguien hace un pedido?",
            "tipo": "seleccion_multiple",
            "opciones": [
                "Nombre", "Teléfono", "Producto", "Sabor", "Cantidad",
                "Fecha de entrega", "Hora de entrega", "Anticipo", "Total",
                "Método de pago", "Dirección", "Notas especiales", "Otro"
            ]
        },
        {
            "id": "problemas_pedidos",
            "pregunta": "¿Qué problemas pasan actualmente con los pedidos?",
            "tipo": "seleccion_multiple",
            "opciones": [
                "Se olvidan pedidos", "Se confunden fechas", "Se confunden sabores",
                "No queda claro si pagaron", "No queda claro si se entregó",
                "Se pierde información en WhatsApp", "Piden con muy poco tiempo",
                "Hay cambios de último momento", "Otro"
            ]
        },
        {
            "id": "anticipacion_ideal",
            "pregunta": "¿Con cuánto tiempo de anticipación deberían pedir idealmente?",
            "tipo": "opcion_unica",
            "opciones": ["Mismo día", "1 día antes", "2 días antes", "3 días antes", "1 semana antes", "Depende del producto"]
        },
        {
            "id": "pedidos_urgentes",
            "pregunta": "¿Aceptas pedidos urgentes o de último momento? ¿En qué casos?",
            "tipo": "texto_largo"
        },
        {
            "id": "cliente_frecuente",
            "pregunta": "¿Te gustaría guardar clientes frecuentes en la app?",
            "tipo": "opcion_unica",
            "opciones": ["Sí", "No", "No estoy segura"]
        },
        {
            "id": "datos_clientes",
            "pregunta": "¿Qué información te gustaría guardar de los clientes?",
            "tipo": "seleccion_multiple",
            "opciones": [
                "Nombre", "Teléfono", "Dirección", "Producto favorito", "Historial de pedidos",
                "Notas especiales", "Cumpleaños", "Total comprado", "Pedidos pendientes", "Otro"
            ]
        },
        {
            "id": "clientes_problema",
            "pregunta": "¿Hay clientes o tipos de pedido que suelen ser más complicados de manejar?",
            "tipo": "texto_largo"
        },
    ],

    "4. Pagos y cobros": [
        {
            "id": "pide_anticipo",
            "pregunta": "¿Pides anticipo para los pedidos?",
            "tipo": "opcion_unica",
            "opciones": ["Sí", "No", "Depende del pedido"]
        },
        {"id": "monto_anticipo", "pregunta": "Si pides anticipo, ¿cuánto pides normalmente?", "tipo": "texto_corto"},
        {
            "id": "metodos_pago",
            "pregunta": "¿Qué métodos de pago aceptas?",
            "tipo": "seleccion_multiple",
            "opciones": ["Efectivo", "Transferencia", "Tarjeta", "Depósito", "Otro"]
        },
        {
            "id": "control_pago_actual",
            "pregunta": "¿Cómo controlas actualmente quién ya pagó y quién debe?",
            "tipo": "texto_largo"
        },
        {
            "id": "info_pagos_app",
            "pregunta": "¿Qué te gustaría que la app mostrara sobre pagos?",
            "tipo": "seleccion_multiple",
            "opciones": [
                "Pedidos pagados", "Pedidos no pagados", "Anticipos recibidos",
                "Dinero pendiente por cobrar", "Ventas del día", "Ventas del mes",
                "Clientes que deben", "Otro"
            ]
        },
    ],

    "5. Tiempos de producción": [
        {
            "id": "tiempo_total_producto",
            "pregunta": "¿Cuánto tarda cada producto en hacerse aproximadamente?",
            "tipo": "texto_largo",
            "ayuda": "Ejemplo: Panqué de nuez — 2 horas en total"
        },
        {
            "id": "tiempos_detallados",
            "pregunta": "Si puedes, separa el tiempo por producto: preparación, horneado, enfriado, decoración y empaque.",
            "tipo": "texto_largo",
            "ayuda": "Ejemplo: Panqué: preparación 20 min, horneado 45 min, enfriado 30 min, empaque 10 min"
        },
        {
            "id": "productos_reposo",
            "pregunta": "¿Qué productos necesitan reposar, enfriarse o prepararse antes de terminarse?",
            "tipo": "texto_largo"
        },
        {"id": "productos_mismo_dia", "pregunta": "¿Qué productos se pueden hacer el mismo día sin problema?", "tipo": "texto_largo"},
        {"id": "productos_anticipacion", "pregunta": "¿Qué productos necesitan prepararse con anticipación?", "tipo": "texto_largo"},
        {
            "id": "productos_primero",
            "pregunta": "Cuando hay varios pedidos, ¿qué productos deben hacerse primero y por qué?",
            "tipo": "texto_largo"
        },
        {
            "id": "tiempos_criticos",
            "pregunta": "¿Qué parte del proceso suele atrasar más la producción?",
            "tipo": "seleccion_multiple",
            "opciones": [
                "Preparación", "Horneado", "Enfriado/reposo", "Decoración", "Empaque",
                "Falta de ingredientes", "Falta de moldes/charolas", "Falta de personal", "Otro"
            ]
        },
    ],

    "6. Lotes, tandas y capacidad": [
        {
            "id": "piezas_por_lote",
            "pregunta": "Cuando haces cada producto, ¿cuántas piezas salen por receta, tanda o lote?",
            "tipo": "texto_largo"
        },
        {
            "id": "cantidad_minima",
            "pregunta": "¿Cuál es la cantidad mínima que conviene producir de cada producto?",
            "tipo": "texto_largo"
        },
        {
            "id": "capacidad_dia_normal",
            "pregunta": "¿Cuál es la cantidad máxima que puedes producir en un día normal?",
            "tipo": "texto_largo"
        },
        {
            "id": "capacidad_dia_pesado",
            "pregunta": "¿Cuál es la cantidad máxima que puedes producir en un día pesado o con muchos pedidos?",
            "tipo": "texto_largo"
        },
        {
            "id": "productos_juntos",
            "pregunta": "¿Qué productos se pueden preparar juntos porque usan la misma masa, mezcla o proceso?",
            "tipo": "texto_largo"
        },
        {"id": "productos_no_juntos", "pregunta": "¿Qué productos no conviene preparar juntos?", "tipo": "texto_largo"},
        {
            "id": "restricciones_produccion",
            "pregunta": "¿Hay alguna restricción importante de producción?",
            "tipo": "texto_largo",
            "ayuda": "Ejemplo: temperatura distinta, contaminación de sabores, alérgenos, falta de espacio, pocos moldes."
        },
    ],

    "7. Ingredientes, recetas e inventario": [
        {"id": "ingredientes_normales", "pregunta": "¿Qué ingredientes usas normalmente?", "tipo": "texto_largo"},
        {"id": "materiales_empaque", "pregunta": "¿Qué materiales o empaques usas?", "tipo": "texto_largo"},
        {
            "id": "inventario_controlar",
            "pregunta": "¿Qué ingredientes o materiales quieres controlar en inventario?",
            "tipo": "seleccion_multiple",
            "opciones": [
                "Harina", "Azúcar", "Huevo", "Mantequilla", "Leche", "Chocolate",
                "Nuez", "Levadura", "Vainilla", "Cajas", "Bolsas", "Etiquetas",
                "Moldes", "Capacillos", "Otro"
            ]
        },
        {
            "id": "unidades_medida",
            "pregunta": "¿En qué unidad mides cada ingrediente?",
            "tipo": "texto_largo",
            "ayuda": "Ejemplo: harina en kg, huevo en piezas, leche en litros."
        },
        {
            "id": "inventario_minimo",
            "pregunta": "¿Cuál es el inventario mínimo que te gustaría tener de cada ingrediente o material?",
            "tipo": "texto_largo"
        },
        {
            "id": "costos_ingredientes",
            "pregunta": "¿Sabes aproximadamente cuánto cuesta cada ingrediente o material?",
            "tipo": "texto_largo",
            "ayuda": "Ejemplo: harina — $25 por kilo"
        },
        {
            "id": "ingredientes_por_producto",
            "pregunta": "Para cada producto, ¿qué ingredientes usa y en qué cantidad?",
            "tipo": "texto_largo",
            "ayuda": "Ejemplo: Panqué de nuez: harina 500g, huevo 4 piezas, azúcar 250g..."
        },
        {
            "id": "receta_cambia_sabor",
            "pregunta": "¿Las cantidades de ingredientes cambian dependiendo del sabor?",
            "tipo": "opcion_unica",
            "opciones": ["Sí", "No", "A veces"]
        },
        {"id": "detalle_cambios_sabor", "pregunta": "Si cambian por sabor, ¿qué cambia?", "tipo": "texto_largo"},
        {
            "id": "ingredientes_problematicos",
            "pregunta": "¿Qué ingredientes se acaban más rápido o causan más problemas cuando faltan?",
            "tipo": "texto_largo"
        },
    ],

    "8. Máquinas, herramientas y espacio": [
        {
            "id": "equipos_actuales",
            "pregunta": "¿Qué máquinas o equipos tienes actualmente?",
            "tipo": "seleccion_multiple",
            "opciones": [
                "Horno", "Batidora", "Amasadora", "Licuadora", "Refrigerador",
                "Congelador", "Báscula", "Mesa de trabajo", "Charolas", "Moldes",
                "Rejillas de enfriamiento", "Empacadora", "Otro"
            ]
        },
        {"id": "hornos_tipo", "pregunta": "¿Cuántos hornos tienes y de qué tipo son?", "tipo": "texto_largo"},
        {
            "id": "capacidad_horno",
            "pregunta": "¿Cuántas charolas o moldes caben en el horno al mismo tiempo?",
            "tipo": "texto_corto"
        },
        {
            "id": "piezas_por_horneada",
            "pregunta": "¿Cuántas piezas caben por horneada aproximadamente?",
            "tipo": "texto_corto"
        },
        {
            "id": "hornear_juntos",
            "pregunta": "¿El horno puede cocinar productos diferentes al mismo tiempo?",
            "tipo": "opcion_unica",
            "opciones": ["Sí", "No", "Depende del producto"]
        },
        {
            "id": "productos_hornear_juntos",
            "pregunta": "¿Cuáles productos sí se pueden hornear juntos y cuáles no?",
            "tipo": "texto_largo"
        },
        {"id": "temperaturas", "pregunta": "¿Qué productos necesitan temperaturas diferentes?", "tipo": "texto_largo"},
        {"id": "tiempo_precalentar", "pregunta": "¿Cuánto tarda el horno en calentarse?", "tipo": "texto_corto"},
        {
            "id": "cuello_botella",
            "pregunta": "¿Qué máquina, herramienta o parte del proceso limita más la producción?",
            "tipo": "seleccion_multiple",
            "opciones": [
                "Horno", "Batidora", "Amasadora", "Espacio de trabajo", "Moldes",
                "Charolas", "Refrigerador", "Tiempo de enfriado", "Personal disponible", "Otro"
            ]
        },
        {
            "id": "equipo_limitado",
            "pregunta": "¿Qué equipo tienes en poca cantidad y a veces te limita?",
            "tipo": "texto_largo"
        },
        {"id": "personas_produccion", "pregunta": "¿Cuántas personas trabajan normalmente en producción?", "tipo": "texto_corto"},
    ],

    "9. Flujo ideal de producción": [
        {
            "id": "decidir_primero",
            "pregunta": "Cuando tienes varios pedidos, ¿cómo decides qué hacer primero?",
            "tipo": "texto_largo"
        },
        {
            "id": "pasos_pedido_entrega",
            "pregunta": "¿Qué pasos sigues desde que recibes un pedido hasta que lo entregas?",
            "tipo": "texto_largo"
        },
        {"id": "pasos_paralelos", "pregunta": "¿Qué pasos se pueden hacer al mismo tiempo?", "tipo": "texto_largo"},
        {
            "id": "dependencias_pasos",
            "pregunta": "¿Qué pasos no pueden empezar hasta que termine otro?",
            "tipo": "texto_largo"
        },
        {
            "id": "dia_bien_organizado",
            "pregunta": "¿Cómo sería para ti un día de producción bien organizado?",
            "tipo": "texto_largo"
        },
        {
            "id": "dia_desordenado",
            "pregunta": "¿Qué hace que un día de producción se vuelva difícil o desordenado?",
            "tipo": "texto_largo"
        },
        {
            "id": "orden_ideal_app",
            "pregunta": "¿Te gustaría que la app te sugiera un orden ideal de producción? ¿Qué debería considerar?",
            "tipo": "texto_largo"
        },
    ],

    "10. Reportes, alertas y funciones deseadas": [
        {
            "id": "info_inicio_app",
            "pregunta": "¿Qué información te gustaría ver al abrir la app?",
            "tipo": "seleccion_multiple",
            "opciones": [
                "Pedidos de hoy", "Pedidos de mañana", "Producción pendiente",
                "Ventas del día", "Dinero pendiente por cobrar", "Inventario bajo",
                "Lista de compras", "Producto más vendido", "Otro"
            ]
        },
        {
            "id": "reportes_utiles",
            "pregunta": "¿Qué reportes te servirían más?",
            "tipo": "seleccion_multiple",
            "opciones": [
                "Ventas por día", "Ventas por semana", "Ventas por mes",
                "Producto más vendido", "Producto más rentable", "Cliente más frecuente",
                "Pedidos pendientes", "Ingredientes más usados", "Lista de compras sugerida", "Otro"
            ]
        },
        {
            "id": "alertas_deseadas",
            "pregunta": "¿Qué alertas te gustaría recibir?",
            "tipo": "seleccion_multiple",
            "opciones": [
                "Pedido para mañana", "Pedido urgente", "Pedido no pagado",
                "Inventario bajo", "No alcanza un ingrediente", "Producto que tarda mucho",
                "Pedido con nota especial", "Cliente frecuente inactivo", "Otro"
            ]
        },
        {
            "id": "funcion_mas_importante",
            "pregunta": "¿Cuál sería la función más importante para ti desde el primer día?",
            "tipo": "texto_largo"
        },
        {
            "id": "que_haria_uso_diario",
            "pregunta": "¿Qué tendría que hacer la app para que de verdad la uses diario?",
            "tipo": "texto_largo"
        },
        {
            "id": "comentarios_finales",
            "pregunta": "Comentarios extra, ideas o cosas que te gustaría que la app tuviera.",
            "tipo": "texto_largo"
        },
    ],
}


# =========================
# FUNCIÓN PARA CREAR PDF
# =========================

def generar_pdf(respuestas):
    buffer = BytesIO()

    doc = SimpleDocTemplate(
        buffer,
        pagesize=letter,
        rightMargin=0.7 * inch,
        leftMargin=0.7 * inch,
        topMargin=0.7 * inch,
        bottomMargin=0.7 * inch
    )

    styles = getSampleStyleSheet()

    titulo_style = ParagraphStyle(
        "Titulo",
        parent=styles["Title"],
        alignment=TA_CENTER,
        fontSize=18,
        spaceAfter=16
    )

    subtitulo_style = ParagraphStyle(
        "Subtitulo",
        parent=styles["Heading2"],
        fontSize=13,
        spaceBefore=14,
        spaceAfter=8
    )

    pregunta_style = ParagraphStyle(
        "Pregunta",
        parent=styles["Heading4"],
        fontSize=10,
        spaceBefore=8,
        spaceAfter=3
    )

    respuesta_style = ParagraphStyle(
        "Respuesta",
        parent=styles["BodyText"],
        fontSize=9,
        leading=12,
        spaceAfter=8
    )

    story = []

    story.append(Paragraph("Encuesta para App Panadería Cristy", titulo_style))
    story.append(
        Paragraph(
            f"Fecha de generación: {datetime.now().strftime('%d/%m/%Y %H:%M')}",
            styles["BodyText"]
        )
    )
    story.append(Spacer(1, 12))

    for seccion, preguntas in SECCIONES.items():
        story.append(Paragraph(escape(seccion), subtitulo_style))

        for pregunta in preguntas:
            pregunta_id = pregunta["id"]
            texto_pregunta = pregunta["pregunta"]
            respuesta = respuestas.get(pregunta_id, "")

            if isinstance(respuesta, list):
                respuesta = ", ".join(respuesta)

            if respuesta is None or respuesta == "" or respuesta == []:
                respuesta = "Sin respuesta"

            texto_pregunta_seguro = escape(str(texto_pregunta))
            respuesta_segura = escape(str(respuesta)).replace("\n", "<br/>")

            story.append(Paragraph(f"<b>{texto_pregunta_seguro}</b>", pregunta_style))
            story.append(Paragraph(respuesta_segura, respuesta_style))

        story.append(Spacer(1, 8))

    doc.build(story)
    buffer.seek(0)

    return buffer


# =========================
# INTERFAZ DE LA ENCUESTA
# =========================

total_preguntas = sum(len(preguntas) for preguntas in SECCIONES.values())
st.caption(f"Total de preguntas: {total_preguntas}")

with st.form("formulario_panaderia"):
    respuestas = {}

    for seccion, preguntas in SECCIONES.items():
        st.header(seccion)

        for pregunta in preguntas:
            pregunta_id = pregunta["id"]
            texto = pregunta["pregunta"]
            ayuda = pregunta.get("ayuda", None)

            if pregunta["tipo"] == "texto_corto":
                respuestas[pregunta_id] = st.text_input(
                    texto,
                    help=ayuda,
                    key=f"input_{pregunta_id}"
                )

            elif pregunta["tipo"] == "texto_largo":
                respuestas[pregunta_id] = st.text_area(
                    texto,
                    help=ayuda,
                    height=120,
                    key=f"area_{pregunta_id}"
                )

            elif pregunta["tipo"] == "opcion_unica":
                respuestas[pregunta_id] = st.radio(
                    texto,
                    pregunta["opciones"],
                    index=None,
                    help=ayuda,
                    key=f"radio_{pregunta_id}"
                )

            elif pregunta["tipo"] == "seleccion_multiple":
                respuestas[pregunta_id] = st.multiselect(
                    texto,
                    pregunta["opciones"],
                    help=ayuda,
                    key=f"multi_{pregunta_id}"
                )

        st.divider()

    enviar = st.form_submit_button("Generar PDF de respuestas")


# =========================
# RESULTADO
# =========================

if enviar:
    respuestas_contestadas = 0

    for valor in respuestas.values():
        if valor not in [None, "", []]:
            respuestas_contestadas += 1

    porcentaje = round((respuestas_contestadas / total_preguntas) * 100, 1)

    st.success("Listo. Ya se generó el PDF con las respuestas.")

    st.write(f"Preguntas contestadas: **{respuestas_contestadas} de {total_preguntas}**")
    st.progress(porcentaje / 100)
    st.write(f"Avance aproximado: **{porcentaje}%**")

    pdf = generar_pdf(respuestas)

    nombre_archivo_pdf = f"respuestas_panaderia_cristy_{datetime.now().strftime('%Y%m%d_%H%M')}.pdf"

    st.download_button(
        label="Descargar PDF",
        data=pdf,
        file_name=nombre_archivo_pdf,
        mime="application/pdf"
    )

    respuestas_json = json.dumps(respuestas, ensure_ascii=False, indent=4)

    st.download_button(
        label="Descargar respaldo en JSON",
        data=respuestas_json,
        file_name="respuestas_panaderia_cristy.json",
        mime="application/json"
    )

    st.caption(
        "Tip: guarda también el JSON. Ese archivo luego puede servir para analizar las respuestas "
        "o alimentar la app final."
    )