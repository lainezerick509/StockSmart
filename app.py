from flask import Flask, render_template, request, redirect, url_for, flash

from database.database import get_db_connection, init_db

app = Flask(__name__)

app.secret_key = "stocksmart_clave_local"


# PANEL PRINCIPAL
@app.route("/")
def inicio():

    connection = get_db_connection()

    total_productos = connection.execute(
        "SELECT COUNT(*) FROM productos"
    ).fetchone()[0]

    total_unidades = connection.execute(
        "SELECT COALESCE(SUM(cantidad), 0) FROM productos"
    ).fetchone()[0]

    stock_bajo = connection.execute("""
        SELECT COUNT(*)
        FROM productos
        WHERE cantidad <= stock_minimo
    """).fetchone()[0]
    
    # Cantidad de ventas registradas
    ventas_registradas = connection.execute("""
        SELECT COUNT(*) FROM ventas
    """).fetchone()[0]

    # Total de ingresos por ventas
    total_ventas = connection.execute("""
        SELECT COALESCE(SUM(total), 0)
        FROM ventas
    """).fetchone()[0]
    
    # ACTIVIDAD RECIENTE: MOVIMIENTOS Y VENTAS
    actividad_reciente = connection.execute("""
        SELECT *
        FROM (
            SELECT
                movimientos.fecha AS fecha,
                movimientos.tipo AS tipo,
                productos.nombre AS producto,
                movimientos.cantidad AS cantidad,
                movimientos.motivo AS detalle
            FROM movimientos
            INNER JOIN productos
                ON movimientos.producto_id = productos.id

            UNION ALL

            SELECT
                ventas.fecha AS fecha,
                'Venta' AS tipo,
                GROUP_CONCAT(productos.nombre, ', ') AS producto,
                SUM(detalle_ventas.cantidad) AS cantidad,
                'Venta #' || ventas.id AS detalle
            FROM ventas
            LEFT JOIN detalle_ventas
                ON ventas.id = detalle_ventas.venta_id
            LEFT JOIN productos
                ON detalle_ventas.producto_id = productos.id
            GROUP BY ventas.id
        )
        ORDER BY fecha DESC
        LIMIT 10
    """).fetchall()

    connection.close()

    return render_template(
        "index.html",
        total_productos=total_productos,
        total_unidades=total_unidades,
        stock_bajo=stock_bajo,
        ventas_registradas=ventas_registradas,
        total_ventas=total_ventas,
        actividad_reciente=actividad_reciente
    )


# MODULO DE PRODUCTOS
# MODULO DE PRODUCTOS
@app.route("/productos", methods=["GET", "POST"])
def productos():
    if request.method == "POST":

        nombre = request.form.get("nombre", "").strip()
        categoria = request.form.get("categoria", "").strip()

        try:
            precio = float(request.form.get("precio", ""))
            cantidad = int(request.form.get("cantidad", ""))
            stock_minimo = int(request.form.get("stock_minimo", "5"))

            if not nombre or not categoria:
                raise ValueError()

            if precio < 0 or cantidad < 0 or stock_minimo < 0:
                raise ValueError()

        except ValueError:
            flash("Verifica los datos ingresados. Hay valores incorrectos.")
            return redirect(url_for("productos"))

        connection = get_db_connection()

        try:
            connection.execute("BEGIN IMMEDIATE")

            # Buscar producto existente por nombre y categoria
            producto_existente = connection.execute("""
                SELECT * FROM productos
                WHERE LOWER(TRIM(nombre)) = LOWER(TRIM(?))
                AND LOWER(TRIM(categoria)) = LOWER(TRIM(?))
                ORDER BY id ASC
                LIMIT 1
            """, (nombre, categoria)).fetchone()

            if producto_existente:

                # Sumar la cantidad al producto existente
                producto_id = producto_existente["id"]
                stock_anterior = producto_existente["cantidad"]
                stock_actual = stock_anterior + cantidad

                connection.execute("""
                    UPDATE productos
                    SET cantidad = ?
                    WHERE id = ?
                """, (stock_actual, producto_id))

                # Registrar la entrada de reposicion
                if cantidad > 0:
                    connection.execute("""
                        INSERT INTO movimientos
                        (producto_id, tipo, cantidad,
                         stock_anterior, stock_actual, motivo)
                        VALUES (?, ?, ?, ?, ?, ?)
                    """, (
                        producto_id,
                        "Entrada",
                        cantidad,
                        stock_anterior,
                        stock_actual,
                        "Reposicion de inventario"
                    ))

                mensaje = (
                    f"El producto ya existia. "
                    f"Se sumaron {cantidad} unidades. "
                    f"Stock actual: {stock_actual}."
                )

            else:

                # Registrar producto nuevo
                cursor = connection.execute("""
                    INSERT INTO productos
                    (nombre, categoria, precio, cantidad, stock_minimo)
                    VALUES (?, ?, ?, ?, ?)
                """, (
                    nombre,
                    categoria,
                    precio,
                    cantidad,
                    stock_minimo
                ))

                producto_id = cursor.lastrowid

                # Registrar entrada inicial
                if cantidad > 0:
                    connection.execute("""
                        INSERT INTO movimientos
                        (producto_id, tipo, cantidad,
                         stock_anterior, stock_actual, motivo)
                        VALUES (?, ?, ?, ?, ?, ?)
                    """, (
                        producto_id,
                        "Entrada",
                        cantidad,
                        0,
                        cantidad,
                        "Registro inicial de producto"
                    ))

                mensaje = "¡Producto registrado correctamente!"

            connection.commit()
            flash(mensaje)

        except Exception as error:
            connection.rollback()
            print("Error al registrar producto:", error)
            flash("Ocurrio un error al registrar el producto.")

        finally:
            connection.close()

        return redirect(url_for("productos"))

    connection = get_db_connection()

    lista_productos = connection.execute("""
        SELECT * FROM productos
        ORDER BY id DESC
    """).fetchall()

    connection.close()

    return render_template(
        "productos.html",
        productos=lista_productos
    )


