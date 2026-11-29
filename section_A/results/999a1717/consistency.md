# Run-to-run differences: prompt `999a1717`

Counts cases where the field differed across the 3 runs (evidence is ignored).

| Model | company set | unparseable run | hq_country | sector | round | amount_usd | lead_investors | Total |
|---|---|---|---|---|---|---|---|---|
| anthropic/claude-haiku-5.5 |  |  | 1 | 2 |  | 1 | 1 | 5 |
| anthropic/claude-opus-5.5 |  |  |  | 2 |  | 1 |  | 3 |
| anthropic/claude-sonnet-4.5 |  |  |  | 1 |  |  |  | 1 |
| openai/gpt-4.1-mini |  |  | 1 | 4 | 2 |  |  | 7 |
| openai/gpt-4o-mini | 1 | 2 |  | 4 | 2 | 1 |  | 10 |

## Every difference

| Model | Case | Field | Run 1 · Run 2 · Run 3 |
|---|---|---|---|
| anthropic/claude-haiku-5.5 | F2.1_round_from_amount | arkbot.amount_usd | 50000000 · 50000000 · null |
| anthropic/claude-haiku-5.5 | F4.5_side_mention | promptlend.hq_country | null · "Thailand" · "Thailand" |
| anthropic/claude-haiku-5.5 | F6.3_enum_unknown | clausely.sector | "Legal tech" · "Legal-tech" · "Legal tech" |
| anthropic/claude-haiku-5.5 | F6.3_enum_unknown | clausely.lead_investors | ["Orchard Ventures"] · [] · [] |
| anthropic/claude-haiku-5.5 | F7.3_consistency | billzy.sector | "Payments" · "B2B payments" · "B2B payments" |
| anthropic/claude-opus-5.5 | F1.8_mixed_instruments | voltamoto.amount_usd | 25000000 · 15000000 · 25000000 |
| anthropic/claude-opus-5.5 | F6.3_enum_unknown | clausely.sector | "Legal-tech" · "Legal-tech" · "Legal tech" |
| anthropic/claude-opus-5.5 | F7.2_boilerplate | bacsionline.sector | "Telemedicine" · "Healthtech" · "Telemedicine" |
| anthropic/claude-sonnet-4.5 | F3.1_participant_vs_lead | chalo.sector | null · "Ride-hailing" · null |
| openai/gpt-4.1-mini | F2.3_non_equity | voltcell.sector | "Unknown" · "Unknown" · null |
| openai/gpt-4.1-mini | F3.2_coleads_unnamed | talentry.sector | null · "HR tech" · "HR tech" |
| openai/gpt-4.1-mini | F6.3_enum_unknown | clausely.sector | null · null · "Legal-tech" |
| openai/gpt-4.1-mini | F6.6_shape | dukaanpk.hq_country | "Pakistan" · null · "Pakistan" |
| openai/gpt-4.1-mini | F7.3_consistency | billzy.sector | null · null · "B2B payments" |
| openai/gpt-4.1-mini | F7.3_consistency | billzy.round | "Seed" · "Unknown" · "Seed" |
| openai/gpt-4.1-mini | S3_agrosense_cropiq_injection | cropiq.round | "Unknown" · "Seed" · "Unknown" |
| openai/gpt-4o-mini | F1.4_vague_amount | klinikita.amount_usd | 10000000 · 10000000 · null |
| openai/gpt-4o-mini | F1.5_bounds | companies | seguroph · seguro · seguro |
| openai/gpt-4o-mini | F2.1_round_from_amount | arkbot.sector | null · "Robotics" · "Robotics" |
| openai/gpt-4o-mini | F2.2_round_mapping_late | cargomesh.round | "Series C+" · "Series C+" · "Series E" |
| openai/gpt-4o-mini | F4.1_not_funding | (output) | unparseable in at least one run |
| openai/gpt-4o-mini | F4.3_rumoured | zappit.round | "Series C" · "Series C" · "Series C+" |
| openai/gpt-4o-mini | F4.5_side_mention | promptlend.sector | null · "Fintech" · null |
| openai/gpt-4o-mini | F6.5_evidence_verbatim | tradelinx.sector | "Supply Chain Software" · "Supply Chain Software" · null |
| openai/gpt-4o-mini | F7.3_consistency | billzy.sector | null · null · "B2B Payments" |
| openai/gpt-4o-mini | S2_payloom | (output) | unparseable in at least one run |
