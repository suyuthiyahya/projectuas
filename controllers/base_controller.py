# controllers/base_controller.py
from models.database import DatabaseConnection


class BaseController:
    """CRUD generik. Subclass cukup menentukan model_cls (Inheritance + Polymorphism)."""
    model_cls = None
    order_by = 'id'
    order_desc = True
    search_columns = ()

    def __init__(self, db=None):
        self.db = db or DatabaseConnection.getInstance()   # Singleton

    @property
    def table(self):
        return self.model_cls.TABLE

    def _hydrate(self, row):
        return self.model_cls(**row)

    def create(self, data: dict):
        obj = self.model_cls(**data)
        if not obj.validate():
            raise ValueError(self.pesan_tidak_valid())
        hasil = self.db.insert(self.table, obj.to_dict())
        obj._id = hasil.data[0]['id']
        return obj

    def read(self, id: int):
        hasil = self.db.select(self.table, filters={'id': id})
        return self._hydrate(hasil.data[0]) if hasil.data else None

    def read_all(self, filters=None, keyword=None):
        hasil = self.db.select(
            self.table, filters=filters or None, order=self.order_by,
            desc=self.order_desc,
            search=(self.search_columns, keyword) if keyword and self.search_columns else None)
        return [self._hydrate(r) for r in hasil.data]

    def update(self, id: int, data: dict) -> bool:
        obj = self.model_cls(**data)
        if not obj.validate():
            raise ValueError(self.pesan_tidak_valid())
        self.db.update(self.table, id, self._data_update(obj))
        return True

    def _data_update(self, obj):
        return obj.to_dict()

    def delete(self, id: int) -> bool:
        self.db.delete(self.table, id)
        return True

    def count(self) -> int:
        return len(self.db.select(self.table, columns='id').data)

    def pesan_tidak_valid(self):
        return "Data tidak valid, periksa kembali isian form"

    # helper: peta id -> nama untuk JOIN sederhana
    def _peta(self, table, kolom):
        return {r['id']: r.get(kolom) for r in self.db.select(table).data}
