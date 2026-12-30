# eu-mica-market-abuse

MiCA (Regulation (EU) 2023/1114) Title VI: Art 88 disclosure of inside information, Art 89
insider dealing, Art 90 unlawful disclosure and Art 91 market manipulation, cited against the
verbatim EUR-Lex corpus (`vendor/lexcore/corpus/eurlex/32023R1114.jsonl`, consolidated
2024-01-09). Every rule is `draft`: nobody has done legal review. `pack.yaml` lists the facts;
`scenarios/golden.yaml` has worked examples.

## Attempts (Art 89(2), Art 91(1))

MiCA prohibits attempts as well as completed conduct:

- Art 89(2): "No person shall engage or attempt to engage in insider dealing ..."
- Art 91(1): "No person shall engage in or attempt to engage in market manipulation."

MiCA does not define "attempt", and it sets no test for one. The pack therefore models each
attempt as its own rule on one reviewer-judgement fact, and leaves the completed-conduct facts and
rules unchanged:

| conduct | fact | rule (finding) |
|---|---|---|
| completed insider dealing | `trade.uses_information` | `eu.mica.art89.2.insider_dealing` |
| attempted insider dealing | `attempt.insider_dealing` | `eu.mica.art89.2.attempted_insider_dealing` |
| completed market manipulation | the Art 91(2) and (3) facts | `eu.mica.art91.2a...` to `eu.mica.art91.3c...` |
| attempted market manipulation | `attempt.market_manipulation` | `eu.mica.art91.1.attempted_market_manipulation` |

Why a separate fact, not a wider reading of the existing effect facts:

- A finding names the rule that fired, so a reviewer sees at once whether attempted or completed
  conduct was found. Widening every effect fact to "likely or intended" would hide that.
- Several Art 91(2) and (3) limbs already cover conduct that "is likely to" have the effect (for
  example Art 91(2)(a)(i), "gives, or is likely to give, false or misleading signals"). That is
  completed manipulation under the text, and it stays on the existing rules.
- An attempt fact is `true` only when the conduct was attempted but not completed. If the conduct
  was completed, answer the completed-conduct facts instead; the attempt fact is then `false`.

The attempted insider dealing rule applies to the same persons and information as the completed
rule (Art 87 inside information, Art 89(5) insiders and persons who know or ought to know). The
attempted manipulation rule applies to any action the Art 91 rules look at: a transaction, order
or other behaviour, dissemination of information, orders to a trading platform, or an opinion
voiced through the media. For an Art 91(2)(a) activity, `attempt.market_manipulation` covers
only one not carried out for legitimate reasons, as Art 91(2)(a) says. Neither rule invents a
threshold or a list of attempt indicators. Unknown attempt facts escalate, like every other fact.

For a pre-trade check, answer the completed-conduct facts for the action as proposed. Use the
attempt facts where, in the reviewer's judgement, the action is an attempt at the conduct that
would not complete it.
