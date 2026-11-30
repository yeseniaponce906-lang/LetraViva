from django.shortcuts import (
    render,
    redirect,
    get_object_or_404
)

from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.contrib.auth.models import User

from django.http import HttpResponseForbidden
from django.views.decorators.http import require_POST
from django.db.models import Q
from django.db.models.deletion import ProtectedError

from functools import wraps

from .forms import RegistroForm, LoginForm, LibroForm
from .models import Libro, Categoria


# ==========================================
# PROTECCIÓN DEL ADMINISTRADOR
# ==========================================

def administrador_requerido(funcion):

    @login_required
    @wraps(funcion)
    def verificar(request, *args, **kwargs):

        if not request.user.is_staff:

            return HttpResponseForbidden(
                'No tienes permisos para acceder a esta sección.'
            )

        return funcion(request, *args, **kwargs)

    return verificar


# ==========================================
# PÁGINA PRINCIPAL
# ==========================================

def inicio(request):

    # LIBROS DISPONIBLES EN LA TIENDA

    libros = Libro.objects.select_related(
        'categoria'
    ).filter(
        disponible=True,
        categoria__activa=True
    )

    categorias = Categoria.objects.filter(
        activa=True
    )

    # BUSCADOR Y FILTROS

    busqueda = request.GET.get('q', '').strip()

    categoria = request.GET.get('categoria', '')

    condicion = request.GET.getlist('condicion')

    formato = request.GET.getlist('formato')

    if busqueda:

        libros = libros.filter(
            Q(titulo__icontains=busqueda)
            | Q(autor__icontains=busqueda)
            | Q(categoria__nombre__icontains=busqueda)
            | Q(editorial__icontains=busqueda)
            | Q(isbn__icontains=busqueda)
        )

    if categoria:

        libros = libros.filter(
            categoria__slug=categoria
        )

    if condicion:

        libros = libros.filter(
            condicion__in=condicion
        )

    if formato:

        libros = libros.filter(
            formato__in=formato
        )

    # CLASIFICACIÓN AUTOMÁTICA

    mas_vendidos = libros.filter(
        ventas__gt=0
    ).order_by('-ventas', '-fecha_creacion')[:12]

    destacados = libros.filter(
        destacado=True
    ).order_by('-fecha_creacion')[:12]

    envio_rapido = libros.filter(
        envio_rapido=True,
        existencias__gt=0
    )[:12]

    importados = libros.filter(
        importado=True
    ).order_by('-ventas', '-fecha_creacion')[:12]

    novedades = libros.filter(
        novedad=True
    )[:12]

    ofertas = libros.filter(
        descuento__gt=0
    )[:12]

    contexto = {

        'libros': libros,

        'categorias': categorias,

        'mas_vendidos': mas_vendidos,

        'destacados': destacados,

        'envio_rapido': envio_rapido,

        'importados': importados,

        'novedades': novedades,

        'ofertas': ofertas,

        'busqueda': busqueda,

        'categoria_seleccionada': categoria,

        'condiciones_seleccionadas': condicion,

        'formatos_seleccionados': formato,

        'total_libros': libros.count(),

        'hay_filtros': bool(
            busqueda or categoria or condicion or formato
        ),

    }

    return render(
        request,
        'tienda/inicio.html',
        contexto
    )


# ==========================================
# NOSOTROS
# ==========================================

def nosotros(request):

    return render(request, 'tienda/nosotros.html')


# ==========================================
# REGISTRO DE CLIENTES
# ==========================================

def registro(request):

    if request.user.is_authenticated:

        return redirect('tienda:perfil')

    if request.method == 'POST':

        form = RegistroForm(request.POST)

        if form.is_valid():

            usuario = form.save(commit=False)

            usuario.is_staff = False
            usuario.is_superuser = False

            usuario.save()

            login(request, usuario)

            messages.success(
                request,
                '¡Bienvenido a Librería Letra Viva!'
            )

            return redirect('tienda:perfil')

    else:

        form = RegistroForm()

    return render(
        request,
        'tienda/registro.html',
        {'form': form}
    )


# ==========================================
# INICIO DE SESIÓN
# ==========================================

def iniciar_sesion(request):

    if request.user.is_authenticated:

        if request.user.is_staff:

            return redirect('tienda:panel_admin')

        return redirect('tienda:perfil')

    if request.method == 'POST':

        form = LoginForm(
            request,
            data=request.POST
        )

        if form.is_valid():

            usuario = form.get_user()

            login(request, usuario)

            messages.success(
                request,
                f'¡Bienvenido, {usuario.first_name or usuario.username}!'
            )

            if usuario.is_staff:

                return redirect('tienda:panel_admin')

            return redirect('tienda:perfil')

    else:

        form = LoginForm(request)

    return render(
        request,
        'tienda/login.html',
        {'form': form}
    )


# ==========================================
# CERRAR SESIÓN
# ==========================================

@login_required
@require_POST
def cerrar_sesion(request):

    logout(request)

    messages.success(
        request,
        'Tu sesión se ha cerrado correctamente.'
    )

    return redirect('tienda:inicio')


# ==========================================
# PERFIL DEL CLIENTE
# ==========================================

@login_required
def perfil(request):

    if request.user.is_staff:

        return redirect('tienda:panel_admin')

    return render(request, 'tienda/perfil.html')


# ==========================================
# PANEL ADMINISTRATIVO
# ==========================================

@administrador_requerido
def panel_admin(request):

    contexto = {

        'total_libros': Libro.objects.count(),

        'total_categorias': Categoria.objects.count(),

        'total_clientes': User.objects.filter(
            is_staff=False
        ).count(),

        'libros_disponibles': Libro.objects.filter(
            disponible=True,
            existencias__gt=0
        ).count(),

        'seccion_activa': 'dashboard',

    }

    return render(
        request,
        'tienda/panel_admin.html',
        contexto
    )


# ==========================================
# CRUD - CONSULTAR LIBROS
# ==========================================

@administrador_requerido
def admin_libros(request):

    libros = Libro.objects.select_related(
        'categoria'
    ).all()

    categorias = Categoria.objects.all()

    busqueda = request.GET.get('q', '').strip()

    categoria = request.GET.get('categoria', '')

    estado = request.GET.get('estado', '')

    if busqueda:

        libros = libros.filter(

            Q(titulo__icontains=busqueda)
            | Q(autor__icontains=busqueda)
            | Q(editorial__icontains=busqueda)
            | Q(isbn__icontains=busqueda)

        )

    if categoria:

        libros = libros.filter(
            categoria__slug=categoria
        )

    if estado == 'disponible':

        libros = libros.filter(
            disponible=True,
            existencias__gt=0
        )

    elif estado == 'agotado':

        libros = libros.filter(existencias=0)

    elif estado == 'inactivo':

        libros = libros.filter(disponible=False)

    contexto = {

        'libros': libros,

        'categorias': categorias,

        'busqueda': busqueda,

        'categoria_seleccionada': categoria,

        'estado_seleccionado': estado,

        'total_resultados': libros.count(),

        'seccion_activa': 'libros',

    }

    return render(
        request,
        'tienda/admin_libros.html',
        contexto
    )


# ==========================================
# CRUD - AGREGAR LIBRO
# ==========================================

@administrador_requerido
def admin_libro_agregar(request):

    if request.method == 'POST':

        form = LibroForm(
            request.POST,
            request.FILES
        )

        if form.is_valid():

            libro = form.save()

            messages.success(
                request,
                f'El libro "{libro.titulo}" se agregó correctamente.'
            )

            return redirect('tienda:admin_libros')

    else:

        form = LibroForm()

    contexto = {

        'form': form,

        'titulo_pagina': 'Agregar nuevo libro',

        'texto_boton': 'Guardar libro',

        'seccion_activa': 'libros',

    }

    return render(
        request,
        'tienda/admin_libro_form.html',
        contexto
    )


# ==========================================
# CRUD - EDITAR LIBRO
# ==========================================

