# Modelo documental MovieStream (MongoDB)

Este documento traduce el modelo relacional de Oracle descrito en `ddl.sql` a un modelo equivalente en MongoDB. Las decisiones siguen el uso típico de MovieStream: catálogo compartido (géneros, segmentos), catálogo de contenido (películas) con metadatos ricos, clientes con perfiles analíticos y hechos de negocio (actividades de uso y ventas).

## Resumen ejecutivo

| Relación relacional (tablas) | Decisión en MongoDB | Dirección de referencias |
|-----------------------------|---------------------|---------------------------|
| `CUSTOMER_SEGMENT` ↔ `CUSTOMER` | **Referenciar** | `customers.segment_id` → `customer_segments._id` (solo hacia el segmento) |
| `GENRE` ↔ `MOVIE` / hechos | **Referenciar** | `movies.genre_ids[]`, `activities.genre_id`, `sales.genre_id` → `genres._id` |
| `ACTOR` (no existía en Oracle; cast en JSON) | **Referenciar** desde película | `movies.cast[].actor_id` → `actors._id` |
| `MOVIE` (crew, studio, premios, etc.) | **Embeber** como subdocumentos/arrays | Contenido dentro de `movies` |
| `CUSTOMER` ↔ hechos | **Referenciar** | `activities.customer_id`, `sales.customer_id` → `customers._id` |
| `MOVIE` ↔ hechos | **Referenciar** | `activities.movie_id`, `sales.movie_id` → `movies._id` |
| `ACTIVITY`, `CUSTSALES` | Colecciones propias con refs | Sin embeber hechos dentro del cliente (evita documentos gigantes) |

**¿Embeber o referenciar?**  
- **Referenciar** cuando el dato es compartido por muchos documentos (género, segmento, película, cliente, actor) o cuando los hechos crecen en el tiempo (actividades, ventas).  
- **Embeber** cuando el dato es específico de la película y se consulta casi siempre junto con ella (equipo técnico, estudio, premios en formato flexible).

**¿Cuántas colecciones quedan?** **7**: `customer_segments`, `genres`, `actors`, `customers`, `movies`, `activities`, `sales`.

---

## Diagrama de referencias (lectura rápida)

```mermaid
flowchart LR
  subgraph dims [Dimensiones]
    customer_segments
    genres
    actors
  end
  subgraph people [Personas]
    customers
  end
  subgraph content [Contenido]
    movies
  end
  subgraph facts [Hechos]
    activities
    sales
  end
  customers --> customer_segments
  movies --> genres
  movies --> actors
  activities --> customers
  activities --> movies
  activities --> genres
  sales --> customers
  sales --> movies
  sales --> genres
```

---

## Colecciones y ejemplos de documento

Los `_id` son `ObjectId` de MongoDB (equivalente lógico a claves sustitutas del modelo relacional).

### 1. `customer_segments`

Catálogo pequeño y estable. **Referenciado** por clientes.

```json
{
  "_id": { "$oid": "674000000000000000000001" },
  "legacy_segment_id": 1,
  "name": "Familias urbanas",
  "short_name": "URB_FAM"
}
```

### 2. `genres`

Catálogo compartido. **Referenciado** por películas (`genre_ids`), actividades y ventas.

```json
{
  "_id": { "$oid": "674000000000000000000010" },
  "legacy_genre_id": 3,
  "name": "Ciencia ficción"
}
```

### 3. `actors`

No existía como tabla en Oracle (el reparto iba en `MOVIE.CAST` JSON). Aquí se **normaliza** para cumplir el dominio de prueba (actores como entidades) y permitir enlazar el mismo actor en varias películas sin duplicar nombre en cada documento.

```json
{
  "_id": { "$oid": "674000000000000000000020" },
  "name": "Elena Rivas"
}
```

### 4. `customers`

Perfil alineado con la tabla `CUSTOMER`. **Referencia** al segmento.

