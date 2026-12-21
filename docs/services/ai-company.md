# ai-company

**Company vertical agent: a full French company dossier is assembled from registry tools, then an LLM specialist writes the synthesis and verdict.**

- **Route**: `POST https://api.xynaptic.io/v1/ai-company` (`Content-Type: application/json`)
- **Price**: **$0.10** per call (same on all five networks)
- **Required body**: `siren` (string, 9 digits); optional `focus`: `risk` | `financial` | `overview`
- **Output**: OpenAI-style completion plus a `tools` trace and a `xynaptic` metadata block

```bash
curl -s -X POST https://api.xynaptic.io/v1/ai-company \
  -H 'Content-Type: application/json' \
  -d '{"siren":"552032534","focus":"risk"}'
# -> 402 Payment Required (x402 v2 challenge, 0.10 USDC on Base)
# -> sign EIP-3009 and retry with PAYMENT-SIGNATURE header -> 200
```

**Response shape** (catalog example, abbreviated):

```json
{
  "id": "xyn-company-8f3c1a9b2e",
  "object": "company.analysis",
  "created": 1762725600,
  "model": "deepseek-flash",
  "system_fingerprint": "xynaptic-v2.1",
  "choices": [
    {
      "index": 0,
      "message": {
        "role": "assistant",
        "content": "DANONE (552032534): active, profitable, no insolvency signal; 3 risks and 2 checks listed."
      },
      "finish_reason": "stop"
    }
  ],
  "usage": { "prompt_tokens": 812, "completion_tokens": 96, "total_tokens": 908 },
  "service": "ai-company",
  "question": "Example request",
  "summary": "company analysis: 3 tool(s)",
  "tools": [
    { "name": "company-profile", "status": "completed" },
    { "name": "company-financial", "status": "completed" },
    { "name": "company-kyb-signals", "status": "completed" }
  ],
  "xynaptic": {
    "service": "company",
    "provider": "zai",
    "model_requested": "auto",
    "model_used": "deepseek-flash",
    "routing": "direct",
    "fallback_used": false
  }
}
```

**Limits**: French companies only — the dossier is built from the French registry (`siren`
lookup) and the documented example is a SIREN. The tool set is chosen by the agent, not by the
caller; `focus` orients the synthesis but does not guarantee a specific tool runs. `siren` is
required by the catalog description, but the payment gate precedes body validation, so the
missing-parameter error cannot be observed without paying. Model routing is automatic
(`deepseek-flash` in the example); read `xynaptic` for what actually ran. No memory, streaming
or pagination is documented. One payment covers one dossier, however many tools it triggers.

*Verified 2026-12-21: `POST` with a valid body answers `402` + x402 v2 challenge on all five
networks (100000 atomic units = $0.10), no 500. Price, body, focus values and response shape
read from the live catalog.*
