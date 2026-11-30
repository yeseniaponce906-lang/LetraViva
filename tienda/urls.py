from django.urls import path
from . import views


app_name = 'tienda'


urlpatterns = [

    # ==========================================
    # PÁGINAS PRINCIPALES
    # ==========================================

    path('', views.inicio, name='inicio'),

    path('nosotros/', views.nosotros, name='nosotros'),


    # ==========================================
    # USUARIOS
    # ==========================================

    path('registro/', views.registro, name='registro'),

    path('login/', views.iniciar_sesion, name='login'),

    path('logout/', views.cerrar_sesion, name='logout'),

    path('mi-cuenta/', views.perfil, name='perfil'),


    # ==========================================
    # DETALLE DE LIBROS
    # ==========================================

    path(
        'libro/<int:pk>/',
        views.detalle_libro,
        name='detalle_libro'
    ),


    # ==========================================
    # RESEÑAS
    # ==========================================

    path(
        'resenas/',
        views.resenas,
        name='resenas'
    ),

    path(
        'libro/<int:pk>/resena/',
        views.crear_resena,
        name='crear_resena'
    ),

    path(
        'resenas/editar/<int:pk>/',
        views.editar_resena,
        name='editar_resena'
    ),

    path(
        'resenas/eliminar/<int:pk>/',
        views.eliminar_resena,
        name='eliminar_resena'
    ),


    # ==========================================
    # CARRITO
    # ==========================================

    path(
        'carrito/',
        views.carrito,
        name='carrito'
    ),

    path(
        'carrito/agregar/<int:pk>/',
        views.agregar_carrito,
        name='agregar_carrito'
    ),

    path(
        'carrito/actualizar/<int:pk>/',
        views.actualizar_carrito,
        name='actualizar_carrito'
    ),

    path(
        'carrito/eliminar/<int:pk>/',
        views.eliminar_carrito,
        name='eliminar_carrito'
    ),

    path(
        'carrito/vaciar/',
        views.vaciar_carrito,
        name='vaciar_carrito'
    ),


    # ==========================================
    # COMPRAS Y PEDIDOS
    # ==========================================

    path(
        'checkout/',
        views.checkout,
        name='checkout'
    ),

    path(
        'pedido-exitoso/<int:pk>/',
        views.pedido_exitoso,
        name='pedido_exitoso'
    ),

    path(
        'mis-pedidos/',
        views.mis_pedidos,
        name='mis_pedidos'
    ),

    path(
        'pedido/<int:pk>/',
        views.detalle_pedido,
        name='detalle_pedido'
    ),


    # ==========================================
    # PANEL ADMINISTRATIVO
    # ==========================================

    path(
        'panel/',
        views.panel_admin,
        name='panel_admin'
    ),


    # ==========================================
    # CRUD DE LIBROS
    # ==========================================

    path(
        'panel/libros/',
        views.admin_libros,
        name='admin_libros'
    ),

    path(
        'panel/libros/agregar/',
        views.admin_libro_agregar,
        name='admin_libro_agregar'
    ),

    path(
        'panel/libros/editar/<int:pk>/',
        views.admin_libro_editar,
        name='admin_libro_editar'
    ),

    path(
        'panel/libros/eliminar/<int:pk>/',
        views.admin_libro_eliminar,
        name='admin_libro_eliminar'
    ),


    # ==========================================
    # CRUD DE CATEGORÍAS
    # ==========================================

    path(
        'panel/categorias/',
        views.admin_categorias,
        name='admin_categorias'
    ),

    path(
        'panel/categorias/agregar/',
        views.admin_categoria_agregar,
        name='admin_categoria_agregar'
    ),

    path(
        'panel/categorias/editar/<int:pk>/',
        views.admin_categoria_editar,
        name='admin_categoria_editar'
    ),

    path(
        'panel/categorias/eliminar/<int:pk>/',
        views.admin_categoria_eliminar,
        name='admin_categoria_eliminar'
    ),


    # ==========================================
    # ADMINISTRACIÓN DE RESEÑAS
    # ==========================================

    path(
        'panel/resenas/',
        views.admin_resenas,
        name='admin_resenas'
    ),

    path(
        'panel/resenas/visibilidad/<int:pk>/',
        views.admin_resena_visibilidad,
        name='admin_resena_visibilidad'
    ),

    path(
        'panel/resenas/eliminar/<int:pk>/',
        views.admin_resena_eliminar,
        name='admin_resena_eliminar'
    ),


    # ==========================================
    # ADMINISTRACIÓN DE PEDIDOS
    # ==========================================

    path(
        'panel/pedidos/',
        views.admin_pedidos,
        name='admin_pedidos'
    ),

    path(
        'panel/pedidos/estado/<int:pk>/',
        views.admin_pedido_estado,
        name='admin_pedido_estado'
    ),


    # ==========================================
    # FAVORITOS Y RESEÑAS PERSONALES
    # ==========================================

    path(
        'favoritos/',
        views.favoritos,
        name='favoritos'
    ),

    path(
        'favoritos/agregar/<int:pk>/',
        views.agregar_favorito,
        name='agregar_favorito'
    ),

    path(
        'favoritos/eliminar/<int:pk>/',
        views.eliminar_favorito,
        name='eliminar_favorito'
    ),

    path(
        'mis-resenas/',
        views.mis_resenas,
        name='mis_resenas'
    ),


    # ==========================================
    # ADMINISTRACIÓN DE USUARIOS
    # ==========================================

    path(
        'panel/usuarios/',
        views.admin_usuarios,
        name='admin_usuarios'
    ),

    path(
        'panel/usuarios/editar/<int:pk>/',
        views.admin_usuario_editar,
        name='admin_usuario_editar'
    ),

    path(
        'panel/usuarios/estado/<int:pk>/',
        views.admin_usuario_estado,
        name='admin_usuario_estado'
    ),

    path(
        'panel/usuarios/detalle/<int:pk>/',
        views.admin_usuario_detalle,
        name='admin_usuario_detalle'
    ),


    # ==========================================
    # CHAT DEL CLIENTE
    # ==========================================

    path(
        'chat/mensajes/',
        views.chat_cliente_mensajes,
        name='chat_cliente_mensajes'
    ),

    path(
        'chat/enviar/',
        views.chat_cliente_enviar,
        name='chat_cliente_enviar'
    ),

    path(
        'chat/leer/',
        views.chat_cliente_leer,
        name='chat_cliente_leer'
    ),


    # ==========================================
    # CHAT DEL ADMINISTRADOR
    # ==========================================

    path(
        'panel/mensajes/',
        views.admin_mensajes,
        name='admin_mensajes'
    ),

    path(
        'panel/chat/conversaciones/',
        views.admin_chat_conversaciones,
        name='admin_chat_conversaciones'
    ),

    path(
        'panel/chat/<int:pk>/mensajes/',
        views.admin_chat_mensajes,
        name='admin_chat_mensajes'
    ),

    path(
        'panel/chat/<int:pk>/enviar/',
        views.admin_chat_enviar,
        name='admin_chat_enviar'
    ),

    path(
        'panel/chat/<int:pk>/leer/',
        views.admin_chat_leer,
        name='admin_chat_leer'
    ),


    # ==========================================
    # NOTIFICACIONES DE MENSAJERÍA
    # ==========================================

    path(
        'chat/no-leidos/',
        views.chat_no_leidos,
        name='chat_no_leidos'
    ),

]
