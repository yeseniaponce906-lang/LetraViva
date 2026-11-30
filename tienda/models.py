from django.db import models
from django.core.validators import MinValueValidator
from decimal import Decimal


# ==========================================
# MODELO DE CATEGORÍAS
# ==========================================

class Categoria(models.Model):

    nombre = models.CharField(max_length=100, unique=True)
    slug = models.SlugField(max_length=100, unique=True)
    descripcion = models.TextField(blank=True)
    icono = models.CharField(
        max_length=100,
        default='fa-solid fa-book'
    )
    activa = models.BooleanField(default=True)

    class Meta:
        verbose_name = 'Categoría'
        verbose_name_plural = 'Categorías'
        ordering = ['nombre']

    def __str__(self):
        return self.nombre


# ==========================================
# MODELO DE LIBROS
# ==========================================

class Libro(models.Model):

    FORMATOS = [
        ('pasta_blanda', 'Pasta blanda'),
        ('pasta_dura', 'Pasta dura'),
        ('digital', 'Digital (eBook)'),
    ]

    CONDICIONES = [
        ('nuevo', 'Nuevo'),
        ('seminuevo', 'Seminuevo'),
        ('usado', 'Usado'),
    ]

    titulo = models.CharField(max_length=250)
    autor = models.CharField(max_length=200)
    editorial = models.CharField(max_length=150, blank=True)

    isbn = models.CharField(
        max_length=20,
        blank=True
    )

    categoria = models.ForeignKey(
        Categoria,
        on_delete=models.PROTECT,
        related_name='libros'
    )

    descripcion = models.TextField()

    precio = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(Decimal('0.01'))]
    )

    descuento = models.PositiveIntegerField(default=0)

    imagen = models.ImageField(
        upload_to='libros/',
        blank=True
    )

    existencias = models.PositiveIntegerField(default=0)

    formato = models.CharField(
        max_length=20,
        choices=FORMATOS,
        default='pasta_blanda'
    )

    condicion = models.CharField(
        max_length=20,
        choices=CONDICIONES,
        default='nuevo'
    )

    idioma = models.CharField(
        max_length=50,
        default='Español'
    )

    paginas = models.PositiveIntegerField(default=0)

    importado = models.BooleanField(default=False)
    envio_rapido = models.BooleanField(default=False)
    novedad = models.BooleanField(default=False)
    destacado = models.BooleanField(default=False)
    disponible = models.BooleanField(default=True)

    ventas = models.PositiveIntegerField(default=0)

    fecha_creacion = models.DateTimeField(auto_now_add=True)
    fecha_actualizacion = models.DateTimeField(auto_now=True)

    @property
    def precio_final(self):
        descuento = min(self.descuento, 100)

        return (
            self.precio * Decimal(100 - descuento)
            / Decimal(100)
        ).quantize(Decimal('0.01'))

    @property
    def en_stock(self):
        return self.existencias > 0 and self.disponible

    class Meta:
        verbose_name = 'Libro'
        verbose_name_plural = 'Libros'
        ordering = ['-fecha_creacion']

        constraints = [
            models.CheckConstraint(
                condition=models.Q(descuento__lte=100),
                name='descuento_libro_valido'
            )
        ]

    def __str__(self):
        return self.titulo


    # ==========================================
# MODELO DE RESEÑAS
# ==========================================

from django.conf import settings
from django.core.validators import MinValueValidator, MaxValueValidator


class Resena(models.Model):

    libro = models.ForeignKey(
        Libro,
        on_delete=models.CASCADE,
        related_name='resenas'
    )

    usuario = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='resenas'
    )

    calificacion = models.PositiveSmallIntegerField(
        validators=[
            MinValueValidator(1),
            MaxValueValidator(5)
        ]
    )

    comentario = models.TextField(
        max_length=1500
    )

    fecha_creacion = models.DateTimeField(
        auto_now_add=True
    )

    fecha_actualizacion = models.DateTimeField(
        auto_now=True
    )

    visible = models.BooleanField(
        default=True
    )

    class Meta:

        ordering = ['-fecha_creacion']

        verbose_name = 'Reseña'

        verbose_name_plural = 'Reseñas'

        constraints = [

            models.UniqueConstraint(
                fields=['libro', 'usuario'],
                name='resena_unica_por_usuario_libro'
            ),

            models.CheckConstraint(
                condition=models.Q(
                    calificacion__gte=1,
                    calificacion__lte=5
                ),
                name='calificacion_resena_valida'
            ),

        ]

    def __str__(self):

        return (
            f'{self.usuario.username} - '
            f'{self.libro.titulo} - '
            f'{self.calificacion} estrellas'
        )

    # ==========================================
