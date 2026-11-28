# models/base_model.py
from abc import ABC, abstractmethod
from datetime import date, datetime


class BaseModel(ABC):
    """Abstract base class untuk semua model (Abstraction + Inheritance).

    Subclass cukup mendefinisikan:
      FIELDS       -> kolom yang disimpan ke database
      EXTRA        -> kolom hasil JOIN (hanya baca, tidak disimpan)
      DEFAULTS     -> nilai bawaan
      INT/FLOAT/DATE_FIELDS -> kolom yang perlu dikonversi tipenya
    Nilai dari form HTML selalu string, jadi konversi dilakukan di sini.
    """
    TABLE = ''
    FIELDS = ()
    EXTRA = ()
    DEFAULTS = {}
    INT_FIELDS = ()
    FLOAT_FIELDS = ()
    DATE_FIELDS = ()

    def __init__(self, id=None, created_at=None, **data):
        self._id = id                      # protected (encapsulation)
        self._created_at = created_at or datetime.now()
        for key in self.FIELDS + self.EXTRA:
            value = data.get(key)
            if isinstance(value, str):
                value = value.strip()
            if value in ('', None):
                value = self.DEFAULTS.get(key)
            self.__dict__['_' + key] = self._konversi(key, value)

    # --- konversi tipe -------------------------------------------------
    def _konversi(self, key, value):
        if value is None:
            return None
        try:
            if key in self.INT_FIELDS:
                return int(value)
            if key in self.FLOAT_FIELDS:
                return float(value)
        except (TypeError, ValueError):
            raise ValueError(f"Nilai '{key}' harus berupa angka")
        if key in self.DATE_FIELDS:
            return self._ke_date(key, value)
        return value

    @staticmethod
    def _ke_date(key, value):
        if isinstance(value, datetime):
            return value.date()
        if isinstance(value, date):
            return value
        try:
            return date.fromisoformat(str(value)[:10])
        except ValueError:
            raise ValueError(f"Format tanggal '{key}' tidak valid")

    # --- akses atribut (getter otomatis untuk template Jinja) ----------
    def __getattr__(self, name):
        # Hanya dipanggil jika atribut biasa tidak ada: klien.status -> self._status
        if not name.startswith('_'):
            private = '_' + name
            if private in self.__dict__:
                return self.__dict__[private]
        raise AttributeError(name)

    @property
    def id(self):
        return self._id

    @property
    def created_at(self):
        return self._created_at

    # --- kontrak untuk subclass ---------------------------------------
    @abstractmethod
    def validate(self) -> bool:
        """Validasi data sebelum disimpan."""

    def to_dict(self) -> dict:
        """Konversi ke dictionary siap kirim ke database (tanpa kolom EXTRA)."""
        hasil = {}
        for key in self.FIELDS:
            value = self.__dict__['_' + key]
            hasil[key] = value.isoformat() if isinstance(value, date) else value
        return hasil

    def save(self) -> bool:
        if not self.validate():
            raise ValueError("Data tidak valid")
        return True
