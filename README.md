# Python AWS Lambda - Hello World

Laboratorio pequeño para entender el ciclo de vida de una función AWS Lambda escrita en Python y automatizada con GitHub Actions.

## Arquitectura

```text
Developer -> Git push -> GitHub Actions -> Pytest
                                  |
                                  +--> (opcional) AWS OIDC -> Update Lambda -> Invoke Lambda
```

## Estructura

```text
.
├── src/
│   └── lambda_function.py
├── tests/
│   └── test_lambda.py
├── .github/workflows/
│   └── lambda-ci-cd.yml
├── requirements-dev.txt
└── README.md
```

## 1. Ejecutar localmente en macOS

Requiere Python 3.10 o superior.

```bash
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install --upgrade pip
python3 -m pip install -r requirements-dev.txt
PYTHONPATH=src pytest -v
```

Para probar el handler sin AWS:

```bash
PYTHONPATH=src python3 -c 'from lambda_function import lambda_handler; print(lambda_handler({"name":"Andres"}, None))'
```

## 2. Crear la función Lambda en AWS

En AWS Lambda crea una función nueva:

- Nombre sugerido: `python-lambda-hello-world`
- Runtime: Python 3.12
- Arquitectura: x86_64 o arm64
- Handler: `lambda_function.lambda_handler`
- Execution role: un rol con permisos básicos para escribir logs en CloudWatch.

El código de la función está en `src/lambda_function.py`. El pipeline actualiza el código de una función existente; no crea la infraestructura.

## 3. Habilitar despliegue desde GitHub Actions (opcional)

El workflow ejecuta las pruebas en cada push y pull request. Para habilitar el despliegue automático al hacer push a `main`, configura:

**GitHub → Settings → Secrets and variables → Actions → Variables**

- `AWS_REGION`: región donde vive la función, por ejemplo `us-east-1`.
- `LAMBDA_FUNCTION_NAME`: `python-lambda-hello-world` (o el nombre real de tu función).

En **Secrets** agrega:

- `AWS_ROLE_ARN`: ARN del rol IAM que GitHub Actions asumirá mediante OIDC.

### Configuración IAM OIDC

En AWS IAM crea un proveedor de identidad OIDC si aún no existe:

- Provider URL: `https://token.actions.githubusercontent.com`
- Audience: `sts.amazonaws.com`

Crea un rol IAM para GitHub Actions con una trust policy restringida al repositorio y rama. Sustituye el ID de cuenta por el tuyo:

```json
{
  "Version": "2012-10-17",
  "Statement": [{
    "Effect": "Allow",
    "Principal": {
      "Federated": "arn:aws:iam::ACCOUNT_ID:oidc-provider/token.actions.githubusercontent.com"
    },
    "Action": "sts:AssumeRoleWithWebIdentity",
    "Condition": {
      "StringEquals": {
        "token.actions.githubusercontent.com:aud": "sts.amazonaws.com",
        "token.actions.githubusercontent.com:sub": "repo:Rokkoso/python-lambda-hello-world:ref:refs/heads/main"
      }
    }
  }]
}
```

Adjunta al rol una policy de permisos mínimos para actualizar e invocar únicamente la función de este laboratorio. Reemplaza región, cuenta y nombre:

```json
{
  "Version": "2012-10-17",
  "Statement": [{
    "Effect": "Allow",
    "Action": [
      "lambda:UpdateFunctionCode",
      "lambda:GetFunction",
      "lambda:InvokeFunction"
    ],
    "Resource": "arn:aws:lambda:REGION:ACCOUNT_ID:function:python-lambda-hello-world"
  }]
}
```

Copia el ARN del rol creado en el secret `AWS_ROLE_ARN`. No uses access keys permanentes en GitHub.

## 4. ¿Qué hace el pipeline?

1. Se activa con push a `main` o pull request hacia `main`.
2. Prepara Python 3.12 e instala Pytest.
3. Ejecuta las pruebas unitarias.
4. En push a `main`, empaqueta el handler.
5. Si están configuradas las variables y el secret AWS, asume el rol con OIDC, actualiza la Lambda y la invoca para verificar la respuesta.

Sin configuración AWS, el pipeline igualmente ejecuta y valida las pruebas; simplemente omite el despliegue.

## 5. Resultado esperado

La invocación de ejemplo devuelve HTTP 200 y un body JSON con el mensaje:

```json
{
  "message": "Hola, GitHub Actions! Saludos desde AWS Lambda con Python.",
  "runtime": "python"
}
```

> Nota: el pipeline actualiza una función Lambda que ya debe existir. La creación de la función y del rol de ejecución de Lambda se realiza una sola vez en AWS.
