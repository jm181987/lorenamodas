# Lorena Modas

[Tienda](https://lorenamodas.knjpro.site/) · [Panel de administración](https://lorenamodas.knjpro.site/admin)

Catálogo de moda femenina en portugués de Brasil. Los precios son de referencia. La bolsa conserva los artículos durante la sesión y la compra se coordina por WhatsApp.

## Editar la tienda

Entra en el panel con la contraseña de administración. En el celular, pulsa **Menu** para abrir la navegación. Los nombres de los botones se muestran aquí tal como aparecen en el panel.

| Para cambiar | Abre |
| --- | --- |
| Productos, precios, descripciones y orden | **Produtos** |
| Fotos, leyendas y enlaces de la galería | **Fotos do Instagram** |
| Categorías, tallas y franjas de texto | **Categorias e tamanhos** |
| Logo, portada y accesos a las categorías | **Menu e logo**, **Capa** y **Coleções** |
| Dirección, atención y textos de la bolsa | **Contato**, **Rodapé** y **Sacola** |
| WhatsApp, Instagram, título, descripción e imagen social | **Links e divulgação** |

### Crear un producto o cambiar una foto

1. En **Produtos**, pulsa **+ Novo produto** o busca una pieza por nombre o categoría y abre su tarjeta.
2. Pulsa **Escolher foto** o **Trocar foto**. Selecciona un JPG, PNG o WebP de hasta **3 MB**. También puedes usar **Usar link de imagem** con una URL HTTPS.
3. Revisa la miniatura, el nombre, la categoría, el precio en reales y la descripción. **Concluir edição** vuelve al catálogo y conserva los cambios en la pestaña.
4. Pulsa **Ver prévia** para revisar la tienda. Después, pulsa **Publicar** y confirma. Espera a que aparezca **Publicado** con el número de versión.

**Publicar guarda todos los cambios de la pestaña.** Si cierras o recargas antes de publicar, pierdes el borrador. Para recuperar la publicación previa, elige **Versão anterior**. Esta acción reemplaza el borrador. Revisa la vista previa y vuelve a publicar para aplicar la restauración.

- Las fotos de **Capa**, **Coleções** y **Fotos do Instagram** se editan por separado de las fotos de producto.
- Cada solicitud de vista previa o publicación admite hasta **24 MB** para el documento completo, incluidas las fotos codificadas. Si alcanzas el límite, reduce las imágenes o usa enlaces HTTPS.
- Al renombrar una categoría, revisa los productos y los destinos de **Coleções**. El panel añade automáticamente el filtro **Tudo**.

### Enlaces compartidos y buscadores

En **Links e divulgação**, edita el título, la descripción y el texto alternativo. Para personalizar la tarjeta de Open Graph y X, indica una URL HTTPS pública de **1200 × 630 px**. Si la dejas vacía, se usa [la imagen predeterminada](https://lorenamodas.knjpro.site/og.jpg).

El servidor genera la URL canónica y los datos estructurados de la tienda. Los iconos del navegador y de Apple se sirven desde el repositorio.

## Despliegue en Coolify

Usa el [repositorio de GitHub](https://github.com/jm181987/lorenamodas), rama `main`, con el [Dockerfile](Dockerfile) de la raíz. Configura el dominio público con HTTPS, la conexión interna por HTTP y la comprobación de salud en `/health`.

| Variable de ejecución | Configuración |
| --- | --- |
| `DATABASE_URL` | Secreto de conexión a PostgreSQL. El usuario necesita crear la tabla `lorena_site` en la primera instalación y leer, insertar y actualizar datos. |
| `ADMIN_PASSWORD` | Secreto independiente para el panel. Usa una contraseña aleatoria de al menos 16 caracteres. |
| `SITE_URL` | `https://lorenamodas.knjpro.site`, sin ruta. Si se omite, se usa el dominio de la solicitud. |
| `PORT` | `3000` por defecto. Debe coincidir con el puerto interno configurado en Coolify. |

Mantén los secretos fuera de Git y de la compilación. Para cambiar la contraseña, actualiza `ADMIN_PASSWORD` y reinicia la aplicación. Limita el acceso a personas de confianza porque **Código da loja** permite editar HTML, CSS y JavaScript.

Los cambios publicados desde el panel se aplican sin redesplegar. Para actualizar el código, comprueba que Coolify haya desplegado el último commit de `main`. Si el despliegue automático está desactivado, usa **Redeploy**.

### Comprobar el servicio

| Ruta | Qué comprueba |
| --- | --- |
| [`/health`](https://lorenamodas.knjpro.site/health) | El servidor web responde. Usa esta ruta para el tráfico público. |
| [`/admin/health`](https://lorenamodas.knjpro.site/admin/health) | La contraseña está configurada y la última sincronización con la base de datos tuvo éxito. Devuelve 503 si el panel no está disponible. |

Si aparece **no available server**, revisa los registros del contenedor, el puerto interno y la ruta de salud. Si solo falla el panel, comprueba los secretos, los permisos de PostgreSQL y la conectividad desde el contenedor. La sincronización se reintenta cada 15 segundos.

### Persistencia y recuperación

Al iniciar, la tienda muestra el catálogo de [seed.json](seed.json) hasta la primera sincronización. Si aún no existe un registro, el servidor lo crea con ese contenido. Los despliegues posteriores conservan la edición guardada en PostgreSQL.

Si se interrumpe la conexión, la tienda mantiene en memoria la última versión sincronizada hasta que se reinicie el proceso. El panel requiere conexión para publicar.

Respalda PostgreSQL antes de cambios importantes. La tabla `lorena_site` guarda la versión actual, la anterior y las fotos subidas desde el panel. Conserva también [media/](media/) para las imágenes originales. Las imágenes enlazadas por URL dependen de su alojamiento externo.
