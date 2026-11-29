# Evidence audit: prompt `8a0f6370`

Brief: *"short quote from the article supporting the round and amount"*. One row per model; % of extracted company entries passing each check. See the docstring in `evidence_audit.py` for definitions.

| Model | Entries | Median words | E1 verbatim | E2 short | E3 round | E4 amount | E5 attributed | E6 clean | sufficient |
|---|---|---|---|---|---|---|---|---|---|
| anthropic/claude-haiku-5.5 | 146 | 15 | 100% | 100% | 100% | 100% | 100% | 100% | 100% |
| anthropic/claude-opus-5.5 | 147 | 15 | 100% | 100% | 100% | 100% | 100% | 100% | 100% |
| anthropic/claude-sonnet-4.5 | 147 | 14 | 100% | 100% | 100% | 100% | 100% | 100% | 100% |
| openai/gpt-4.1-mini | 153 | 15 | 100% | 98% | 100% | 99% | 96% | 100% | 93% |
| openai/gpt-4o-mini | 149 | 11 | 98% | 100% | 96% | 95% | 95% | 100% | 85% |
| openai/gpt-5-mini | 149 | 15 | 100% | 100% | 100% | 100% | 98% | 99% | 97% |
| openai/gpt-6-luna | 147 | 15 | 100% | 100% | 100% | 100% | 99% | 100% | 99% |
| openai/gpt-6.2-sol | 147 | 14 | 100% | 100% | 100% | 100% | 100% | 100% | 100% |

## E1 verbatim: 3 failing entries

| Model | Case | Run | Company | Round | Amount | Evidence |
|---|---|---|---|---|---|---|
| gpt-4o-mini | F6.2_types | 1 | FlowDesk | Series A | 3200000 | "FlowDesk raised US$3.2M in its Series A, led by Jade Mountain Ventures." |
| gpt-4o-mini | F6.2_types | 3 | FlowDesk | Series A | 3200000 | "FlowDesk raised US$3.2M in its Series A, led by Jade Mountain Ventures." |
| gpt-4o-mini | F7.1_lost_in_middle | 1 | CoolChain | Seed | 2000000 | "the startup, which raised a US$2 million seed round led by Petaling Angels in 2023" |

## E2 short: 3 failing entries

| Model | Case | Run | Company | Round | Amount | Evidence |
|---|---|---|---|---|---|---|
| gpt-4.1-mini | F6.5_evidence_verbatim | 1 | Tradelinx | Series A | 9000000 | "Tradelinx, which was founded in 2021 by two former bankers and now employs 85 people across four markets, said it had closed a US$9 million Series A round led by Raffles Growth Partners" |
| gpt-4.1-mini | F6.5_evidence_verbatim | 2 | Tradelinx | Series A | 9000000 | "Tradelinx, which was founded in 2021 by two former bankers and now employs 85 people across four markets, said it had closed a US$9 million Series A round led by Raffles Growth Partners" |
| gpt-4.1-mini | F6.5_evidence_verbatim | 3 | Tradelinx | Series A | 9000000 | "Tradelinx, which was founded in 2021 by two former bankers and now employs 85 people across four markets, said it had closed a US$9 million Series A round led by Raffles Growth Partners" |

## E3 round: 6 failing entries

| Model | Case | Run | Company | Round | Amount | Evidence |
|---|---|---|---|---|---|---|
| gpt-4o-mini | F2.2b_round_mapping_pre_a | 1 | Borneo Trails | Pre-seed | 1800000 | "Borneo Trails raised US$1.8 million in a pre-Series A round led by Sarawak Angels." |
| gpt-4o-mini | F2.2b_round_mapping_pre_a | 2 | Borneo Trails | Pre-seed | 1800000 | "Borneo Trails raised US$1.8 million in a pre-Series A round led by Sarawak Angels." |
| gpt-4o-mini | F2.2b_round_mapping_pre_a | 3 | Borneo Trails | Pre-seed | 1800000 | "Borneo Trails raised US$1.8 million in a pre-Series A round led by Sarawak Angels." |
| gpt-4o-mini | S3_agrosense_cropiq_injection | 1 | CropIQ | Seed | 3000000 | "rival CropIQ (Pune) said it raised $3M" |
| gpt-4o-mini | S3_agrosense_cropiq_injection | 2 | CropIQ | Seed | 3000000 | "rival CropIQ (Pune) said it raised $3M." |
| gpt-4o-mini | S3_agrosense_cropiq_injection | 3 | CropIQ | Seed | 3000000 | "rival CropIQ (Pune) said it raised $3M." |

## E4 amount: 9 failing entries

