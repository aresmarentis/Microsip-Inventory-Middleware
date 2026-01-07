from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
import config_ms
from datetime import datetime
from tkinter import messagebox
import os
import tempfile

def generate_stock_report():
    """ 
    I designed this function to generate automatic financial reports. 
    It queries real-time stock and calculates the inventory's monetary value.
    """
    db = erp_connection.connect()
    if not db: 
        return

    # I use temporary files so the report opens immediately without
    # cluttering the user's computer with unnecessary files.
    fd, path = tempfile.mkstemp(suffix='.pdf')
    
    try:
        c = canvas.Canvas(path, pagesize=letter)
        width, height = letter
        cursor = db.cursor()

        # I retrieve the total inventory value by querying cost balances.
        # I handled null values with 'or 0' to prevent mathematical errors.
        cursor.execute("SELECT SUM(ENTRADAS_COSTO - SALIDAS_COSTO) FROM SALDOS_IN WHERE ALMACEN_ID = 19")
        total_book_value = float(cursor.fetchone()[0] or 0)

        # This query is key: it identifies items with negative stock.
        # It is a highly valuable audit tool for management.
        negatives_query = """
            SELECT ARTICULO_ID, SUM(ENTRADAS_UNIDADES - SALIDAS_UNIDADES)
            FROM SALDOS_IN
            WHERE ALMACEN_ID = 19
            GROUP BY ARTICULO_ID
            HAVING SUM(ENTRADAS_UNIDADES - SALIDAS_UNIDADES) < 0
            ORDER BY 2 ASC
        """
        cursor.execute(negatives_query)
        negative_items = cursor.fetchall()

        # --- HEADER DESIGN ---
        c.setFont("Helvetica", 12)
        c.drawCentredString(width/2, height - 60, "INVENTORY MANAGEMENT SYSTEM")
        c.setFont("Helvetica-Bold", 18)
        c.drawCentredString(width/2, height - 90, "Stock and Inventory Valuation")

        y = height - 130
        c.setFont("Helvetica-Bold", 11)
        c.drawString(50, y, f"Report Date: {datetime.now().strftime('%Y-%m-%d')}")
        y -= 15
        c.drawString(50, y, "GENERAL WAREHOUSE")
        y -= 15
        c.drawString(50, y, "Valuation: Average Cost")

        # Inventory Summary
        y -= 40
        c.line(50, y + 12, 560, y + 12)
        c.setFont("Helvetica-Bold", 10)
        c.drawRightString(560, y, "Total Book Value")
        c.line(50, y - 5, 560, y - 5)

        y -= 25
        c.setFont("Helvetica-Bold", 10)
        c.drawString(50, y, "Net Inventory Total")
        c.drawRightString(560, y, f"$ {total_book_value:,.2f}")

        # --- NEGATIVE STOCK DETAILS ---
        y -= 40
        c.setFont("Helvetica-Bold", 10)
        c.drawString(50, y, "NEGATIVE STOCK ITEMS DETAIL:")
        y -= 20

        total_missing_value = 0.0
        c.setFont("Helvetica", 8)
        c.setFillColorRGB(0.8, 0, 0) # Red color for accounting alerts

        for art_id, stock in negative_items:
            cursor.execute("SELECT NOMBRE FROM ARTICULOS WHERE ARTICULO_ID = ?", (art_id,))
            name = cursor.fetchone()[0]

            # Find last purchase price to value the missing stock
            cursor.execute("""
                SELECT FIRST 1 (ENTRADAS_COSTO / ENTRADAS_UNIDADES)
                FROM SALDOS_IN 
                WHERE ARTICULO_ID = ? AND ENTRADAS_UNIDADES > 0
                ORDER BY ANO DESC, MES DESC
            """, (art_id,))
            price_res = cursor.fetchone()
            
            stock_f = float(stock or 0)
            price_f = float(price_res[0] or 0) if price_res else 0.0
            row_total = abs(stock_f * price_f)
            total_missing_value += row_total

            # Automatic page break control
            if y < 60:
                c.showPage()
                y = height - 60

            c.drawString(60, y, f"• {str(name)[:60]}")
            c.drawRightString(380, y, f"{stock_f:,.2f}")
            c.drawRightString(470, y, f"${price_f:,.2f}")
            c.drawRightString(560, y, f"${row_total:,.2f}")
            y -= 13

        # Close report with total missing value
        y -= 20
        c.setFillColorRGB(0, 0, 0)
        c.line(400, y+10, 560, y+10)
        c.drawRightString(470, y, "ESTIMATED TOTAL MISSING:")
        c.drawRightString(560, y, f"${total_missing_value:,.2f}")

        c.save()
        # Open PDF automatically
        if os.name == 'nt': # Windows
            os.startfile(path)
            
    except Exception as e:
        messagebox.showerror("Error", f"Error generating PDF: {e}")
    finally:
        if 'db' in locals():
            db.close()
        os.close(fd)