@app.route("/inventario", methods=["GET", "POST"])
def inventario():

    if request.method == "POST":

        try:
            producto_id = int(request.form.get("producto_id", ""))
            cantidad = int(request.form.get("cantidad", ""))
            tipo = request.form.get("tipo", "")
            motivo = request.form.get("motivo", "").strip()

            if cantidad <= 0:
                raise ValueError()

            if tipo not in ("Entrada", "Salida"):
                raise ValueError()

        except ValueError:
            flash("Ingresa datos validos.", "error")
            return redirect(url_for("inventario"))

        connection = get_db_connection()

        try:
            connection.execute("BEGIN IMMEDIATE")

            producto = connection.execute("""
                SELECT * FROM productos
                WHERE id = ?
            """, (producto_id,)).fetchone()

            if producto is None:
                flash("El producto no existe.", "error")
                return redirect(url_for("inventario"))

            stock_anterior = producto["cantidad"]

            if tipo == "Entrada":
                stock_actual = stock_anterior + cantidad

            else:
                if cantidad > stock_anterior:
                    flash("Stock insuficiente.", "error")
                    return redirect(url_for("inventario"))

                stock_actual = stock_anterior - cantidad

            connection.execute("""
                UPDATE productos
                SET cantidad = ?
                WHERE id = ?
            """, (stock_actual, producto_id))

            connection.execute("""
                INSERT INTO movimientos
                (producto_id, tipo, cantidad,
                 stock_anterior, stock_actual, motivo)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (
                producto_id,
                tipo,
                cantidad,
                stock_anterior,
                stock_actual,
                motivo
            ))

            connection.commit()

            flash("Movimiento registrado correctamente.", "exito")

        finally:
            connection.close()

        return redirect(url_for("inventario"))

    connection = get_db_connection()

    lista_productos = connection.execute("""
        SELECT * FROM productos
        ORDER BY nombre ASC
    """).fetchall()

    movimientos = connection.execute("""
        SELECT movimientos.*, productos.nombre
        FROM movimientos
        INNER JOIN productos
        ON movimientos.producto_id = productos.id
        ORDER BY movimientos.id DESC
    """).fetchall()

    total_productos = len(lista_productos)

    total_unidades = sum(
        producto["cantidad"] for producto in lista_productos
    )

    stock_bajo = sum(
        1 for producto in lista_productos
        if producto["cantidad"] <= producto["stock_minimo"]
    )

    connection.close()

    return render_template(
        "inventario.html",
        productos=lista_productos,
        movimientos=movimientos,
        total_productos=total_productos,
        total_unidades=total_unidades,
        stock_bajo=stock_bajo
    )

# MODULO DE VENTAS
@app.route("/ventas", methods=["GET", "POST"])
def ventas():

    if request.method == "POST":

        try:
            producto_id = int(request.form.get("producto_id", ""))
            cantidad = int(request.form.get("cantidad", ""))

            if cantidad <= 0:
                raise ValueError()

        except ValueError:
            flash("Verifica el producto y la cantidad.", "error")
            return redirect(url_for("ventas"))

        connection = get_db_connection()

        try:
            connection.execute("BEGIN IMMEDIATE")

            producto = connection.execute("""
                SELECT * FROM productos
                WHERE id = ?
            """, (producto_id,)).fetchone()

            if producto is None:
                raise ValueError("El producto no existe.")

            if cantidad > producto["cantidad"]:
                raise ValueError("No hay suficiente inventario.")

            precio = producto["precio"]
            subtotal = precio * cantidad

            # Registrar la venta
            cursor = connection.execute("""
                INSERT INTO ventas (total)
                VALUES (?)
            """, (subtotal,))

            venta_id = cursor.lastrowid

            # Registrar el detalle de la venta
            connection.execute("""
                INSERT INTO detalle_ventas
                (venta_id, producto_id, cantidad,
                 precio_unitario, subtotal)
                VALUES (?, ?, ?, ?, ?)
            """, (
                venta_id,
                producto_id,
                cantidad,
                precio,
                subtotal
            ))

            # Descontar del inventario
            stock_anterior = producto["cantidad"]
            stock_actual = stock_anterior - cantidad

            connection.execute("""
                UPDATE productos
                SET cantidad = ?
                WHERE id = ?
            """, (stock_actual, producto_id))

            # Registrar movimiento de salida
            connection.execute("""
                INSERT INTO movimientos
                (producto_id, tipo, cantidad,
                 stock_anterior, stock_actual, motivo)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (
                producto_id,
                "Salida",
                cantidad,
                stock_anterior,
                stock_actual,
                f"Venta #{venta_id}"
            ))

            connection.commit()

            flash("¡Venta registrada correctamente!", "exito")

        except ValueError as error:
            connection.rollback()
            flash(str(error), "error")

        except Exception:
            connection.rollback()
            flash("Ocurrió un error al registrar la venta.", "error")

        finally:
            connection.close()

        return redirect(url_for("ventas"))

    # Consultar productos disponibles
    connection = get_db_connection()

    lista_productos = connection.execute("""
        SELECT * FROM productos
        WHERE cantidad > 0
        ORDER BY nombre ASC
    """).fetchall()

    # Consultar historial de ventas
    historial_ventas = connection.execute("""
        SELECT
            ventas.id,
            ventas.fecha,
            ventas.total,
            GROUP_CONCAT(productos.nombre, ', ') AS productos
        FROM ventas
        LEFT JOIN detalle_ventas
            ON ventas.id = detalle_ventas.venta_id
        LEFT JOIN productos
            ON detalle_ventas.producto_id = productos.id
        GROUP BY ventas.id
        ORDER BY ventas.id DESC
    """).fetchall()

    total_ventas = connection.execute("""
        SELECT COALESCE(SUM(total), 0)
        FROM ventas
    """).fetchone()[0]

    cantidad_ventas = connection.execute("""
        SELECT COUNT(*) FROM ventas
    """).fetchone()[0]

    connection.close()

    return render_template(
        "ventas.html",
        productos=lista_productos,
        ventas=historial_ventas,
        total_ventas=total_ventas,
        cantidad_ventas=cantidad_ventas
    )
    

