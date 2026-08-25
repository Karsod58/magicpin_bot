# Azure OpenAI Setup Guide for Vera

This guide explains how to set up Azure OpenAI for the Vera message engine.

## Prerequisites

- Azure subscription (free trial available)
- Azure OpenAI access (requires application approval)

## Step 1: Get Azure OpenAI Access

1. **Apply for Access**
   - Go to: https://aka.ms/oai/access
   - Fill out the application form
   - Approval typically takes 1-2 business days

2. **Alternative for Immediate Testing**
   - If you already have Azure OpenAI access, skip to Step 2
   - If waiting for approval, you can temporarily use OpenAI API directly (see QUICKSTART.md)

## Step 2: Create Azure OpenAI Resource

1. **Navigate to Azure Portal**
   - Go to: https://portal.azure.com
   - Sign in with your Azure account

2. **Create Resource**
   - Click "Create a resource"
   - Search for "Azure OpenAI"
   - Click "Create"

3. **Configure Resource**
   - **Subscription**: Select your subscription
   - **Resource Group**: Create new or use existing (e.g., "vera-rg")
   - **Region**: Choose a region (e.g., "East US", "West Europe")
   - **Name**: Give it a unique name (e.g., "vera-openai-resource")
   - **Pricing Tier**: Standard S0
   - Click "Review + Create" → "Create"

4. **Wait for Deployment**
   - Takes ~2-3 minutes
   - Click "Go to resource" when ready

## Step 3: Deploy GPT-4 Model

1. **Navigate to Deployments**
   - In your Azure OpenAI resource, click "Deployments" (or "Model deployments")
   - Click "Create new deployment"

