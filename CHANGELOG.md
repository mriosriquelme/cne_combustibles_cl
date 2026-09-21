# Changelog

## 0.6.0

### Corregido

- **La integración dejaba de actualizar cuando expiraba el token.** La API de la
  CNE responde con HTTP 200 y un cuerpo
  `{"status": "Authorization Token not found"}` en vez de un 401, así que ni el
  reintento con renovación de token ni el flujo de reautenticación llegaban a
  dispararse y todos los sensores quedaban en `unavailable`. Ahora el error se
  detecta por el contenido: se renueva el token automáticamente y, si vuelve a
  fallar, se solicita reautenticación.

### Añadido

- **Estaciones en el mapa de Home Assistant.** Nueva plataforma `geo_location`
  que publica las estaciones más cercanas del radio como entidades de mapa, con
  la distancia como estado y los precios por combustible en los atributos. La
  cantidad la controla la opción «Cantidad de estaciones en el Top».
- Tests del aplanado de precios de la API.

### Cambiado

- **El sensor «Estación más cercana» ya no expone `nearby_stations` ni
  `prices`.** Esa información ahora vive en las entidades de mapa, lo que evita
  que el recorder guarde listas largas en cada actualización. Se añade
  `stations_on_map` con la cantidad de estaciones publicadas.

## 0.5.0

### Corregido

- El estado de los sensores «Dónde cargar» se recorta a 255 caracteres, el
  máximo que acepta Home Assistant.
- La ubicación de Home Assistant se lee en cada actualización, no solo al
  cargar la integración.
- Los errores inesperados del flujo de configuración quedan registrados en el
  log en lugar de descartarse en silencio.

### Añadido

- `state_class: measurement` en todos los sensores numéricos, lo que habilita
  estadísticas de largo plazo y gráficos de tendencia.
- Los sensores quedan `unavailable` cuando no hay datos, en lugar de `unknown`.
- Validación de tipo de atención: ya no es posible desactivar a la vez los
  precios asistidos y los de autoservicio.
- Flujo de reconfiguración para cambiar credenciales y filtros sin borrar la
  integración.
- `icons.json` en lugar de iconos codificados en el descriptor del sensor.
- Plantillas de issue y de pull request.

### Cambiado

- El procesamiento de distancias se ejecuta fuera del bucle de eventos.
- Traducción al inglés completada: faltaban `tank_capacity_l` y los cinco
  sensores de ubicación.
- El flujo de configuración usa `ConfigFlowResult` y `_get_reauth_entry()`.
- CI unificado en un solo workflow que además ejecuta los tests.

## 0.4.0

- Añade sensores de recomendación “Dónde cargar” para cada combustible.
- Añade capacidad configurable del estanque.
- Añade costo estimado de llenar el estanque.
- Añade comparación con la estación más cercana que vende el mismo combustible.
- Añade ahorro estimado por estanque.
- Mejora el dashboard oficial con dirección, distancia, tipo de atención y Google Maps.
- Incorpora README completo, capturas y nueva identidad visual.

## 0.3.0

- Nombre visible unificado como Chile Combustibles.
- Opciones configurables desde la interfaz.
- Top de estaciones, precio promedio y diagnósticos.