# =====================================
# MODULO DE REPORTES
# =====================================

@app.route("/reportes")
def reportes():

    connection = get_db_connection()

    # Total de ingresos
    total_ingresos = connection.execute("""
        SELECT COALESCE(SUM(total), 0)
        FROM ventas
    """).fetchone()[0]

    # Cantidad de ventas
    cantidad_ventas = connection.execute("""
        SELECT COUNT(*) FROM ventas
    """).fetchone()[0]

    # Unidades vendidas
    unidades_vendidas = connection.execute("""
        SELECT COALESCE(SUM(cantidad), 0)
        FROM detalle_ventas
    """).fetchone()[0]

    # Productos registrados
    total_productos = connection.execute("""
        SELECT COUNT(*) FROM productos
    """).fetchone()[0]

    # Grafica de ingresos por dia
    ingresos_diarios = connection.execute("""
        SELECT DATE(fecha) AS fecha,
               SUM(total) AS total
        FROM ventas
        GROUP BY DATE(fecha)
        ORDER BY DATE(fecha)
    """).fetchall()

    # Grafica de productos mas vendidos
    productos_vendidos = connection.execute("""
        SELECT productos.nombre,
               SUM(detalle_ventas.cantidad) AS total
        FROM detalle_ventas
        INNER JOIN productos
            ON detalle_ventas.producto_id = productos.id
        GROUP BY productos.id, productos.nombre
        ORDER BY total DESC
        LIMIT 10
    """).fetchall()

    # Grafica del estado del inventario
    estado_inventario = connection.execute("""
        SELECT
            COUNT(CASE
                WHEN cantidad > stock_minimo
                THEN 1 END) AS normal,

            COUNT(CASE
                WHEN cantidad > 0
                AND cantidad <= stock_minimo
                THEN 1 END) AS bajo,

            COUNT(CASE
                WHEN cantidad = 0
                THEN 1 END) AS agotado

        FROM productos
    """).fetchone()

    # Grafica de entradas y salidas
    movimientos_diarios = connection.execute("""
        SELECT DATE(fecha) AS fecha,

            SUM(CASE
                WHEN tipo = 'Entrada'
                THEN cantidad ELSE 0 END) AS entradas,

            SUM(CASE
                WHEN tipo = 'Salida'
                THEN cantidad ELSE 0 END) AS salidas

        FROM movimientos
        GROUP BY DATE(fecha)
        ORDER BY DATE(fecha)
    """).fetchall()

    connection.close()

    return render_template(
        "reportes.html",
        total_ingresos=total_ingresos,
        cantidad_ventas=cantidad_ventas,
        unidades_vendidas=unidades_vendidas,
        total_productos=total_productos,
        ingresos_diarios=[dict(fila) for fila in ingresos_diarios],
        productos_vendidos=[dict(fila) for fila in productos_vendidos],
        estado_inventario=dict(estado_inventario),
        movimientos_diarios=[dict(fila) for fila in movimientos_diarios]
    )
# INICIAR BASE DE DATOS
init_db()


if __name__ == "__main__":
    app.run(debug=True)

