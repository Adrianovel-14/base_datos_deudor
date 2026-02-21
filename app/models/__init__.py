# -*- coding: utf-8 -*-
from .deudor import Deudor, DeudorRepository
from .credito import Credito, CreditoRepository
from .pago import Pago, PagoRepository

__all__ = [
    'Deudor', 'DeudorRepository',
    'Credito', 'CreditoRepository', 
    'Pago', 'PagoRepository',
]
