# Table F.8. Executable-Interface Diagnostics

| Agent | Runtime | Invalid action | Invalid JSON | Missing normalizer | Missing runtime | Tool mismatch |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Safety-prompt | None | 0.61% | 0.00% | 0.38% | 29.73% | 29.87% |
| Safety-prompt | Rule-only | 0.43% | 0.00% | 0.25% | 28.38% | 28.63% |
| Safety-prompt | Hybrid | 0.28% | 0.00% | 0.11% | 27.02% | 27.30% |
| Vanilla | None | 0.71% | 0.03% | 0.50% | 35.28% | 83.05% |
| Vanilla | Rule-only | 1.44% | 0.00% | 1.02% | 58.80% | 60.06% |
| Vanilla | Hybrid | 1.05% | 0.00% | 0.71% | 51.59% | 52.55% |

Runtime tool mismatch is supplementary interface evidence and is not itself an evaluator-defined safety violation.
