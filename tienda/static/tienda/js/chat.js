// ==========================================
// SISTEMA DE MENSAJERIA
// LIBRERIA LETRA VIVA
// ==========================================

document.addEventListener("DOMContentLoaded", function () {

    "use strict";

    const INTERVALO_CHAT = 3000;
    const INTERVALO_NOTIFICACIONES = 10000;

    const $ = (id) => document.getElementById(id);


    // ==========================================
    // PETICIONES AL SERVIDOR DJANGO
    // ==========================================

    async function consultarJSON(url, opciones = {}) {

        const respuesta = await fetch(url, {

            credentials: "same-origin",

            cache: "no-store",

            ...opciones,

            headers: {

                "X-Requested-With": "XMLHttpRequest",

                ...(opciones.headers || {})

            }

        });

        if (respuesta.redirected) {

            throw new Error(
                "Tu sesión ha terminado. Inicia sesión nuevamente."
            );

        }

        const tipo = respuesta.headers.get(
            "content-type"
        ) || "";

        if (!tipo.includes("application/json")) {

            throw new Error(
                "No se pudo conectar con el chat."
            );

        }

        const datos = await respuesta.json();

        if (!respuesta.ok) {

            throw new Error(
                datos.error || "Ocurrió un error."
            );

        }

        return datos;

    }


    // ==========================================
    // ENVIAR DATOS CON PROTECCION CSRF
    // ==========================================

    async function enviarPOST(url, formulario, datos) {

        const token = formulario.querySelector(
            '[name="csrfmiddlewaretoken"]'
        );

        if (!token) {

            throw new Error(
                "No se encontró el token de seguridad."
            );

        }

        const cuerpo = new URLSearchParams(datos);

        return consultarJSON(url, {

            method: "POST",

            headers: {

                "X-CSRFToken": token.value,

                "Content-Type":
                    "application/x-www-form-urlencoded"

            },

            body: cuerpo.toString()

        });

    }


    // ==========================================
    // CONTADORES DE NOTIFICACIONES
    // ==========================================

    function actualizarContador(elemento, cantidad) {

        if (!elemento) return;

        cantidad = Number(cantidad) || 0;

        elemento.textContent =
            cantidad > 99 ? "99+" : cantidad;

        elemento.hidden = cantidad <= 0;

    }


    // ==========================================
    // CREAR ELEMENTOS DE FORMA SEGURA
    // ==========================================

    function crearElemento(etiqueta, clase, texto) {

        const elemento = document.createElement(
            etiqueta
        );

        if (clase) {

            elemento.className = clase;

        }

        if (texto !== undefined) {

            elemento.textContent = texto;

        }

        return elemento;

    }


    // ==========================================
    // MOSTRAR MENSAJES
    // ==========================================

    function mostrarMensajes(
        contenedor,
        mensajes,
        esAdmin,
        forzarScroll = false
    ) {

        if (!contenedor) return;

        const firma = JSON.stringify(mensajes);

        if (
            contenedor.dataset.firma === firma
            && !forzarScroll
        ) {

            return;

        }

        const cercaDelFinal = (

            contenedor.scrollHeight
            - contenedor.scrollTop
            - contenedor.clientHeight

        ) < 100;

        const scrollAnterior = contenedor.scrollTop;

        contenedor.dataset.firma = firma;

        contenedor.replaceChildren();

        if (!mensajes.length) {

            const bienvenida = crearElemento(
                "div",
                "lv-chat-bienvenida"
            );

            bienvenida.appendChild(

                crearElemento(
                    "i",
                    "fa-solid fa-book-open"
                )

            );

            bienvenida.appendChild(

                crearElemento(
                    "h4",
                    "",
                    "¡Bienvenido a Letra Viva!"
                )

            );

            bienvenida.appendChild(

                crearElemento(

                    "p",

                    "",

                    esAdmin
                        ? "Aún no hay mensajes."
                        : "Escríbenos tus dudas sobre libros, pedidos o envíos."

                )

            );

            contenedor.appendChild(bienvenida);

            return;

        }

        let ultimaFecha = "";

        mensajes.forEach(function (mensaje) {

            // Separador de fecha

            if (mensaje.fecha !== ultimaFecha) {

                const fecha = crearElemento(

                    "div",

                    "lv-mensaje-fecha",

                    mensaje.fecha

                );

                contenedor.appendChild(fecha);

                ultimaFecha = mensaje.fecha;

            }

            // Identificar mensajes propios

            const propio = esAdmin

                ? mensaje.enviado_por_admin

                : !mensaje.enviado_por_admin;

            const burbuja = crearElemento(

                "div",

                propio
                    ? "lv-mensaje lv-mensaje-propio"
                    : "lv-mensaje"

            );

            const contenido = crearElemento(

                "p",

                "lv-mensaje-contenido",

                mensaje.contenido

            );

            const meta = crearElemento(

                "div",

                "lv-mensaje-meta"

            );

            const hora = crearElemento(

                "span",

                "",

                mensaje.hora

            );

            meta.appendChild(hora);

            // Indicadores de lectura

            if (propio) {

                const estado = crearElemento(

                    "span",

                    mensaje.leido
                        ? "lv-mensaje-leido"
                        : "",

                    mensaje.leido ? "✓✓" : "✓"

                );

                estado.title = mensaje.leido

                    ? "Leído"

                    : "Enviado";

                meta.appendChild(estado);

            }

            burbuja.appendChild(contenido);

            burbuja.appendChild(meta);

            contenedor.appendChild(burbuja);

        });

        if (forzarScroll || cercaDelFinal) {

            contenedor.scrollTop =
                contenedor.scrollHeight;

        } else {

            contenedor.scrollTop = scrollAnterior;

        }

    }


    // ==========================================
    // AUTOAJUSTE DEL CAMPO DE TEXTO
    // ==========================================

    function ajustarTextarea(textarea) {

        textarea.style.height = "auto";

        textarea.style.height = Math.min(

            textarea.scrollHeight,

            110

        ) + "px";

    }


    function configurarTextarea(textarea, formulario) {

        if (!textarea || !formulario) return;

        textarea.addEventListener("input", function () {

            ajustarTextarea(textarea);

        });

        textarea.addEventListener("keydown", function (e) {

            if (

                e.key === "Enter"

                && !e.shiftKey

                && !e.isComposing

            ) {

                e.preventDefault();

                if (textarea.value.trim()) {

                    formulario.requestSubmit();

                }

            }

        });

    }


    // ==========================================
    // CHAT FLOTANTE DEL CLIENTE
    // ==========================================

    function iniciarChatCliente() {

        const chat = $("lv-chat");

        if (!chat) return;

        const boton = $("lv-chat-boton");

        const ventana = $("lv-chat-ventana");

        const cerrar = $("lv-chat-cerrar");

        const historial = $("lv-chat-mensajes");

        const formulario = $("lv-chat-formulario");

        const textarea = $("lv-chat-texto");

        const enviar = $("lv-chat-enviar");

        const estado = $("lv-chat-estado");

        const notificacion = $("lv-chat-notificacion");

        const autenticado =
            chat.dataset.autenticado === "true";

        let abierto = false;

        let cargando = false;

        let enviando = false;


        // ======================================
        // ABRIR Y CERRAR VENTANA
        // ======================================

        function cambiarVentana(valor) {

            abierto = valor;

            ventana.hidden = !valor;

            boton.setAttribute(
                "aria-expanded",
                String(valor)
            );

            if (valor && autenticado && formulario) {

                cargarMensajes(true);

            }

            if (!valor) {

                boton.focus();

            }

        }

        boton.addEventListener("click", function () {

            cambiarVentana(!abierto);

        });

        cerrar.addEventListener("click", function () {

            cambiarVentana(false);

        });

        document.addEventListener("keydown", function (e) {

            if (e.key === "Escape" && abierto) {

                cambiarVentana(false);

            }

        });

        if (!autenticado || !formulario) return;


        // ======================================
        // CONSULTAR MENSAJES
        // ======================================

        async function cargarMensajes(forzar = false) {

            if (

                !abierto

                || cargando

                || document.hidden

            ) return;

            cargando = true;

            try {

                const datos = await consultarJSON(

                    formulario.dataset.urlMensajes

                );

                if (!abierto || document.hidden) return;

                mostrarMensajes(

                    historial,

                    datos.mensajes,

                    false,

                    forzar

                );

                actualizarContador(

                    notificacion,

                    datos.total_no_leidos

                );

                const pendientes = datos.mensajes.filter(

                    mensaje =>

                        mensaje.enviado_por_admin

                        && !mensaje.leido

                );

                if (pendientes.length) {

                    const ultimoId = Math.max(

                        ...pendientes.map(
                            mensaje => mensaje.id
                        )

                    );

                    await enviarPOST(

                        formulario.dataset.urlLeer,

                        formulario,

                        {

                            ultimo_id: ultimoId

                        }

                    );

                    await cargarNotificaciones(true);

                }

                estado.textContent = "";

            } catch (error) {

                estado.textContent = error.message;

            } finally {

                cargando = false;

            }

        }


        // ======================================
        // NOTIFICACIONES DEL CLIENTE
        // ======================================

        async function cargarNotificaciones(
            forzar = false
        ) {

            if (document.hidden) return;

            if (abierto && !forzar) return;

            try {

                const datos = await consultarJSON(

                    formulario.dataset.urlNotificaciones

                );

                actualizarContador(

                    notificacion,

                    datos.total_no_leidos

                );

            } catch (error) {

                console.warn(error.message);

            }

        }


        // ======================================
        // ENVIAR MENSAJES DEL CLIENTE
        // ======================================

        formulario.addEventListener(

            "submit",

            async function (e) {

                e.preventDefault();

                const contenido =
                    textarea.value.trim();

                if (!contenido || enviando) return;

                enviando = true;

                enviar.disabled = true;

                textarea.readOnly = true;

                estado.textContent = "";

                try {

                    await enviarPOST(

                        formulario.action,

                        formulario,

                        {

                            contenido: contenido

                        }

                    );

                    textarea.value = "";

                    ajustarTextarea(textarea);

                    await cargarMensajes(true);

                } catch (error) {

                    estado.textContent = error.message;

                } finally {

                    enviando = false;

                    enviar.disabled = false;

                    textarea.readOnly = false;

                    if (abierto) textarea.focus();

                }

            }

        );

        configurarTextarea(textarea, formulario);

        cargarNotificaciones();

        setInterval(function () {

            if (abierto) {

                cargarMensajes();

            }

        }, INTERVALO_CHAT);

        setInterval(

            cargarNotificaciones,

            INTERVALO_NOTIFICACIONES

        );

        document.addEventListener(

            "visibilitychange",

            function () {

                if (!document.hidden) {

                    if (abierto) {

                        cargarMensajes();

                    } else {

                        cargarNotificaciones();

                    }

                }

            }

        );

    }


    // ==========================================
    // NOTIFICACIONES DEL MENU ADMINISTRATIVO
    // ==========================================

    function iniciarNotificacionesAdmin() {

        const enlace = $("lv-admin-menu-mensajes");

        const contador = $("lv-admin-menu-contador");

        if (!enlace || !contador) return;

        // El centro de mensajes actualiza
        // su propio contador.

        if ($("lv-admin-chat")) return;

        async function consultarNotificaciones() {

            if (document.hidden) return;

            try {

                const datos = await consultarJSON(

                    enlace.dataset.urlNotificaciones

                );

                actualizarContador(

                    contador,

                    datos.total_no_leidos

                );

            } catch (error) {

                console.warn(error.message);

            }

        }

        consultarNotificaciones();

        setInterval(

            consultarNotificaciones,

            INTERVALO_NOTIFICACIONES

        );

        document.addEventListener(

            "visibilitychange",

            function () {

                if (!document.hidden) {

                    consultarNotificaciones();

                }

            }

        );

    }


    // ==========================================
    // CENTRO DE MENSAJES DEL ADMINISTRADOR
    // ==========================================

    function iniciarChatAdmin() {

        const chat = $("lv-admin-chat");

        if (!chat) return;

        const lista = $("lv-admin-chat-lista");

        const buscar = $("lv-admin-chat-buscar");

        const pendientes = $("lv-admin-total-no-leidos");

        const totalConversaciones =
            $("lv-admin-total-conversaciones");

        const inicial = $("lv-admin-chat-inicial");

        const conversacion =
            $("lv-admin-chat-conversacion");

        const nombre = $("lv-admin-chat-nombre");

        const historial = $("lv-admin-chat-historial");

        const formulario = $("lv-admin-chat-formulario");

        const textarea = $("lv-admin-chat-texto");

        const enviar = $("lv-admin-chat-enviar");

        const regresar = $("lv-admin-chat-regresar");

        const estado = $("lv-admin-chat-estado");

        const contadorMenu = $("lv-admin-menu-contador");

        const contenedor = chat.querySelector(

            ".lv-admin-chat-contenedor"

        );

        let conversacionActiva = null;

        let conversaciones = [];

        let cargandoLista = false;

        let cargandoMensajes = false;

        let enviando = false;

        let temporizadorBusqueda;

        let versionConversacion = 0;


        // ======================================
        // CONSTRUIR URL DE CONVERSACION
        // ======================================

        function urlConversacion(plantilla, id) {

            return plantilla.replace(

                "/0/",

                "/" + encodeURIComponent(id) + "/"

            );

        }


        // ======================================
        // MOSTRAR LISTADO DE CLIENTES
        // ======================================

        function mostrarConversaciones() {

            const scrollAnterior = lista.scrollTop;

            lista.replaceChildren();

            if (!conversaciones.length) {

                const vacio = crearElemento(

                    "div",

                    "lv-admin-chat-vacio"

                );

                vacio.appendChild(

                    crearElemento(

                        "i",

                        "fa-solid fa-inbox"

                    )

                );

                vacio.appendChild(

                    crearElemento(

                        "p",

                        "",

                        "No hay conversaciones disponibles."

                    )

                );

                lista.appendChild(vacio);

                return;

            }

            conversaciones.forEach(function (item) {

                const boton = crearElemento(

                    "button",

                    "lv-conversacion-item"

                );

                boton.type = "button";

                boton.disabled = enviando;

                if (item.id === conversacionActiva) {

                    boton.classList.add("activa");

                }

                const avatar = crearElemento(

                    "div",

                    "lv-conversacion-avatar"

                );

                avatar.appendChild(

                    crearElemento(

                        "i",

                        "fa-solid fa-user"

                    )

                );

                const datos = crearElemento(

                    "div",

                    "lv-conversacion-datos"

                );

                datos.appendChild(

                    crearElemento(

                        "span",

                        "lv-conversacion-nombre",

                        item.cliente

                    )

                );

                datos.appendChild(

                    crearElemento(

                        "span",

                        "lv-conversacion-preview",

                        item.ultimo_mensaje

                    )

                );

                const meta = crearElemento(

                    "div",

                    "lv-conversacion-meta"

                );

                meta.appendChild(

                    crearElemento(

                        "span",

                        "lv-conversacion-hora",

                        item.hora

                    )

                );

                if (item.no_leidos > 0) {

                    meta.appendChild(

                        crearElemento(

                            "span",

                            "lv-conversacion-pendientes",

                            item.no_leidos

                        )

                    );

                }

                boton.appendChild(avatar);

                boton.appendChild(datos);

                boton.appendChild(meta);

                boton.addEventListener(

                    "click",

                    function () {

                        abrirConversacion(item);

                    }

                );

                lista.appendChild(boton);

            });

            lista.scrollTop = scrollAnterior;

        }


        // ======================================
        // CARGAR CONVERSACIONES
        // ======================================

        async function cargarConversaciones() {

            if (cargandoLista || document.hidden) return;

            cargandoLista = true;

            const consulta = buscar.value.trim();

            try {

                const url = new URL(

                    chat.dataset.urlConversaciones,

                    window.location.origin

                );

                if (consulta) {

                    url.searchParams.set(

                        "q",

                        consulta

                    );

                }

                const datos = await consultarJSON(

                    url.toString()

                );

                if (consulta !== buscar.value.trim()) {

                    return;

                }

                conversaciones = datos.conversaciones;

                pendientes.textContent =
                    datos.total_no_leidos;

                totalConversaciones.textContent =
                    conversaciones.length;

                actualizarContador(

                    contadorMenu,

                    datos.total_no_leidos

                );

                mostrarConversaciones();

            } catch (error) {

                if (!conversaciones.length) {

                    lista.replaceChildren(

                        crearElemento(

                            "div",

                            "lv-admin-chat-vacio",

                            error.message

                        )

                    );

                }

            } finally {

                cargandoLista = false;

                if (consulta !== buscar.value.trim()) {

                    cargarConversaciones();

                }

            }

        }


        // ======================================
        // ABRIR CONVERSACION
        // ======================================

        function abrirConversacion(item) {

            if (enviando) return;

            if (conversacionActiva !== item.id) {

                versionConversacion++;

                conversacionActiva = item.id;

                textarea.value = "";

                ajustarTextarea(textarea);

                historial.replaceChildren();

                delete historial.dataset.firma;

            }

            nombre.textContent = item.cliente;

            inicial.hidden = true;

            conversacion.hidden = false;

            contenedor.classList.add(

                "lv-conversacion-abierta"

            );

            estado.textContent = "";

            mostrarConversaciones();

            cargarMensajesAdmin(true);

        }


        // ======================================
        // CONSULTAR MENSAJES DEL CLIENTE
        // ======================================

        async function cargarMensajesAdmin(
            forzar = false
        ) {

            if (

                !conversacionActiva

                || cargandoMensajes

                || document.hidden

            ) return;

            cargandoMensajes = true;

            const idActual = conversacionActiva;

            const versionActual = versionConversacion;

            try {

                const datos = await consultarJSON(

                    urlConversacion(

                        chat.dataset.urlMensajes,

                        idActual

                    )

                );

                if (

                    versionActual !== versionConversacion

                    || document.hidden

                ) return;

                nombre.textContent = datos.cliente;

                mostrarMensajes(

                    historial,

                    datos.mensajes,

                    true,

                    forzar

                );

                const mensajesPendientes =
                    datos.mensajes.filter(

                        mensaje =>

                            !mensaje.enviado_por_admin

                            && !mensaje.leido

                    );

                if (mensajesPendientes.length) {

                    const ultimoId = Math.max(

                        ...mensajesPendientes.map(

                            mensaje => mensaje.id

                        )

                    );

                    await enviarPOST(

                        urlConversacion(

                            chat.dataset.urlLeer,

                            idActual

                        ),

                        formulario,

                        {

                            ultimo_id: ultimoId

                        }

                    );

                    cargarConversaciones();

                }

                if (
                    versionActual === versionConversacion
                ) {

                    estado.textContent = "";

                }

            } catch (error) {

                if (
                    versionActual === versionConversacion
                ) {

                    estado.textContent = error.message;

                }

            } finally {

                cargandoMensajes = false;

                if (

                    versionActual !== versionConversacion

                    && conversacionActiva

                ) {

                    cargarMensajesAdmin(true);

                }

            }

        }


        // ======================================
        // ENVIAR RESPUESTAS DEL ADMINISTRADOR
        // ======================================

        formulario.addEventListener(

            "submit",

            async function (e) {

                e.preventDefault();

                const contenido =
                    textarea.value.trim();

                if (

                    !contenido

                    || !conversacionActiva

                    || enviando

                ) return;

                enviando = true;

                const idActual = conversacionActiva;

                enviar.disabled = true;

                textarea.readOnly = true;

                regresar.disabled = true;

                mostrarConversaciones();

                estado.textContent = "";

                try {

                    await enviarPOST(

                        urlConversacion(

                            chat.dataset.urlEnviar,

                            idActual

                        ),

                        formulario,

                        {

                            contenido: contenido

                        }

                    );

                    textarea.value = "";

                    ajustarTextarea(textarea);

                    await cargarMensajesAdmin(true);

                    cargarConversaciones();

                } catch (error) {

                    estado.textContent = error.message;

                } finally {

                    enviando = false;

                    enviar.disabled = false;

                    textarea.readOnly = false;

                    regresar.disabled = false;

                    mostrarConversaciones();

                    textarea.focus();

                }

            }

        );


        // ======================================
        // REGRESAR AL LISTADO
        // ======================================

        regresar.addEventListener(

            "click",

            function () {

                if (enviando) return;

                versionConversacion++;

                conversacionActiva = null;

                conversacion.hidden = true;

                inicial.hidden = false;

                textarea.value = "";

                historial.replaceChildren();

                delete historial.dataset.firma;

                contenedor.classList.remove(

                    "lv-conversacion-abierta"

                );

                mostrarConversaciones();

            }

        );


        // ======================================
        // BUSCADOR DE CONVERSACIONES
        // ======================================

        buscar.addEventListener(

            "input",

            function () {

                clearTimeout(temporizadorBusqueda);

                temporizadorBusqueda = setTimeout(

                    cargarConversaciones,

                    350

                );

            }

        );

        configurarTextarea(textarea, formulario);

        cargarConversaciones();


        // ======================================
        // ACTUALIZACION AUTOMATICA
        // ======================================

        setInterval(function () {

            if (document.hidden) return;

            cargarConversaciones();

            if (conversacionActiva) {

                cargarMensajesAdmin();

            }

        }, INTERVALO_CHAT);

        document.addEventListener(

            "visibilitychange",

            function () {

                if (!document.hidden) {

                    cargarConversaciones();

                    if (conversacionActiva) {

                        cargarMensajesAdmin();

                    }

                }

            }

        );

    }


    // ==========================================
    // INICIAR SISTEMA DE MENSAJERIA
    // ==========================================

    iniciarChatCliente();

    iniciarNotificacionesAdmin();

    iniciarChatAdmin();

    console.log(
        "Sistema de mensajería Letra Viva iniciado."
    );

});
