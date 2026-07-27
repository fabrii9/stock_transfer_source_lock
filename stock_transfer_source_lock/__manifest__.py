{
    'name': 'Stock Transfer Source Lock',
    'version': '1.0.0',
    'category': 'Inventory/Inventory',
    'summary': 'Impide crear transferencias a sucursales con ubicación de origen incorrecta',
    'description': """
        Valida que las operaciones de los tipos "Ordenes de Transferencias de
        SX a Sucursales" (OUT-TS1, OUT-TS2, OUT-TD3) usen como ubicación de
        origen la ubicación por defecto del tipo de operación (ej. S1/Existencias).

        La restricción se aplica:
        - Al crear o guardar una operación (cubre duplicación de otras
          operaciones, cambios manuales de tipo, importaciones y RPC).
        - Al confirmar, verificando también las líneas de movimiento
          (cubre borradores ya existentes con origen incorrecto y
          modificaciones a nivel línea).

        Además hace obligatoria la "Dirección de entrega" (partner) en esos
        mismos tipos de operación, tanto en el formulario como al confirmar,
        ya que del cliente depende que el destino sea la ubicación de
        tránsito correcta y no Partners/Customers.
    """,
    'depends': ['stock'],
    'data': [
        'views/stock_picking_views.xml',
    ],
    'installable': True,
    'auto_install': False,
    'license': 'LGPL-3',
}
