# poc-ssp-chatbot-services
- PoC for SSP Chat bot, SAM project

## Dependenies

- SAM CLI, version 1.142.1
- aws cli, version 2.28.4

# Setting Up AWS CLI Configuration Files on Windows and Linux

## Prerequisites
- AWS CLI v2 installed
- AWS IAM user credentials (Access Key ID and Secret Access Key)

---

## 📁 File Locations

### Windows
- Config: `%USERPROFILE%\.aws\config`
- Credentials: `%USERPROFILE%\.aws\credentials`

### Linux / macOS
- Config: `~/.aws/config`
- Credentials: `~/.aws/credentials`

---

## 🛠️ Steps to Create the Files

### Linux

```bash
# Create the .aws directory
mkdir -p ~/.aws

# Create and edit the credentials file
nano ~/.aws/credentials
```

```ini
[default]
aws_access_key_id = YOUR_ACCESS_KEY_ID
aws_secret_access_key = YOUR_SECRET_ACCESS_KEY

[my-profile]
aws_access_key_id = ANOTHER_ACCESS_KEY_ID
aws_secret_access_key = ANOTHER_SECRET_ACCESS_KEY
```

```bash
# Create and edit the config file
nano ~/.aws/config
```

```ini
[default]
region = us-east-1
output = json

[profile my-profile]
region = us-west-2
output = yaml
```

```bash
# Test the configuration
aws sts get-caller-identity
```

### Windows

```powershell
# Create the .aws directory
mkdir $HOME\.aws

# Create and edit the credentials file
notepad $HOME\.aws\credentials
```

```ini
[default]
aws_access_key_id = YOUR_ACCESS_KEY_ID
aws_secret_access_key = YOUR_SECRET_ACCESS_KEY

[my-profile]
aws_access_key_id = ANOTHER_ACCESS_KEY_ID
aws_secret_access_key = ANOTHER_SECRET_ACCESS_KEY
```

```powershell
# Create and edit the config file
notepad $HOME\.aws\config
```

```ini
[default]
region = us-east-1
output = json

[profile my-profile]
region = us-west-2
output = yaml
```

```powershell
# Test the configuration
aws sts get-caller-identity
```
## Build & Deployment
- From project's root

```bash
# Build the SAM application
sam build --template-file templates/template.yaml

# Deploy the SAM application with guided prompts
sam deploy --guided \
  --template-file templates/template.yaml \
  --stack-name poc-ssp-development \
  --capabilities CAPABILITY_IAM CAPABILITY_NAMED_IAM \
  --parameter-overrides ServiceName=pocssp Environment=development
```

If you want to make a new stack please use another value for --stack-name e.g = developmentCarlos and environment = developmentCarlos

## Running AWS Lambda Functions Locally with AWS SAM

AWS Serverless Application Model (SAM) is an open-source framework for building serverless applications. It provides tools to locally build, test, and debug AWS Lambda functions.

For more info Locally invoke Lambda functions with AWS SAM please see this [documentation.](https://docs.aws.amazon.com/serverless-application-model/latest/developerguide/serverless-sam-cli-using-invoke.html)

# APIs

## OCR

### Dependencies

- `Python 3.13`: Version de python a usar
- `boto 3`: Conexión con los servicios de AWS
- `langchain`: Intrucciones adecuadas a los LLMS y conexión con Bedrock
- `langgraph`: Orquestas Agentes de IA
- `pymupdf`: Convertir PDF a imagenes

### AWS Services

- Amazon Textract
- API Gateway
- AWS Lambda
- AWS Lambda Layers
- Amazon Bedrock


## QUIZ

### Dependencies

- `Python 3.13`: Version de python a usar
- `boto 3`: Conexión con los servicios de AWS
- `langchain`: Intrucciones adecuadas a los LLMS y conexión con Bedrock

### AWS Services

- API Gateway
- AWS Lambda
- AWS Lambda Layers
- Amazon Bedrock

## Lambda Layers

To create a zipfile for a lambda layer and you are using arm architecture,, use this command if you lambda is x_86

``` bash
pip3 install <package> -t . \                                                               
  --platform manylinux2014_x86_64 \
  --only-binary=:all: \
  --implementation cp \
  --python-version 3.13 \
  --abi cp313 \
  --upgrade
```