# Environment Setup Guide

## Prerequisites

<tool>- Python 3.8 or later
- Azure subscription with AI Foundry project
- Azure CLI installed
- Git

## Step 1: Clone the Repository

```bash
git clone <your-repo-url>
cd azure-ai-foundry-evaluations
```

## Step 2: Create Virtual Environment

```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate

# On macOS/Linux:
source venv/bin/activate
```

## Step 3: Install Dependencies

```bash
pip install -r setup/requirements.txt
```

## Step 4: Azure Setup

### 4.1 Login to Azure

```bash
az login
az account set --subscription <your-subscription-id>
```

### 4.2 Create AI Foundry Project (if needed)

```bash
# Create resource group
az group create --name rg-ai-foundry --location eastus2

# Note: Create AI Foundry project through Azure Portal
# https://portal.azure.com -> Create Resource -> AI Foundry
```

### 4.3 Deploy Azure OpenAI Model

```bash
# Create Azure OpenAI resource
az cognitiveservices account create \
  --name <your-aoai-resource> \
  --resource-group rg-ai-foundry \
  --kind OpenAI \
  --sku S0 \
  --location eastus2

# Deploy GPT-4o model (recommended for evaluations)
az cognitiveservices account deployment create \
  --name <your-aoai-resource> \
  --resource-group rg-ai-foundry \
  --deployment-name gpt-4o \
  --model-name gpt-4o \
  --model-version "2024-08-06" \
  --model-format OpenAI \
  --sku-capacity 10 \
  --sku-name "Standard"
```

## Step 5: Configure Environment Variables

Create a `.env` file in the project root:

```bash
# Azure OpenAI Configuration
AZURE_OPENAI_ENDPOINT=https://<your-resource>.openai.azure.com/
AZURE_OPENAI_API_KEY=<your-api-key>
AZURE_OPENAI_DEPLOYMENT=gpt-4o
AZURE_OPENAI_API_VERSION=2024-08-01-preview

# Azure AI Foundry Project
AZURE_SUBSCRIPTION_ID=<your-subscription-id>
AZURE_RESOURCE_GROUP=<your-resource-group>
AZURE_PROJECT_NAME=<your-project-name>
PROJECT_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>
```

To get these values:

**Azure OpenAI Endpoint and Key**:
```bash
# Get endpoint
az cognitiveservices account show \
  --name <your-aoai-resource> \
  --resource-group rg-ai-foundry \
  --query "properties.endpoint" -o tsv

# Get API key
az cognitiveservices account keys list \
  --name <your-aoai-resource> \
  --resource-group rg-ai-foundry \
  --query "key1" -o tsv
```

**AI Foundry Project Details**:
- Go to https://ai.azure.com
- Select your project
- Click on project name dropdown → View details
- Copy Subscription ID, Resource Group, Project Name, and Endpoint

## Step 6: Set Up Storage Account (for Cloud Evaluations)

```bash
# Create storage account
az storage account create \
  --name <unique-storage-name> \
  --resource-group rg-ai-foundry \
  --location eastus2 \
  --sku Standard_GRS

# Connect to AI Foundry project via portal:
# 1. Go to ai.azure.com → Your Project
# 2. Management Center → Connected Resources
# 3. New Connection → Storage Account
# 4. Select your storage account
# 5. Authentication: Microsoft Entra ID
```

Give project permissions:
```bash
# Get project managed identity object ID from portal
# Then assign Storage Blob Data Contributor role

az role assignment create \
  --role "Storage Blob Data Contributor" \
  --assignee <project-managed-identity-object-id> \
  --scope /subscriptions/<sub-id>/resourceGroups/<rg-name>/providers/Microsoft.Storage/storageAccounts/<storage-name>
```

## Step 7: Verify Setup

Run the verification script:

```bash
python setup/verify_setup.py
```

Expected output:
```
✅ Python version: 3.10.x
✅ Azure CLI installed
✅ Azure AI Evaluation SDK installed
✅ Environment variables configured
✅ Azure OpenAI connection successful
✅ AI Foundry project accessible
✅ Setup complete!
```

## Step 8: Run First Evaluation

```bash
cd tutorials/01-local-evaluation
python local_eval_quickstart.py
```

## Troubleshooting

### Issue: ModuleNotFoundError

**Solution**: Make sure virtual environment is activated and dependencies installed
```bash
source venv/bin/activate  # or venv\Scripts\activate on Windows
pip install -r setup/requirements.txt
```

### Issue: Azure authentication failed

**Solution**: Re-login and verify subscription
```bash
az login
az account list
az account set --subscription <correct-subscription-id>
```

### Issue: Azure OpenAI quota exceeded

**Solution**: Request quota increase or use existing deployment
- Go to Azure Portal → Your OpenAI resource → Model deployments → Quotas
- Request increase or reduce deployment capacity temporarily

### Issue: AI Foundry project not found

**Solution**: Verify project details
```python
from azure.ai.projects import AIProjectClient
from azure.identity import DefaultAzureCredential

# Test connection
client = AIProjectClient(
    endpoint="<your-endpoint>",
    credential=DefaultAzureCredential()
)
print("Connection successful!")
```

## Regional Availability

Some evaluation features have regional restrictions:

**AI-Assisted Safety Evaluations** (available in):
- East US 2
- France Central
- UK South
- Sweden Central

**Recommendation**: Create your AI Foundry project in one of these regions for full feature access.

## Next Steps

1. ✅ Complete Tutorial 1: [Local Evaluation](../tutorials/01-local-evaluation/README.md)
2. ✅ Explore the [Knowledge Base](../docs/knowledge-base.md)
3. ✅ Try sample evaluator notebooks
4. ✅ Build your first custom evaluator

---

**Ready to start?** Head to [Tutorial 1](../tutorials/01-local-evaluation/README.md)!
