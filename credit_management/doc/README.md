# Módulo de Gestión de Crédito y Aval de Facturas

## 1. Introducción

Este módulo gestiona el ciclo de vida de las solicitudes de cupo de crédito para clientes (partners) en Odoo. Permite a los usuarios consultar el estado crediticio de un cliente, gestionar bloqueos, renovaciones y nuevas solicitudes de cupo, integrándose con sistemas externos (BPM) para el análisis de riesgo.

El diseño sigue los principios SOLID, separando las responsabilidades en diferentes clases y modelos para garantizar un código mantenible, escalable y fácil de testear.

## 2. Diagrama de Clases (Modelo de Datos)

El siguiente diagrama de clases muestra las principales entidades del sistema y sus relaciones.

```mermaid
classDiagram
    class ResPartner {
        +credit_status: selection
        +credit_limit: float
        +credit_limit_available: float
        +credit_expiration_date: date
        +is_blocked: boolean
        +block_reason: text
        +credit_request_ids: one2many
        +check_credit_status()
    }

    class CreditRequest {
        +partner_id: many2one
        +requested_amount: float
        +approved_amount: float
        +state: selection
        +external_bpm_id: char
        +request_type: selection ('new', 'renewal', 'increase')
        +submit_to_bpm()
    }

    class CreditCheckWizard {
        +partner_id: many2one
        +check_credit() object
    }

    class CreditService {
        <<Service>>
        +check_partner_status(partner)
        +create_credit_request(partner)
    }

    ResPartner "1" -- "0..*" CreditRequest : "tiene"
    CreditCheckWizard ..> CreditService : "utiliza"
    CreditService ..> ResPartner : "consulta"
    CreditService ..> CreditRequest : "crea"
    CreditRequest ..> CreditAPIService : "envía a"

    class CreditAPIService {
        <<External>>
        +send_for_evaluation(request_data)
    }

```

### Descripción de Modelos:

*   **ResPartner**: Se extiende el modelo base de Odoo para añadir campos relacionados con el estado del crédito del cliente.
*   **CreditRequest**: Almacena cada solicitud de cupo (nueva, renovación o aumento).
*   **CreditCheckWizard**: Asistente (wizard) que inicia el flujo de consulta. Es el punto de entrada para el usuario.
*   **CreditService**: Clase de servicio (no es un modelo de Odoo) que encapsula la lógica de negocio principal. Decide qué acción tomar basándose en el estado del cliente.
*   **CreditAPIService**: Representa el conector con el sistema BPM externo.

## 3. Diagrama de Secuencia del Proceso "Solicitud de Cupo"

Este diagrama detalla el flujo de interacciones cuando un usuario consulta el estado de crédito de un cliente.

```mermaid
sequenceDiagram
    participant User as Usuario
    participant Wizard as CreditCheckWizard
    participant Service as CreditService
    participant Partner as ResPartner
    participant BPM as CreditAPIService
    participant RequestForm as Formulario Solicitud

    User->>Wizard: Ingresa Cédula y consulta
    Wizard->>Service: check_partner_status(partner_id)
    Service->>Partner: check_credit_status()

    alt Usuario Bloqueado
        Partner-->>Service: Retorna estado "Bloqueado"
        Service-->>Wizard: Muestra mensaje("Usuario bloqueado por...")
        Wizard-->>User: Notifica bloqueo

    else Cupo Vencido
        Partner-->>Service: Retorna estado "Vencido"
        Service-->>Wizard: Muestra mensaje("Cupo vencido. Solicite renovación.")
        Wizard->>RequestForm: Abrir formulario para renovación
        RequestForm-->>User: Solicita datos de renovación

    else Ya tiene Cupo
        Partner-->>Service: Retorna estado "Activo"
        Service-->>Wizard: Muestra mensaje("Ya tiene cupo activo.")
        Wizard-->>User: Ofrece opciones (Avalar factura, Aumentar cupo)

    else No tiene Cupo
        Partner-->>Service: Retorna estado "Sin Cupo"
        Service->>RequestForm: create_credit_request(partner_id)
        RequestForm->>BPM: submit_to_bpm(request_data)
        BPM-->>RequestForm: Retorna ID de proceso
        RequestForm-->>User: Muestra formulario de solicitud con datos precargados
    end

```

## 4. Estructura de Tests

Los tests se ubicarán en el directorio `/tests` y seguirán una estructura que permita probar cada caso de uso de forma aislada:

*   **`test_credit_flow.py`**:
    *   `test_partner_is_blocked`: Simula la consulta de un cliente bloqueado.
    *   `test_partner_credit_expired`: Simula la consulta de un cliente con cupo vencido.
    *   `test_partner_has_active_credit`: Simula la consulta de un cliente con cupo activo.
    *   `test_partner_has_no_credit`: Simula la creación de una nueva solicitud para un cliente sin cupo.
    *   `test_credit_request_submission`: Verifica que la solicitud se envía correctamente al sistema BPM (usando un mock).
