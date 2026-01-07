from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
import configuracion_ms
from datetime import datetime
from tkinter import messagebox
import os
import tempfile

def generar_reporte_existencias():
    """ 
    Diseñé esta función para generar reportes financieros automáticos. 
    Consulta el stock real y calcula el valor monetario del inventario.
    """
    db = conexion_ms.conectar()
    if not db: 
        return

    # Utilizo archivos temporales para que el reporte se abra de inmediato
    # sin llenar de archivos innecesarios la computadora del usuario.
    fd, path = tempfile.mkstemp(suffix='.pdf')
    
    try:
        c = canvas.Canvas(path, pagesize=letter)
        width, height = letter
        cursor = db.cursor()

        # Obtengo el valor total del inventario consultando los saldos de costos.
        # Decidí manejar los nulos con 'or 0' para evitar errores matemáticos.
        cursor.execute("SELECT SUM(ENTRADAS_COSTO - SALIDAS_COSTO) FROM SALDOS_IN WHERE ALMACEN_ID = 19")
        val_total_libros = float(cursor.fetchone()[0] or 0)

        # Esta consulta es clave: identifica artículos con stock en negativo.
        # Es una herramienta de auditoría muy valiosa para la gerencia.
        query_negativos = """
            SELECT ARTICULO_ID, SUM(ENTRADAS_UNIDADES - SALIDAS_UNIDADES)
            FROM SALDOS_IN
            WHERE ALMACEN_ID = 19
            GROUP BY ARTICULO_ID
            HAVING SUM(ENTRADAS_UNIDADES - SALIDAS_UNIDADES) < 0
            ORDER BY 2 ASC
        """
        cursor.execute(query_negativos)
        articulos_neg_ids = cursor.fetchall()

        # --- DISEÑO DEL ENCABEZADO ---
        c.setFont("Helvetica", 12)
        c.drawCentredString(width/2, height - 60, "SISTEMA DE GESTIÓN DE INVENTARIOS")
        c.setFont("Helvetica-Bold", 18)
        c.drawCentredString(width/2, height - 90, "Existencia y Valor del Inventario")

        y = height - 130
        c.setFont("Helvetica-Bold", 11)
        c.drawString(50, y, f"Fecha de reporte: {datetime.now().strftime('%d/%m/%Y')}")
        y -= 15
        c.drawString(50, y, "ALMACÉN GENERAL")
        y -= 15
        c.drawString(50, y, "Valuación: Costo promedio")

        # Resumen financiero
        y -= 40
        c.line(50, y + 12, 560, y + 12)
        c.setFont("Helvetica-Bold", 10)
        c.drawRightString(560, y, "Valor Total en Libros")
        c.line(50, y - 5, 560, y - 5)

        y -= 25
        c.setFont("Helvetica-Bold", 10)
        c.drawString(50, y, "Total Neto del Inventario")
        c.drawRightString(560, y, f"$ {val_total_libros:,.2f}")

        # --- DETALLE DE FALTANTES ---
        y -= 40
        c.setFont("Helvetica-Bold", 10)
        c.drawString(50, y, "DETALLE DE ARTÍCULOS NEGATIVOS:")
        y -= 20

        suma_total_faltante = 0.0
        c.setFont("Helvetica", 8)
        c.setFillColorRGB(0.8, 0, 0) # Uso rojo para resaltar alertas contables

        for art_id, stock in articulos_neg_ids:
            cursor.execute("SELECT NOMBRE FROM ARTICULOS WHERE ARTICULO_ID = ?", (art_id,))
            nombre = cursor.fetchone()[0]

            # Busco el último precio de compra para valuar el faltante.
            cursor.execute("""
                SELECT FIRST 1 (ENTRADAS_COSTO / ENTRADAS_UNIDADES)
                FROM SALDOS_IN 
                WHERE ARTICULO_ID = ? AND ENTRADAS_UNIDADES > 0
                ORDER BY ANO DESC, MES DESC
            """, (art_id,))
            res_p = cursor.fetchone()
            
            stock_f = float(stock or 0)
            precio_f = float(res_p[0] or 0) if res_p else 0.0
            importe_fila = abs(stock_f * precio_f)
            suma_total_faltante += importe_fila

            # Control de salto de página automático
            if y < 60:
                c.showPage()
                y = height - 60

            c.drawString(60, y, f"• {str(nombre)[:60]}")
            c.drawRightString(380, y, f"{stock_f:,.2f}")
            c.drawRightString(470, y, f"${precio_f:,.2f}")
            c.drawRightString(560, y, f"${importe_fila:,.2f}")
            y -= 13

        # Cierre del reporte con el total del faltante
        y -= 20
        c.setFillColorRGB(0, 0, 0)
        c.line(400, y+10, 560, y+10)
        c.drawRightString(470, y, "TOTAL FALTANTE ESTIMADO:")
        c.drawRightString(560, y, f"${suma_total_faltante:,.2f}")

        c.save()
        os.startfile(path) # Abre el PDF automáticamente
            
    except Exception as e:
        messagebox.showerror("Error", f"Error al generar el PDF: {e}")
    finally:
        db.close()
        os.close(fd)
