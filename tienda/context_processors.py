from django.db.models import Sum

from .models import Categoria, CarritoItem, Favorito


# ==========================================
# CATEGORÍAS GLOBALES
# ==========================================

def categorias_globales(request):

    return {

        'categorias_menu': Categoria.objects.filter(
            activa=True
        ).order_by('nombre')

    }


# ==========================================
# CONTADOR GLOBAL DEL CARRITO
# ==========================================

def carrito_global(request):

    cantidad_carrito = 0

    if request.user.is_authenticated:

        if not request.user.is_staff:

            cantidad_carrito = CarritoItem.objects.filter(

                usuario=request.user

            ).aggregate(

                total=Sum('cantidad')

            )['total'] or 0

    return {

        'cantidad_carrito': cantidad_carrito

    }


# ==========================================
# FAVORITOS GLOBALES
# ==========================================

def favoritos_globales(request):

    favoritos_ids = set()

    if request.user.is_authenticated:

        if not request.user.is_staff:

            favoritos_ids = set(

                Favorito.objects.filter(

                    usuario=request.user

                ).values_list(

                    'libro_id',

                    flat=True

                )

            )

    return {

        'favoritos_ids': favoritos_ids,

        'cantidad_favoritos': len(favoritos_ids),

    }