"""
Recrea desde cero las colecciones de MovieStream en MongoDB.
Ejecutar desde la carpeta backend:  python seed.py
Requiere DATABASE_URL en .env (o en el entorno).
"""

from __future__ import annotations

import os
import random
from datetime import datetime, timedelta, timezone

from dotenv import load_dotenv
from pymongo import MongoClient
from pymongo.uri_parser import parse_uri

from app.mongo_tls import mongo_client_kwargs

load_dotenv()

DATABASE_URL = os.environ.get("DATABASE_URL")
MONGODB_DB = os.environ.get("MONGODB_DB")

COLLECTIONS = [
    "activities",
    "sales",
    "movies",
    "customers",
    "actors",
    "genres",
    "customer_segments",
]


def database_name() -> str:
    if MONGODB_DB:
        return MONGODB_DB
    parsed = parse_uri(DATABASE_URL)
    name = parsed.get("database")
    if name:
        return name
    return "moviestream"


def main() -> None:
    if not DATABASE_URL:
        raise SystemExit("Falta DATABASE_URL en el entorno o en .env")

    client = MongoClient(DATABASE_URL, **mongo_client_kwargs())
    db = client[database_name()]

    for name in COLLECTIONS:
        db[name].drop()

    # --- Dimensiones ---
    seg_docs = [
        {"legacy_segment_id": 1, "name": "Hogares jóvenes urbanos", "short_name": "JOV_URB"},
        {"legacy_segment_id": 2, "name": "Profesionales de alto ingreso", "short_name": "PRO_HI"},
        {"legacy_segment_id": 3, "name": "Familias con niños", "short_name": "FAM_NI"},
        {"legacy_segment_id": 4, "name": "Adultos mayores activos", "short_name": "AMA_AC"},
    ]
    sids = db.customer_segments.insert_many(seg_docs).inserted_ids

    genre_docs = [
        {"legacy_genre_id": 1, "name": "Drama"},
        {"legacy_genre_id": 2, "name": "Comedia"},
        {"legacy_genre_id": 3, "name": "Ciencia ficción"},
        {"legacy_genre_id": 4, "name": "Suspenso"},
        {"legacy_genre_id": 5, "name": "Animación"},
    ]
    gids = db.genres.insert_many(genre_docs).inserted_ids

    actor_docs = [
        {"name": "Elena Rivas"},
        {"name": "Mateo Contreras"},
        {"name": "Valeria Soto"},
        {"name": "Diego Paredes"},
        {"name": "Camila Núñez"},
        {"name": "Andrés Mejía"},
        {"name": "Lucía Herrera"},
        {"name": "Javier Ortega"},
        {"name": "Paula Campos"},
        {"name": "Tomás Figueroa"},
    ]
    aids = db.actors.insert_many(actor_docs).inserted_ids

    first_names = [
        "María",
        "Luis",
        "Ana",
        "Carlos",
        "Sofía",
        "Jorge",
        "Patricia",
        "Ricardo",
        "Gabriela",
        "Fernando",
        "Laura",
        "Miguel",
        "Daniela",
        "Roberto",
        "Alejandra",
    ]
    last_names = [
        "López",
        "García",
        "Martínez",
        "Hernández",
        "Ruiz",
        "Díaz",
        "Morales",
        "Vega",
        "Castro",
        "Silva",
        "Torres",
        "Ramos",
        "Flores",
        "Peña",
        "Navarro",
    ]

    cust_docs = []
    for i in range(15):
        fn, ln = first_names[i], last_names[i]
        cust_docs.append(
            {
                "legacy_cust_id": 2001 + i,
                "segment_id": random.choice(sids),
                "last_name": ln,
                "first_name": fn,
                "email": f"{fn.lower()}.{ln.lower()}{i}@example.com",
                "city": random.choice(["Guadalajara", "Monterrey", "CDMX", "Mérida", "Puebla"]),
                "country": "México",
                "age": 22 + (i * 2) % 40,
                "gender": "F" if i % 3 == 0 else "M",
                "income": 35000 + i * 4200,
            }
        )
    cids = db.customers.insert_many(cust_docs).inserted_ids

    def gid_idx(*indices: int) -> list:
        return [gids[i] for i in indices]

    def cast_lines(*pairs: tuple[int, str]) -> list[dict]:
        return [{"actor_id": aids[ai], "role": role} for ai, role in pairs]

    year = datetime.now(timezone.utc).year
    movie_specs: list[dict] = [
        {
            "legacy_movie_id": 501,
            "title": "Horizonte rojo",
            "genre_idx": (2,),
            "cast": ((0, "Capitana Vega"), (1, "Ingeniero Mora")),
        },
        {
            "legacy_movie_id": 502,
            "title": "Risas en la oficina",
            "genre_idx": (1,),
            "cast": ((2, "Recepcionista Ana"), (3, "Jefe Ramírez")),
        },
        {
            "legacy_movie_id": 503,
            "title": "Sombras del barrio",
            "genre_idx": (3, 0),
            "cast": ((4, "Detective Salas"), (5, "Informante 7")),
        },
        {
            "legacy_movie_id": 504,
            "title": "El último tren a Querétaro",
            "genre_idx": (0, 3),
            "cast": ((6, "Lucía"), (7, "Mateo")),
        },
        {
            "legacy_movie_id": 505,
            "title": "Planetas lejanos",
            "genre_idx": (2,),
            "cast": ((8, "Comandante Ruiz"), (9, "IA VERA")),
        },
        {
            "legacy_movie_id": 506,
            "title": "Pan con chocolate",
            "genre_idx": (1, 0),
            "cast": ((0, "Panadera Mina"), (2, "Cliente fiel")),
        },
        {
            "legacy_movie_id": 507,
            "title": "Código cifrado",
            "genre_idx": (3, 2),
            "cast": ((1, "Hacker Grey"), (4, "Agente Ortega")),
        },
        {
            "legacy_movie_id": 508,
            "title": "La casa del lago",
            "genre_idx": (0,),
            "cast": ((3, "Arquitecto Iván"), (6, "Visitante Clara")),
        },
        {
            "legacy_movie_id": 509,
            "title": "Robot con corazón",
            "genre_idx": (2, 4),
            "cast": ((5, "Voz del robot"), (7, "Niño Leo")),
        },
        {
            "legacy_movie_id": 510,
            "title": "Noche de tormenta",
            "genre_idx": (3,),
            "cast": ((8, "Taxista Noé"), (9, "Pasajera misteriosa")),
        },
        {
            "legacy_movie_id": 511,
            "title": "Amigos improbables",
            "genre_idx": (1,),
            "cast": ((2, "Paula"), (5, "Gonzalo")),
        },
        {
            "legacy_movie_id": 512,
            "title": "Memorias de papel",
            "genre_idx": (0,),
            "cast": ((1, "Editora Jimena"), (4, "Autor anciano")),
        },
        {
            "legacy_movie_id": 513,
            "title": "Salto cuántico",
            "genre_idx": (2,),
            "cast": ((0, "Física Dana"), (9, "Piloto Ríos")),
        },
        {
            "legacy_movie_id": 514,
            "title": "El festival del pueblo",
            "genre_idx": (1, 4),
            "cast": ((3, "Alcalde"), (6, "Organizadora")),
        },
        {
            "legacy_movie_id": 515,
            "title": "Línea muerta",
            "genre_idx": (3,),
            "cast": ((7, "Periodista"), (8, "Testigo")),
        },
        {
            "legacy_movie_id": 516,
            "title": "Bajo la lluvia",
            "genre_idx": (0,),
            "cast": ((2, "Cantante"), (6, "Pianista")),
        },
        {
            "legacy_movie_id": 517,
            "title": "Galaxia en miniatura",
            "genre_idx": (2, 4),
            "cast": ((4, "Científica"), (5, "Astronauta")),
        },
        {
            "legacy_movie_id": 518,
            "title": "El caso del reloj azul",
            "genre_idx": (3, 0),
            "cast": ((1, "Abogado"), (9, "Juez")),
        },
        {
            "legacy_movie_id": 519,
            "title": "Vecinos ruidosos",
            "genre_idx": (1,),
            "cast": ((3, "Vecino A"), (7, "Vecino B")),
        },
        {
            "legacy_movie_id": 520,
            "title": "Isla desierta",
            "genre_idx": (0, 3),
            "cast": ((0, "Superviviente"), (8, "Radio")),
        },
        {
            "legacy_movie_id": 521,
            "title": "Canción de medianoche",
            "genre_idx": (0, 1),
            "cast": ((5, "Cantautor"), (6, "Productora")),
        },
        {
            "legacy_movie_id": 522,
            "title": "Misión Marte-1",
            "genre_idx": (2,),
            "cast": ((2, "Comandante"), (4, "Médica de vuelo")),
        },
    ]

    movie_docs = []
    for spec in movie_specs:
        gi = spec["genre_idx"]
        movie_docs.append(
            {
                "legacy_movie_id": spec["legacy_movie_id"],
                "sku": f"MV-{spec['legacy_movie_id']:05d}",
                "title": spec["title"],
                "year": year - random.randint(0, 8),
                "summary": f"Sinopsis ficticia de «{spec['title']}», creada para pruebas del curso.",
                "runtime": f"{90 + (spec['legacy_movie_id'] % 40)} min",
                "opening_date": datetime(year - 2, 1 + (spec["legacy_movie_id"] % 11), 10, tzinfo=timezone.utc),
                "list_price": float(79 + (spec["legacy_movie_id"] % 6) * 15),
                "views": 10000 + (spec["legacy_movie_id"] % 50) * 3000,
                "genre_ids": gid_idx(*gi),
                "cast": cast_lines(*spec["cast"]),
                "crew": [
                    {"name": "I. Soto", "job": "Director"},
                    {"name": "R. Campos", "job": "Fotografía"},
                ],
                "studio": {"name": "Andes Streaming Originals", "country": "MX"},
                "awards": [{"name": "Premio Fénix ficticio", "year": year - 1, "category": "Sonido"}],
                "nominations": [{"name": "Ariel ficticio", "year": year - 1, "category": "Dirección"}],
                "image_url": f"https://example.com/posters/{spec['legacy_movie_id']}.jpg",
                "wiki_article": spec["title"].replace(" ", "_"),
                "main_subject": random.choice(["familia", "ciencia", "amistad", "misterio"]),
                "gross": f"${random.randint(1, 9)}M",
                "budget": f"${random.randint(1, 5)}M",
            }
        )

    mids = db.movies.insert_many(movie_docs).inserted_ids

    rng = random.Random(42)
    activities = []
    base = datetime.now(timezone.utc) - timedelta(days=60)
    for cust in cids:
        for _ in range(rng.randint(2, 5)):
            m = rng.choice(mids)
            movie = db.movies.find_one({"_id": m})
            assert movie
            g = rng.choice(movie["genre_ids"])
            act_type = rng.choice(["view", "view", "view", "rate"])
            rating = None
            if act_type == "rate":
                rating = rng.randint(1, 5)
            activities.append(
                {
                    "customer_id": cust,
                    "movie_id": m,
                    "genre_id": g,
                    "activity_type": act_type,
                    "rating": rating,
                    "os": rng.choice(["Android", "iOS", "Web", "tvOS"]),
                    "app": "MovieStream",
                    "device": rng.choice(["phone", "tablet", "tv", "web"]),
                    "activity_time": base + timedelta(hours=rng.randint(0, 1400)),
                }
            )
    db.activities.insert_many(activities)

    sales = []
    for i in range(28):
        cust = rng.choice(cids)
        m = rng.choice(mids)
        movie = db.movies.find_one({"_id": m})
        assert movie
        g = rng.choice(movie["genre_ids"])
        day = datetime(year - 1, 1, 1, tzinfo=timezone.utc) + timedelta(days=rng.randint(0, 300))
        list_price = float(79 + rng.randint(0, 5) * 10)
        disc_pct = rng.choice([0, 0, 10, 15, 20])
        actual = round(list_price * (1 - disc_pct / 100.0), 2)
        sales.append(
            {
                "day_id": day,
                "customer_id": cust,
                "movie_id": m,
                "genre_id": g,
                "app": "MovieStream",
                "device": rng.choice(["phone", "tv"]),
                "os": rng.choice(["Android", "Tizen", "WebOS"]),
                "payment_method": rng.choice(["card", "wallet", "paypal"]),
                "list_price": list_price,
                "discount_type": "member" if disc_pct else "none",
                "discount_percent": disc_pct,
                "actual_price": actual,
            }
        )
    db.sales.insert_many(sales)

    print(f"Base «{database_name()}» poblada correctamente.")
    print(f"Segmentos: {len(sids)}, géneros: {len(gids)}, actores: {len(aids)}")
    print(f"Clientes: {len(cids)}, películas: {len(mids)}")
    print(f"Actividades: {len(activities)}, ventas: {len(sales)}")


if __name__ == "__main__":
    main()
