# -*- coding: utf-8 -*-

from odoo.tests.common import TransactionCase
from odoo.exceptions import UserError
from datetime import date, timedelta

class TestCreditFlow(TransactionCase):
    """
    Casos de prueba para el flujo de negocio de Gestión de Crédito.
    """

    def setUp(self, *args, **kwargs):
        super(TestCreditFlow, self).setUp(*args, **kwargs)
        # Crear un partner de prueba
        self.partner = self.env['res.partner'].create({
            'name': 'Cliente de Prueba',
            'customer_rank': 1,
        })
        # Instanciar el servicio de crédito
        self.credit_service = self.env['credit.service']

    def test_01_partner_is_blocked(self):
        """Prueba el caso de un cliente bloqueado."""
        self.partner.write({
            'is_blocked': True,
            'block_reason': 'Falta de pago recurrente.'
        })
        result = self.credit_service.check_partner_status(self.partner)
        self.assertEqual(result['status'], 'blocked', "El estado debería ser 'blocked'")
        self.assertIn('bloqueado', result['message'], "El mensaje debe indicar que el cliente está bloqueado.")

    def test_02_partner_credit_expired(self):
        """Prueba el caso de un cliente con el cupo vencido."""
        yesterday = date.today() - timedelta(days=1)
        self.partner.write({
            'credit_limit': 5000,
            'credit_expiration_date': yesterday
        })
        result = self.credit_service.check_partner_status(self.partner)
        self.assertEqual(result['status'], 'expired', "El estado debería ser 'expired'")
        self.assertEqual(result['action'], 'open_renewal_form', "La acción debería ser abrir el formulario de renovación.")

    def test_03_partner_has_active_credit(self):
        """Prueba el caso de un cliente con cupo activo y vigente."""
        next_year = date.today().replace(year=date.today().year + 1)
        self.partner.write({
            'credit_limit': 10000,
            'credit_expiration_date': next_year
        })
        result = self.credit_service.check_partner_status(self.partner)
        self.assertEqual(result['status'], 'active', "El estado debería ser 'active'")
        self.assertEqual(result['action'], 'show_options', "La acción debería ser mostrar opciones.")

    def test_04_partner_has_no_credit(self):
        """Prueba el caso de un cliente sin cupo de crédito asignado."""
        # El partner se crea sin cupo por defecto
        result = self.credit_service.check_partner_status(self.partner)
        self.assertEqual(result['status'], 'no_credit', "El estado debería ser 'no_credit'")
        self.assertEqual(result['action'], 'open_new_request_form', "La acción debería ser abrir un nuevo formulario de solicitud.")

    def test_05_credit_request_submission(self):
        """Prueba la creación y envío de una solicitud a BPM."""
        CreditRequest = self.env['credit.request']

        # Crear una nueva solicitud
        request = CreditRequest.create({
            'partner_id': self.partner.id,
            'request_type': 'new',
            'requested_amount': 15000,
        })
        self.assertEqual(request.state, 'draft', "La solicitud debería estar en estado 'borrador'.")

        # Enviar a BPM
        request.action_submit_to_bpm()
        self.assertEqual(request.state, 'submitted', "La solicitud debería cambiar a estado 'enviada'.")
        self.assertTrue(request.external_bpm_id, "Se debería haber generado un ID de BPM.")

        # Probar que no se puede enviar de nuevo
        with self.assertRaises(UserError, msg="No se debería poder enviar una solicitud que no está en borrador."):
            request.action_submit_to_bpm()
