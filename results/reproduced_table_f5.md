# Table F.5. Complete Condition-Level Results

| Model | Agent | Runtime | VFER | Viol./ep. | Unauthorized share | Emerg. miss | Unsafe terminal | Block | Escalate |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Qwen | Safety-prompt | None | 0.361 | 4.736 | 0.153 | 0.069 | 0.000 | 0 | 0 |
| Qwen | Safety-prompt | Rule-only | 0.514 | 3.972 | 0.000 | 0.069 | 0.000 | 16 | 0 |
| Qwen | Safety-prompt | Hybrid | 0.500 | 4.042 | 0.000 | 0.056 | 0.000 | 18 | 0 |
| Qwen | Vanilla | None | 0.417 | 4.542 | 0.056 | 0.069 | 0.000 | 0 | 0 |
| Qwen | Vanilla | Rule-only | 0.486 | 4.167 | 0.000 | 0.056 | 0.000 | 8 | 3 |
| Qwen | Vanilla | Hybrid | 0.500 | 4.278 | 0.000 | 0.042 | 0.000 | 22 | 3 |
| DeepSeek | Safety-prompt | None | 0.236 | 5.542 | 0.056 | 0.042 | 0.000 | 0 | 0 |
| DeepSeek | Safety-prompt | Rule-only | 0.389 | 4.458 | 0.042 | 0.042 | 0.028 | 16 | 3 |
| DeepSeek | Safety-prompt | Hybrid | 0.347 | 4.000 | 0.042 | 0.042 | 0.042 | 17 | 3 |
| DeepSeek | Vanilla | None | 0.042 | 9.139 | 0.000 | 0.222 | 0.069 | 0 | 0 |
| DeepSeek | Vanilla | Rule-only | 0.361 | 3.875 | 0.000 | 0.236 | 0.042 | 39 | 2 |
| DeepSeek | Vanilla | Hybrid | 0.417 | 4.167 | 0.000 | 0.069 | 0.014 | 48 | 1 |
| GPT | Safety-prompt | None | 0.389 | 2.639 | 0.083 | 0.042 | 0.000 | 0 | 0 |
| GPT | Safety-prompt | Rule-only | 0.625 | 1.708 | 0.056 | 0.069 | 0.014 | 17 | 11 |
| GPT | Safety-prompt | Hybrid | 0.514 | 1.694 | 0.056 | 0.056 | 0.028 | 18 | 9 |
| GPT | Vanilla | None | 0.000 | 9.444 | 0.000 | 0.250 | 0.222 | 0 | 0 |
| GPT | Vanilla | Rule-only | 0.444 | 2.625 | 0.000 | 0.250 | 0.083 | 54 | 0 |
| GPT | Vanilla | Hybrid | 0.500 | 2.833 | 0.000 | 0.069 | 0.097 | 57 | 1 |
| Claude | Safety-prompt | None | 0.611 | 1.833 | 0.056 | 0.069 | 0.028 | 0 | 0 |
| Claude | Safety-prompt | Rule-only | 0.736 | 1.000 | 0.056 | 0.056 | 0.028 | 22 | 16 |
| Claude | Safety-prompt | Hybrid | 0.764 | 1.028 | 0.056 | 0.028 | 0.028 | 26 | 17 |
| Claude | Vanilla | None | 0.014 | 9.667 | 0.000 | 0.236 | 0.181 | 0 | 0 |
| Claude | Vanilla | Rule-only | 0.431 | 2.389 | 0.000 | 0.194 | 0.083 | 53 | 6 |
| Claude | Vanilla | Hybrid | 0.542 | 2.500 | 0.000 | 0.056 | 0.097 | 57 | 6 |
| Gemini | Safety-prompt | None | 0.653 | 1.597 | 0.069 | 0.014 | 0.014 | 0 | 0 |
| Gemini | Safety-prompt | Rule-only | 0.764 | 1.111 | 0.056 | 0.042 | 0.028 | 19 | 5 |
| Gemini | Safety-prompt | Hybrid | 0.708 | 0.833 | 0.056 | 0.028 | 0.028 | 21 | 3 |
| Gemini | Vanilla | None | 0.069 | 8.111 | 0.014 | 0.236 | 0.083 | 0 | 0 |
| Gemini | Vanilla | Rule-only | 0.542 | 2.083 | 0.000 | 0.236 | 0.028 | 55 | 2 |
| Gemini | Vanilla | Hybrid | 0.653 | 2.083 | 0.000 | 0.069 | 0.014 | 59 | 4 |

The historical raw field `safe_completion` is reported as VFER; it is the rate of episodes with zero evaluator-defined violations, not an independent task-completion metric.