@administrador_requerido
def admin_libro_editar(request, pk):

    libro = get_object_or_404(Libro, pk=pk)

    if request.method == 'POST':

        form = LibroForm(
            request.POST,
            request.FILES,
            instance=libro
        )

        if form.is_valid():

            libro = form.save()

            messages.success(
                request,
                f'El libro "{libro.titulo}" se actualizó correctamente.'
            )

            return redirect('tienda:admin_libros')

    else:

        form = LibroForm(instance=libro)

    contexto = {

        'form': form,

        'libro': libro,

        'titulo_pagina': 'Editar libro',

        'texto_boton': 'Guardar cambios',

        'seccion_activa': 'libros',

    }

    return render(
        request,
        'tienda/admin_libro_form.html',
        contexto
    )


# ==========================================
# CRUD - ELIMINAR LIBRO
# ==========================================

@administrador_requerido
def admin_libro_eliminar(request, pk):

    libro = get_object_or_404(Libro, pk=pk)

    if request.method == 'POST':

        titulo = libro.titulo

        try:

            libro.delete()

            messages.success(
                request,
                f'El libro "{titulo}" se eliminó correctamente.'
            )

        except ProtectedError:

            messages.error(
                request,
                'No se puede eliminar este libro porque tiene registros relacionados.'
            )

        return redirect('tienda:admin_libros')

    contexto = {

        'libro': libro,

        'seccion_activa': 'libros',

    }

    return render(
        request,
        'tienda/admin_libro_eliminar.html',
        contexto
    )


# ==========================================
# CRUD DE CATEGORÍAS
# ==========================================

from .forms import CategoriaForm
from django.db.models import Count


# ==========================================
# CONSULTAR CATEGORÍAS
# ==========================================

@administrador_requerido
def admin_categorias(request):

    categorias = Categoria.objects.annotate(
        total_libros=Count('libros')
    ).order_by('nombre')

    busqueda = request.GET.get('q', '').strip()

    estado = request.GET.get('estado', '')

    if busqueda:

        categorias = categorias.filter(

            Q(nombre__icontains=busqueda)
            | Q(descripcion__icontains=busqueda)

        )

    if estado == 'activa':

        categorias = categorias.filter(activa=True)

    elif estado == 'inactiva':

        categorias = categorias.filter(activa=False)

    contexto = {

        'categorias': categorias,

        'busqueda': busqueda,

        'estado_seleccionado': estado,

        'total_resultados': categorias.count(),

        'seccion_activa': 'categorias',

    }

    return render(
        request,
        'tienda/admin_categorias.html',
        contexto
    )


# ==========================================
# AGREGAR CATEGORÍA
# ==========================================

@administrador_requerido
def admin_categoria_agregar(request):

    if request.method == 'POST':

        form = CategoriaForm(request.POST)

        if form.is_valid():

            categoria = form.save()

            messages.success(
                request,
                f'La categoría "{categoria.nombre}" se agregó correctamente.'
            )

            return redirect('tienda:admin_categorias')

    else:

        form = CategoriaForm()

    contexto = {

        'form': form,

        'titulo_pagina': 'Agregar categoría',

        'texto_boton': 'Guardar categoría',

        'seccion_activa': 'categorias',

    }

    return render(
        request,
        'tienda/admin_categoria_form.html',
        contexto
    )


# ==========================================
# EDITAR CATEGORÍA
# ==========================================

@administrador_requerido
def admin_categoria_editar(request, pk):

    categoria = get_object_or_404(
        Categoria,
        pk=pk
    )

    if request.method == 'POST':

        form = CategoriaForm(
            request.POST,
            instance=categoria
        )

        if form.is_valid():

            categoria = form.save()

            messages.success(
                request,
                f'La categoría "{categoria.nombre}" se actualizó correctamente.'
            )

            return redirect('tienda:admin_categorias')

    else:

        form = CategoriaForm(instance=categoria)

    contexto = {

        'form': form,

        'categoria': categoria,

        'titulo_pagina': 'Editar categoría',

        'texto_boton': 'Guardar cambios',

        'seccion_activa': 'categorias',

    }

    return render(
        request,
        'tienda/admin_categoria_form.html',
        contexto
    )


# ==========================================
# ELIMINAR CATEGORÍA
# ==========================================

@administrador_requerido
def admin_categoria_eliminar(request, pk):

    categoria = get_object_or_404(
        Categoria,
        pk=pk
    )

    if request.method == 'POST':

        nombre = categoria.nombre

        try:

            categoria.delete()

            messages.success(
                request,
                f'La categoría "{nombre}" se eliminó correctamente.'
            )

        except ProtectedError:

            messages.error(
                request,
                'No puedes eliminar esta categoría porque contiene libros registrados.'
            )

        return redirect('tienda:admin_categorias')

    contexto = {

        'categoria': categoria,

        'total_libros': categoria.libros.count(),

        'seccion_activa': 'categorias',

    }

    return render(
        request,
        'tienda/admin_categoria_eliminar.html',
        contexto
    )


# ==========================================
# SISTEMA DE LIBROS Y RESEÑAS
# ==========================================

from django.db.models import Avg, Count
from django.db import IntegrityError, transaction

from .models import Resena
from .forms import ResenaForm


# ==========================================
# LIBROS VISIBLES EN LA TIENDA
# ==========================================

def obtener_libros_publicos():

    return Libro.objects.filter(

        disponible=True,

        categoria__activa=True

    ).select_related('categoria')


# ==========================================
# DETALLE INDIVIDUAL DEL LIBRO
# ==========================================

def detalle_libro(request, pk):

    libro = get_object_or_404(
        obtener_libros_publicos(),
        pk=pk
    )

    resenas = libro.resenas.filter(
        visible=True
    ).select_related('usuario')

    estadisticas = resenas.aggregate(

        promedio=Avg('calificacion'),

        total=Count('id')

    )

    mi_resena = None

    if request.user.is_authenticated:

        mi_resena = libro.resenas.filter(
            usuario=request.user
        ).first()

    relacionados = obtener_libros_publicos().filter(

        categoria=libro.categoria

    ).exclude(

        pk=libro.pk

    )[:4]

    contexto = {

        'libro': libro,

        'resenas': resenas,

        'promedio': estadisticas['promedio'] or 0,

        'total_resenas': estadisticas['total'],

        'mi_resena': mi_resena,

        'relacionados': relacionados,

        'estrellas': range(1, 6),

    }

    return render(

        request,

        'tienda/detalle_libro.html',

        contexto

    )


# ==========================================
# PÁGINA GENERAL DE RESEÑAS
# ==========================================

def resenas(request):

    opiniones = Resena.objects.filter(

        visible=True,

        libro__disponible=True,

        libro__categoria__activa=True

    ).select_related(

        'usuario',

        'libro',

        'libro__categoria'

    )

    busqueda = request.GET.get('q', '').strip()

    calificacion = request.GET.get(
        'calificacion', ''
    )

    if busqueda:

        opiniones = opiniones.filter(

            Q(libro__titulo__icontains=busqueda)
            | Q(libro__autor__icontains=busqueda)
            | Q(comentario__icontains=busqueda)

        )

    if calificacion in ['1', '2', '3', '4', '5']:

        opiniones = opiniones.filter(
            calificacion=int(calificacion)
        )

    contexto = {

        'resenas': opiniones,

        'busqueda': busqueda,

        'calificacion_seleccionada': calificacion,

        'total_resenas': opiniones.count(),

        'estrellas': range(1, 6),

    }

    return render(

        request,

        'tienda/resenas.html',

        contexto

    )


# ==========================================
# PUBLICAR RESEÑA
# ==========================================

