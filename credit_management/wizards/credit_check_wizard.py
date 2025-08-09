# -*- coding: utf-8 -*-

from odoo import models, fields, api, _
from odoo.exceptions import UserError

class CreditCheckWizard(models.TransientModel):
    _name = 'credit.check.wizard'
    _description = 'Asistente para Consulta de Estado de Crédito'

    partner_id = fields.Many2one(
        'res.partner',
        string='Cliente',
        required=True,
        domain="[('customer_rank', '>', 0)]" # Filtrar solo clientes
    )

    def check_credit(self):
        """
        Punto de entrada del wizard. Llama al servicio de crédito y actúa
        según la respuesta.
        """
        self.ensure_one()

        credit_service = self.env['credit.service']
        result = credit_service.check_partner_status(self.partner_id)

        status = result.get('status')
        message = result.get('message')
        action = result.get('action')

        # Si no hay una acción específica, solo mostrar un mensaje
        if not action:
            raise UserError(message)

        # Si la acción es abrir un nuevo formulario de solicitud
        if action == 'open_new_request_form':
            return self._create_new_request_action()

        # Si la acción es abrir un formulario de renovación
        if action == 'open_renewal_form':
            return self._create_renewal_request_action()

        # Si la acción es solo mostrar un mensaje de éxito (ya tiene cupo)
        if action == 'show_options':
            # En un caso real, aquí podríamos abrir un menú de opciones.
            # Por ahora, mostramos una notificación.
            return {
                'type': 'ir.actions.client',
                'tag': 'display_notification',
                'params': {
                    'title': _('Consulta Exitosa'),
                    'message': message,
                    'sticky': False,
                    'type': 'success',
                }
            }

        return True

    def _create_new_request_action(self):
        """Devuelve la acción para abrir el formulario de una nueva solicitud."""
        return self._get_request_form_action('new')

    def _create_renewal_request_action(self):
        """Devuelve la acción para abrir el formulario de una renovación."""
        return self._get_request_form_action('renewal')

    def _get_request_form_action(self, request_type):
        """
        Crea y devuelve la acción para abrir el formulario de CreditRequest.
        """
        ctx = {
            'default_partner_id': self.partner_id.id,
            'default_request_type': request_type,
        }

        return {
            'name': _('Solicitud de Cupo de Crédito'),
            'type': 'ir.actions.act_window',
            'res_model': 'credit.request',
            'view_mode': 'form',
            'target': 'new', # Abrir en un pop-up
            'context': ctx,
        }
