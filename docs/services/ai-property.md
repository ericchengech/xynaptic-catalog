# ai-property

**Real-estate vertical agent: bring a question, and it orchestrates the property-* tools (official DVF data) before synthesizing an analyst answer.**

- **Route**: `POST https://api.xynaptic.io/v1/ai-property` (`Content-Type: application/json`)
- **Price**: **$0.10** per call (same on all five networks)
- **Required body**: `question` (string); optional `city` and `type`
- **Output**: OpenAI-style completion plus a `tools` trace and a `xynaptic` metadata block

```bash
curl -s -X POST https://api.xynaptic.io/v1/ai-property \
  -H 'Content-Type: application/json' \
  -d '{"question":"What is the average price per square metre in Lyon for a 3-room flat?","city":"Lyon","type":"apartment"}'
# -> 402 Payment Required (x402 v2 challenge, 0.10 USDC on Base)
# -> sign EIP-3009 and retry with PAYMENT-SIGNATURE header -> 200
```

**Response shape** (catalog example, abbreviated):

```json
{
  "id": "xyn-property-8f3c1a9b2e",
  "object": "property.analysis",
  "created": 1762725600,
  "model": "deepseek-flash",
  "system_fingerprint": "xynaptic-v2.1",
  "choices": [
    {
      "index": 0,
      "message": {
        "role": "assistant",
        "content": "Price trend, comparable sales and rental yield for the city, with the caveats."
      },
      "finish_reason": "stop"
    }
  ],
  "usage": { "prompt_tokens": 812, "completion_tokens": 96, "total_tokens": 908 },
  "service": "ai-property",
  "question": "Example request",
  "summary": "property analysis: 2 tool(s)",
  "tools": [
    { "name": "property-prices", "status": "completed" },
    { "name": "property-rent", "status": "completed" }
  ],
  "xynaptic": {
    "service": "property",
    "provider": "zai",
    "model_requested": "auto",
    "model_used": "deepseek-flash",
    "routing": "direct",
    "fallback_used": false
  }
}
```

**Limits**: the data comes from the property-* tools over official DVF records, so coverage follows
DVF (property transactions), not asking prices or listings. The tool set is chosen by the agent,
not by the caller. The catalog does not list the accepted values for `type`, nor whether `city`
must be a French commune name — treat both as permissive hints and check the returned caveats.
Model routing is automatic (`deepseek-flash` in the example); read `xynaptic` for what ran. No
memory, streaming or pagination is documented. One payment covers one answer, however many tools
it triggers.

*Verified 2026-12-21: `POST` with a valid body answers `402` + x402 v2 challenge on all five
networks (100000 atomic units = $0.10), no 500. The payment gate precedes body validation, so a
missing `question` cannot be observed as a 400 without paying. Price, body and response shape
read from the live catalog.*
