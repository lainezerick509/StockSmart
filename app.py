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

    connection.close()

    return render_template(
        "index.html",
        total_productos=total_productos,
        total_unidades=total_unidades,
        stock_bajo=stock_bajo
    )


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
                raise ValueError("Completa todos los campos.")

            if precio < 0 or cantidad < 0 or stock_minimo < 0:
                raise ValueError("No se permiten valores negativos.")

        except ValueError:
            flash("Verifica los datos ingresados. Hay valores incorrectos.")
            return redirect(url_for("productos"))

        connection = get_db_connection()

        connection.execute("""
            INSERT INTO productos
            (nombre, categoria, precio, cantidad, stock_minimo)

            VALUES (?, ?, ?, ?, ?)
        """, (nombre, categoria, precio, cantidad, stock_minimo))

        connection.commit()
        connection.close()

        flash("¡Producto registrado correctamente!")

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

# INICIAR BASE DE DATOS
init_db()


if __name__ == "__main__":
    app.run(debug=True)