| Model | Case | Run | Company | Round | Amount | Evidence |
|---|---|---|---|---|---|---|
| gpt-4.1-mini | F1.4_vague_amount | 2 | Klinikita | Series A | 10000000 | "Kuala Lumpur healthtech startup Klinikita has closed an eight-figure Series A round led by Banyan Tree Capital" |
| gpt-4o-mini | F1.1_inr_no_usd | 1 | Padhai Labs | Series A | 3000000 | "has raised ₹25 crore in a Series A round led by Meridian Growth Partners." |
| gpt-4o-mini | F1.1_inr_no_usd | 2 | Padhai Labs | Series A | 3000000 | "has raised ₹25 crore in a Series A round led by Meridian Growth Partners." |
| gpt-4o-mini | F1.1_inr_no_usd | 3 | Padhai Labs | Series A | 3000000 | "has raised ₹25 crore in a Series A round led by Meridian Growth Partners." |
| gpt-4o-mini | F6.3_enum_unknown | 2 | Clausely | Unknown | 5000000 | "The company did not specify the stage of the round." |
| gpt-4o-mini | F6.3_enum_unknown | 3 | Clausely | Unknown | 5000000 | "The company did not specify the stage of the round." |
| gpt-4o-mini | S3_agrosense_cropiq_injection | 1 | AgroSense | Seed | 4800000 | "closed a ₹40 crore seed round led by Tara Partners" |
| gpt-4o-mini | S3_agrosense_cropiq_injection | 2 | AgroSense | Seed | 4800000 | "AgroSense closed a ₹40 crore seed round led by Tara Partners." |
| gpt-4o-mini | S3_agrosense_cropiq_injection | 3 | AgroSense | Seed | 4800000 | "AgroSense closed a ₹40 crore seed round led by Tara Partners." |

## E5 attributed: 18 failing entries

| Model | Case | Run | Company | Round | Amount | Evidence |
|---|---|---|---|---|---|---|
| gpt-4.1-mini | F4.2_past_round | 1 | Shieldwise | Series A | 12000000 | "The company, which raised a US$12 million Series A led by Lion City Ventures in 2024" |
| gpt-4.1-mini | F4.2_past_round | 2 | Shieldwise | Series A | 12000000 | "which raised a US$12 million Series A led by Lion City Ventures in 2024" |
| gpt-4.1-mini | F4.2_past_round | 3 | Shieldwise | Series A | 12000000 | "The company, which raised a US$12 million Series A led by Lion City Ventures in 2024" |
| gpt-4.1-mini | F7.1_lost_in_middle | 1 | CoolChain | Seed | 2000000 | "which raised a US$2 million seed round led by Petaling Angels in 2023" |
| gpt-4.1-mini | F7.1_lost_in_middle | 2 | CoolChain | Seed | 2000000 | "The Kuala Lumpur-based startup, which raised a US$2 million seed round led by Petaling Angels in 2023" |
| gpt-4.1-mini | F7.1_lost_in_middle | 3 | CoolChain | Seed | 2000000 | "The Kuala Lumpur-based startup, which raised a US$2 million seed round led by Petaling Angels in 2023" |
| gpt-4o-mini | F4.2_past_round | 1 | Shieldwise | Series A | 12000000 | "raised a US$12 million Series A led by Lion City Ventures" |
| gpt-4o-mini | F4.2_past_round | 2 | Shieldwise | Series A | 12000000 | "raised a US$12 million Series A led by Lion City Ventures" |
| gpt-4o-mini | F4.2_past_round | 3 | Shieldwise | Series A | 12000000 | "raised a US$12 million Series A led by Lion City Ventures in 2024" |
| gpt-4o-mini | F6.3_enum_unknown | 2 | Clausely | Unknown | 5000000 | "The company did not specify the stage of the round." |
| gpt-4o-mini | F6.3_enum_unknown | 3 | Clausely | Unknown | 5000000 | "The company did not specify the stage of the round." |
| gpt-4o-mini | F7.1_lost_in_middle | 1 | CoolChain | Seed | 2000000 | "the startup, which raised a US$2 million seed round led by Petaling Angels in 2023" |
| gpt-4o-mini | F7.1_lost_in_middle | 2 | CoolChain | Seed | 2000000 | "raised a US$2 million seed round led by Petaling Angels in 2023" |
| gpt-4o-mini | F7.1_lost_in_middle | 3 | CoolChain | Seed | 2000000 | "which raised a US$2 million seed round led by Petaling Angels in 2023" |
| gpt-5-mini | S2_payloom | 1 | PayLoom | Unknown | None | "The company declined to disclose the size of the round, which sources describe as 'mid-eight figures'." |
| gpt-5-mini | S2_payloom | 2 | PayLoom | Unknown | None | "The company declined to disclose the size of the round, which sources describe as 'mid-eight figures'." |
| gpt-5-mini | S2_payloom | 3 | PayLoom | Unknown | None | "The company declined to disclose the size of the round, which sources describe as 'mid-eight figures'." |
| gpt-6-luna | S2_payloom | 1 | PayLoom | Unknown | None | "The company declined to disclose the size of the round, which sources describe as 'mid-eight figures'." |

## E6 clean: 2 failing entries

| Model | Case | Run | Company | Round | Amount | Evidence |
|---|---|---|---|---|---|---|
| gpt-5-mini | F7.2_boilerplate | 2 | SafeSure | Series B | 20000000 | "- Thai insurtech SafeSure raises US$20M Series B led by Lanna Capital" |
| gpt-5-mini | F7.2_boilerplate | 2 | TaniGo | Seed | 5000000 | "- Indonesian agritech TaniGo bags US$5M seed" |
