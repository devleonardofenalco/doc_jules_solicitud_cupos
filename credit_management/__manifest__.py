{
    'name': 'Gestión de Crédito y Aval',
    'version': '16.0.1.0.0',
    'summary': 'Módulo para la gestión de solicitudes de cupo de crédito.',
    'description': """
        Este módulo centraliza la lógica para solicitar, aprobar y gestionar
        cupos de crédito para clientes. Se integra con sistemas externos
        para el análisis de riesgo.
    """,
    'author': 'Jules, AI Engineer',
    'website': 'https://www.example.com',
    'category': 'Sales/Credit',
    'license': 'LGPL-3',
    'depends': ['base', 'mail'],
    'data': [
        'security/ir.model.access.csv',
        'data/credit_request_sequence.xml',
        'wizards/credit_check_wizard_views.xml',
        'views/credit_request_views.xml',
        'views/menu_items.xml',
    ],
    'installable': True,
    'application': True,
    'auto_install': False,
}
