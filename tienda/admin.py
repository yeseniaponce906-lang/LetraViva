from django.contrib import admin
from .models import Categoria, Libro


# ==========================================
# ADMINISTRACIÓN DE CATEGORÍAS
# ==========================================

@admin.register(Categoria)
class CategoriaAdmin(admin.ModelAdmin):

    list_display = (
        'nombre',
        'slug',
        'activa',
    )

    search_fields = (
        'nombre',
        'descripcion',
    )

    list_filter = (
        'activa',
    )

    prepopulated_fields = {
        'slug': ('nombre',)
    }

    list_editable = (
        'activa',
    )


# ==========================================
# ADMINISTRACIÓN DE LIBROS
# ==========================================

@admin.register(Libro)
class LibroAdmin(admin.ModelAdmin):

    list_display = (
        'titulo',
        'autor',
        'categoria',
        'precio',
        'descuento',
        'precio_con_descuento',
        'existencias',
        'ventas',
        'disponible',
    )

    list_editable = (
        'precio',
        'descuento',
        'existencias',
        'disponible',
    )

    list_filter = (
        'categoria',
        'formato',
        'condicion',
        'idioma',
        'importado',
        'envio_rapido',
        'novedad',
        'destacado',
        'disponible',
    )

    search_fields = (
        'titulo',
        'autor',
        'editorial',
        'isbn',
    )

    readonly_fields = (
        'fecha_creacion',
        'fecha_actualizacion',
        'ventas',
    )

    list_per_page = 20

    ordering = (
        '-fecha_creacion',
    )

    fieldsets = (

        ('Información general', {
            'fields': (
                'titulo',
                'autor',
                'editorial',
                'isbn',
                'categoria',
                'descripcion',
                'imagen',
            )
        }),

        ('Precio e inventario', {
            'fields': (
                'precio',
                'descuento',
                'existencias',
                'ventas',
                'disponible',
            )
        }),

        ('Características del libro', {
            'fields': (
                'formato',
                'condicion',
                'idioma',
                'paginas',
            )
        }),

        ('Clasificación comercial', {
            'fields': (
                'importado',
                'envio_rapido',
                'novedad',
                'destacado',
            )
        }),

        ('Información del sistema', {
            'fields': (
                'fecha_creacion',
                'fecha_actualizacion',
            )
        }),

    )

    @admin.display(description='Precio final')
    def precio_con_descuento(self, obj):
        return f'${obj.precio_final:,.2f}'


# ==========================================
# PERSONALIZACIÓN DEL ADMINISTRADOR
# ==========================================

admin.site.site_header = 'Librería Letra Viva | Administración'

admin.site.site_title = 'Letra Viva Admin'

admin.site.index_title = 'Panel de administración'