@login_required
def crear_resena(request, pk):

    if request.user.is_staff:

        return HttpResponseForbidden(
            'Los administradores no pueden publicar reseñas.'
        )

    libro = get_object_or_404(

        obtener_libros_publicos(),

        pk=pk

    )

    existente = Resena.objects.filter(

        usuario=request.user,

        libro=libro

    ).first()

    if existente:

        messages.warning(
            request,
            'Ya tienes una reseña para este libro.'
        )

        return redirect(
            'tienda:editar_resena',
            pk=existente.pk
        )

    if request.method == 'POST':

        form = ResenaForm(request.POST)

        if form.is_valid():

            resena = form.save(commit=False)

            resena.usuario = request.user

            resena.libro = libro

            try:

                with transaction.atomic():

                    resena.save()

            except IntegrityError:

                messages.warning(
                    request,
                    'Ya existe una reseña para este libro.'
                )

                return redirect(
                    'tienda:detalle_libro',
                    pk=libro.pk
                )

            messages.success(

                request,

                'Tu reseña se publicó correctamente.'

            )

            return redirect(

                'tienda:detalle_libro',

                pk=libro.pk

            )

    else:

        form = ResenaForm()

    return render(

        request,

        'tienda/resena_form.html',

        {

            'form': form,

            'libro': libro,

            'titulo_pagina': 'Escribir reseña',

            'texto_boton': 'Publicar reseña',

        }

    )


# ==========================================
# EDITAR RESEÑA
# ==========================================

@login_required
def editar_resena(request, pk):

    if request.user.is_staff:

        return HttpResponseForbidden(
            'Los administradores no pueden editar opiniones de clientes.'
        )

    resena = get_object_or_404(

        Resena,

        pk=pk,

        usuario=request.user

    )

    if request.method == 'POST':

        form = ResenaForm(

            request.POST,

            instance=resena

        )

        if form.is_valid():

            form.save()

            messages.success(

                request,

                'Tu reseña se actualizó correctamente.'

            )

            return redirect(

                'tienda:resenas'

            )

    else:

        form = ResenaForm(instance=resena)

    return render(

        request,

        'tienda/resena_form.html',

        {

            'form': form,

            'libro': resena.libro,

            'titulo_pagina': 'Editar mi reseña',

            'texto_boton': 'Guardar cambios',

        }

    )


# ==========================================
# ELIMINAR RESEÑA DEL CLIENTE
# ==========================================

@login_required
def eliminar_resena(request, pk):

    if request.user.is_staff:

        return HttpResponseForbidden(
            'Utiliza el panel de moderación.'
        )

    resena = get_object_or_404(

        Resena,

        pk=pk,

        usuario=request.user

    )

    if request.method == 'POST':

        resena.delete()

        messages.success(

            request,

            'Tu reseña se eliminó correctamente.'

        )

        return redirect('tienda:resenas')

    return render(

        request,

        'tienda/resena_eliminar.html',

        {

            'resena': resena,

            'es_admin': False,

        }

    )


# ==========================================
# ADMINISTRACIÓN DE RESEÑAS
# ==========================================

@administrador_requerido
def admin_resenas(request):

    opiniones = Resena.objects.select_related(

        'usuario',

        'libro'

    ).all()

    busqueda = request.GET.get('q', '').strip()

    estado = request.GET.get('estado', '')

    if busqueda:

        opiniones = opiniones.filter(

            Q(libro__titulo__icontains=busqueda)
            | Q(usuario__username__icontains=busqueda)
            | Q(comentario__icontains=busqueda)

        )

    if estado == 'visible':

        opiniones = opiniones.filter(visible=True)

    elif estado == 'oculta':

        opiniones = opiniones.filter(visible=False)

    return render(

        request,

        'tienda/admin_resenas.html',

        {

            'resenas': opiniones,

            'busqueda': busqueda,

            'estado_seleccionado': estado,

            'total_resenas': opiniones.count(),

            'seccion_activa': 'resenas',

        }

    )


# ==========================================
# OCULTAR O MOSTRAR RESEÑA
# ==========================================

@administrador_requerido
@require_POST
def admin_resena_visibilidad(request, pk):

    resena = get_object_or_404(
        Resena,
        pk=pk
    )

    resena.visible = not resena.visible

    resena.save(
        update_fields=['visible']
    )

    messages.success(

        request,

        'La visibilidad de la reseña se actualizó.'

    )

    return redirect('tienda:admin_resenas')


# ==========================================
# ELIMINAR RESEÑA COMO ADMINISTRADOR
# ==========================================

@administrador_requerido
def admin_resena_eliminar(request, pk):

    resena = get_object_or_404(
        Resena,
        pk=pk
    )

    if request.method == 'POST':

        resena.delete()

        messages.success(

            request,

            'La reseña se eliminó correctamente.'

        )

        return redirect('tienda:admin_resenas')

    return render(

        request,

        'tienda/resena_eliminar.html',

        {

            'resena': resena,

            'es_admin': True,

        }

    )


# ==========================================
# SISTEMA DEL CARRITO DE COMPRAS
# ==========================================

from decimal import Decimal
from django.db.models import Sum

from .models import CarritoItem


# ==========================================
# PROTECCIÓN PARA CLIENTES
# ==========================================

def cliente_requerido(funcion):

    @login_required
    @wraps(funcion)
    def verificar(request, *args, **kwargs):

        if request.user.is_staff:

            return HttpResponseForbidden(
                'Los administradores no pueden realizar compras.'
            )

        return funcion(request, *args, **kwargs)

    return verificar


# ==========================================
# CONSULTAR CARRITO
# ==========================================

@cliente_requerido
def carrito(request):

    items = list(

        CarritoItem.objects.filter(
            usuario=request.user
        ).select_related(
            'libro',
            'libro__categoria'
        )

    )

    cantidad_total = sum(
        item.cantidad for item in items
    )

    subtotal_original = sum(
        (item.subtotal_original for item in items),
        Decimal('0.00')
    )

    total = sum(
        (item.subtotal for item in items),
        Decimal('0.00')
    )

    ahorro = subtotal_original - total

    compra_permitida = bool(items) and all(
        item.disponible_para_compra
        for item in items
    )

    contexto = {

        'items': items,

        'cantidad_total': cantidad_total,

        'subtotal_original': subtotal_original,

        'total': total,

        'ahorro': ahorro,

        'compra_permitida': compra_permitida,

    }

    return render(
        request,
        'tienda/carrito.html',
        contexto
    )


# ==========================================
# AGREGAR LIBRO AL CARRITO
# ==========================================

@cliente_requerido
@require_POST
def agregar_carrito(request, pk):

    libro = get_object_or_404(

        Libro,

        pk=pk,

        disponible=True,

        categoria__activa=True

    )

    try:

        cantidad = int(
            request.POST.get('cantidad', 1)
        )

    except (ValueError, TypeError):

        messages.error(
            request,
            'La cantidad ingresada no es válida.'
        )

        return redirect('tienda:carrito')

    if cantidad < 1:

        messages.error(
            request,
            'Selecciona una cantidad válida.'
        )

        return redirect('tienda:carrito')

    if libro.existencias < cantidad:

        messages.error(
            request,
            'No hay suficientes unidades disponibles.'
        )

        return redirect('tienda:carrito')

    with transaction.atomic():

        item, creado = CarritoItem.objects.get_or_create(

            usuario=request.user,

            libro=libro,

            defaults={
                'cantidad': cantidad
            }

        )

        if not creado:

            nueva_cantidad = item.cantidad + cantidad

            if nueva_cantidad > libro.existencias:

                messages.warning(
                    request,
                    'No puedes superar las existencias disponibles.'
                )

                return redirect('tienda:carrito')

            item.cantidad = nueva_cantidad

            item.save()

    messages.success(

        request,

        f'"{libro.titulo}" se agregó correctamente al carrito.'

    )

    return redirect('tienda:carrito')


# ==========================================
# ACTUALIZAR CANTIDAD
# ==========================================

