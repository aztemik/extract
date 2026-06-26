# `bdToMongo` — Importación de registros COVID-19 a MongoDB

Carpeta que contiene la conexión y el script de inserción para importar los
443,837 registros de `producto1/14_MUNICIPIO_RES_COMPLETO_DIAS.csv` a MongoDB.

---

## Archivos

| Archivo | Descripción |
|---|---|
| `connection.py` | Configura y exporta el cliente, la base de datos y la colección de MongoDB |
| `insert.py` | Lee el CSV, convierte tipos y lo inserta en lotes de 1,000 documentos |

---

## Configuración (`connection.py`)

Sin credenciales hardcodeadas — todo configurable por variables de entorno:

| Variable | Default |
|---|---|
| `MONGO_URI` | `mongodb://localhost:27017` |
| `MONGO_DB` | `covid19_queretaro` |
| `MONGO_COLLECTION` | `registros` |

---

## Conversiones de tipo (`insert.py`)

| Columna(s) | Tipo en MongoDB |
|---|---|
| `FECHA_INGRESO`, `FECHA_SINTOMAS` | `Date` |
| `FECHA_DEF` | `Date` si es fecha válida · `"NA"` si el paciente no murió · `null` si el dato está vacío |
| `EDAD` | `int` |
| `Días sin atención` | `int` (siempre presente, 0 nulos) |
| `Días contagio`, `Días atención` | `int` o `null` (434,105 filas sin `FECHA_DEF` válida) |
| Resto | `string` |

`FECHA_DEF` preserva los tres estados documentados en `producto1/final.md`:

| Estado | Filas | Valor en MongoDB |
|---|--:|---|
| Fecha válida | 9,732 | `Date` |
| `"NA"` (paciente no murió) | 429,047 | `"NA"` |
| `""` (dato faltante) | 5,058 | `null` |

---

## Uso

```bash
cd bdToMongo

# Con MongoDB local (default)
python insert.py

# Con URI personalizada
MONGO_URI="mongodb://user:pass@host:27017" python insert.py

# Con base de datos y colección distintas
MONGO_URI="..." MONGO_DB="mi_bd" MONGO_COLLECTION="covid" python insert.py
```

Si la colección ya tiene documentos, el script lo avisa y pide confirmación
antes de continuar.

---

## Dependencia

```bash
pip install pymongo
```

---

## Fuente de datos

`../producto1/14_MUNICIPIO_RES_COMPLETO_DIAS.csv` — producto analítico final
del pipeline COVID-19 México (2020-2026), entidad 22 (Querétaro).
443,837 filas · 44 columnas.
