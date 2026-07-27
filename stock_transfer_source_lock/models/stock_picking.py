from odoo import _, api, fields, models
from odoo.exceptions import ValidationError

TRANSFER_SEQUENCE_CODES = ("OUT-TS1", "OUT-TS2", "OUT-TD3")


class StockPicking(models.Model):
    _inherit = "stock.picking"

    picking_type_sequence_code = fields.Char(
        related="picking_type_id.sequence_code",
        string="Código de secuencia del tipo de operación",
    )

    def _get_branch_transfer_type(self):
        """Devuelve el picking type si es de transferencia a sucursales, si no, False."""
        self.ensure_one()
        picking_type = self.picking_type_id
        if picking_type.sequence_code in TRANSFER_SEQUENCE_CODES:
            return picking_type
        return False

    @api.constrains("picking_type_id", "location_id")
    def _check_branch_transfer_source(self):
        for picking in self:
            picking_type = picking._get_branch_transfer_type()
            expected = picking_type and picking_type.default_location_src_id
            if expected and picking.location_id != expected:
                raise ValidationError(_(
                    "El origen de una transferencia a sucursales (%(tipo)s) debe ser "
                    "%(esperado)s y no %(actual)s.\n\n"
                    "Si duplicaste otra operación (una entrega o una recepción), "
                    "corregí la ubicación de origen o creá la operación desde el "
                    "menú del tipo de operación correspondiente.",
                    tipo=picking_type.name,
                    esperado=expected.complete_name,
                    actual=picking.location_id.complete_name,
                ))

    def action_confirm(self):
        for picking in self:
            picking_type = picking._get_branch_transfer_type()
            expected = picking_type and picking_type.default_location_src_id
            if not expected:
                continue
            if picking.location_id != expected:
                raise ValidationError(_(
                    "No se puede confirmar %(nombre)s: el origen debe ser "
                    "%(esperado)s y no %(actual)s.",
                    nombre=picking.name,
                    esperado=expected.complete_name,
                    actual=picking.location_id.complete_name,
                ))
            wrong_moves = picking.move_ids.filtered(
                lambda m: m.location_id != expected and m.state != "cancel"
            )
            if wrong_moves:
                raise ValidationError(_(
                    "No se puede confirmar %(nombre)s: las líneas de los productos "
                    "%(productos)s tienen origen distinto de %(esperado)s.",
                    nombre=picking.name,
                    productos=", ".join(wrong_moves.mapped("product_id.display_name")[:5]),
                    esperado=expected.complete_name,
                ))
            if not picking.partner_id:
                raise ValidationError(_(
                    "No se puede confirmar %(nombre)s: falta completar la "
                    "'Dirección de entrega' (el cliente de la sucursal destino). "
                    "Sin ese dato el destino queda en Partners/Customers en vez "
                    "de la ubicación de tránsito correcta.",
                    nombre=picking.name,
                ))
        return super().action_confirm()
