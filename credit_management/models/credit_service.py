# -*- coding: utf-8 -*-

from odoo import models, _
from odoo.exceptions import UserError
from datetime import date

class CreditService(models.AbstractModel):
    """
    Clase de servicio para encapsular la lógica de negocio de la gestión de crédito.
    No se almacena en la base de datos, solo proporciona métodos de lógica.
    """
    _name = 'credit.service'
    _description = 'Servicio de Lógica de Negocio para Créditos'

    def check_partner_status(self, partner):
        """
        Verifica el estado crediticio de un partner y devuelve un diccionario
        con el resultado y la acción a tomar.

        :param recordset partner: El registro del partner a verificar.
        :return: dict
        """
        if not partner:
            raise UserError(_("Debe seleccionar un cliente."))

        # 1. Verificar si el cliente está bloqueado
        if partner.is_blocked:
            return {
                'status': 'blocked',
                'message': _("El cliente '%s' se encuentra bloqueado. Razón: %s") % (partner.name, partner.block_reason),
                'action': None
            }

        # 2. Verificar si tiene un cupo y está vencido
        if partner.credit_limit > 0 and partner.credit_expiration_date and partner.credit_expiration_date < date.today():
            return {
                'status': 'expired',
                'message': _("El cupo de crédito del cliente '%s' ha vencido. Es necesario solicitar una renovación.") % partner.name,
                'action': 'open_renewal_form'
            }

        # 3. Verificar si ya tiene un cupo activo
        if partner.credit_limit > 0:
            return {
                'status': 'active',
                'message': _("El cliente '%s' ya tiene un cupo de crédito activo por valor de %s.") % (partner.name, partner.credit_limit),
                'action': 'show_options'
            }

        # 4. Si no tiene cupo, proponer crear una nueva solicitud
        return {
            'status': 'no_credit',
            'message': _("El cliente '%s' no tiene un cupo de crédito asignado. Se procederá a crear una solicitud.") % partner.name,
            'action': 'open_new_request_form'
        }
