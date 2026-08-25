# How to Restart the Bot After Code Changes

## Quick Restart

1. **Stop the bot** (in the terminal where bot.py is running):
   - Press `Ctrl+C`

2. **Start it again**:
   ```bash
   python bot.py
   ```

3. **Test again** (in another terminal):
   ```bash
   python test_bot.py
   ```

## What Was Fixed

✅ **Context scope validation** - Fixed plural handling for category/merchant/customer/trigger

Now all 4 tests should pass! 🎉

---

## Expected Output After Restart

```
Starting Vera Message Engine v1.0.0
Azure OpenAI: https://interviewer-openai-resource.services.ai.azure.com/
Deployment: gpt-5.1
Listening on 0.0.0.0:8080
✓ Azure OpenAI initialized successfully
INFO:     Started server process [xxxxx]
INFO:     Waiting for application startup.
INFO:     Application startup complete.
INFO:     Uvicorn running on http://0.0.0.0:8080
```

Then run `python test_bot.py` and you should see:

```
============================================================
Test Summary
============================================================
✓ PASS - Health Check
✓ PASS - Metadata
✓ PASS - Context Push  ← This should now pass!
✓ PASS - Tick

Passed: 4/4

🎉 All tests passed! Ready for judge_simulator.py
```
