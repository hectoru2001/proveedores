import pyodbc
from typing import List, Dict, Any
from django.conf import settings

def ejecuta_query(query: str, params: tuple = ()) -> List[Dict[str, Any]]:
    resultados: List[Dict[str, Any]] = []
    try:
        with pyodbc.connect(settings.SYBASE_CONN) as conn:
            cursor = conn.cursor()
            cursor.execute(query, params)
            columns = [col[0] for col in cursor.description]
            resultados = [dict(zip(columns, row)) for row in cursor.fetchall()]
    except pyodbc.Error as e:
        print(f"Error al ejecutar query Sybase: {e}")
        raise
    return resultados
