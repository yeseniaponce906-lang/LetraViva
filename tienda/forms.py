from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import (
    UserCreationForm,
    AuthenticationForm
)

from .models import Libro, Categoria


# ==========================================
# FORMULARIO DE REGISTRO
# ==========================================

class RegistroForm(UserCreationForm):

    first_name = forms.CharField(
        max_length=150,
        required=True,
        label='Nombre'
    )

    last_name = forms.CharField(
        max_length=150,
        required=True,
        label='Apellidos'
    )

    email = forms.EmailField(
        required=True,
        label='Correo electrónico'
    )

    class Meta:
        model = User

        fields = [
            'first_name',
            'last_name',
            'username',
            'email',
            'password1',
            'password2',
        ]

        labels = {
            'username': 'Nombre de usuario',
        }

    def __init__(self, *args, **kwargs):

        super().__init__(*args, **kwargs)

        placeholders = {
            'first_name': 'Escribe tu nombre',
            'last_name': 'Escribe tus apellidos',
            'username': 'Crea un nombre de usuario',
            'email': 'ejemplo@correo.com',
            'password1': 'Crea una contraseña',
            'password2': 'Confirma tu contraseña',
        }

        self.fields['password1'].label = 'Contraseña'
        self.fields['password2'].label = 'Confirmar contraseña'

        for nombre, campo in self.fields.items():

            campo.widget.attrs.update({
                'class': 'campo-formulario',
                'placeholder': placeholders.get(nombre, ''),
            })

    def clean_email(self):

        email = self.cleaned_data['email'].strip().lower()

        if User.objects.filter(email__iexact=email).exists():

            raise forms.ValidationError(
                'Este correo electrónico ya está registrado.'
            )

        return email


# ==========================================
# FORMULARIO DE INICIO DE SESIÓN
# ==========================================

class LoginForm(AuthenticationForm):

    def __init__(self, *args, **kwargs):

        super().__init__(*args, **kwargs)

        self.fields['username'].label = 'Nombre de usuario'
        self.fields['password'].label = 'Contraseña'

        self.fields['username'].widget.attrs.update({
            'class': 'campo-formulario',
            'placeholder': 'Escribe tu usuario',
            'autocomplete': 'username',
        })

        self.fields['password'].widget.attrs.update({
            'class': 'campo-formulario',
            'placeholder': 'Escribe tu contraseña',
            'autocomplete': 'current-password',
        })


# ==========================================
# FORMULARIO DE LIBROS
# ==========================================

class LibroForm(forms.ModelForm):

    class Meta:

        model = Libro

        fields = [
            'titulo',
            'autor',
            'editorial',
            'isbn',
            'categoria',
            'descripcion',
            'precio',
            'descuento',
            'imagen',
            'existencias',
            'formato',
            'condicion',
            'idioma',
            'paginas',
            'importado',
            'envio_rapido',
            'novedad',
            'destacado',
            'disponible',
        ]

        labels = {
            'titulo': 'Título del libro',
            'autor': 'Autor',
            'editorial': 'Editorial',
            'isbn': 'ISBN',
            'categoria': 'Categoría',
            'descripcion': 'Descripción del libro',
            'precio': 'Precio (MXN)',
            'descuento': 'Descuento (%)',
            'imagen': 'Portada del libro',
            'existencias': 'Existencias',
            'formato': 'Formato',
            'condicion': 'Condición',
            'idioma': 'Idioma',
            'paginas': 'Número de páginas',
            'importado': 'Libro importado',
            'envio_rapido': 'Envío rápido',
            'novedad': 'Novedad',
            'destacado': 'Libro destacado',
            'disponible': 'Disponible para venta',
        }

        widgets = {

            'descripcion': forms.Textarea(
                attrs={
                    'rows': 5,
                    'placeholder': 'Escribe una descripción del libro...',
                }
            ),

            'precio': forms.NumberInput(
                attrs={'min': '0.01', 'step': '0.01'}
            ),

            'descuento': forms.NumberInput(
                attrs={'min': '0', 'max': '100'}
            ),

            'existencias': forms.NumberInput(
                attrs={'min': '0'}
            ),

            'paginas': forms.NumberInput(
                attrs={'min': '0'}
            ),

            'imagen': forms.ClearableFileInput(
                attrs={
                    'accept': 'image/jpeg,image/png,image/webp'
                }
            ),

        }

    def __init__(self, *args, **kwargs):

        super().__init__(*args, **kwargs)

        categorias = Categoria.objects.filter(activa=True)

        if self.instance.pk:
            categorias = Categoria.objects.filter(
                forms_categoria_activa()
                | forms_categoria_actual(self.instance.categoria_id)
            )

        self.fields['categoria'].queryset = categorias

        for nombre, campo in self.fields.items():

            if isinstance(campo.widget, forms.CheckboxInput):

                campo.widget.attrs.update({
                    'class': 'campo-checkbox'
                })

            else:

                campo.widget.attrs.update({
                    'class': 'campo-formulario'
                })

    def clean_descuento(self):

        descuento = self.cleaned_data['descuento']

        if descuento < 0 or descuento > 100:

            raise forms.ValidationError(
                'El descuento debe estar entre 0 y 100.'
            )

        return descuento

    def clean_imagen(self):

        imagen = self.cleaned_data.get('imagen')

        if imagen and imagen != self.instance.imagen:

            if imagen.size > 5 * 1024 * 1024:

                raise forms.ValidationError(
                    'La imagen no debe superar los 5 MB.'
                )

            if getattr(imagen, 'content_type', '') not in [
                'image/jpeg',
                'image/png',
                'image/webp',
            ]:

                raise forms.ValidationError(
                    'Selecciona una imagen JPG, PNG o WEBP.'
                )

        return imagen


