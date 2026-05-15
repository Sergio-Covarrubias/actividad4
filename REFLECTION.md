**1. Volviendo a empezar. Si tuvieras que rediseñar tu modelo desde cero hoy, ¿qué cambiarías? Piensa en ese momento durante la implementación en el que dijiste "esto debí haberlo hecho diferente". ¿Qué fue, y qué información te faltaba al inicio que solo descubriste cuando empezaste a escribir queries?**

Primero alinearía desde el inicio cómo listar películas con nombres de género y actores porque actualmente el backend crea la respuesta en la función que serializa cada película en el router de películas leyendo la colección movies y luego consultando genres con una sola búsqueda por lista de ids y cada actor del cast con una búsqueda por id dentro de un bucle, lo que funciona, pero me obligó a pensar el orden de las consultas y el caso de actores faltantes. Al inicio solo tenía el diagrama de colecciones y no tenía claro cuántas idas y vueltas haría el API por cada fila de tabla en el frontend.

Segundo, definiría antes si quiero denormalizar nombres de género dentro de movies solo para lectura o si acepto siempre dos pasos. Esa decisión no estaba escrita al abrir el proyecto y solo apareció cuando quise que la UI mostrara partes legibles sin que el usuario vea solo identificadores de objeto.

**2. La conversación con tu modelo. Mientras construías el CRUD, ¿hubo alguna operación que se sintió incómoda o forzada? ¿Una donde tuviste que hacer dos o tres queries para algo que en SQL hubiera sido un JOIN trivial? Descríbela. ¿Crees que ese dolor era inherente a NoSQL, o era una consecuencia de cómo se modeló?**

Lo más incómodo fue enriquecer cada película para la lista porque para géneros al menos hay una sola consulta con todos los ids. Para el reparto el código hace una consulta por cada línea del cast dentro de un bucle en la misma función que arma la respuesta mientas que en SQL sería un join a una tabla de actores o una consulta común con tabla y listo.

Ese dolor no es una ley de NoSQL sino que es causado por cómo modelé referencias a actores sin traer el nombre embebido y de cómo elegí resolverlo en Python en lugar de una sola agregación con lookup en el motor. Podría haber cargado todos los actores de la película con una búsqueda por lista de ids como hice con géneros o guardar el nombre denormalizado en cada línea del cast. Entonces el incómodo fue por el camino práctico que tomé en el router no porque Mongo obligue siempre a muchas consultas seguidas.

**3. La pregunta honesta. Para el dominio de MovieStream específicamente (no para "aplicaciones modernas" en abstracto) ¿realmente NoSQL fue mejor opción que el modelo relacional original? Argumenta tu respuesta tomando en cuenta tu experiencia construyendo la app, no lo que dice la teoría. Si tu respuesta es "depende", explica de qué.**

Depende de qué parte del dominio miras porque para películas con crew studio y awards en un solo documento y estructura flexible me fue cómodo encajar lo que en Oracle ya venía como JSON en la tabla de película pues una lectura por id devuelve casi todo lo que muestras en ficha sin pensar en muchas tablas hijas.

Para cosas como activities y sales con referencias a cliente película y género la experiencia fue parecida a un modelo relacional. Validar borrado de género con comprobaciones en tres colecciones en el router de géneros se siente como reglas de clave foránea que el motor SQL haría gratis por lo que NoSQL no me ahorró trabajo frente al SQL original.

En resumen para MovieStream mixto NoSQL ayudó en el catálogo rico pero sentí que era molesto para cumplir las reglas de integridad que igual tuve que programar a mano, además de que, si el se requieren reportes y analíticas para estos datos, seguiría pensando tablas y si fuera solo fichas de contenido con poco join pensaría documentos.

Honestamente, para este caso siento que SQL sigue siendo mejor pues, a pesar de que NoSQL me evitó definir tablas auxiliares para datos como el reparto, usar JSON en SQL con denormalización controlada (como ya hace la solución original en Oracle) me parece una opción más clara que pasar todo a NoSQL.

La razón es que en SQL los datos suelen organizarse según cómo se relacionan entre sí, lo que da mucha flexibilidad en el tipo de consultas mientras que en NoSQL el modelo suele optimizarse para cómo se lee la información. Por eso NoSQL puede ser más barato o rápido en los accesos concretos para los que se diseñó, por ejemplo leer una película en un solo documento. Pero si necesitas consultas que lean muchas tablas, SQL suele ser más directa y ahorra trabajo manual.

Y dada la naturaleza de generar reportes y usar analítica para identificar tendencias entre clientes y películas que ven, por lo general las consultas pueden volverse muy específicas e involucrar muchas tablas. Por eso la flexibilidad en el tipo de consultas me parece más importante aquí que la flexibilidad solo al modelar los datos. De hecho, por esto mismo mi solución en MongoDB acabó con más referencias y menos datos embebidos.