2. **Configure Deployment**
   - **Model**: Select `gpt-4` or `gpt-4-32k` (recommended: gpt-4)
   - **Model version**: Latest available (e.g., 0613)
   - **Deployment name**: `gpt-4` (this is what you'll use in .env)
   - **Tokens per Minute Rate Limit**: 10K (or higher if available)
   - Click "Create"

**Alternative Models:**
- `gpt-4-turbo`: Faster, cheaper, good quality
- `gpt-35-turbo`: Fastest, cheapest, lower quality
- `gpt-4o`: Latest multimodal model (if available in your region)

## Step 4: Get API Credentials

1. **Get Endpoint**
   - In your Azure OpenAI resource, go to "Keys and Endpoint"
   - Copy the **Endpoint** (e.g., `https://vera-openai-resource.openai.azure.com/`)

2. **Get API Key**
   - Copy **Key 1** or **Key 2** (either works)
   - Keep this secret!

3. **Note API Version**
   - Current recommended version: `2024-02-15-preview`
   - Check latest at: https://learn.microsoft.com/en-us/azure/ai-services/openai/reference

## Step 5: Configure Vera

1. **Create .env file**
   ```bash
   copy .env.example .env
   ```

2. **Edit .env with your credentials**
   ```env
   # Azure OpenAI Configuration
   AZURE_OPENAI_ENDPOINT=https://vera-openai-resource.openai.azure.com/
   AZURE_OPENAI_API_KEY=1234567890abcdef1234567890abcdef
   AZURE_OPENAI_DEPLOYMENT=gpt-4
   AZURE_OPENAI_API_VERSION=2024-02-15-preview

   # Server Configuration
   BOT_PORT=8080
   BOT_HOST=0.0.0.0

   # Team Configuration
   TEAM_NAME=Your Team Name
   TEAM_MEMBERS=Member1,Member2,Member3
   TEAM_EMAIL=yourteam@example.com
   ```

3. **Important Notes**
   - `AZURE_OPENAI_ENDPOINT` must include `https://` and trailing `/`
   - `AZURE_OPENAI_DEPLOYMENT` must exactly match your deployment name from Step 3
   - `AZURE_OPENAI_API_KEY` is from your resource's "Keys and Endpoint"

## Step 6: Test Configuration

1. **Start the bot**
   ```bash
   python bot.py
   ```

2. **Expected output**
   ```
   Starting Vera Message Engine v1.0.0
   Initialized Azure OpenAI: https://vera-openai-resource.openai.azure.com
   Deployment: gpt-4
   API Version: 2024-02-15-preview
   ✓ Azure OpenAI initialized successfully
   INFO:     Uvicorn running on http://0.0.0.0:8080
   ```

3. **If you see errors**
   ```
   ✗ Failed to initialize Azure OpenAI: AZURE_OPENAI_ENDPOINT is required
   ```
   
   Check:
   - Is .env file in the correct directory?
   - Are all 4 Azure variables set?
   - Is the endpoint URL correct with `https://`?

## Step 7: Verify API Connection

**In another terminal:**

```bash
python test_bot.py
```

Expected:
```
Testing /v1/healthz...
  ✓ Status: ok
  ✓ Uptime: 5s
  ✓ Contexts: {'category': 0, 'merchant': 0, 'customer': 0, 'trigger': 0}

Testing /v1/metadata...
  ✓ Team: Your Team Name
  ✓ Model: gpt-4
  ✓ Version: 1.0.0
```

## Troubleshooting

### Error: "401 Unauthorized"

**Cause:** API key is incorrect

**Solution:**
1. Go to Azure Portal → Your Resource → "Keys and Endpoint"
2. Copy Key 1 again
3. Update `AZURE_OPENAI_API_KEY` in .env
4. Restart bot

### Error: "404 Not Found"

**Cause:** Deployment name doesn't match or endpoint is wrong

**Solution:**
1. Check deployment name in Azure Portal → "Deployments"
2. Verify `AZURE_OPENAI_DEPLOYMENT` matches exactly
3. Verify endpoint includes resource name: `https://YOUR-RESOURCE-NAME.openai.azure.com/`

### Error: "429 Rate Limit"

**Cause:** Too many requests or quota exceeded

**Solution:**
1. Wait 60 seconds and retry
2. Check quota in Azure Portal → "Quotas"
3. Increase tokens-per-minute if needed

### Error: "DeploymentNotFound"

**Cause:** Model deployment doesn't exist

**Solution:**
1. Go to Azure Portal → Your Resource → "Deployments"
2. Verify deployment status is "Succeeded"
3. Create deployment if missing (Step 3)

### Error: "API version not supported"

**Cause:** Old API version

**Solution:**
1. Update `AZURE_OPENAI_API_VERSION=2024-02-15-preview` in .env
2. Check latest version at: https://learn.microsoft.com/en-us/azure/ai-services/openai/reference

### Connection Timeout

**Cause:** Network/firewall issues

**Solution:**
1. Check your internet connection
2. Verify firewall allows outbound HTTPS to *.openai.azure.com
3. If behind corporate proxy, configure proxy settings

## Cost Estimation

Azure OpenAI pricing (as of 2024):

| Model | Input | Output | Est. Cost per 1000 Compositions |
|-------|-------|--------|--------------------------------|
| GPT-4 | $0.03/1K tokens | $0.06/1K tokens | ~$5-10 |
| GPT-4 Turbo | $0.01/1K tokens | $0.03/1K tokens | ~$2-5 |
| GPT-3.5 Turbo | $0.0005/1K tokens | $0.0015/1K tokens | ~$0.20-0.50 |

**For the challenge:**
- Judge simulation: ~30 test pairs = ~$0.30-1.00
- Development testing: ~100-200 calls = ~$1-3
- **Total estimated**: ~$5-10 for full testing

**Tips to minimize cost:**
1. Use `gpt-4-turbo` or `gpt-35-turbo` for development
2. Switch to `gpt-4` for final submission
3. Set rate limits in Azure Portal
4. Monitor usage in "Metrics" dashboard

## Monitoring Usage

1. **View Metrics**
   - Azure Portal → Your Resource → "Metrics"
   - Add metric: "Processed Inference Tokens"
   - Add metric: "Requests"

2. **Set Alerts**
   - Click "New alert rule"
   - Set threshold (e.g., "Tokens > 100K")
   - Add email notification

3. **View Quota**
   - Azure Portal → Your Resource → "Quotas"
   - See current usage vs. limit

## Security Best Practices

1. **Never commit .env to git**
   ```bash
   # Already in .gitignore, but verify:
   echo .env >> .gitignore
   ```

2. **Rotate keys regularly**
   - Azure Portal → Keys and Endpoint → Regenerate Key 1
   - Update .env with new key

3. **Use Key Vault (Production)**
   ```bash
   # Store key in Azure Key Vault
   az keyvault secret set --vault-name myVault --name azure-openai-key --value "..."
   
   # Reference in app
   AZURE_OPENAI_API_KEY=$(az keyvault secret show --vault-name myVault --name azure-openai-key --query value -o tsv)
   ```

4. **Set resource locks**
   - Azure Portal → Resource → Locks
   - Add "CanNotDelete" lock to prevent accidental deletion

## Production Deployment

When deploying Vera to production:

1. **Use Managed Identity (recommended)**
   - No keys in environment variables
   - Auto-rotating credentials
   - [Setup guide](https://learn.microsoft.com/en-us/azure/ai-services/openai/how-to/managed-identity)

2. **Deploy to Azure App Service**
   ```bash
   az webapp create --name vera-bot --resource-group vera-rg --runtime "PYTHON:3.11"
   az webapp config appsettings set --name vera-bot --resource-group vera-rg --settings @appsettings.json
   az webapp deployment source config-zip --name vera-bot --resource-group vera-rg --src bot.zip
   ```

3. **Use Azure Container Apps (serverless)**
   ```bash
   az containerapp create --name vera-bot --resource-group vera-rg --image vera:latest --ingress external --target-port 8080
   ```

## Reference Links

- **Azure OpenAI Documentation**: https://learn.microsoft.com/en-us/azure/ai-services/openai/
- **API Reference**: https://learn.microsoft.com/en-us/azure/ai-services/openai/reference
- **Pricing**: https://azure.microsoft.com/en-us/pricing/details/cognitive-services/openai-service/
- **Quota Management**: https://learn.microsoft.com/en-us/azure/ai-services/openai/how-to/quota
- **Apply for Access**: https://aka.ms/oai/access

## Support

If you encounter issues:

1. Check Azure OpenAI service health: https://status.azure.com
2. Review Azure Portal → Your Resource → "Activity log" for errors
3. Check bot logs: `python bot.py` output
4. Test direct API call:

```bash
curl -X POST "https://YOUR-RESOURCE.openai.azure.com/openai/deployments/gpt-4/chat/completions?api-version=2024-02-15-preview" \
  -H "Content-Type: application/json" \
  -H "api-key: YOUR-API-KEY" \
  -d '{
    "messages": [{"role": "user", "content": "Hello"}],
    "max_tokens": 100
  }'
```

Expected response: JSON with `choices[0].message.content`

## Next Steps

Once Azure OpenAI is configured:

1. ✅ Run `python test_bot.py` to verify
2. ✅ Run `python judge_simulator.py` to score (configure judge's LLM separately)
3. ✅ Iterate on prompts to improve scores
4. ✅ Deploy to public URL for submission

Good luck! 🚀
