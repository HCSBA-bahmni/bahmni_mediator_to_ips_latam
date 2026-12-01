# AtomFeed con OpenMRS 2.6

El consumidor autentica la cuenta existente en REST y usa la cookie de esa sesión para leer el feed Atom por HTTPS. Esta secuencia se verificó después del corte de OpenMRS 2.6.15. Tanto el login como la lectura del feed validan la CA de OpenMRS.

Conservar `ATOM_FEED_URL`, `OPENMRS_USER`, `OPENMRS_PASS` y los destinos OpenHIM en el archivo de entorno privado de la instalación. Apuntar `HIS_ATOMFEED_CA_FILE` al certificado de CA y `HIS_ATOMFEED_CHECKPOINT_FILE` al archivo persistente existente de `seen_entries.json`. Ambas rutas deben ser absolutas. Guardar una copia del checkpoint y registrar su hash y el número de entradas con el consumidor detenido.

Agregar `docker-compose.openmrs26-feed.yml` al final de los archivos activos del mismo proyecto. El bind del script permite conservar la imagen instalada. Este ejemplo supone que los dos archivos de Compose y el checkout versionado están en el mismo directorio.

```sh
docker compose -f docker-compose.yml -f docker-compose.openmrs26-feed.yml config --quiet
docker compose -f docker-compose.yml -f docker-compose.openmrs26-feed.yml up -d --no-deps --no-build --pull never feed-mediator
```

Verificar que el feed entregue XML Atom, que el consumidor esté activo y que las entradas previas sigan en el checkpoint después de una lectura. Para revertir el script, volver a la composición anterior con el mismo volumen de estado.
