"""
Repository layer for database operations.
All SQL queries are parameterized to prevent SQL injection.
Matches actual PostgreSQL database schema.
"""
from typing import List, Optional, Dict, Any, Tuple
from datetime import datetime
from app.data.db import get_cursor, transaction
from app.domain.models import (
    Asegurado, Dependiente, AseguradoBase, DependienteBase,
    NotFoundError, ConflictError
)


# ============================================================================
# Column Whitelists (for security) - Updated to match actual DB schema
# ============================================================================

ASEGURADO_SORTABLE_COLUMNS = {
    "id": "a.id",
    "created_at": "a.created_at",
    "updated_at": "a.updated_at",
    "primer_nombre": "a.primer_nombre",
    "primer_apellido": "a.primer_apellido",
    "segundo_apellido": "a.segundo_apellido",
    "fecha_nacimiento": "a.fecha_nacimiento",
    "correo_electronico": "a.correo_electronico",
    "telefono": "a.telefono",
    "plan": "a.plan",
    "deducible": "a.deducible",
}

ASEGURADO_FILTERABLE_COLUMNS = {
    "sexo": "a.sexo",
    "plan": "a.plan",
    "status": "a.status",
}

ASEGURADO_SEARCHABLE_COLUMNS = [
    "a.primer_nombre",
    "a.segundo_nombre",
    "a.tercer_nombre",
    "a.primer_apellido",
    "a.segundo_apellido",
    "a.apellido_casada",
]


# ============================================================================
# Repository Class
# ============================================================================