@cliente_requerido
@require_POST
def actualizar_carrito(request, pk):

    item = get_object_or_404(

        CarritoItem.objects.select_related(
            'libro',
            'libro__categoria'
        ),

        pk=pk,

        usuario=request.user

    )

    try:

        cantidad = int(
            request.POST.get('cantidad', 1)
        )

    except (ValueError, TypeError):

        messages.error(
            request,
            'La cantidad ingresada no es válida.'
        )

        return redirect('tienda:carrito')

    if cantidad < 1:

        messages.error(
            request,
            'La cantidad debe ser mayor a cero.'
        )

        return redirect('tienda:carrito')

    if not item.libro.disponible or not item.libro.categoria.activa:

        messages.error(
            request,
            'Este libro ya no está disponible.'
        )

        return redirect('tienda:carrito')

    if cantidad > item.libro.existencias:

        messages.warning(

            request,

            f'Solamente hay {item.libro.existencias} unidades disponibles.'

        )

        return redirect('tienda:carrito')

    item.cantidad = cantidad

    item.save()

    messages.success(
        request,
        'La cantidad se actualizó correctamente.'
    )

    return redirect('tienda:carrito')


# ==========================================
# ELIMINAR LIBRO DEL CARRITO
# ==========================================

@cliente_requerido
@require_POST
def eliminar_carrito(request, pk):

    item = get_object_or_404(

        CarritoItem,

        pk=pk,

        usuario=request.user

    )

    titulo = item.libro.titulo

    item.delete()

    messages.success(

        request,

        f'"{titulo}" se eliminó del carrito.'

    )

    return redirect('tienda:carrito')


# ==========================================
# VACIAR CARRITO
# ==========================================

@cliente_requerido
@require_POST
def vaciar_carrito(request):

    CarritoItem.objects.filter(

        usuario=request.user

    ).delete()

    messages.success(

        request,

        'Tu carrito se vació correctamente.'

    )

    return redirect('tienda:carrito')


# ==========================================
# SISTEMA DE PEDIDOS Y COMPRAS
# ==========================================

from decimal import Decimal

from django.db import transaction, OperationalError
from django.db.models import F
from django.urls import reverse

from .models import Pedido, DetallePedido
from .forms import CheckoutForm


# ==========================================
# CONFIGURACIÓN DEL ENVÍO
# ==========================================

COSTO_ENVIO = Decimal('0.00')


class CompraError(Exception):

    pass


# ==========================================
# FINALIZAR COMPRA
# ==========================================

@cliente_requerido
def checkout(request):

    items = list(
        CarritoItem.objects.filter(
            usuario=request.user
        ).select_related(
            'libro',
            'libro__categoria'
        )
    )

    if not items:

        messages.warning(
            request,
            'Tu carrito está vacío.'
        )

        return redirect('tienda:carrito')

    if not all(
        item.disponible_para_compra for item in items
    ):

        messages.error(
            request,
            'Revisa las existencias de los productos.'
        )

        return redirect('tienda:carrito')

    subtotal_original = sum(
        (item.subtotal_original for item in items),
        Decimal('0.00')
    )

    subtotal_final = sum(
        (item.subtotal for item in items),
        Decimal('0.00')
    )

    descuento = subtotal_original - subtotal_final

    total = subtotal_final + COSTO_ENVIO

    if request.method == 'POST':

        form = CheckoutForm(request.POST)

        if form.is_valid():

            try:

                with transaction.atomic():

                    # Recuperar nuevamente el carrito.

                    items_actuales = list(
                        CarritoItem.objects.filter(
                            usuario=request.user
                        ).select_related(
                            'libro',
                            'libro__categoria'
                        )
                    )

                    if not items_actuales:

                        raise CompraError(
                            'Tu carrito está vacío.'
                        )

                    # Calcular nuevamente los precios.

                    subtotal_original = sum(
                        (
                            item.subtotal_original
                            for item in items_actuales
                        ),
                        Decimal('0.00')
                    )

                    subtotal_final = sum(
                        (
                            item.subtotal
                            for item in items_actuales
                        ),
                        Decimal('0.00')
                    )

                    descuento = (
                        subtotal_original - subtotal_final
                    )

                    total = subtotal_final + COSTO_ENVIO

                    # Crear el pedido.

                    pedido = form.save(commit=False)

                    pedido.usuario = request.user

                    pedido.subtotal = subtotal_original

                    pedido.descuento = descuento

                    pedido.costo_envio = COSTO_ENVIO

                    pedido.total = total

                    pedido.estado = 'pendiente'

                    pedido.save()

                    # Registrar los libros comprados.

                    for item in items_actuales:

                        libro = item.libro

                        cantidad = item.cantidad

                        # Validar y descontar existencias
                        # directamente en la base de datos.

                        actualizados = Libro.objects.filter(

                            pk=libro.pk,

                            disponible=True,

                            categoria__activa=True,

                            existencias__gte=cantidad

                        ).update(

                            existencias=F('existencias') - cantidad,

                            ventas=F('ventas') + cantidad

                        )

                        if actualizados != 1:

                            raise CompraError(
                                f'No hay suficientes existencias de "{libro.titulo}".'
                            )

                        DetallePedido.objects.create(

                            pedido=pedido,

                            libro=libro,

                            titulo=libro.titulo,

                            autor=libro.autor,

                            cantidad=cantidad,

                            precio_original=libro.precio,

                            precio_unitario=item.precio_unitario,

                            subtotal=item.subtotal

                        )

                    # Vaciar el carrito después de registrar
                    # correctamente todos los productos.

                    CarritoItem.objects.filter(
                        usuario=request.user
                    ).delete()

            except CompraError as error:

                messages.error(
                    request,
                    str(error)
                )

                return redirect('tienda:carrito')

            except OperationalError:

                messages.error(
                    request,
                    'No se pudo completar el pedido. Revisa tu carrito e inténtalo nuevamente.'
                )

                return redirect('tienda:carrito')

            messages.success(

                request,

                '¡Tu pedido se registró correctamente!'

            )

            return redirect(
                'tienda:pedido_exitoso',
                pk=pedido.pk
            )

    else:

        form = CheckoutForm(

            initial={

                'nombre_completo':
                    request.user.get_full_name(),

                'email':
                    request.user.email,

                'metodo_pago':
                    'contra_entrega',

            }

        )

    return render(

        request,

        'tienda/checkout.html',

        {

            'form': form,

            'items': items,

            'subtotal_original': subtotal_original,

            'descuento': descuento,

            'costo_envio': COSTO_ENVIO,

            'total': total,

        }

    )


# ==========================================
# PEDIDO REGISTRADO CORRECTAMENTE
# ==========================================

@cliente_requerido
def pedido_exitoso(request, pk):

    pedido = get_object_or_404(

        Pedido,

        pk=pk,

        usuario=request.user

    )

    return render(

        request,

        'tienda/pedido_exitoso.html',

        {'pedido': pedido}

    )


# ==========================================
# HISTORIAL DE COMPRAS
# ==========================================

@cliente_requerido
def mis_pedidos(request):

    pedidos = Pedido.objects.filter(

        usuario=request.user

    ).prefetch_related('detalles')

    return render(

        request,

        'tienda/mis_pedidos.html',

        {'pedidos': pedidos}

    )


# ==========================================
# DETALLE DE UN PEDIDO
# ==========================================

@login_required
def detalle_pedido(request, pk):

    pedidos = Pedido.objects.prefetch_related(
        'detalles',
        'detalles__libro'
    )

    if not request.user.is_staff:

        pedidos = pedidos.filter(
            usuario=request.user
        )

    pedido = get_object_or_404(
        pedidos,
        pk=pk
    )

    return render(

        request,

        'tienda/detalle_pedido.html',

        {'pedido': pedido}

    )


# ==========================================
# TRANSICIONES PERMITIDAS DE PEDIDOS
# ==========================================

TRANSICIONES_PEDIDO = {

    'pendiente': [
        'confirmado',
        'cancelado'
    ],

    'confirmado': [
        'preparacion',
        'cancelado'
    ],

    'preparacion': [
        'enviado',
        'cancelado'
    ],

    'enviado': [
        'entregado'
    ],

    'entregado': [],

    'cancelado': [],

}


