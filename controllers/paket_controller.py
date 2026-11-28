# controllers/paket_controller.py
from controllers.base_controller import BaseController
from models.paket import Paket


class PaketController(BaseController):
    model_cls = Paket
    order_by = 'harga'
    order_desc = False
