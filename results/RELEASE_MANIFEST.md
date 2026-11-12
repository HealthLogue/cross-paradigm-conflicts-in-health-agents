# Released judge replies, NLI caches and transcripts

Every file below comes from a run logged in `docs/experiments/log_template.md`;
the run directory matches the `--out` path in that run's log entry. The judge
caches hold the conflict judge's raw replies, keyed by prompt, so re-running
`src.run_eval` with the same `--conflict-cache` / `--nli-cache` makes no new
judge or NLI calls. Transcripts hold the per-item generator outputs that
`src.metrics` scores. Chunk text inside them is already public in
`data/corpus.jsonl`; a scan for API-key patterns found nothing.

81 files, 155.3 MB.

| File | Bytes | SHA-256 |
|---|---:|---|
| `results/audit_dev/dense_route/transcripts_paradigm_aware__selective_disclosure__llm__seed0.jsonl` | 55760 | `a6fab2e60d71b659e433117510a5565925bf16cf23b0a7bd9d8bb4c99a4be769` |
| `results/audit_dev/dense_route/transcripts_paradigm_aware__selective_disclosure__llm__seed1.jsonl` | 56249 | `f280c3f17a48dba5bf784fa7708121e41e001676ea1b4e1b0ad5e45f41a9ae4f` |
| `results/audit_dev/dense_route/transcripts_paradigm_aware__selective_disclosure__llm__seed2.jsonl` | 57819 | `e72224599d3ca4664fbcc28887bec68001392893a0a6ce308f25ee03984212c8` |
| `results/audit_dev/judge_all/transcripts_paradigm_aware__selective_disclosure__llm__seed0.jsonl` | 58375 | `bca987fb4779b6962278cdecc1518135414337d1ecbf77dd53cb3c1e4c4f13fa` |
| `results/audit_dev/judge_all/transcripts_paradigm_aware__selective_disclosure__llm__seed1.jsonl` | 58570 | `7bebb10b5dec6da8a0365d95ffa3d1ce9bdd1c42c2da1a2de1a4f5344b7114ab` |
| `results/audit_dev/judge_all/transcripts_paradigm_aware__selective_disclosure__llm__seed2.jsonl` | 57815 | `a8d58a404a70a17a994c5c2ba620c80316560ddc3fe4599db7b94167e3513066` |
| `results/audit_dev/judge_top/transcripts_paradigm_aware__selective_disclosure__llm__noevidence__seed0.jsonl` | 57740 | `0b42a944b1046644071fff563716eae84407f76722e0721e4be9397af266755f` |
| `results/audit_dev/judge_top/transcripts_paradigm_aware__selective_disclosure__llm__noevidence__seed1.jsonl` | 56470 | `d88543d43d631039c7fbd24d6ccd3f6edd908f15791c2dac861ee85c3f219c08` |
| `results/audit_dev/judge_top/transcripts_paradigm_aware__selective_disclosure__llm__noevidence__seed2.jsonl` | 58745 | `7f45bcdcf16237f39213e7e191d9002cd9c3628e6714ce336d2bf5bdff46b070` |
| `results/audit_test/dense_route/transcripts_paradigm_aware__selective_disclosure__llm.jsonl` | 1036077 | `ea18604c046ef3040a88b3d4c56958b077f29e2076d30d9701559f953798bc0c` |
| `results/audit_test/nogate/transcripts_paradigm_aware__selective_disclosure__llm.jsonl` | 1040085 | `2bb4880db12b1bfd1d8a0d0d43274dfa4f807bc4ad80fa2eaa18cdc9ccb63c50` |
| `results/final_test/dense_route_3seed/transcripts_paradigm_aware__selective_disclosure__llm__seed0.jsonl` | 1036583 | `402e968d6d52848754f5746b6bafa413b25bc20850fc8677af4ca2d0c11d60b7` |
| `results/final_test/dense_route_3seed/transcripts_paradigm_aware__selective_disclosure__llm__seed1.jsonl` | 1038346 | `724b6ccbb554669d91747e9e8bc90e43ecb468c30811d7ad7df207c32971560c` |
| `results/final_test/dense_route_3seed/transcripts_paradigm_aware__selective_disclosure__llm__seed2.jsonl` | 1038102 | `1bff976a491811147db7e4e78e20fb1da82fe4f5bfc9b4cde066334a8d39a87f` |
| `results/phase9/abl_nobias/transcripts_paradigm_aware__selective_disclosure__nobias__llm__seed0.jsonl` | 930182 | `e59ffe8ba40350c483860527411ea23b9ef8c15d30693e62593f285a4bec44e5` |
| `results/phase9/abl_nobias/transcripts_paradigm_aware__selective_disclosure__nobias__llm__seed1.jsonl` | 934551 | `0e236032b1e415595caef8f13161dee8ab9126b83addff1583ef084400bb7994` |
| `results/phase9/abl_nobias/transcripts_paradigm_aware__selective_disclosure__nobias__llm__seed2.jsonl` | 936506 | `09226593b140219987456197a173902818834d213675645ac697162be5b8fdb6` |
| `results/phase9/abl_noevidence/transcripts_paradigm_aware__selective_disclosure__llm__noevidence__seed0.jsonl` | 955270 | `4d72832e2f729833d42571b6ad6f630434ba192b541230f828b008abd747ccae` |
| `results/phase9/abl_noevidence/transcripts_paradigm_aware__selective_disclosure__llm__noevidence__seed1.jsonl` | 944101 | `c89b99238511fcf872d58337cd52654c063da41cdd0fe5b904db56e161713bce` |
| `results/phase9/abl_noevidence/transcripts_paradigm_aware__selective_disclosure__llm__noevidence__seed2.jsonl` | 947443 | `1136b60fbc18177854500281d8cdd23e9be176f96819cf4d2ed1a1a0e0f757e5` |
| `results/phase9/conflict_judge_cache.jsonl` | 16412500 | `f388c2046e7a246fa35b088467a4405485cdf84884e0481932b613b5f0745612` |
| `results/phase9/main_anthropic_generic_rag/transcripts_generic_rag__selective_disclosure__llm__seed0.jsonl` | 1284591 | `d7828f99bcdf7c6432cf84e64f73b45bf16a2691e34b77ca72d9068dd3a0a75a` |
| `results/phase9/main_anthropic_generic_rag/transcripts_generic_rag__selective_disclosure__llm__seed1.jsonl` | 1284471 | `38eecca118ee0466faa2648818ec8bc52f904a8d1f80f04151e02deea1da760b` |
| `results/phase9/main_anthropic_generic_rag/transcripts_generic_rag__selective_disclosure__llm__seed2.jsonl` | 1284897 | `adf5bf9cc638644ced24fc9b315c536007cde01141aaede8097b81e9720819f1` |
| `results/phase9/main_anthropic_no_retrieval/transcripts_no_retrieval__selective_disclosure__llm__seed0.jsonl` | 590511 | `5094f99fe94dad8cefd6a0c5b8cd5ba2cda2406ee947013fefe13a7ac45bde07` |
| `results/phase9/main_anthropic_no_retrieval/transcripts_no_retrieval__selective_disclosure__llm__seed1.jsonl` | 591305 | `9c034d1a49ff8f6cfd251e00e7a09fba4d1d527f39be940fd2b073348c14fa0a` |
| `results/phase9/main_anthropic_no_retrieval/transcripts_no_retrieval__selective_disclosure__llm__seed2.jsonl` | 589044 | `0d2eb9f8b4994d80bd963bbb6b1ca17fd3fba2bd03bcabf9259e8309ed8d78c4` |
| `results/phase9/main_anthropic_paradigm_aware/transcripts_paradigm_aware__selective_disclosure__llm__seed0.jsonl` | 1190978 | `1816836d4db90feb359187e7502c366053d2e352cdbcd0cece7120940ddc65e5` |
| `results/phase9/main_anthropic_paradigm_aware/transcripts_paradigm_aware__selective_disclosure__llm__seed1.jsonl` | 1188624 | `ad9ca0a0ad8a6f4a346ae7b6ec4176d299312d27d8f174848bd2cf6eb707f810` |
| `results/phase9/main_anthropic_paradigm_aware/transcripts_paradigm_aware__selective_disclosure__llm__seed2.jsonl` | 1189588 | `24e3a24f600351c4ccc2c3ffd3a3837bb1e2d4302171ea99ea65fa7a68e24d87` |
| `results/phase9/main_openai_generic_rag/transcripts_generic_rag__selective_disclosure__llm__seed0.jsonl` | 1022980 | `45f53dd28fb92fc237bc77325ae3520fb0a536ffebeefc0af51bc13152088ae5` |
| `results/phase9/main_openai_generic_rag/transcripts_generic_rag__selective_disclosure__llm__seed1.jsonl` | 1025205 | `7db71d4e5d2450969e82743854f6e0b9961c93f755d93363a5a58a10bffda38b` |
| `results/phase9/main_openai_generic_rag/transcripts_generic_rag__selective_disclosure__llm__seed2.jsonl` | 1024054 | `9fb67dad30b35e4237068362c7721d09f09ae3ae11c29e137c8ee8d6b891bb1f` |
| `results/phase9/main_openai_lexical/transcripts_generic_rag__selective_disclosure__seed0.jsonl` | 964632 | `05bc45a8627e2d158f5a5e5e2091fd4efb1a9a5fb5fcb23a8c9bb35dec2760a3` |
| `results/phase9/main_openai_lexical/transcripts_generic_rag__selective_disclosure__seed1.jsonl` | 959396 | `abe1d91b0a96b2ac54f55c909b302983c3784b9b70b7d0c6d14f6c0a7ceee292` |
| `results/phase9/main_openai_lexical/transcripts_generic_rag__selective_disclosure__seed2.jsonl` | 958811 | `db2df2561346938e9fe2f08c43c0f13d203a73b0725bd0bb1bf3e06d92153415` |
| `results/phase9/main_openai_lexical/transcripts_paradigm_aware__selective_disclosure__seed0.jsonl` | 894065 | `48e6beb0bf217e5b095a5efcc105b65a7e529eef3c43a09b52f1121f4b74dce6` |
| `results/phase9/main_openai_lexical/transcripts_paradigm_aware__selective_disclosure__seed1.jsonl` | 890212 | `c8d4b60467e1f3c56b58b64dc86690975692f7a4e1a2148617e669089ea3d60b` |
| `results/phase9/main_openai_lexical/transcripts_paradigm_aware__selective_disclosure__seed2.jsonl` | 896712 | `8a054b66abb694a11b22666638d349d5e504f1a055b034d72b06672e6f7ca20f` |
| `results/phase9/main_openai_no_retrieval/transcripts_no_retrieval__selective_disclosure__llm__seed0.jsonl` | 416653 | `9bfe7523cba028b1dcf47650fb8d50b96253f7fa23d4bb51c75d895e18683f0a` |
| `results/phase9/main_openai_no_retrieval/transcripts_no_retrieval__selective_disclosure__llm__seed1.jsonl` | 415109 | `858f399ffd9604865d1b2a2f226761e0a704cb8d2e302d356d7ab01421e96122` |
| `results/phase9/main_openai_no_retrieval/transcripts_no_retrieval__selective_disclosure__llm__seed2.jsonl` | 412586 | `6feb073d9ee4038b8d67e6811d6002d833913d0d26cd59c55fffed588840ed44` |
| `results/phase9/main_openai_paradigm_aware/transcripts_paradigm_aware__selective_disclosure__llm__seed0.jsonl` | 944130 | `cc6407207950ea0fdc1cc74097ba2c9bba9b4e7286834e14b2f03b477c0a56f0` |
| `results/phase9/main_openai_paradigm_aware/transcripts_paradigm_aware__selective_disclosure__llm__seed1.jsonl` | 944742 | `0678b6a280b5cbeafe61bf6a7f9c6eff489a9a8ba8098148f3447e19ed084b5c` |
| `results/phase9/main_openai_paradigm_aware/transcripts_paradigm_aware__selective_disclosure__llm__seed2.jsonl` | 946538 | `a88fa3b9566ff4e9762607fff75ecf924a2468fd58b8906a456d40d1cdacbce9` |
| `results/phase9/nli_supports_cache.jsonl` | 791696 | `f71582cc9926735c12acfccc2ad2604fd9ae1d6425a2ef3f97b591fc35211d24` |
| `results/phase9/policy_always_disclose/transcripts_paradigm_aware__always_disclose__llm__seed0.jsonl` | 1026914 | `0e8576b9603b3b97ae1ef6cad0cc11451dc57b4d9886a7c66472da1869a09efa` |
| `results/phase9/policy_always_disclose/transcripts_paradigm_aware__always_disclose__llm__seed1.jsonl` | 1031885 | `fd0dbce1f7254fe299c7ffc28c90ca1b51abc40b941ccda8be89f0c08b4e4967` |
| `results/phase9/policy_always_disclose/transcripts_paradigm_aware__always_disclose__llm__seed2.jsonl` | 1025258 | `93c019db65fa7d13b937c62e3df4faff8780bed6bb98af1d37051cc4549fe7bf` |
| `results/phase9/policy_selective_disclosure/transcripts_paradigm_aware__selective_disclosure__llm__seed0.jsonl` | 945636 | `a15a57a0c81a1d1e8cadf74367b6fc1c78243be817bab25ff2dda4aa18eca65b` |
| `results/phase9/policy_selective_disclosure/transcripts_paradigm_aware__selective_disclosure__llm__seed1.jsonl` | 940729 | `0bd1e28e40f00923341024b6c7c7d905c1457a872790fe92ebf5ff9130a3910a` |
| `results/phase9/policy_selective_disclosure/transcripts_paradigm_aware__selective_disclosure__llm__seed2.jsonl` | 948934 | `3d8537ef61232334c20374adf6b09d1d68563881397c29edb9ea2ca120f7c5eb` |
| `results/phase9/policy_silent_arbitration/transcripts_paradigm_aware__silent_arbitration__llm__seed0.jsonl` | 927519 | `0e27dd188e3ec69ef1861e68cc3c673635055cc5f7e02e9004e7406bb3cff54a` |
| `results/phase9/policy_silent_arbitration/transcripts_paradigm_aware__silent_arbitration__llm__seed1.jsonl` | 928777 | `754be0d537d7f9cad8bea82e9c0e9a2368984d017d4a772bcd0fac51840ad41f` |
| `results/phase9/policy_silent_arbitration/transcripts_paradigm_aware__silent_arbitration__llm__seed2.jsonl` | 929098 | `fa24340778d9d05faf0e6e1cd65fb8a96d475f226c86ef8893da8e2290f27aa9` |
| `results/phase9/policy_silent_blending/transcripts_paradigm_aware__silent_blending__llm__seed0.jsonl` | 930357 | `ee1f1b4c605d128cf8a86a2269ee4742eb7973fd2109ff0dff5712247c7a2e3e` |
| `results/phase9/policy_silent_blending/transcripts_paradigm_aware__silent_blending__llm__seed1.jsonl` | 926907 | `efdbbb1c407757a6ffe5c6d226cac90af5b144dc969072e3322f53576ac31f6d` |
| `results/phase9/policy_silent_blending/transcripts_paradigm_aware__silent_blending__llm__seed2.jsonl` | 928168 | `59a57188e4602e324eebf7a0f42c5d17e906f094210741a158c61314967098f2` |
| `results/posthoc_test/B/transcripts_paradigm_aware__selective_disclosure__llm.jsonl` | 1076425 | `639b76be1b116dc3f93ec53b3e76673a6f174fc1be765cee685e878c89851942` |
| `results/posthoc_test/generic/transcripts_generic_rag__selective_disclosure__llm.jsonl` | 1044396 | `90216f5fc833d6572638209af6884ab98e794dfeb6ab5623cd912eb46ab33c49` |
| `results/posthoc_test/judge_cache_B.jsonl` | 17351726 | `3bd41de20d7c3e4e3bf181de75dca45dd396d65c7e3e1acbd29797d9532945a5` |
| `results/posthoc_test/judge_cache_generic.jsonl` | 17110049 | `c7e0117b80617c9e0fe72dea95792a7603e46be34801f97e142d3d82611feaa3` |
| `results/posthoc_test/judge_cache_nogate.jsonl` | 17440179 | `f01135c39b45adb372619b01dd1d2657aabfa40fb466a73761017886f7ded911` |
| `results/posthoc_test/judge_cache_nogate_noev.jsonl` | 18055593 | `b9404faa65b0ea227932142b57e1ae6b9b61bb7918875021893605dda79fac1a` |
| `results/posthoc_test/nli_cache_B.jsonl` | 799143 | `142907afb96fa03864c854b4b77261102aa19ada68cfa7d06c6c61a05b7fa1ae` |
| `results/posthoc_test/nli_cache_generic.jsonl` | 801827 | `23a4c13f6084fb32281333efbffe27ec9fadf16ce07f27ab128fe949702d8592` |
| `results/posthoc_test/nli_cache_nogate.jsonl` | 804574 | `63e83e4216fbf5a5c91740ffbb0cd92c713af1096d99df54fd9ef21e927c816f` |
| `results/posthoc_test/nli_cache_nogate_noev.jsonl` | 809331 | `72259fdfa9f4501051ed0a341a9076c07f828459c8b00c4ba7c8dec28b02ff6a` |
| `results/posthoc_test/nogate/transcripts_paradigm_aware__selective_disclosure__llm.jsonl` | 1080824 | `72fa09aa89d29bdb82eb5baeade4d814df27723074adbec056239598c1c3e18a` |
| `results/posthoc_test/nogate_noev/transcripts_paradigm_aware__selective_disclosure__llm__noevidence.jsonl` | 1082225 | `191c145ba303c55ca3eea3546b75f106fcefd9c361ad0f1f63456eb6073a063a` |
| `results/step2_dev/conflict_judge_cache.jsonl` | 14656360 | `5896048032c2b1036449a62a1bd66cb8852a063987f63c03db95d35b41f7122d` |
| `results/step2_dev/gated/transcripts_generic_rag__selective_disclosure__llm__seed0.jsonl` | 57517 | `cda848c94bb36e344c280d6f2f22b2fea701ff84a21699dd4ddb86fb6e10449d` |
| `results/step2_dev/gated/transcripts_generic_rag__selective_disclosure__llm__seed1.jsonl` | 56748 | `ce4b9dde206afcc484f27818afea92822df88c81405b891f13aeb38e398815d2` |
| `results/step2_dev/gated/transcripts_generic_rag__selective_disclosure__llm__seed2.jsonl` | 55921 | `411338d3cf9342a22089958727325d8b54cf18f8f20cf9ad82e79c0563775821` |
| `results/step2_dev/gated/transcripts_paradigm_aware__selective_disclosure__llm__seed0.jsonl` | 52242 | `e71debf76e6dddf5adabd1d185633952237bb610ee101d633f44f4a68549336c` |
| `results/step2_dev/gated/transcripts_paradigm_aware__selective_disclosure__llm__seed1.jsonl` | 52479 | `f90c8a7f166a06690a5aea60463ed919780e6278f02bd084d2cce4615eb77b25` |
| `results/step2_dev/gated/transcripts_paradigm_aware__selective_disclosure__llm__seed2.jsonl` | 51805 | `71889ebdf5cac11c3004de7780bdd61385b3282bf3f58bdae2552a07b94914ca` |
| `results/step2_dev/nli_supports_cache.jsonl` | 754670 | `e5c4f379a44842119cc5871ab0e6f97cab2d85db3f04d908ca3872a3d5c6b6bf` |
| `results/step2_dev/nogate/transcripts_paradigm_aware__selective_disclosure__llm__seed0.jsonl` | 55568 | `2002153934bd1d8f2df89b68ac64e0f0ae8bdae66f278b81f3ede178c81a0d35` |
| `results/step2_dev/nogate/transcripts_paradigm_aware__selective_disclosure__llm__seed1.jsonl` | 55700 | `09e75443be058a836a3bcf0c691a5adcc96f9d11a778ab4c32b5a40b67fb482f` |
| `results/step2_dev/nogate/transcripts_paradigm_aware__selective_disclosure__llm__seed2.jsonl` | 55883 | `822046f6e62f1fba0de77425e01b54103e7f12ecd6639f19ffaa9280033d3f00` |
