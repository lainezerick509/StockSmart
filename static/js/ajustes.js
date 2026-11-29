
// =================================
// AJUSTES DE STOCKSMART
// =================================

document.addEventListener("DOMContentLoaded", function () {

    const botonAjustes = document.getElementById("botonAjustes");
    const menuAjustes = document.getElementById("menuAjustes");
    const temaSistema = document.getElementById("temaSistema");
    const fuenteSistema = document.getElementById("fuenteSistema");

    // Recuperar preferencias guardadas

    const temaGuardado =
        localStorage.getItem("stocksmart_tema") || "claro";

    const fuenteGuardada =
        localStorage.getItem("stocksmart_fuente") || "original";


    // APLICAR TEMA

    function aplicarTema(tema) {

        document.body.classList.toggle(
            "modo-oscuro",
            tema === "oscuro"
        );

        localStorage.setItem("stocksmart_tema", tema);

        if (temaSistema) {
            temaSistema.value = tema;
        }

    }


    // APLICAR ESTILO DE LETRA

    function aplicarFuente(fuente) {

        if (fuente === "original") {

            document.body.style.removeProperty(
                "--fuente-sistema"
            );

        } else {

            document.body.style.setProperty(
                "--fuente-sistema",
                fuente
            );

        }

        localStorage.setItem("stocksmart_fuente", fuente);

        if (fuenteSistema) {
            fuenteSistema.value = fuente;
        }

    }


    // Cargar preferencias al abrir StockSmart

    aplicarTema(temaGuardado);
    aplicarFuente(fuenteGuardada);


    // ABRIR Y CERRAR MENU DE AJUSTES

    if (botonAjustes && menuAjustes) {

        botonAjustes.addEventListener("click", function () {

            menuAjustes.hidden = !menuAjustes.hidden;

            botonAjustes.setAttribute(
                "aria-expanded",
                String(!menuAjustes.hidden)
            );

        });


        // Cerrar al hacer clic fuera del menu

        document.addEventListener("click", function (evento) {

            if (
                !menuAjustes.contains(evento.target) &&
                !botonAjustes.contains(evento.target)
            ) {

                menuAjustes.hidden = true;

                botonAjustes.setAttribute(
                    "aria-expanded",
                    "false"
                );

            }

        });


        // Cerrar con la tecla Escape

        document.addEventListener("keydown", function (evento) {

            if (evento.key === "Escape" && !menuAjustes.hidden) {

                menuAjustes.hidden = true;

                botonAjustes.setAttribute(
                    "aria-expanded",
                    "false"
                );

                botonAjustes.focus();

            }

        });

    }


    // CAMBIAR TEMA

    if (temaSistema) {

        temaSistema.addEventListener("change", function () {

            aplicarTema(this.value);

        });

    }


    // CAMBIAR ESTILO DE LETRA

    if (fuenteSistema) {

        fuenteSistema.addEventListener("change", function () {

            aplicarFuente(this.value);

        });

    }

});