# ==========================================
# CONSULTAS AUXILIARES DE CATEGORÍAS
# ==========================================

from django.db.models import Q


def forms_categoria_activa():
    return Q(activa=True)


def forms_categoria_actual(categoria_id):
    return Q(pk=categoria_id)



# ==========================================
# FORMULARIO DE CATEGORÍAS
# ==========================================

from django.utils.text import slugify


class CategoriaForm(forms.ModelForm):

    class Meta:

        model = Categoria

        fields = [
            'nombre',
            'descripcion',
            'icono',
            'activa',
        ]

        labels = {
            'nombre': 'Nombre de la categoría',
            'descripcion': 'Descripción',
            'icono': 'Icono de la categoría',
            'activa': 'Categoría activa',
        }

        widgets = {

            'nombre': forms.TextInput(
                attrs={
                    'placeholder': 'Ejemplo: Ciencia ficción'
                }
            ),

            'descripcion': forms.Textarea(
                attrs={
                    'rows': 4,
                    'placeholder': 'Escribe una descripción corta...'
                }
            ),

            'icono': forms.TextInput(
                attrs={
                    'placeholder': 'fa-solid fa-book'
                }
            ),

        }

    def __init__(self, *args, **kwargs):

        super().__init__(*args, **kwargs)

        for nombre, campo in self.fields.items():

            if isinstance(campo.widget, forms.CheckboxInput):

                campo.widget.attrs.update({
                    'class': 'campo-checkbox'
                })

            else:

                campo.widget.attrs.update({
                    'class': 'campo-formulario'
                })

    def clean_nombre(self):

        nombre = self.cleaned_data['nombre'].strip()

        categorias = Categoria.objects.filter(
            nombre__iexact=nombre
        )

        if self.instance.pk:

            categorias = categorias.exclude(
                pk=self.instance.pk
            )

        if categorias.exists():

            raise forms.ValidationError(
                'Ya existe una categoría con este nombre.'
            )

        return nombre

    def save(self, commit=True):

        categoria = super().save(commit=False)

        if not categoria.slug:

            slug_base = slugify(categoria.nombre)[:90] or 'categoria'

            slug = slug_base

            contador = 1

            while Categoria.objects.filter(
                slug=slug
            ).exclude(pk=categoria.pk).exists():

                slug = f'{slug_base}-{contador}'

                contador += 1

            categoria.slug = slug

        if commit:

            categoria.save()

        return categoria


    # ==========================================
# FORMULARIO DE RESEÑAS
# ==========================================

from .models import Resena