```json
{
  "_id": { "$oid": "674000000000000000000030" },
  "legacy_cust_id": 101,
  "segment_id": { "$oid": "674000000000000000000001" },
  "last_name": "López",
  "first_name": "María",
  "email": "maria.lopez@example.com",
  "city": "Guadalajara",
  "country": "México",
  "age": 34,
  "gender": "F",
  "income": 52000
}
```

*(El resto de campos del DDL pueden almacenarse con los mismos nombres en snake_case; el seed y la API pueden usar un subconjunto para la demo.)*

### 5. `movies`

Campos escalares como en `MOVIE`. **Referencias**: `genre_ids[]`, `cast[]` con `actor_id`. **Embebido**: `crew`, `studio`, `awards`, `nominations` (equivalente a los JSON Oracle).

```json
{
  "_id": { "$oid": "674000000000000000000040" },
  "legacy_movie_id": 501,
  "sku": "MV-00501",
  "title": "Horizonte rojo",
  "year": 2021,
  "summary": "Una tripulación afronta un fenómeno en el borde del sistema solar.",
  "runtime": "118 min",
  "opening_date": { "$date": "2021-09-10T00:00:00Z" },
  "list_price": 129.0,
  "views": 125000,
  "genre_ids": [{ "$oid": "674000000000000000000010" }],
  "cast": [
    { "actor_id": { "$oid": "674000000000000000000020" }, "role": "Capitana Vega" }
  ],
  "crew": [{ "name": "I. Soto", "job": "Director" }],
  "studio": { "name": "Andes Pictures", "country": "CL" },
  "awards": [{ "name": "Premio Fénix", "year": 2022, "category": "Mejor sonido" }],
  "nominations": [{ "name": "Ariel", "year": 2022, "category": "Mejor dirección" }],
  "image_url": "https://example.com/posters/horizonte.jpg",
  "wiki_article": "Horizonte_rojo_(película)"
}
```

### 6. `activities`

Equivalente a `ACTIVITY`. **Referencias** a cliente, película y género. `activity_type` amplía el modelo para ratings (`rate`) además de vistas u otras acciones.

```json
{
  "_id": { "$oid": "674000000000000000000050" },
  "customer_id": { "$oid": "674000000000000000000030" },
  "movie_id": { "$oid": "674000000000000000000040" },
  "genre_id": { "$oid": "674000000000000000000010" },
  "activity_type": "view",
  "rating": null,
  "os": "Android",
  "app": "MovieStream",
  "device": "phone",
  "activity_time": { "$date": "2025-04-02T21:15:00Z" }
}
```

### 7. `sales`

Equivalente a `CUSTSALES`. `day_id` se modela como **fecha** (no hay FK a dimensión tiempo).

```json
{
  "_id": { "$oid": "674000000000000000000060" },
  "day_id": { "$date": "2025-04-03T00:00:00Z" },
  "customer_id": { "$oid": "674000000000000000000030" },
  "movie_id": { "$oid": "674000000000000000000040" },
  "genre_id": { "$oid": "674000000000000000000010" },
  "app": "MovieStream",
  "device": "tv",
  "os": "Tizen",
  "payment_method": "card",
  "list_price": 129.0,
  "discount_type": "member",
  "discount_percent": 15,
  "actual_price": 109.65
}
```

---

## Consultas: más fáciles vs. más difíciles

### Más fáciles (favorecidas por este modelo)

- **Película con metadatos ricos en una sola lectura**: al embeber `crew`, `studio`, `awards`, `nominations`, un `findOne` en `movies` devuelve el documento completo sin joins.
- **Hechos por cliente o por película**: índices y filtros sobre `activities` / `sales` por `customer_id` o `movie_id` (patrón de “fact table” por colección).
- **Catálogo de géneros o segmentos**: colecciones pequeñas, actualización centralizada.

### Más difíciles (coste típico en documental)