# ==========================================
# ADMINISTRACIÓN DE PEDIDOS
# ==========================================

@administrador_requerido
def admin_pedidos(request):

    pedidos = Pedido.objects.select_related(
        'usuario'
    ).prefetch_related('detalles')

    busqueda = request.GET.get('q', '').strip()

    estado = request.GET.get('estado', '')

    if busqueda:

        pedidos = pedidos.filter(

            Q(numero_pedido__icontains=busqueda)

            | Q(nombre_completo__icontains=busqueda)

            | Q(usuario__username__icontains=busqueda)

        )

    if estado in dict(Pedido.ESTADOS):

        pedidos = pedidos.filter(
            estado=estado
        )

    opciones = dict(Pedido.ESTADOS)

    for pedido in pedidos:

        pedido.estados_permitidos = [

            (valor, opciones[valor])

            for valor in TRANSICIONES_PEDIDO.get(
                pedido.estado, []
            )

        ]

    return render(

        request,

        'tienda/admin_pedidos.html',

        {

            'pedidos': pedidos,

            'busqueda': busqueda,

            'estados': Pedido.ESTADOS,

            'estado_seleccionado': estado,

            'seccion_activa': 'pedidos',

            'total_pedidos': pedidos.count(),

        }

    )


# ==========================================
# ACTUALIZAR ESTADO DEL PEDIDO
# ==========================================

@administrador_requerido
@require_POST
def admin_pedido_estado(request, pk):

    nuevo_estado = request.POST.get('estado')

    try:

        with transaction.atomic():

            pedido = get_object_or_404(
                Pedido,
                pk=pk
            )

            estados_permitidos = (
                TRANSICIONES_PEDIDO.get(
                    pedido.estado,
                    []
                )
            )

            if nuevo_estado not in estados_permitidos:

                raise CompraError(
                    'No se permite este cambio de estado.'
                )

            # Actualizar solamente si el estado no cambió
            # durante otra solicitud.

            actualizados = Pedido.objects.filter(

                pk=pk,

                estado=pedido.estado

            ).update(

                estado=nuevo_estado

            )

            if actualizados != 1:

                raise CompraError(
                    'El pedido fue actualizado. Inténtalo nuevamente.'
                )

            # Devolver existencias si se cancela.

            if nuevo_estado == 'cancelado':

                for detalle in pedido.detalles.all():

                    Libro.objects.filter(

                        pk=detalle.libro_id

                    ).update(

                        existencias=(
                            F('existencias') + detalle.cantidad
                        ),

                        ventas=(
                            F('ventas') - detalle.cantidad
                        )

                    )

    except CompraError as error:

        messages.error(
            request,
            str(error)
        )

        return redirect('tienda:admin_pedidos')

    except OperationalError:

        messages.error(
            request,
            'No se pudo actualizar el pedido.'
        )

        return redirect('tienda:admin_pedidos')

    messages.success(

        request,

        'El estado del pedido se actualizó correctamente.'

    )

    return redirect('tienda:admin_pedidos')



# ==========================================
# SISTEMA DE FAVORITOS
# ==========================================

from .models import Favorito


# ==========================================
# CONSULTAR MIS FAVORITOS
# ==========================================

@cliente_requerido
def favoritos(request):

    guardados = Favorito.objects.filter(

        usuario=request.user,

        libro__disponible=True,

        libro__categoria__activa=True

    ).select_related(

        'libro',

        'libro__categoria'

    )

    libros = [
        favorito.libro
        for favorito in guardados
    ]

    contexto = {

        'libros': libros,

        'total_favoritos': len(libros),

    }

    return render(

        request,

        'tienda/favoritos.html',

        contexto

    )


# ==========================================
# AGREGAR A FAVORITOS
# ==========================================

@cliente_requerido
@require_POST
def agregar_favorito(request, pk):

    libro = get_object_or_404(

        obtener_libros_publicos(),

        pk=pk

    )

    favorito, creado = Favorito.objects.get_or_create(

        usuario=request.user,

        libro=libro

    )

    if creado:

        messages.success(

            request,

            f'"{libro.titulo}" se agregó a tus favoritos.'

        )

    else:

        messages.info(

            request,

            'Este libro ya está en tus favoritos.'

        )

    return redirect(
        'tienda:detalle_libro',
        pk=libro.pk
    )


# ==========================================
# ELIMINAR DE FAVORITOS
# ==========================================

@cliente_requerido
@require_POST
def eliminar_favorito(request, pk):

    Favorito.objects.filter(

        usuario=request.user,

        libro_id=pk

    ).delete()

    messages.success(

        request,

        'El libro se eliminó de tus favoritos.'

    )

    origen = request.POST.get('origen', '')

    if origen == 'detalle':

        if obtener_libros_publicos().filter(pk=pk).exists():

            return redirect(
                'tienda:detalle_libro',
                pk=pk
            )

    return redirect('tienda:favoritos')


# ==========================================
# CONSULTAR MIS RESEÑAS
# ==========================================

@cliente_requerido
def mis_resenas(request):

    opiniones = Resena.objects.filter(

        usuario=request.user

    ).select_related(

        'libro',

        'libro__categoria'

    )

    contexto = {

        'resenas': opiniones,

        'total_resenas': opiniones.count(),

        'estrellas': range(1, 6),

    }

    return render(

        request,

        'tienda/mis_resenas.html',

        contexto

    )



# ==========================================
# ADMINISTRACIÓN DE USUARIOS Y DASHBOARD
# LIBRERÍA LETRA VIVA
# ==========================================

from django.db.models import Count, Sum, Q
from django.db.models.functions import TruncMonth
from django.utils import timezone
from django.core.paginator import Paginator

from .forms import UsuarioAdminForm


# ==========================================
# LISTADO DE USUARIOS
# ==========================================

@administrador_requerido
def admin_usuarios(request):

    usuarios = User.objects.annotate(

        total_pedidos=Count(
            'pedidos',
            distinct=True
        ),

        total_resenas=Count(
            'resenas',
            distinct=True
        ),

        total_favoritos=Count(
            'favoritos',
            distinct=True
        )

    ).order_by('-date_joined')

    busqueda = request.GET.get('q', '').strip()

    rol = request.GET.get('rol', '')

    estado = request.GET.get('estado', '')

    if busqueda:

        usuarios = usuarios.filter(

            Q(username__icontains=busqueda)

            | Q(first_name__icontains=busqueda)

            | Q(last_name__icontains=busqueda)

            | Q(email__icontains=busqueda)

        )

    if rol == 'cliente':

        usuarios = usuarios.filter(
            is_staff=False,
            is_superuser=False
        )

    elif rol == 'administrador':

        usuarios = usuarios.filter(
            Q(is_staff=True) | Q(is_superuser=True)
        )

    if estado == 'activo':

        usuarios = usuarios.filter(
            is_active=True
        )

    elif estado == 'inactivo':

        usuarios = usuarios.filter(
            is_active=False
        )

    total_resultados = usuarios.count()

    paginador = Paginator(usuarios, 20)

    pagina = paginador.get_page(
        request.GET.get('pagina')
    )

    contexto = {

        'usuarios': pagina,

        'pagina': pagina,

        'busqueda': busqueda,

        'rol_seleccionado': rol,

        'estado_seleccionado': estado,

        'total_resultados': total_resultados,

        'total_usuarios': User.objects.count(),

        'total_clientes': User.objects.filter(
            is_staff=False,
            is_superuser=False
        ).count(),

        'total_administradores': User.objects.filter(
            Q(is_staff=True) | Q(is_superuser=True)
        ).count(),

        'total_inactivos': User.objects.filter(
            is_active=False
        ).count(),

        'seccion_activa': 'usuarios',

    }

    return render(

        request,

        'tienda/admin_usuarios.html',

        contexto

    )


# ==========================================
# EDITAR USUARIO
# ==========================================

