# Documentación de Endpoints (Contratos y Errores)

Este documento describe de forma detallada los contratos de cada endpoint: autenticación requerida, cuerpo de la petición, estructura de la respuesta, códigos de error tipados y recomendaciones para resolverlos. Complementa la arquitectura general en [docs/arquitectura.md](arquitectura.md) y la guía de errores en [docs/errores.md](errores.md).

Todos los endpoints usan el mismo sobre de respuesta definido en [src/Http/Response.php](../src/Http/Response.php):
