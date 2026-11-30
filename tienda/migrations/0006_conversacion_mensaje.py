from django.conf import settings
from django.db import migrations, models

import django.db.models.deletion


class Migration(migrations.Migration):

    dependencies = [

        ('tienda', '0005_favorito'),

        migrations.swappable_dependency(
            settings.AUTH_USER_MODEL
        ),

    ]

    operations = [

        # ==========================================
        # CREAR TABLA DE CONVERSACIONES
        # ==========================================

        migrations.CreateModel(

            name='Conversacion',

            fields=[

                (
                    'id',
                    models.BigAutoField(
                        auto_created=True,
                        primary_key=True,
                        serialize=False,
                        verbose_name='ID'
                    )
                ),

                (
                    'fecha_creacion',
                    models.DateTimeField(
                        auto_now_add=True
                    )
                ),

                (
                    'fecha_actualizacion',
                    models.DateTimeField(
                        auto_now=True
                    )
                ),

                (
                    'cliente',
                    models.OneToOneField(
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name='conversacion_soporte',
                        to=settings.AUTH_USER_MODEL
                    )
                ),

            ],

            options={

                'verbose_name': 'Conversación',

                'verbose_name_plural': 'Conversaciones',

                'ordering': ['-fecha_actualizacion'],

            },

        ),


        # ==========================================
        # CREAR TABLA DE MENSAJES
        # ==========================================

        migrations.CreateModel(

            name='Mensaje',

            fields=[

                (
                    'id',
                    models.BigAutoField(
                        auto_created=True,
                        primary_key=True,
                        serialize=False,
                        verbose_name='ID'
                    )
                ),

                (
                    'contenido',
                    models.TextField(
                        max_length=2000
                    )
                ),

                (
                    'enviado_por_admin',
                    models.BooleanField(
                        default=False
                    )
                ),

                (
                    'leido',
                    models.BooleanField(
                        default=False
                    )
                ),

                (
                    'fecha_envio',
                    models.DateTimeField(
                        auto_now_add=True
                    )
                ),

                (
                    'fecha_lectura',
                    models.DateTimeField(
                        blank=True,
                        null=True
                    )
                ),

                (
                    'conversacion',
                    models.ForeignKey(
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name='mensajes',
                        to='tienda.conversacion'
                    )
                ),

                (
                    'remitente',
                    models.ForeignKey(
                        on_delete=django.db.models.deletion.PROTECT,
                        related_name='mensajes_enviados',
                        to=settings.AUTH_USER_MODEL
                    )
                ),

            ],

            options={

                'verbose_name': 'Mensaje',

                'verbose_name_plural': 'Mensajes',

                'ordering': ['fecha_envio', 'id'],

                'indexes': [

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

                ],

            },

        ),

    ]