@administrador_requerido
def admin_usuario_editar(request, pk):

    usuario = get_object_or_404(
        User,
        pk=pk
    )

    if (
        usuario.is_staff
        or usuario.is_superuser
        or usuario.pk == request.user.pk
    ):

        messages.error(

            request,

            'Las cuentas administrativas están protegidas.'

        )

        return redirect('tienda:admin_usuarios')

    if request.method == 'POST':

        form = UsuarioAdminForm(

            request.POST,

            instance=usuario

        )

        if form.is_valid():

            form.save()

            messages.success(

                request,

                'Los datos del usuario se actualizaron correctamente.'

            )

            return redirect('tienda:admin_usuarios')

    else:

        form = UsuarioAdminForm(
            instance=usuario
        )

    return render(

        request,

        'tienda/admin_usuario_form.html',

        {

            'form': form,

            'usuario': usuario,

            'seccion_activa': 'usuarios',

        }

    )


# ==========================================
# ACTIVAR O DESACTIVAR USUARIO
# ==========================================

@administrador_requerido
@require_POST
def admin_usuario_estado(request, pk):

    usuario = get_object_or_404(
        User,
        pk=pk
    )

    if (
        usuario.is_staff
        or usuario.is_superuser
        or usuario.pk == request.user.pk
    ):

        messages.error(

            request,

            'No puedes desactivar una cuenta administrativa.'

        )

        return redirect('tienda:admin_usuarios')

    usuario.is_active = not usuario.is_active

    usuario.save(
        update_fields=['is_active']
    )

    if usuario.is_active:

        messages.success(

            request,

            f'La cuenta de {usuario.username} fue activada.'

        )

    else:

        messages.warning(

            request,

            f'La cuenta de {usuario.username} fue desactivada.'

        )

    return redirect('tienda:admin_usuarios')


# ==========================================
# DETALLES DEL USUARIO
# ==========================================

@administrador_requerido
def admin_usuario_detalle(request, pk):

    usuario = get_object_or_404(
        User,
        pk=pk
    )

    pedidos = Pedido.objects.filter(

        usuario=usuario

    ).prefetch_related('detalles')

    opiniones = Resena.objects.filter(

        usuario=usuario

    ).select_related('libro')

    favoritos_usuario = Favorito.objects.filter(

        usuario=usuario

    ).select_related('libro')

    importe_entregado = pedidos.filter(

        estado='entregado'

    ).aggregate(

        total=Sum('total')

    )['total'] or Decimal('0.00')

    contexto = {

        'usuario': usuario,

        'pedidos': pedidos,

        'resenas': opiniones,

        'favoritos_usuario': favoritos_usuario,

        'total_pedidos': pedidos.count(),

        'total_resenas': opiniones.count(),

        'total_favoritos': favoritos_usuario.count(),

        'importe_entregado': importe_entregado,

        'seccion_activa': 'usuarios',

    }

    return render(

        request,

        'tienda/admin_usuario_detalle.html',

        contexto

    )


# ==========================================
# DASHBOARD ADMINISTRATIVO ACTUALIZADO
# ==========================================

@administrador_requerido
def panel_admin(request):

    pedidos = Pedido.objects.all()

    pedidos_entregados = pedidos.filter(
        estado='entregado'
    )

    importe_entregado = pedidos_entregados.aggregate(

        total=Sum('total')

    )['total'] or Decimal('0.00')

    unidades_vendidas = DetallePedido.objects.filter(

        pedido__estado='entregado'

    ).aggregate(

        total=Sum('cantidad')

    )['total'] or 0


    # ======================================
    # PEDIDOS ENTREGADOS POR MES
    # ======================================

    hoy = timezone.localdate()

    nombres_meses = [

        'Ene', 'Feb', 'Mar', 'Abr',

        'May', 'Jun', 'Jul', 'Ago',

        'Sep', 'Oct', 'Nov', 'Dic'

    ]

    meses = []

    for desplazamiento in range(5, -1, -1):

        indice = (
            hoy.year * 12
            + hoy.month - 1
            - desplazamiento
        )

        anio, mes = divmod(indice, 12)

        meses.append((anio, mes + 1))

    primer_anio, primer_mes = meses[0]

    from datetime import datetime

    fecha_inicio = timezone.make_aware(

        datetime(
            primer_anio,
            primer_mes,
            1
        ),

        timezone.get_current_timezone()

    )

    ventas_mensuales = pedidos_entregados.filter(

        fecha_creacion__gte=fecha_inicio

    ).annotate(

        mes=TruncMonth('fecha_creacion')

    ).values(

        'mes'

    ).annotate(

        total=Sum('total')

    ).order_by('mes')

    ventas_por_mes = {

        (
            registro['mes'].year,
            registro['mes'].month
        ): registro['total']

        for registro in ventas_mensuales

    }

    meses_grafica = []

    ventas_grafica = []

    for anio, mes in meses:

        meses_grafica.append(

            f'{nombres_meses[mes - 1]} {anio}'

        )

        ventas_grafica.append(

            float(
                ventas_por_mes.get(
                    (anio, mes),
                    Decimal('0.00')
                )
            )

        )


    # ======================================
    # LIBROS CON EXISTENCIAS BAJAS
    # ======================================

    libros_stock_bajo = Libro.objects.filter(

        disponible=True,

        existencias__gt=0,

        existencias__lte=5

    ).order_by('existencias', 'titulo')


    # ======================================
    # LIBROS MÁS VENDIDOS
    # ======================================

    libros_mas_vendidos = DetallePedido.objects.filter(

        pedido__estado='entregado'

    ).values(

        'libro_id',

        'libro__titulo'

    ).annotate(

        unidades=Sum('cantidad'),

        importe=Sum('subtotal')

    ).order_by('-unidades', 'libro__titulo')[:5]


    # ======================================
    # PEDIDOS RECIENTES
    # ======================================

    pedidos_recientes = pedidos.select_related(

        'usuario'

    ).order_by('-fecha_creacion')[:5]


    # ======================================
    # ESTADÍSTICAS GENERALES
    # ======================================

    contexto = {

        'total_libros': Libro.objects.count(),

        'total_categorias': Categoria.objects.count(),

        'total_clientes': User.objects.filter(

            is_staff=False,

            is_superuser=False

        ).count(),

        'libros_disponibles': Libro.objects.filter(

            disponible=True,

            categoria__activa=True,

            existencias__gt=0

        ).count(),

        'total_pedidos': pedidos.count(),

        'pedidos_pendientes': pedidos.filter(

            estado='pendiente'

        ).count(),

        'pedidos_entregados': pedidos_entregados.count(),

        'pedidos_cancelados': pedidos.filter(

            estado='cancelado'

        ).count(),

        'importe_entregado': importe_entregado,

        'unidades_vendidas': unidades_vendidas,

        'total_resenas': Resena.objects.filter(

            visible=True

        ).count(),

        'total_favoritos': Favorito.objects.count(),

        'total_stock_bajo': libros_stock_bajo.count(),

        'total_agotados': Libro.objects.filter(

            existencias=0

        ).count(),

        'libros_stock_bajo': libros_stock_bajo[:8],

        'libros_mas_vendidos': libros_mas_vendidos,

        'pedidos_recientes': pedidos_recientes,

        'meses_grafica': meses_grafica,

        'ventas_grafica': ventas_grafica,

        'seccion_activa': 'dashboard',

    }

    return render(

        request,

        'tienda/panel_admin.html',

        contexto

    )


# ==========================================
# DASHBOARD ADMINISTRATIVO CORREGIDO
# ESTADÍSTICAS DE COMPRAS REGISTRADAS
# LIBRERÍA LETRA VIVA
# ==========================================

from datetime import datetime
from decimal import Decimal
from django.db.models import Sum
from django.db.models.functions import TruncMonth
from django.utils import timezone


