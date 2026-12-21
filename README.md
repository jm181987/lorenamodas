# Lorena Modas

Tienda en portugués con pedidos por WhatsApp. Los importes son de referencia. La bolsa dura una sesión y los pedidos se coordinan por WhatsApp.

## Coolify

1. Crear una aplicación desde https://github.com/jm181987/lorenamodas en la rama main con Dockerfile en la raíz.
2. Configurar el puerto interno 3000, un dominio HTTPS y la ruta de salud `/health`.
3. Añadir como secretos de ejecución `DATABASE_URL` (URL de PostgreSQL) y `ADMIN_PASSWORD` (contraseña aleatoria independiente, mínimo 16 caracteres). Evitar incluirlos en la compilación.
4. Comprobar que el servidor puede conectar a PostgreSQL y que el usuario tiene permiso de crear la tabla `lorena_site`. Desplegar y verificar que /health responde ok.
5. Abrir /admin. Revisar la vista previa y publicar. La versión anterior se carga como borrador y requiere volver a publicar.

El primer inicio importa seed.json. Los siguientes conservan la edición guardada. Respaldar PostgreSQL antes de cambios importantes. Mantener media/ en el repositorio para las fotos originales. Las nuevas fotos se almacenan en el documento de la tienda. Límite de 3 MB por archivo y 24 MB por solicitud incluyendo la codificación. Para catálogos grandes usar enlaces HTTPS.

El editor avanzado permite ejecutar código en la tienda. Reservar la clave para administradores de confianza. Para cambiarla, actualizar ADMIN_PASSWORD y reiniciar. Al cambiar categorías actualizar también los productos y los destinos en colecoes. Mantener Tudo en primer lugar.

## Metadatos y enlaces compartidos

En Coolify se puede definir SITE_URL con el origen HTTPS público, sin ruta, para fijar el dominio canónico. Si se omite se usa el dominio de la solicitud con HTTPS. En /admin → Configurações se editan título, descripción, URL HTTPS de imagen social y texto alternativo. Dejar la URL vacía usa /og.jpg (1200 × 630). Los cambios de metadatos se aplican también a las tiendas ya inicializadas.

## Disponibilidad en Coolify

Usar el puerto interno 3000 (o el mismo valor que PORT) y HTTP para la conexión interna. El Dockerfile incluye una prueba de /health que verifica el proceso web sin depender de PostgreSQL. /admin/health devuelve 503 si el panel no está configurado o la última sincronización falló. No usar esta segunda ruta para el enrutamiento público.

Al arrancar se sirve el catálogo original hasta la primera sincronización. Durante una interrupción posterior se conserva la última versión en memoria hasta reiniciar el contenedor. Se reintenta cada 15 segundos. Las escrituras requieren la base de datos y la contraseña administrativa.
