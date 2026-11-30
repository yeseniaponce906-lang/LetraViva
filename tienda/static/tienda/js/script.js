// =========================================
// LIBRERÍA LETRA VIVA
// FUNCIONES GENERALES
// =========================================

document.addEventListener("DOMContentLoaded", function () {

    console.log("Librería Letra Viva funcionando correctamente");

    const botonMenu = document.getElementById("menu-movil");
    const menuPrincipal = document.getElementById("menu-principal");

    // MENÚ RESPONSIVO

    if (botonMenu && menuPrincipal) {

        botonMenu.addEventListener("click", function () {

            const abierto = menuPrincipal.classList.toggle("activo");

            botonMenu.setAttribute(
                "aria-expanded",
                String(abierto)
            );

        });

    }

});