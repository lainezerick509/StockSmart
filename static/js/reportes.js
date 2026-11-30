
document.addEventListener("DOMContentLoaded", function () {

    const datos = JSON.parse(
        document.getElementById("datos-reportes").textContent
    );

    const graficas = [];


    function obtenerEstilos() {

        const elemento = document.querySelector(".grafica-reporte");
        const estilos = getComputedStyle(elemento);

        return {
            color: estilos.color,
            fuente: estilos.fontFamily
        };
    }

    function opciones(esCircular = false) {

        const estilos = obtenerEstilos();

        const configuracion = {
            responsive: true,
            maintainAspectRatio: false,
            color: estilos.color,

            plugins: {
                legend: {
                    labels: {
                        color: estilos.color,
                        font: {
                            family: estilos.fuente,
                            size: 12
                        }
                    }
                }
            }
        };

        if (!esCircular) {

            configuracion.scales = {
                x: {
                    ticks: {
                        color: estilos.color,
                        font: {
                            family: estilos.fuente
                        }
                    },
                    grid: {
                        color: "rgba(128,128,128,0.15)"
                    }
                },

                y: {
                    beginAtZero: true,
                    ticks: {
                        color: estilos.color,
                        font: {
                            family: estilos.fuente
                        }
                    },
                    grid: {
                        color: "rgba(128,128,128,0.15)"
                    }
                }
            };
        }

        return configuracion;
    }


    function crearGrafica(id, configuracion, hayDatos) {

        const canvas = document.getElementById(id);

        if (!hayDatos) {

            canvas.parentElement.innerHTML =
                '<div class="reporte-sin-datos">' +
                'Todavía no hay datos registrados.' +
                '</div>';

            return;
        }

        const grafica = new Chart(canvas, configuracion);

        graficas.push(grafica);
    }


    crearGrafica("graficaIngresos", {

        type: "line",

        data: {
            labels: datos.ingresos.map(fila => fila.fecha),

            datasets: [{
                label: "Ingresos ($)",
                data: datos.ingresos.map(fila => fila.total),
                borderColor: "#3B82F6",
                backgroundColor: "rgba(59,130,246,0.15)",
                borderWidth: 3,
                tension: 0.35,
                fill: true,
                pointRadius: 4
            }]
        },

        options: opciones()

    }, datos.ingresos.length > 0);



    crearGrafica("graficaProductos", {

        type: "bar",

        data: {
            labels: datos.productos.map(fila => fila.nombre),

            datasets: [{
                label: "Unidades vendidas",
                data: datos.productos.map(fila => fila.total),
                backgroundColor: "#3B82F6",
                borderRadius: 6
            }]
        },

        options: opciones()

    }, datos.productos.length > 0);



    crearGrafica("graficaInventario", {

        type: "doughnut",

        data: {
            labels: [
                "Stock normal",
                "Stock bajo",
                "Agotado"
            ],

            datasets: [{
                data: [
                    datos.inventario.normal,
                    datos.inventario.bajo,
                    datos.inventario.agotado
                ],

                backgroundColor: [
                    "#22C55E",
                    "#F59E0B",
                    "#EF4444"
                ],

                borderWidth: 0,
                hoverOffset: 8
            }]
        },

        options: {
            ...opciones(true),
            cutout: "65%"
        }

    }, Object.values(datos.inventario).some(valor => valor > 0));


    // 4. MOVIMIENTOS DE INVENTARIO

    crearGrafica("graficaMovimientos", {

        type: "bar",

        data: {
            labels: datos.movimientos.map(fila => fila.fecha),

            datasets: [
                {
                    label: "Entradas",
                    data: datos.movimientos.map(fila => fila.entradas),
                    backgroundColor: "#22C55E",
                    borderRadius: 5
                },

                {
                    label: "Salidas",
                    data: datos.movimientos.map(fila => fila.salidas),
                    backgroundColor: "#EF4444",
                    borderRadius: 5
                }
            ]
        },

        options: opciones()

    }, datos.movimientos.length > 0);


    // ACTUALIZAR TEMA Y ESTILO DE LETRA

    function actualizarGraficas() {

        const estilos = obtenerEstilos();

        graficas.forEach(grafica => {

            grafica.options.color = estilos.color;

            grafica.options.plugins.legend.labels.color =
                estilos.color;

            grafica.options.plugins.legend.labels.font.family =
                estilos.fuente;

            if (grafica.options.scales) {

                Object.values(grafica.options.scales).forEach(escala => {

                    if (escala.ticks) {
                        escala.ticks.color = estilos.color;

                        escala.ticks.font = {
                            family: estilos.fuente
                        };
                    }
                });
            }

            grafica.update("none");
        });
    }

    const observador = new MutationObserver(actualizarGraficas);

    observador.observe(document.documentElement, {
        attributes: true
    });

    observador.observe(document.body, {
        attributes: true
    });

});