# MODELO DEL CARRITO DE COMPRAS
# ==========================================

from decimal import Decimal
from django.conf import settings
from django.core.validators import MinValueValidator


class CarritoItem(models.Model):

    usuario = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='carrito_items'
    )

    libro = models.ForeignKey(
        Libro,
        on_delete=models.CASCADE,
        related_name='carrito_items'
    )

    cantidad = models.PositiveIntegerField(
        default=1,
        validators=[MinValueValidator(1)]
    )

    fecha_agregado = models.DateTimeField(
        auto_now_add=True
    )

    fecha_actualizacion = models.DateTimeField(
        auto_now=True
    )

    class Meta:

        ordering = ['-fecha_agregado']

        verbose_name = 'Producto del carrito'

        verbose_name_plural = 'Productos del carrito'

        constraints = [

            models.UniqueConstraint(
                fields=['usuario', 'libro'],
                name='libro_unico_por_carrito'
            ),

            models.CheckConstraint(
                condition=models.Q(cantidad__gte=1),
                name='cantidad_carrito_valida'
            ),

        ]

    @property
    def precio_unitario(self):

        return Decimal(
            str(self.libro.precio_final)
        ).quantize(Decimal('0.01'))

    @property
    def subtotal(self):

        return self.precio_unitario * self.cantidad

    @property
    def subtotal_original(self):

        return self.libro.precio * self.cantidad

    @property
    def ahorro(self):

        return self.subtotal_original - self.subtotal

    @property
    def disponible_para_compra(self):

        return (
            self.libro.disponible
            and self.libro.categoria.activa
            and self.libro.existencias >= self.cantidad
        )

    def __str__(self):

        return (
            f'{self.usuario.username} - '
            f'{self.libro.titulo} x {self.cantidad}'
        )


    # ==========================================
# MODELOS DE PEDIDOS
# ==========================================

import uuid

from decimal import Decimal
from django.conf import settings
from django.core.validators import MinValueValidator


def generar_numero_pedido():

    return f'LV-{uuid.uuid4().hex[:16].upper()}'


class Pedido(models.Model):

    ESTADOS = [
        ('pendiente', 'Pendiente'),
        ('confirmado', 'Confirmado'),
        ('preparacion', 'En preparación'),
        ('enviado', 'Enviado'),
        ('entregado', 'Entregado'),
        ('cancelado', 'Cancelado'),
    ]

    METODOS_PAGO = [
        ('contra_entrega', 'Pago contra entrega'),
        ('transferencia', 'Transferencia bancaria'),
    ]

    usuario = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name='pedidos'
    )

    numero_pedido = models.CharField(
        max_length=25,
        unique=True,
        default=generar_numero_pedido,
        editable=False
    )

    nombre_completo = models.CharField(max_length=200)

    email = models.EmailField()

    telefono = models.CharField(max_length=10)

    direccion = models.CharField(max_length=250)

    colonia = models.CharField(max_length=150)

    codigo_postal = models.CharField(max_length=5)

    ciudad = models.CharField(max_length=100)

    estado_envio = models.CharField(max_length=100)

    referencias = models.TextField(blank=True)

    metodo_pago = models.CharField(
        max_length=25,
        choices=METODOS_PAGO
    )

    estado = models.CharField(
        max_length=20,
        choices=ESTADOS,
        default='pendiente'
    )

    subtotal = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=Decimal('0.00')
    )

    descuento = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=Decimal('0.00')
    )

    costo_envio = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=Decimal('0.00')
    )

    total = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=Decimal('0.00')
    )

    fecha_creacion = models.DateTimeField(
        auto_now_add=True
    )

    fecha_actualizacion = models.DateTimeField(
        auto_now=True
    )

    class Meta:

        ordering = ['-fecha_creacion']

        verbose_name = 'Pedido'

        verbose_name_plural = 'Pedidos'

    @property
    def cantidad_productos(self):

        return sum(
            detalle.cantidad
            for detalle in self.detalles.all()
        )

    def __str__(self):

        return self.numero_pedido