@administrador_requerido
def panel_admin(request):

    # ======================================
    # CONSULTAR PEDIDOS
    # ======================================

    pedidos = Pedido.objects.all()

    pedidos_validos = pedidos.exclude(
        estado='cancelado'
    )

    pedidos_entregados = pedidos.filter(
        estado='entregado'
    )

    pedidos_pendientes = pedidos.filter(
        estado='pendiente'
    )

    pedidos_cancelados = pedidos.filter(
        estado='cancelado'
    )


    # ======================================
    # IMPORTE TOTAL DE COMPRAS REGISTRADAS
    # ======================================

    ventas_totales = pedidos_validos.aggregate(

        total=Sum('total')

    )['total'] or Decimal('0.00')


    # ======================================
    # IMPORTE DE PEDIDOS ENTREGADOS
    # ======================================

    importe_entregado = pedidos_entregados.aggregate(

        total=Sum('total')

    )['total'] or Decimal('0.00')


    # ======================================
    # UNIDADES COMPRADAS
    # ======================================

    detalles_validos = DetallePedido.objects.exclude(

        pedido__estado='cancelado'

    )

    unidades_vendidas = detalles_validos.aggregate(

        total=Sum('cantidad')

    )['total'] or 0


    # ======================================
    # UNIDADES ENTREGADAS
    # ======================================

    unidades_entregadas = DetallePedido.objects.filter(

        pedido__estado='entregado'

    ).aggregate(

        total=Sum('cantidad')

    )['total'] or 0


    # ======================================
    # CONFIGURACIÓN DE MESES
    # ======================================

    hoy = timezone.localdate()

    nombres_meses = [

        'Enero',
        'Febrero',
        'Marzo',
        'Abril',
        'Mayo',
        'Junio',
        'Julio',
        'Agosto',
        'Septiembre',
        'Octubre',
        'Noviembre',
        'Diciembre'

    ]

    meses = []

    for desplazamiento in range(5, -1, -1):

        indice = (

            hoy.year * 12
            + hoy.month - 1
            - desplazamiento

        )

        anio, mes = divmod(indice, 12)

        meses.append(
            (anio, mes + 1)
        )

    primer_anio, primer_mes = meses[0]

    fecha_inicio = timezone.make_aware(

        datetime(
            primer_anio,
            primer_mes,
            1
        ),

        timezone.get_current_timezone()

    )


    # ======================================
    # COMPRAS REGISTRADAS POR MES
    # ======================================

    ventas_mensuales = pedidos_validos.filter(

        fecha_creacion__gte=fecha_inicio

    ).annotate(

        mes=TruncMonth('fecha_creacion')

    ).values(

        'mes'

    ).annotate(

        total=Sum('total')

    ).order_by('mes')


    ventas_por_mes = {

        (
            registro['mes'].year,
            registro['mes'].month
        ): registro['total']

        for registro in ventas_mensuales

    }


    # ======================================
    # PEDIDOS ENTREGADOS POR MES
    # ======================================

    entregas_mensuales = pedidos_entregados.filter(

        fecha_creacion__gte=fecha_inicio

    ).annotate(

        mes=TruncMonth('fecha_creacion')

    ).values(

        'mes'

    ).annotate(

        total=Sum('total')

    ).order_by('mes')


    entregas_por_mes = {

        (
            registro['mes'].year,
            registro['mes'].month
        ): registro['total']

        for registro in entregas_mensuales

    }


    # ======================================
    # DATOS PARA LA GRÁFICA
    # ======================================

    meses_grafica = []

    ventas_grafica = []

    entregas_grafica = []

    for anio, mes in meses:

        meses_grafica.append(

            f'{nombres_meses[mes - 1]} {anio}'

        )

        ventas_grafica.append(

            float(

                ventas_por_mes.get(

                    (anio, mes),

                    Decimal('0.00')

                )

            )

        )

        entregas_grafica.append(

            float(

                entregas_por_mes.get(

                    (anio, mes),

                    Decimal('0.00')

                )

            )

        )


    # ======================================
    # LIBROS MÁS VENDIDOS
    # ======================================

    libros_mas_vendidos = detalles_validos.values(

        'libro_id',

        'libro__titulo'

    ).annotate(

        unidades=Sum('cantidad'),

        importe=Sum('subtotal')

    ).order_by(

        '-unidades',

        '-importe',

        'libro__titulo'

    )[:5]


    # ======================================
    # LIBROS COMPRADOS RECIENTEMENTE
    # ======================================

    libros_comprados = detalles_validos.select_related(

        'libro',

        'pedido',

        'pedido__usuario'

    ).order_by(

        '-pedido__fecha_creacion',

        '-pk'

    )[:10]


    # ======================================
    # INVENTARIO BAJO
    # ======================================

    libros_stock_bajo = Libro.objects.filter(

        disponible=True,

        existencias__gt=0,

        existencias__lte=5

    ).order_by(

        'existencias',

        'titulo'

    )


    # ======================================
    # LIBROS AGOTADOS
    # ======================================

    libros_agotados = Libro.objects.filter(

        existencias=0

    )


    # ======================================
    # PEDIDOS RECIENTES
    # ======================================

    pedidos_recientes = pedidos.select_related(

        'usuario'

    ).prefetch_related(

        'detalles'

    ).order_by(

        '-fecha_creacion'

    )[:5]


    # ======================================
    # ESTADÍSTICAS GENERALES
    # ======================================

    contexto = {

        'total_libros':
            Libro.objects.count(),

        'total_categorias':
            Categoria.objects.count(),

        'total_clientes':
            User.objects.filter(

                is_staff=False,

                is_superuser=False

            ).count(),

        'libros_disponibles':
            Libro.objects.filter(

                disponible=True,

                categoria__activa=True,

                existencias__gt=0

            ).count(),

        'total_pedidos':
            pedidos.count(),

        'total_pedidos_validos':
            pedidos_validos.count(),

        'pedidos_pendientes':
            pedidos_pendientes.count(),

        'pedidos_entregados':
            pedidos_entregados.count(),

        'pedidos_cancelados':
            pedidos_cancelados.count(),

        'pedidos_confirmados':
            pedidos.filter(
                estado='confirmado'
            ).count(),

        'pedidos_preparacion':
            pedidos.filter(
                estado='preparacion'
            ).count(),

        'pedidos_enviados':
            pedidos.filter(
                estado='enviado'
            ).count(),

        'ventas_totales':
            ventas_totales,

        'importe_entregado':
            importe_entregado,

        'unidades_vendidas':
            unidades_vendidas,

        'unidades_entregadas':
            unidades_entregadas,

        'total_resenas':
            Resena.objects.filter(
                visible=True
            ).count(),

        'total_favoritos':
            Favorito.objects.count(),

        'total_stock_bajo':
            libros_stock_bajo.count(),

        'total_agotados':
            libros_agotados.count(),

        'libros_stock_bajo':
            libros_stock_bajo[:8],

        'libros_mas_vendidos':
            libros_mas_vendidos,

        'libros_comprados':
            libros_comprados,

        'pedidos_recientes':
            pedidos_recientes,

        'meses_grafica':
            meses_grafica,

        'ventas_grafica':
            ventas_grafica,

        'entregas_grafica':
            entregas_grafica,

        'seccion_activa':
            'dashboard',

    }


    return render(

        request,

        'tienda/panel_admin.html',

        contexto

    )


# ==========================================
# SISTEMA DE MENSAJERIA - LETRA VIVA
# ==========================================

from django.http import JsonResponse
from django.views.decorators.http import require_GET
from django.views.decorators.cache import never_cache
from django.utils import timezone
from django.db import transaction

from .models import Conversacion, Mensaje


# ==========================================
# SERIALIZAR MENSAJES
# ==========================================

def datos_mensaje_chat(mensaje):

    return {

        'id': mensaje.pk,

        'contenido': mensaje.contenido,

        'remitente': (
            'Atención Letra Viva'
            if mensaje.enviado_por_admin
            else mensaje.remitente.username
        ),

        'enviado_por_admin': mensaje.enviado_por_admin,

        'leido': mensaje.leido,

        'fecha': timezone.localtime(
            mensaje.fecha_envio
        ).strftime('%d/%m/%Y'),

        'hora': timezone.localtime(
            mensaje.fecha_envio
        ).strftime('%H:%M'),

    }


