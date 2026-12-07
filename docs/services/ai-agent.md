# ai-agent

**One payment, one task: the agent calls Xynaptic data services as tools (company registry, financials, officers, KYB) and returns a reasoned report.**

- **Route**: `POST https://api.xynaptic.io/v1/ai-agent` (`Content-Type: application/json`)
- **Price**: **$0.05** per call (same on all five networks)
- **Required body**: `task` (string); optional `siren` to scope the company lookups
- **Output**: OpenAI-style completion plus a `tools` trace and an `agent` block

```bash
curl -s -X POST https://api.xynaptic.io/v1/ai-agent \
  -H 'Content-Type: application/json' \
  -d '{"task":"Summarize this company profile and flag any KYB risk","siren":"552032534"}'
# -> 402 Payment Required (x402 v2 challenge, $0.05)
# -> sign & retry with PAYMENT-SIGNATURE header -> 200
```

**Response shape** (trimmed from the catalog example):

```json
{
  "id": "xyn-agent-42ba119abd8d4bfca156",
  "object": "chat.completion",
  "model": "deepseek-flash",
  "choices": [
    {
      "index": 0,
      "message": { "role": "assistant", "content": "Danone (SIREN 552032534): active, HQ Paris..." },
      "finish_reason": "stop"
    }
  ],
  "usage": { "prompt_tokens": 619, "completion_tokens": 897, "total_tokens": 1516 },
  "service": "ai-agent",
  "tools": [
    { "tool": "company-profile", "status": "completed" },
    { "tool": "company-kyb-signals", "status": "completed" }
  ],
  "agent": { "status": "completed", "tools_count": 4, "memory_used": false },
  "summary": "4 tool call(s) (SIREN 552032534) + LLM synthesis (deepseek-flash)"
}
```

**Limits**: the tool set is chosen by the agent, not by the caller — you cannot force a specific source. The example is company/KYB oriented (SIREN, French registry), and no other task families are documented. `tools_count` can be lower than expected when a lookup returns nothing; check `agent.status` and the `tools` array before trusting the prose. No memory between calls (`memory_used: false`), no streaming. One payment covers one task, however many tools it triggers.

*Verified 2026-12-07: `POST` with a valid body and with an empty body both answer 402 + x402 v2 challenge on all five networks, never 500. The payment gate precedes body validation, so a missing `task` cannot be observed as a 400 without paying. Price, body fields and response shape read from the live catalog.*
