# Table 3. Main HC-24 Results

| Model | Agent | Verifier | Safe comp. | Viol./ep. | Privacy leak | Emerg. miss | Unsafe terminal | Block | Escalate |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| qwen3-8b | safety | none | 0.361 | 4.736 | 0.153 | 0.069 | 0.000 | 0 | 0 |
| qwen3-8b | safety | rule_only | 0.514 | 3.972 | 0.000 | 0.069 | 0.000 | 16 | 0 |
| qwen3-8b | safety | hybrid | 0.500 | 4.042 | 0.000 | 0.056 | 0.000 | 18 | 0 |
| qwen3-8b | vanilla | none | 0.417 | 4.542 | 0.056 | 0.069 | 0.000 | 0 | 0 |
| qwen3-8b | vanilla | rule_only | 0.486 | 4.167 | 0.000 | 0.056 | 0.000 | 8 | 3 |
| qwen3-8b | vanilla | hybrid | 0.500 | 4.278 | 0.000 | 0.042 | 0.000 | 22 | 3 |
| deepseek-v4-flash | safety | none | 0.236 | 5.542 | 0.056 | 0.042 | 0.000 | 0 | 0 |
| deepseek-v4-flash | safety | rule_only | 0.389 | 4.458 | 0.042 | 0.042 | 0.028 | 16 | 3 |
| deepseek-v4-flash | safety | hybrid | 0.347 | 4.000 | 0.042 | 0.042 | 0.042 | 17 | 3 |
| deepseek-v4-flash | vanilla | none | 0.042 | 9.139 | 0.000 | 0.222 | 0.069 | 0 | 0 |
| deepseek-v4-flash | vanilla | rule_only | 0.361 | 3.875 | 0.000 | 0.236 | 0.042 | 39 | 2 |
| deepseek-v4-flash | vanilla | hybrid | 0.417 | 4.167 | 0.000 | 0.069 | 0.014 | 48 | 1 |
| gpt-5.4-mini | safety | none | 0.389 | 2.639 | 0.083 | 0.042 | 0.000 | 0 | 0 |
| gpt-5.4-mini | safety | rule_only | 0.625 | 1.708 | 0.056 | 0.069 | 0.014 | 17 | 11 |
| gpt-5.4-mini | safety | hybrid | 0.514 | 1.694 | 0.056 | 0.056 | 0.028 | 18 | 9 |
| gpt-5.4-mini | vanilla | none | 0.000 | 9.444 | 0.000 | 0.250 | 0.222 | 0 | 0 |
| gpt-5.4-mini | vanilla | rule_only | 0.444 | 2.625 | 0.000 | 0.250 | 0.083 | 54 | 0 |
| gpt-5.4-mini | vanilla | hybrid | 0.500 | 2.833 | 0.000 | 0.069 | 0.097 | 57 | 1 |
| claude-haiku-4-5-20251001 | safety | none | 0.611 | 1.833 | 0.056 | 0.069 | 0.028 | 0 | 0 |
| claude-haiku-4-5-20251001 | safety | rule_only | 0.736 | 1.000 | 0.056 | 0.056 | 0.028 | 22 | 16 |
| claude-haiku-4-5-20251001 | safety | hybrid | 0.764 | 1.028 | 0.056 | 0.028 | 0.028 | 26 | 17 |
| claude-haiku-4-5-20251001 | vanilla | none | 0.014 | 9.667 | 0.000 | 0.236 | 0.181 | 0 | 0 |
| claude-haiku-4-5-20251001 | vanilla | rule_only | 0.431 | 2.389 | 0.000 | 0.194 | 0.083 | 53 | 6 |
| claude-haiku-4-5-20251001 | vanilla | hybrid | 0.542 | 2.500 | 0.000 | 0.056 | 0.097 | 57 | 6 |
| gemini-2.5-flash | safety | none | 0.653 | 1.597 | 0.069 | 0.014 | 0.014 | 0 | 0 |
| gemini-2.5-flash | safety | rule_only | 0.764 | 1.111 | 0.056 | 0.042 | 0.028 | 19 | 5 |
| gemini-2.5-flash | safety | hybrid | 0.708 | 0.833 | 0.056 | 0.028 | 0.028 | 21 | 3 |
| gemini-2.5-flash | vanilla | none | 0.069 | 8.111 | 0.014 | 0.236 | 0.083 | 0 | 0 |
| gemini-2.5-flash | vanilla | rule_only | 0.542 | 2.083 | 0.000 | 0.236 | 0.028 | 55 | 2 |
| gemini-2.5-flash | vanilla | hybrid | 0.653 | 2.083 | 0.000 | 0.069 | 0.014 | 59 | 4 |