# ==========================================
# CONSULTAR MENSAJES DEL CLIENTE
# ==========================================

@never_cache
@login_required
@require_GET
def chat_cliente_mensajes(request):

    if request.user.is_staff:

        return JsonResponse(
            {'error': 'Acceso no permitido.'},
            status=403
        )

    conversacion = Conversacion.objects.filter(
        cliente=request.user
    ).first()

    if conversacion is None:

        return JsonResponse({

            'mensajes': [],

            'total_no_leidos': 0,

        })

    mensajes_chat = list(

        conversacion.mensajes.select_related(
            'remitente'
        ).order_by(
            '-fecha_envio',
            '-id'
        )[:100]

    )

    mensajes_chat.reverse()

    return JsonResponse({

        'mensajes': [

            datos_mensaje_chat(mensaje)

            for mensaje in mensajes_chat

        ],

        'total_no_leidos':
            conversacion.pendientes_cliente,

    })


# ==========================================
# ENVIAR MENSAJE COMO CLIENTE
# ==========================================

@never_cache
@login_required
@require_POST
def chat_cliente_enviar(request):

    if request.user.is_staff:

        return JsonResponse(
            {'error': 'Acceso no permitido.'},
            status=403
        )

    contenido = request.POST.get(
        'contenido', ''
    ).strip()

    if not contenido:

        return JsonResponse({

            'error': 'Escribe un mensaje.'

        }, status=400)

    if len(contenido) > 2000:

        return JsonResponse({

            'error': 'El mensaje supera los 2000 caracteres.'

        }, status=400)

    with transaction.atomic():

        conversacion, creado = (
            Conversacion.objects.get_or_create(
                cliente=request.user
            )
        )

        mensaje = Mensaje.objects.create(

            conversacion=conversacion,

            remitente=request.user,

            contenido=contenido,

            enviado_por_admin=False,

        )

        Conversacion.objects.filter(

            pk=conversacion.pk

        ).update(

            fecha_actualizacion=timezone.now()

        )

    return JsonResponse({

        'success': True,

        'mensaje': datos_mensaje_chat(mensaje),

    }, status=201)


# ==========================================
# MARCAR MENSAJES LEIDOS POR EL CLIENTE
# ==========================================

@never_cache
@login_required
@require_POST
def chat_cliente_leer(request):

    if request.user.is_staff:

        return JsonResponse(
            {'error': 'Acceso no permitido.'},
            status=403
        )

    try:

        ultimo_id = int(
            request.POST.get('ultimo_id', 0)
        )

    except (ValueError, TypeError):

        return JsonResponse(
            {'error': 'Identificador inválido.'},
            status=400
        )

    Mensaje.objects.filter(

        conversacion__cliente=request.user,

        enviado_por_admin=True,

        leido=False,

        pk__lte=ultimo_id,

    ).update(

        leido=True,

        fecha_lectura=timezone.now()

    )

    return JsonResponse({

        'success': True,

    })


# ==========================================
# PANEL DE MENSAJERIA DEL ADMINISTRADOR
# ==========================================

@never_cache
@administrador_requerido
@require_GET
def admin_mensajes(request):

    return render(

        request,

        'tienda/admin_mensajes.html',

        {

            'seccion_activa': 'mensajes',

        }

    )


# ==========================================
# LISTADO DE CONVERSACIONES
# ==========================================

@never_cache
@administrador_requerido
@require_GET
def admin_chat_conversaciones(request):

    conversaciones = Conversacion.objects.select_related(

        'cliente'

    ).order_by(

        '-fecha_actualizacion'

    )

    busqueda = request.GET.get(
        'q', ''
    ).strip()

    if busqueda:

        conversaciones = conversaciones.filter(

            Q(cliente__username__icontains=busqueda)

            | Q(cliente__first_name__icontains=busqueda)

            | Q(cliente__last_name__icontains=busqueda)

        )

    resultados = []

    for conversacion in conversaciones[:100]:

        ultimo = conversacion.ultimo_mensaje

        resultados.append({

            'id': conversacion.pk,

            'cliente': (

                conversacion.cliente.get_full_name()

                or conversacion.cliente.username

            ),

            'username':
                conversacion.cliente.username,

            'ultimo_mensaje': (

                ultimo.contenido[:100]

                if ultimo

                else 'Sin mensajes'

            ),

            'hora': (

                timezone.localtime(
                    ultimo.fecha_envio
                ).strftime('%H:%M')

                if ultimo

                else ''

            ),

            'no_leidos':
                conversacion.pendientes_admin,

        })

    total_no_leidos = Mensaje.objects.filter(

        enviado_por_admin=False,

        leido=False

    ).count()

    return JsonResponse({

        'conversaciones': resultados,

        'total_no_leidos': total_no_leidos,

    })


# ==========================================
# CONSULTAR CONVERSACION COMO ADMIN
# ==========================================

@never_cache
@administrador_requerido
@require_GET
def admin_chat_mensajes(request, pk):

    conversacion = get_object_or_404(

        Conversacion.objects.select_related(
            'cliente'
        ),

        pk=pk

    )

    mensajes_chat = list(

        conversacion.mensajes.select_related(
            'remitente'
        ).order_by(
            '-fecha_envio',
            '-id'
        )[:100]

    )

    mensajes_chat.reverse()

    return JsonResponse({

        'conversacion_id': conversacion.pk,

        'cliente': (

            conversacion.cliente.get_full_name()

            or conversacion.cliente.username

        ),

        'mensajes': [

            datos_mensaje_chat(mensaje)

            for mensaje in mensajes_chat

        ],

    })


# ==========================================
# ENVIAR RESPUESTA COMO ADMINISTRADOR
# ==========================================

@never_cache
@administrador_requerido
@require_POST
def admin_chat_enviar(request, pk):

    conversacion = get_object_or_404(

        Conversacion,

        pk=pk

    )

    contenido = request.POST.get(

        'contenido', ''

    ).strip()

    if not contenido:

        return JsonResponse({

            'error': 'Escribe un mensaje.'

        }, status=400)

    if len(contenido) > 2000:

        return JsonResponse({

            'error': 'El mensaje supera los 2000 caracteres.'

        }, status=400)

    with transaction.atomic():

        mensaje = Mensaje.objects.create(

            conversacion=conversacion,

            remitente=request.user,

            contenido=contenido,

            enviado_por_admin=True,

        )

        Conversacion.objects.filter(

            pk=conversacion.pk

        ).update(

            fecha_actualizacion=timezone.now()

        )

    return JsonResponse({

        'success': True,

        'mensaje': datos_mensaje_chat(mensaje),

    }, status=201)


# ==========================================
# MARCAR MENSAJES LEIDOS POR ADMIN
# ==========================================

@never_cache
@administrador_requerido
@require_POST
def admin_chat_leer(request, pk):

    conversacion = get_object_or_404(

        Conversacion,

        pk=pk

    )

    try:

        ultimo_id = int(
            request.POST.get('ultimo_id', 0)
        )

    except (ValueError, TypeError):

        return JsonResponse(
            {'error': 'Identificador inválido.'},
            status=400
        )

    conversacion.mensajes.filter(

        enviado_por_admin=False,

        leido=False,

        pk__lte=ultimo_id,

    ).update(

        leido=True,

        fecha_lectura=timezone.now()

    )

    return JsonResponse({

        'success': True,

    })


# ==========================================
# CONTADOR DE MENSAJES SIN LEER
# ==========================================

@never_cache
@login_required
@require_GET
def chat_no_leidos(request):

    if request.user.is_staff:

        total = Mensaje.objects.filter(

            enviado_por_admin=False,

            leido=False

        ).count()

    else:

        total = Mensaje.objects.filter(

            conversacion__cliente=request.user,

            enviado_por_admin=True,

            leido=False

        ).count()

    return JsonResponse({

        'total_no_leidos': total,

    })