- **Informe que cruza muchas entidades con agregaciones complejas** (p. ej. ventas + detalle de cliente + jerarquía de segmento + texto de película): requiere `$lookup` en cadena o varias consultas y ensamblado en la aplicación (similar a joins SQL).
- **Integridad referencial**: Mongo no valida FKs; hay que validar en la API (p. ej. no borrar un género si sigue referenciado).
- **Listado de películas con nombres de género y reparto resuelto**: implica `$lookup` o consultas adicionales a `genres` y `actors` (la API de esta actividad puede resolverlo al serializar la respuesta).

---

## Justificación breve por relación del ERD original

1. **`CUSTOMER_SEGMENT` – `CUSTOMER`**: referencia unidireccional desde cliente hacia segmento; evita duplicar nombre de segmento en miles de clientes y permite renombrar el segmento en un solo documento.

2. **`GENRE` – `MOVIE` / hechos**: referencia por `ObjectId`; un género compartido por muchas películas y hechos. El JSON `GENRE` de Oracle se sustituye por `genre_ids` como fuente de verdad única para enlazar con actividades y ventas.

3. **`MOVIE` (cast/crew/…)**: cast hacia `actors` por referencia; resto de JSON Oracle embebido en `movies` por cohesión de lectura y flexibilidad de esquema.

4. **`ACTIVITY` / `CUSTSALES`**: colecciones separadas con referencias; evita crecimiento ilimitado embebido en `customers` o `movies` y replica el modelo analítico relacional.

Este diseño equilibra **lectura rápida del catálogo** (película como documento rico) con **hechos normalizados** (actividades y ventas) y **catálogos reutilizables** (géneros, segmentos, actores).

---

## Comportamiento de la API y la interfaz

Esta sección enlaza el modelo documental con lo que hace la aplicación web de demo (FastAPI + frontend estático) y responde a las preguntas habituales de la consigna.

### ¿Cómo se crea (o edita) una película con sus géneros?

En el formulario de **Películas**, los géneros se eligen en un `<select multiple>` alimentado con `GET /api/genres`. Al guardar, el frontend envía un JSON con el array `genre_ids` (cadenas hex de `ObjectId`).

En el backend (`POST /api/movies` y `PUT /api/movies/{id}`), antes de insertar o actualizar se comprueba que **cada id exista** en la colección `genres` (`count_documents` con `$in`). Si falta alguno, la API responde **400** con un mensaje claro y no escribe el documento. Así se evitan referencias rotas sin usar transacciones obligatorias en cada operación.

### ¿Qué pasa al borrar un género que está siendo referenciado?

La API implementa una política de **rechazo**: `DELETE /api/genres/{id}` comprueba si el `ObjectId` aparece en `movies.genre_ids`, en `activities.genre_id` o en `sales.genre_id`. Si existe al menos una referencia, responde **409 Conflict** con un texto que indica qué tipo de hecho bloquea el borrado.

En la interfaz, ese mensaje se muestra en el toast de error. El usuario debe reasignar o borrar antes los datos dependientes (por ejemplo, quitar el género de las películas en edición), o no eliminar el género. Es una decisión explícita de **integridad en la capa de aplicación**, típica cuando no hay FKs nativas como en SQL.

### ¿Cómo se muestran los datos relacionados al usuario?

Para **películas**, el listado y el detalle usan la misma serialización en el backend:

1. Se lee el documento de `movies` (con `genre_ids` y `cast` con `actor_id`).
2. Se consultan los nombres en `genres` y `actors` con filtros `$in` sobre los ids referenciados.
3. La respuesta JSON incluye arrays derivados: `genres` (id + nombre) y `cast` (actor_id, actor_name, role).

No es obligatorio usar `$lookup` en una sola agregación de MongoDB; el ensamblado en Python es más legible para esta demo y evita una pipeline larga. La UI pinta chips con los nombres de género y, en edición, vuelve a pedir `GET /api/movies/{id}` para rellenar géneros seleccionados y filas de reparto.

En conjunto, las **decisiones de modelo** (referencias a géneros y actores, metadatos embebidos en la película) se reflejan directamente en cómo la API valida y enriquece las respuestas para el usuario final.
