
from datetime import datetime
from lenguaje import normalizar

def preparar_memoria(conexion):
    conexion.execute("""
        CREATE TABLE IF NOT EXISTS agustin_memoria (
            concepto TEXT PRIMARY KEY,
            significado TEXT NOT NULL,
            tipo TEXT NOT NULL,
            fecha TEXT NOT NULL
        )
    """)

    conexion.execute("""
        CREATE TABLE IF NOT EXISTS agustin_historial (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            concepto TEXT,
            significado TEXT,
            tipo TEXT,
            fecha TEXT
        )
    """)

    conexion.commit()

def aprender(conexion, concepto, significado,
             tipo="definicion"):

    concepto = normalizar(concepto)
    fecha = datetime.now().isoformat()

    conexion.execute("""
        INSERT INTO agustin_memoria
        (concepto, significado, tipo, fecha)
        VALUES (?, ?, ?, ?)
        ON CONFLICT(concepto) DO UPDATE SET
        significado = excluded.significado,
        tipo = excluded.tipo,
        fecha = excluded.fecha
    """, (concepto, significado, tipo, fecha))

    conexion.execute("""
        INSERT INTO agustin_historial
        (concepto, significado, tipo, fecha)
        VALUES (?, ?, ?, ?)
    """, (concepto, significado, tipo, fecha))

    conexion.commit()

def consultar(conexion, concepto):
    return conexion.execute("""
        SELECT significado, tipo
        FROM agustin_memoria
        WHERE concepto = ?
    """, (normalizar(concepto),)).fetchone()

def conocimientos(conexion):
    return conexion.execute("""
        SELECT concepto, significado
        FROM agustin_memoria
        ORDER BY fecha DESC
    """).fetchall()

def olvidar(conexion, concepto):
    resultado = conexion.execute("""
        DELETE FROM agustin_memoria
        WHERE concepto = ?
    """, (normalizar(concepto),))

    conexion.commit()
    return resultado.rowcount > 0