# ==========================================
# DETALLES DEL PEDIDO
# ==========================================

class DetallePedido(models.Model):

    pedido = models.ForeignKey(
        Pedido,
        on_delete=models.CASCADE,
        related_name='detalles'
    )

    libro = models.ForeignKey(
        Libro,
        on_delete=models.PROTECT,
        related_name='detalles_pedido'
    )

    titulo = models.CharField(max_length=255)

    autor = models.CharField(max_length=255)

    cantidad = models.PositiveIntegerField(
        validators=[MinValueValidator(1)]
    )

    precio_original = models.DecimalField(
        max_digits=10,
        decimal_places=2
    )

    precio_unitario = models.DecimalField(
        max_digits=10,
        decimal_places=2
    )

    subtotal = models.DecimalField(
        max_digits=12,
        decimal_places=2
    )

    class Meta:

        verbose_name = 'Detalle de pedido'

        verbose_name_plural = 'Detalles de pedidos'

        constraints = [

            models.CheckConstraint(
                condition=models.Q(cantidad__gte=1),
                name='cantidad_detalle_pedido_valida'
            ),

        ]

    def __str__(self):

        return f'{self.titulo} x {self.cantidad}'


    # ==========================================
# MODELO DE FAVORITOS
# ==========================================

class Favorito(models.Model):

    usuario = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='favoritos'
    )

    libro = models.ForeignKey(
        Libro,
        on_delete=models.CASCADE,
        related_name='favoritos'
    )

    fecha_agregado = models.DateTimeField(
        auto_now_add=True
    )

    class Meta:

        ordering = ['-fecha_agregado']

        verbose_name = 'Favorito'

        verbose_name_plural = 'Favoritos'

        constraints = [

            models.UniqueConstraint(
                fields=['usuario', 'libro'],
                name='favorito_unico_por_usuario'
            ),

        ]

    def __str__(self):

        return f'{self.usuario.username} - {self.libro.titulo}'


# ==========================================
# MODELO DE CONVERSACIONES
# ==========================================

class Conversacion(models.Model):

    cliente = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='conversacion_soporte'
    )

    fecha_creacion = models.DateTimeField(
        auto_now_add=True
    )

    fecha_actualizacion = models.DateTimeField(
        auto_now=True
    )

    class Meta:

        ordering = ['-fecha_actualizacion']

        verbose_name = 'Conversación'

        verbose_name_plural = 'Conversaciones'

    @property
    def ultimo_mensaje(self):

        return self.mensajes.order_by(
            '-fecha_envio',
            '-id'
        ).first()

    @property
    def pendientes_admin(self):

        return self.mensajes.filter(
            enviado_por_admin=False,
            leido=False
        ).count()

    @property
    def pendientes_cliente(self):

        return self.mensajes.filter(
            enviado_por_admin=True,
            leido=False
        ).count()

    def __str__(self):

        return f'Conversación con {self.cliente.username}'


# ==========================================
# MODELO DE MENSAJES
# ==========================================

class Mensaje(models.Model):

    conversacion = models.ForeignKey(
        Conversacion,
        on_delete=models.CASCADE,
        related_name='mensajes'
    )

    remitente = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name='mensajes_enviados'
    )

    contenido = models.TextField(
        max_length=2000
    )

    enviado_por_admin = models.BooleanField(
        default=False
    )

    leido = models.BooleanField(
        default=False
    )

    fecha_envio = models.DateTimeField(
        auto_now_add=True
    )

    fecha_lectura = models.DateTimeField(
        null=True,
        blank=True
    )

    class Meta:

        ordering = ['fecha_envio', 'id']

        verbose_name = 'Mensaje'

        verbose_name_plural = 'Mensajes'

        indexes = [

            models.Index(
                fields=[
                    'conversacion',
                    'fecha_envio'
                ],
                name='chat_conv_fecha_idx'
            ),

            models.Index(
                fields=[
                    'conversacion',
                    'enviado_por_admin',
                    'leido'
                ],
                name='chat_no_leidos_idx'
            ),

        ]

    def __str__(self):

        return (
            f'{self.remitente.username}: '
            f'{self.contenido[:50]}'
        )
