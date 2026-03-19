from fastapi import FastAPI, Query
from fastapi.middleware.cors import CORSMiddleware
import sqlite3
import os
from pydantic import BaseModel
from typing import List, Optional

app = FastAPI(title="Sistema de CNPJ API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Caminho para o banco de dados (na raiz do projeto no Vercel)
# Como a pasta api/ está um nível abaixo, o DB está em ../cnpj.db
DB_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'cnpj.db')

class Empresa(BaseModel):
    cnpj: str
    nome_fantasia: str
    uf: str
    cnae: str
    categoria: str

class PaginatedResponse(BaseModel):
    total: int
    page: int
    limit: int
    data: List[Empresa]

def get_db_connection():
    # Vercel filesystem is read-only, ensure we open it safely
    if not os.path.exists(DB_PATH):
        raise FileNotFoundError(f"Database not found at {DB_PATH}. Please generate it first running processar.py.")
    conn = sqlite3.connect(f"file:{DB_PATH}?mode=ro", uri=True)
    conn.row_factory = sqlite3.Row
    return conn

@app.get("/api/health")
def health_check():
    return {"status": "ok", "db_exists": os.path.exists(DB_PATH)}

@app.get("/api/empresas", response_model=PaginatedResponse)
def listar_empresas(
    uf: Optional[str] = Query(None, description="Filtrar por UF (GO, DF, TO, etc)"),
    categoria: Optional[str] = Query(None, description="Filtrar por Categoria (INDUSTRIA, COMERCIO, etc)"),
    busca: Optional[str] = Query(None, description="Buscar por Nome Fantasia ou CNPJ"),
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=100)
):
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        query_base = "FROM empresa WHERE 1=1"
        params = []
        
        if uf:
            query_base += " AND uf = ?"
            params.append(uf.upper())
            
        if categoria:
            query_base += " AND categoria = ?"
            params.append(categoria.upper())
            
        if busca:
            query_base += " AND (nome_fantasia LIKE ? OR cnpj LIKE ?)"
            params.append(f"%{busca.upper()}%")
            params.append(f"%{busca}%")
            
        # Obter o total de resultados
        cursor.execute(f"SELECT COUNT(*) as total {query_base}", params)
        total = cursor.fetchone()['total']
        
        # Obter a página
        offset = (page - 1) * limit
        cursor.execute(f"SELECT cnpj, nome_fantasia, uf, cnae, categoria {query_base} LIMIT ? OFFSET ?", params + [limit, offset])
        rows = cursor.fetchall()
        
        empresas = [Empresa(**dict(row)) for row in rows]
        
        return {
            "total": total,
            "page": page,
            "limit": limit,
            "data": empresas
        }
    except Exception as e:
        return {"error": str(e), "total": 0, "page": page, "limit": limit, "data": []}
    finally:
        if 'conn' in locals():
            conn.close()
