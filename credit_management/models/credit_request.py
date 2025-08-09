# -*- coding: utf-8 -*-

from odoo import models, fields, api, _
from odoo.exceptions import UserError

class CreditRequest(models.Model):
    _name = 'credit.request'
    _description = 'Solicitud de Cupo de Crédito'
    _inherit = ['mail.thread', 'mail.activity.mixin']

    name = fields.Char(
        string='Referencia',
        required=True,
        copy=False,
        readonly=True,
        default=lambda self: _('Nuevo')
    )
    partner_id = fields.Many2one(
        'res.partner',
        string='Cliente',
        required=True,
        tracking=True
    )
    request_type = fields.Selection(
        [
            ('new', 'Nueva Solicitud'),
            ('renewal', 'Renovación'),
            ('increase', 'Aumento de Cupo')
        ],
        string='Tipo de Solicitud',
        required=True,
        default='new',
        tracking=True
    )
    requested_amount = fields.Monetary(
        string='Monto Solicitado',
        currency_field='currency_id',
        required=True,
        tracking=True
    )
    approved_amount = fields.Monetary(
        string='Monto Aprobado',
        currency_field='currency_id',
        readonly=True,
        tracking=True
    )
    state = fields.Selection(
        [
            ('draft', 'Borrador'),
            ('submitted', 'Enviada a BPM'),
            ('approved', 'Aprobada'),
            ('rejected', 'Rechazada')
        ],
        string='Estado',
        default='draft',
        tracking=True
    )
    external_bpm_id = fields.Char(
        string='ID Proceso BPM',
        readonly=True,
        copy=False
    )
    currency_id = fields.Many2one(
        'res.currency',
        related='partner_id.currency_id',
        store=True
    )

    @api.model
    def create(self, vals):
        if vals.get('name', _('Nuevo')) == _('Nuevo'):
            vals['name'] = self.env['ir.sequence'].next_by_code('credit.request') or _('Nuevo')
        return super(CreditRequest, self).create(vals)

    def action_submit_to_bpm(self):
        """
        Simula el envío de la solicitud a un sistema BPM externo.
        En una implementación real, aquí iría el código para llamar a la API del BPM.
        """
        for req in self:
            if req.state != 'draft':
                raise UserError(_("Solo se pueden enviar solicitudes en estado borrador."))

            # Simulación de la llamada a la API
            bpm_id = f"BPM-{req.name}-{fields.Datetime.now().strftime('%Y%m%d%H%M')}"

            req.write({
                'state': 'submitted',
                'external_bpm_id': bpm_id
            })

            # Registrar mensaje en el chatter
            req.message_post(body=_("Solicitud enviada al sistema de análisis de riesgo (BPM). ID Externo: %s") % bpm_id)

    def action_approve(self, approved_amount=0):
        """Acción para aprobar la solicitud."""
        for req in self:
            final_amount = approved_amount or req.requested_amount
            req.write({
                'state': 'approved',
                'approved_amount': final_amount
            })
            # Actualizar el cupo en el partner
            req.partner_id.write({
                'credit_limit': final_amount,
                # Se podría definir una política de expiración, ej: 1 año
                'credit_expiration_date': fields.Date.today().replace(year=fields.Date.today().year + 1)
            })
            req.message_post(body=_("Solicitud aprobada con un monto de %s.") % final_amount)

    def action_reject(self, reason=""):
        """Acción para rechazar la solicitud."""
        for req in self:
            req.write({'state': 'rejected'})
            req.message_post(body=_("Solicitud rechazada. Razón: %s") % reason)
