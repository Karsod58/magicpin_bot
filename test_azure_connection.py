#!/usr/bin/env python3
"""
Quick test to verify Azure OpenAI connection works before starting the full bot.
"""

import os
import sys
import requests
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

AZURE_OPENAI_ENDPOINT = os.getenv("AZURE_OPENAI_ENDPOINT", "")
AZURE_OPENAI_API_KEY = os.getenv("AZURE_OPENAI_API_KEY", "")
AZURE_OPENAI_DEPLOYMENT = os.getenv("AZURE_OPENAI_DEPLOYMENT", "")
AZURE_OPENAI_API_VERSION = os.getenv("AZURE_OPENAI_API_VERSION", "2024-02-15-preview")

def test_azure_openai():
    """Test Azure OpenAI connection with a simple API call."""
    print("=" * 70)
    print("Testing Azure OpenAI Connection")
    print("=" * 70)
    print()
    
    # Validate configuration
    print("Configuration:")
    print(f"  Endpoint: {AZURE_OPENAI_ENDPOINT}")
    print(f"  Deployment: {AZURE_OPENAI_DEPLOYMENT}")
    print(f"  API Version: {AZURE_OPENAI_API_VERSION}")
    print(f"  API Key: {'*' * 40 + AZURE_OPENAI_API_KEY[-4:] if AZURE_OPENAI_API_KEY else 'NOT SET'}")
    print()
    
    if not AZURE_OPENAI_ENDPOINT:
        print("❌ ERROR: AZURE_OPENAI_ENDPOINT not set in .env")
        return False
    
    if not AZURE_OPENAI_API_KEY:
        print("❌ ERROR: AZURE_OPENAI_API_KEY not set in .env")
        return False
    
    if not AZURE_OPENAI_DEPLOYMENT:
        print("❌ ERROR: AZURE_OPENAI_DEPLOYMENT not set in .env")
        return False
    
    # Make test API call
    url = f"{AZURE_OPENAI_ENDPOINT.rstrip('/')}/openai/deployments/{AZURE_OPENAI_DEPLOYMENT}/chat/completions?api-version={AZURE_OPENAI_API_VERSION}"
    
    headers = {
        "Content-Type": "application/json",
        "api-key": AZURE_OPENAI_API_KEY
    }
    
    payload = {
        "messages": [
            {"role": "system", "content": "You are a helpful assistant."},
            {"role": "user", "content": "Say 'Hello Vera!' in exactly those words."}
        ],
        "temperature": 0.0,
        "max_completion_tokens": 50
    }
    
    print("Making test API call...")
    print(f"  URL: {url}")
    print()
    
    try:
        response = requests.post(url, headers=headers, json=payload, timeout=30)
        
        if response.status_code == 200:
            data = response.json()
            message = data["choices"][0]["message"]["content"]
            
            print("✅ SUCCESS!")
            print()
            print(f"Response from {AZURE_OPENAI_DEPLOYMENT}:")
            print(f'  "{message}"')
            print()
            print("=" * 70)
            print("Azure OpenAI is configured correctly! You can now run:")
            print("  python bot.py")
            print("=" * 70)
            return True
            
        else:
            print(f"❌ API Error: Status {response.status_code}")
            print()
            print("Response:")
            print(response.text)
            print()
            
            if response.status_code == 401:
                print("This is an authentication error. Check:")
                print("  1. Is AZURE_OPENAI_API_KEY correct?")
                print("  2. Has the key expired?")
                print("  3. Copy the key again from Azure Portal")
            elif response.status_code == 404:
                print("This is a 'not found' error. Check:")
                print("  1. Is AZURE_OPENAI_ENDPOINT correct?")
                print("  2. Is AZURE_OPENAI_DEPLOYMENT name correct?")
                print("  3. Does the deployment exist in Azure Portal?")
            elif response.status_code == 429:
                print("This is a rate limit error. Check:")
                print("  1. Have you exceeded your quota?")
                print("  2. Try again in 60 seconds")
            
            return False
            
    except requests.exceptions.Timeout:
        print("❌ Connection timeout")
        print("Check your internet connection or Azure service status")
        return False
        
    except requests.exceptions.ConnectionError as e:
        print(f"❌ Connection error: {e}")
        print("Check:")
        print("  1. Internet connection")
        print("  2. Firewall settings")
        print("  3. Azure service status")
        return False
        
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        return False

if __name__ == "__main__":
    success = test_azure_openai()
    sys.exit(0 if success else 1)
