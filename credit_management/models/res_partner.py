# -*- coding: utf-8 -*-

from odoo import models, fields, api, _

class ResPartner(models.Model):
    _inherit = 'res.partner'

    credit_status = fields.Selection(
        [
            ('none', 'Sin Cupo'),
            ('active', 'Activo'),
            ('expired', 'Vencido'),
            ('blocked', 'Bloqueado')
        ],
        string='Estado del Cupo',
        default='none',
        compute='_compute_credit_status',
        store=True,
        readonly=True,
        copy=False,
    )
    credit_limit = fields.Monetary(
        string='Límite de Crédito',
        currency_field='currency_id',
        copy=False
    )
    credit_limit_available = fields.Monetary(
        string='Cupo Disponible',
        currency_field='currency_id',
        compute='_compute_credit_limit_available',
        store=True,
        readonly=True,
        copy=False,
    )
    credit_expiration_date = fields.Date(
        string='Fecha de Vencimiento del Cupo',
        copy=False
    )
    is_blocked = fields.Boolean(
        string='Bloqueado para Crédito',
        default=False,
        copy=False
    )
    block_reason = fields.Text(
        string='Razón del Bloqueo',
        copy=False
    )
    credit_request_ids = fields.One2many(
        'credit.request',
        'partner_id',
        string='Solicitudes de Crédito'
    )
    currency_id = fields.Many2one(
        'res.currency',
        string='Moneda',
        default=lambda self: self.env.company.currency_id
    )

    @api.depends('is_blocked', 'credit_limit', 'credit_expiration_date')
    def _compute_credit_status(self):
        """Calcula el estado del cupo basado en las condiciones del partner."""
        for partner in self:
            if partner.is_blocked:
                partner.credit_status = 'blocked'
            elif partner.credit_limit > 0:
                if partner.credit_expiration_date and partner.credit_expiration_date < fields.Date.today():
                    partner.credit_status = 'expired'
                else:
                    partner.credit_status = 'active'
            else:
                partner.credit_status = 'none'

    @api.depends('credit_limit') # Placeholder, se debería depender de las facturas no pagadas
    def _compute_credit_limit_available(self):
        """
        Calcula el cupo disponible.
        NOTA: Para una implementación real, se debe restar el valor de las
        facturas pendientes de pago.
        """
        for partner in self:
            # Lógica de ejemplo. En un caso real, se haría una búsqueda de `account.move`
            partner.credit_limit_available = partner.credit_limit