class ResenaForm(forms.ModelForm):

    calificacion = forms.TypedChoiceField(

        choices=[
            (1, '1 estrella'),
            (2, '2 estrellas'),
            (3, '3 estrellas'),
            (4, '4 estrellas'),
            (5, '5 estrellas'),
        ],

        coerce=int,

        widget=forms.RadioSelect,

        label='Calificación'

    )

    class Meta:

        model = Resena

        fields = [
            'calificacion',
            'comentario',
        ]

        labels = {

            'comentario': 'Tu opinión sobre el libro',

        }

        widgets = {

            'comentario': forms.Textarea(

                attrs={

                    'class': 'campo-formulario',

                    'rows': 5,

                    'maxlength': 1500,

                    'placeholder':
                        'Cuéntanos qué te pareció este libro...',

                }

            ),

        }

    def clean_comentario(self):

        comentario = self.cleaned_data[
            'comentario'
        ].strip()

        if len(comentario) < 10:

            raise forms.ValidationError(
                'Escribe una opinión de al menos 10 caracteres.'
            )

        return comentario



    # ==========================================
# FORMULARIO DE CONFIRMACIÓN DE COMPRA
# ==========================================

from .models import Pedido


class CheckoutForm(forms.ModelForm):

    class Meta:

        model = Pedido

        fields = [
            'nombre_completo',
            'email',
            'telefono',
            'direccion',
            'colonia',
            'codigo_postal',
            'ciudad',
            'estado_envio',
            'referencias',
            'metodo_pago',
        ]

        labels = {
            'nombre_completo': 'Nombre completo',
            'email': 'Correo electrónico',
            'telefono': 'Teléfono',
            'direccion': 'Calle y número',
            'colonia': 'Colonia',
            'codigo_postal': 'Código postal',
            'ciudad': 'Ciudad o municipio',
            'estado_envio': 'Estado',
            'referencias': 'Referencias del domicilio',
            'metodo_pago': 'Método de pago',
        }

        widgets = {

            'referencias': forms.Textarea(
                attrs={
                    'rows': 3,
                    'placeholder': 'Indicaciones adicionales del domicilio'
                }
            ),

            'telefono': forms.TextInput(
                attrs={
                    'maxlength': 10,
                    'inputmode': 'numeric',
                    'placeholder': '10 dígitos'
                }
            ),

            'codigo_postal': forms.TextInput(
                attrs={
                    'maxlength': 5,
                    'inputmode': 'numeric',
                    'placeholder': '5 dígitos'
                }
            ),

            'metodo_pago': forms.RadioSelect(),

        }

    def __init__(self, *args, **kwargs):

        super().__init__(*args, **kwargs)

        for nombre, campo in self.fields.items():

            if nombre != 'metodo_pago':

                campo.widget.attrs.update({
                    'class': 'campo-formulario'
                })

    def clean_telefono(self):

        telefono = self.cleaned_data['telefono'].strip()

        if len(telefono) != 10 or not telefono.isascii() or not telefono.isdigit():

            raise forms.ValidationError(
                'Ingresa un teléfono válido de 10 dígitos.'
            )

        return telefono

    def clean_codigo_postal(self):

        codigo = self.cleaned_data['codigo_postal'].strip()

        if len(codigo) != 5 or not codigo.isascii() or not codigo.isdigit():

            raise forms.ValidationError(
                'Ingresa un código postal de 5 dígitos.'
            )

        return codigo




    # ==========================================
# FORMULARIO DE ADMINISTRACIÓN DE USUARIOS
# ==========================================

class UsuarioAdminForm(forms.ModelForm):

    first_name = forms.CharField(
        max_length=150,
        required=True,
        label='Nombre'
    )

    last_name = forms.CharField(
        max_length=150,
        required=True,
        label='Apellidos'
    )

    email = forms.EmailField(
        required=True,
        label='Correo electrónico'
    )

    class Meta:

        model = User

        fields = [
            'first_name',
            'last_name',
            'username',
            'email',
        ]

        labels = {
            'username': 'Nombre de usuario',
        }

    def __init__(self, *args, **kwargs):

        super().__init__(*args, **kwargs)

        for nombre, campo in self.fields.items():

            campo.widget.attrs.update({

                'class': 'campo-formulario'

            })

    def clean_email(self):

        email = self.cleaned_data['email'].strip().lower()

        usuarios = User.objects.filter(
            email__iexact=email
        ).exclude(
            pk=self.instance.pk
        )

        if usuarios.exists():

            raise forms.ValidationError(
                'Este correo electrónico ya pertenece a otro usuario.'
            )

        return email