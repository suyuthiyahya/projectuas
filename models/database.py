# models/database.py
import os
from dotenv import load_dotenv
from supabase import create_client

load_dotenv()


class DatabaseConnection:
    """Singleton: hanya ada satu koneksi Supabase di seluruh aplikasi."""
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._client = create_client(
                os.getenv('SUPABASE_URL'), os.getenv('SUPABASE_KEY'))
        return cls._instance

    @classmethod
    def getInstance(cls):
        if cls._instance is None:
            cls()
        return cls._instance

    @property
    def client(self):
        return self._client

    @staticmethod
    def auth_client():
        """Client terpisah khusus login.

        Sengaja BUKAN singleton: sign_in menyimpan sesi user di client. Kalau
        memakai client bersama, sesi satu user akan terbawa ke semua request.
        """
        return create_client(os.getenv('SUPABASE_URL'), os.getenv('SUPABASE_KEY'))

    # --- operasi CRUD --------------------------------------------------
    def insert(self, table: str, data: dict):
        return self._client.table(table).insert(data).execute()

    def select(self, table: str, columns='*', filters=None,
               search=None, order=None, desc=False):
        """filters: {kolom: nilai}; search: ([kolom,...], keyword); order: kolom."""
        q = self._client.table(table).select(columns)
        for col, val in (filters or {}).items():
            q = q.eq(col, val)
        if search:
            cols, keyword = search
            # karakter ini merusak sintaks filter or_ PostgREST
            bersih = keyword.translate(str.maketrans('', '', ',()%*'))
            if bersih:
                q = q.or_(','.join(f'{c}.ilike.%{bersih}%' for c in cols))
        if order:
            q = q.order(order, desc=desc)
        return q.execute()

    def update(self, table: str, id: int, data: dict):
        return self._client.table(table).update(data).eq('id', id).execute()

    def delete(self, table: str, id: int):
        return self._client.table(table).delete().eq('id', id).execute()
