# controllers/vendor_controller.py
from controllers.base_controller import BaseController
from models.vendor import Vendor


class VendorController(BaseController):
    model_cls = Vendor
    order_by = 'nama'
    order_desc = False
    search_columns = ('nama', 'kontak')

    def read_all(self, kategori: str = None, keyword: str = None):
        return super().read_all({'kategori': kategori} if kategori else None, keyword)