class SegurosRepository:
    """Repository for Seguros CRUD operations"""
    
    # ========================================================================
    # Search and List Operations
    # ========================================================================
    
    def search_asegurados_by_name(
        self,
        query: Optional[str] = None,
        column_filters: Optional[List[Dict]] = None,
        sort_column: str = "created_at",
        sort_desc: bool = True,
        page_index: int = 0,
        page_size: int = 25,
        cursor: Optional[Tuple[datetime, int]] = None
    ) -> Tuple[List[Dict], int, Optional[str]]:
        """
        Search asegurados by name with pagination, sorting, and filtering.
        Returns (rows, total_count, next_cursor)
        """
        # Build WHERE clause
        where_clauses = ["a.status = true"]
        params = []
        
        # Free-text search
        if query:
            search_conditions = " OR ".join(
                [f"{col} ILIKE %s" for col in ASEGURADO_SEARCHABLE_COLUMNS]
            )
            where_clauses.append(f"({search_conditions})")
            search_term = f"%{query}%"
            params.extend([search_term] * len(ASEGURADO_SEARCHABLE_COLUMNS))
        
        # Column filters
        if column_filters:
            for filter_item in column_filters:
                col_id = filter_item.get("id")
                value = filter_item.get("value")
                if col_id in ASEGURADO_FILTERABLE_COLUMNS and value:
                    col_name = ASEGURADO_FILTERABLE_COLUMNS[col_id]
                    where_clauses.append(f"{col_name} = %s")
                    params.append(value)
        
        where_sql = f"WHERE {' AND '.join(where_clauses)}" if where_clauses else ""
        
        # Sorting
        sort_col = ASEGURADO_SORTABLE_COLUMNS.get(sort_column, "a.created_at")
        sort_dir = "DESC" if sort_desc else "ASC"
        order_by = f"ORDER BY {sort_col} {sort_dir}, a.id {sort_dir}"
        
        # Count query
        count_sql = f"""
            SELECT COUNT(*) as count
            FROM public.asegurados a
            {where_sql}
        """
        
        with get_cursor() as cur:
            cur.execute(count_sql, params)
            total_count = cur.fetchone()["count"]
            
            # Data query with pagination
            if cursor:
                # Cursor-based pagination
                cursor_dt, cursor_id = cursor
                where_clauses.append(f"({sort_col}, a.id) < (%s, %s)")
                params.extend([cursor_dt, cursor_id])
                where_sql = f"WHERE {' AND '.join(where_clauses)}"
                
                data_sql = f"""
                    SELECT a.*
                    FROM public.asegurados a
                    {where_sql}
                    {order_by}
                    LIMIT %s
                """
                params.append(page_size)
            else:
                # Offset-based pagination
                offset = page_index * page_size
                data_sql = f"""
                    SELECT a.*
                    FROM public.asegurados a
                    {where_sql}
                    {order_by}
                    LIMIT %s OFFSET %s
                """
                params.extend([page_size, offset])
            
            cur.execute(data_sql, params)
            rows = cur.fetchall()
            
            # Generate next cursor if using cursor pagination
            next_cursor = None
            if cursor and rows:
                last_row = rows[-1]
                next_cursor = f"{last_row['created_at'].isoformat()},{last_row['id']}"
            
            return rows, total_count, next_cursor
    
    def list_asegurados(
        self,
        column_filters: Optional[List[Dict]] = None,
        sort_column: str = "created_at",
        sort_desc: bool = True,
        page_index: int = 0,
        page_size: int = 25,
        cursor: Optional[Tuple[datetime, int]] = None
    ) -> Tuple[List[Dict], int, Optional[str]]:
        """
        List all asegurados with pagination, sorting, and filtering.
        Same as search but without free-text query.
        """
        return self.search_asegurados_by_name(
            query=None,
            column_filters=column_filters,
            sort_column=sort_column,
            sort_desc=sort_desc,
            page_index=page_index,
            page_size=page_size,
            cursor=cursor
        )
    
    def get_dependientes_by_asegurado(
        self,
        asegurado_id: int,
        page_index: int = 0,
        page_size: int = 100
    ) -> Tuple[List[Dict], int]:
        """
        Get all active dependientes for a given active asegurado.
        Returns (rows, total_count)
        """
        count_sql = """
            SELECT COUNT(*) as count
            FROM public.dependientes d
            JOIN public.asegurado_dependiente ad ON ad.id_dependientes = d.id
            WHERE ad.id_asegurados = %s AND d.status = true
        """
        
        data_sql = """
            SELECT d.*
            FROM public.dependientes d
            JOIN public.asegurado_dependiente ad ON ad.id_dependientes = d.id
            WHERE ad.id_asegurados = %s AND d.status = true
            ORDER BY d.created_at DESC, d.id DESC
            LIMIT %s OFFSET %s
        """
        
        with get_cursor() as cur:
            cur.execute(count_sql, (asegurado_id,))
            total_count = cur.fetchone()["count"]
            
            offset = page_index * page_size
            cur.execute(data_sql, (asegurado_id, page_size, offset))
            rows = cur.fetchall()
            
            return rows, total_count
    
    # ========================================================================
    # Get Operations
    # ========================================================================
    
    def get_asegurado_by_id(self, asegurado_id: int) -> Optional[Dict]:
        """Get a single active asegurado by ID"""
        sql = "SELECT * FROM public.asegurados WHERE id = %s AND status = true"
        
        with get_cursor() as cur:
            cur.execute(sql, (asegurado_id,))
            return cur.fetchone()
    
    def get_dependiente_by_id(self, dependiente_id: int) -> Optional[Dict]:
        """Get a single active dependiente by ID"""
        sql = "SELECT * FROM public.dependientes WHERE id = %s AND status = true"
        
        with get_cursor() as cur:
            cur.execute(sql, (dependiente_id,))
            return cur.fetchone()
    
    # ========================================================================
    # Create Operations
    # ========================================================================
    
    def create_asegurado_with_dependientes(
        self,
        asegurado_data: Dict[str, Any],
        dependientes_data: List[Dict[str, Any]]
    ) -> Dict:
        """
        Create an asegurado with its dependientes in a single transaction.
        Returns the created asegurado with its dependientes.
        """
        with transaction() as cur:
            # Insert asegurado
            asegurado_cols = [k for k in asegurado_data.keys() if asegurado_data[k] is not None]
            asegurado_vals = [asegurado_data[k] for k in asegurado_cols]
            
            cols_str = ", ".join(asegurado_cols)
            placeholders = ", ".join(["%s"] * len(asegurado_cols))
            
            asegurado_sql = f"""
                INSERT INTO public.asegurados ({cols_str})
                VALUES ({placeholders})
                RETURNING *
            """
            
            cur.execute(asegurado_sql, asegurado_vals)
            asegurado = cur.fetchone()
            asegurado_id = asegurado["id"]
            
            # Insert dependientes and link them
            dependientes = []
            for dep_data in dependientes_data:
                dep_cols = [k for k in dep_data.keys() if dep_data[k] is not None]
                dep_vals = [dep_data[k] for k in dep_cols]
                
                if dep_cols:
                    dep_cols_str = ", ".join(dep_cols)
                    dep_placeholders = ", ".join(["%s"] * len(dep_cols))
                    
                    dep_sql = f"""
                        INSERT INTO public.dependientes ({dep_cols_str})
                        VALUES ({dep_placeholders})
                        RETURNING *
                    """
                    
                    cur.execute(dep_sql, dep_vals)
                    dependiente = cur.fetchone()
                    dependiente_id = dependiente["id"]
                    
                    # Link asegurado and dependiente
                    link_sql = """
                        INSERT INTO public.asegurado_dependiente (id_asegurados, id_dependientes)
                        VALUES (%s, %s)
                    """
                    cur.execute(link_sql, (asegurado_id, dependiente_id))
                    
                    dependientes.append(dependiente)
            
            result = dict(asegurado)
            result["dependientes"] = dependientes
            return result
    
    # ========================================================================
    # Update Operations
    # ========================================================================
    
    def update_asegurado(self, asegurado_id: int, updates: Dict[str, Any]) -> Optional[Dict]:
        """
        Update an asegurado by ID.
        Only updates provided fields (partial update).
        """
        if not updates:
            return self.get_asegurado_by_id(asegurado_id)
        
        # Filter out None values and build SET clause
        update_cols = [k for k in updates.keys() if updates[k] is not None]
        update_vals = [updates[k] for k in update_cols]
        
        if not update_cols:
            return self.get_asegurado_by_id(asegurado_id)
        
        set_clause = ", ".join([f"{col} = %s" for col in update_cols])
        update_vals.append(asegurado_id)
        
        sql = f"""
            UPDATE public.asegurados
            SET {set_clause}, updated_at = CURRENT_TIMESTAMP
            WHERE id = %s
            RETURNING *
        """
        
        with transaction() as cur:
            cur.execute(sql, update_vals)
            result = cur.fetchone()
            if not result:
                raise NotFoundError(f"Asegurado with id {asegurado_id} not found")
            return result
    
    def update_dependiente(self, dependiente_id: int, updates: Dict[str, Any]) -> Optional[Dict]:
        """
        Update a dependiente by ID.
        Only updates provided fields (partial update).
        """
        if not updates:
            return self.get_dependiente_by_id(dependiente_id)
        
        # Filter out None values and build SET clause
        update_cols = [k for k in updates.keys() if updates[k] is not None]
        update_vals = [updates[k] for k in update_cols]
        
        if not update_cols:
            return self.get_dependiente_by_id(dependiente_id)
        
        set_clause = ", ".join([f"{col} = %s" for col in update_cols])
        update_vals.append(dependiente_id)
        
        sql = f"""
            UPDATE public.dependientes
            SET {set_clause}, updated_at = CURRENT_TIMESTAMP
            WHERE id = %s
            RETURNING *
        """
        
        with transaction() as cur:
            cur.execute(sql, update_vals)
            result = cur.fetchone()
            if not result:
                raise NotFoundError(f"Dependiente with id {dependiente_id} not found")
            return result
    
    # ========================================================================
    # Create Dependiente
    # ========================================================================
    
    def add_dependiente_to_asegurado(self, asegurado_id: int, dependiente_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Add a new dependiente and link it to an existing asegurado.
        All operations in a single transaction.
        """
        with transaction() as cur:
            # First check if asegurado exists and is active
            cur.execute("SELECT id FROM public.asegurados WHERE id = %s AND status = true", (asegurado_id,))
            if not cur.fetchone():
                raise NotFoundError(f"Asegurado with id {asegurado_id} not found")
            
            # Insert the dependiente
            dep_cols = [k for k in dependiente_data.keys() if dependiente_data[k] is not None]
            dep_vals = [dependiente_data[k] for k in dep_cols]
            
            # Ensure status is set to true by default
            if 'status' not in dep_cols:
                dep_cols.append('status')
                dep_vals.append(True)
            
            dep_cols_str = ", ".join(dep_cols)
            dep_placeholders = ", ".join(["%s"] * len(dep_cols))
            
            dep_sql = f"""
                INSERT INTO public.dependientes ({dep_cols_str})
                VALUES ({dep_placeholders})
                RETURNING *
            """
            
            cur.execute(dep_sql, dep_vals)
            dependiente = cur.fetchone()
            dependiente_id = dependiente["id"]
            
            # Link asegurado and dependiente
            link_sql = """
                INSERT INTO public.asegurado_dependiente (id_asegurados, id_dependientes)
                VALUES (%s, %s)
            """
            cur.execute(link_sql, (asegurado_id, dependiente_id))
            
            return dict(dependiente)
    
    # ========================================================================
    # Delete Operations
    # ========================================================================
    
    def delete_dependiente(self, dependiente_id: int) -> bool:
        """
        Soft delete a dependiente (set status = false).
        This will remove it from all asegurados.
        """
        with transaction() as cur:
            # First check if dependiente exists and is active
            cur.execute("SELECT id FROM public.dependientes WHERE id = %s AND status = true", (dependiente_id,))
            if not cur.fetchone():
                raise NotFoundError(f"Dependiente with id {dependiente_id} not found")
            
            # Soft delete the dependiente
            cur.execute("""
                UPDATE public.dependientes 
                SET status = false, updated_at = CURRENT_TIMESTAMP 
                WHERE id = %s
            """, (dependiente_id,))
            
            return True
    
    def delete_asegurado_and_exclusive_dependientes(self, asegurado_id: int) -> bool:
        """
        Soft delete an asegurado (set status = false) and any dependientes exclusively linked to it.
        All operations in a single transaction.
        """
        with transaction() as cur:
            # First check if asegurado exists and is active
            cur.execute("SELECT id FROM public.asegurados WHERE id = %s AND status = true", (asegurado_id,))
            if not cur.fetchone():
                raise NotFoundError(f"Asegurado with id {asegurado_id} not found")
            
            # Soft delete the asegurado
            cur.execute("""
                UPDATE public.asegurados 
                SET status = false, updated_at = CURRENT_TIMESTAMP 
                WHERE id = %s
            """, (asegurado_id,))
            
            # Soft delete dependientes that are exclusively linked to this asegurado
            soft_delete_orphaned_sql = """
                UPDATE public.dependientes d
                SET status = false, updated_at = CURRENT_TIMESTAMP
                WHERE d.id IN (
                    SELECT DISTINCT ad.id_dependientes
                    FROM public.asegurado_dependiente ad
                    WHERE ad.id_asegurados = %s
                    AND NOT EXISTS (
                        SELECT 1 
                        FROM public.asegurado_dependiente ad2
                        INNER JOIN public.asegurados a2 ON a2.id = ad2.id_asegurados AND a2.status = true
                        WHERE ad2.id_dependientes = ad.id_dependientes
                        AND ad2.id_asegurados != %s
                    )
                )
            """
            cur.execute(soft_delete_orphaned_sql, (asegurado_id, asegurado_id))
            
            return True


# Global repository instance (reused across invocations)
repository = SegurosRepository()
