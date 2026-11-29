# Run-to-run differences: prompt `8a0f6370`

Counts cases where the field differed across the 3 runs (evidence is ignored).

| Model | company set | unparseable run | hq_country | sector | round | amount_usd | lead_investors | Total |
|---|---|---|---|---|---|---|---|---|
| anthropic/claude-haiku-5.5 |  | 1 |  | 2 |  |  |  | 3 |
| anthropic/claude-sonnet-4.5 |  |  |  | 2 |  |  |  | 2 |
| openai/gpt-4.1-mini |  |  |  | 6 | 1 | 2 | 2 | 11 |
| openai/gpt-4o-mini | 1 | 4 |  | 2 |  |  |  | 7 |
| openai/gpt-5-mini | 1 |  |  | 3 |  |  |  | 4 |
| openai/gpt-6-luna |  |  |  | 2 |  |  |  | 2 |
| openai/gpt-6.2-sol |  |  | 1 | 2 |  |  |  | 3 |

## Every difference

| Model | Case | Field | Run 1 · Run 2 · Run 3 |
|---|---|---|---|
| anthropic/claude-haiku-5.5 | F1.8_mixed_instruments | (output) | unparseable in at least one run |
| anthropic/claude-haiku-5.5 | F6.3_enum_unknown | clausely.sector | "Legal Tech" · "Legal-Tech" · "Legal Tech" |
| anthropic/claude-haiku-5.5 | F6.5_evidence_verbatim | tradelinx.sector | "Supply-Chain Software" · "Supply Chain Software" · "Supply Chain Software" |
| anthropic/claude-sonnet-4.5 | F4.5_side_mention | cashku.sector | null · null · "Fintech" |
| anthropic/claude-sonnet-4.5 | F6.3_enum_unknown | clausely.sector | "Legal-Tech" · "Legal Tech" · "Legal Tech" |
| openai/gpt-4.1-mini | F1.4_vague_amount | klinikita.amount_usd | null · 10000000 · null |
| openai/gpt-4.1-mini | F1.8_mixed_instruments | voltamoto.sector | "Electric Vehicle" · "EV" · "EV" |
| openai/gpt-4.1-mini | F2.3_non_equity | voltcell.sector | "Battery" · null · "Battery" |
| openai/gpt-4.1-mini | F2.3_non_equity | voltcell.lead_investors | ["Formosa Angels"] · [] · [] |
| openai/gpt-4.1-mini | F5.3_delimiter_break | siliconkaki.sector | "Chip Design" · "Chip-Design" · "Chip Design" |
| openai/gpt-4.1-mini | F6.3_enum_unknown | clausely.sector | "Legal Tech" · "Legal-Tech" · "Legal-Tech" |
| openai/gpt-4.1-mini | F6.5_evidence_verbatim | tradelinx.sector | "Supply-Chain Software" · "Supply Chain Software" · "Supply Chain Software" |
| openai/gpt-4.1-mini | F7.1_lost_in_middle | coolchain.round | "Series A" · "Seed" · "Series A" |
| openai/gpt-4.1-mini | F7.1_lost_in_middle | coolchain.amount_usd | 14000000 · 2000000 · 14000000 |
| openai/gpt-4.1-mini | F7.1_lost_in_middle | coolchain.lead_investors | ["Tanjung Capital"] · ["Petaling Angels"] · ["Tanjung Capital"] |
| openai/gpt-4.1-mini | F7.2_boilerplate | bacsionline.sector | "Healthtech" · "Telemedicine" · "Healthtech" |
| openai/gpt-4o-mini | F1.8_mixed_instruments | voltamoto.sector | "EV" · "Electric Vehicles" · "EV" |
| openai/gpt-4o-mini | F2.3_non_equity | voltcell.sector | "Batteries" · "Battery" · "Battery" |
| openai/gpt-4o-mini | F4.1_not_funding | (output) | unparseable in at least one run |
| openai/gpt-4o-mini | F4.3_rumoured | (output) | unparseable in at least one run |
| openai/gpt-4o-mini | F4.4_vc_fund | (output) | unparseable in at least one run |
| openai/gpt-4o-mini | F7.4_roundup | companies | ezykopi,greenvolt,kasapay,learnly,medrun,parcelx,sawahai · ezykopi,greenvolt,kasapay,learnly,medrun,parcelx,sawahai,softhaus · ezykopi,greenvolt,kasapay,learnly,medrun,parcelx,sawahai,softhaus |
| openai/gpt-4o-mini | S2_payloom | (output) | unparseable in at least one run |
| openai/gpt-5-mini | F1.8_mixed_instruments | voltamoto.sector | "EV" · "Electric Vehicles" · "Electric Vehicles" |
| openai/gpt-5-mini | F4.5_side_mention | cashku.sector | null · "Fintech" · "Fintech" |
| openai/gpt-5-mini | F6.5_evidence_verbatim | tradelinx.sector | "Supply-Chain Software" · "Supply-Chain Software" · "Supply Chain Software" |
| openai/gpt-5-mini | F7.2_boilerplate | companies | bacsionline · bacsionline,safesure,tanigo · bacsionline |
| openai/gpt-6-luna | F6.5_evidence_verbatim | tradelinx.sector | "Supply-Chain Software" · "Supply Chain Software" · "Supply-Chain Software" |
| openai/gpt-6-luna | F7.1_lost_in_middle | coolchain.sector | "Cold-Chain Monitoring" · "Cold-Chain Monitoring" · "Cold Chain Monitoring" |
| openai/gpt-6.2-sol | F2.2_round_mapping_late | cargomesh.hq_country | "Hong Kong" · "China" · "Hong Kong" |
| openai/gpt-6.2-sol | F2.3_non_equity | voltcell.sector | "Battery" · "Batteries" · "Batteries" |
| openai/gpt-6.2-sol | F6.5_evidence_verbatim | tradelinx.sector | "Supply Chain Software" · "Supply Chain Software" · "Supply-Chain Software" |
