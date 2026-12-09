
# H200-P3 分层耗时


满载 · H200 · 每副本 BS 25 · 2 个采样步 · 平均时延 6779.019 ms


[索引](README.md) · [逐次调用与完整 shape](H200-P3.zip) · [部署校准](../部署校准.md)


原仿真边界点。A3 双 die 和 950 的部署配置另见校准表，不能将本页算子耗时直接用于校准后的 BS。


## 循环与各层耗时（ms）

|循环|层号|GDN ①|GDN ②|GDN ③|QSA ④|合计|
|---|---|---:|---:|---:|---:|---:|
|1|1–4|154.7440|219.4093|154.7440|203.8958|732.7930|
|2|5–8|154.7440|154.7440|154.7440|203.8958|668.1277|
|3|9–12|154.7440|154.7440|154.7440|203.8958|668.1277|
|4|13–16|154.7440|154.7440|154.7440|203.8958|668.1277|
|5|17–20|154.7440|154.7440|154.7440|203.8958|668.1277|
|6|21–24|154.7440|154.7440|154.7440|203.8958|668.1277|
|7|25–28|154.7440|154.7440|154.7440|203.8958|668.1277|
|8|29–32|154.7440|154.7440|154.7440|203.8958|668.1277|
|9|33–36|154.7440|154.7440|154.7440|203.8958|668.1277|
|10|37–40|154.7440|154.7440|154.7440|203.8958|668.1277|

未标层事件（含输入输出） 19.8826 ms，附加层 0.0000 ms。


## 全程 Top 15

|算子|次数|合计 ms|占比|MFU|MBU|
|---|---:|---:|---:|---:|---:|
| tensor_cast.grouped_rmsnorm.default | 84 | 469.93043 | 6.9456% | — | 74.9732% |
| aten.mm.default | 41 | 406.975887 | 6.0152% | 69.9647% | 8.8735% |
| tensor_cast.linear_attn_chunk_gated_delta_rule.default | 30 | 394.47425 | 5.8304% | 18.1464% | 74.7433% |
| tensor_cast.qsa_indexer.default | 10 | 360.986086 | 5.3354% | 18.5059% | 74.9896% |
| tensor_cast.grouped_rmsnorm.default | 84 | 286.42963 | 4.2335% | — | 74.9560% |
| aten.mm.default | 41 | 248.081009 | 3.6667% | 69.9422% | 8.9158% |
| tensor_cast.linear_attn_chunk_gated_delta_rule.default | 30 | 240.916916 | 3.5608% | 18.1061% | 74.5797% |
| aten.add.Tensor | 82 | 229.452619 | 3.3913% | — | 74.9464% |
| tensor_cast.qsa_indexer.default | 10 | 228.889539 | 3.3830% | 18.4894% | 74.9836% |
| tensor_cast.grouped_matmul_fp8_swiglu.default | 40 | 201.128885 | 2.9727% | 69.0589% | 23.1097% |
| aten.mm.default | 40 | 198.624823 | 2.9357% | 69.9295% | 10.6287% |
| tensor_cast.hc_gated_stream_mean.default | 81 | 170.031312 | 2.5131% | — | 74.9285% |
| tensor_cast.unpermute_tokens.default | 40 | 149.356444 | 2.2075% | — | 74.9598% |
| aten.mul.Tensor | 40 | 149.247218 | 2.2059% | — | 74.9598% |
| aten.mm.default | 30 | 148.968617 | 2.2018% | 69.9295% | 10.6287% |

## 各层调用


展开查看按首次调用排序的算子汇总。利用率按耗时加权，缺失项显示 —。完全相同的层合并。


<details><summary>层 未标层</summary>

|算子|次数|合计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|aten.embedding.default|2|754.756|—|74.60|
|aten.unsqueeze.default|2|0.000|—|—|
|aten.expand.default|4|0.000|—|—|
|aten.slice.Tensor|2|0.000|—|—|
|aten.arange.start|2|4.732|—|11.61|
|aten.detach.default|2|0.000|—|—|
|aten.add.Tensor|4|10.930|—|20.10|
|aten.select.int|2|0.000|—|—|
|aten.view.default|12|0.000|—|—|
|aten.index_select.default|6|60.455|—|60.11|
|aten.repeat.default|2|1879.058|—|74.84|
|tensor_cast.grouped_rmsnorm.default|2|9004.286|—|74.97|
|aten.t.default|6|0.000|—|—|
|aten.mm.default|6|4593.770|61.95|59.93|
|aten._unsafe_view.default|6|0.000|—|—|
|aten.div.Tensor|2|97.753|—|71.93|
|aten.silu.default|2|97.753|—|71.93|
|tensor_cast.hc_gated_stream_mean.default|2|3379.104|—|74.91|

</details>


<details><summary>层 1、3、5、6、7、9、10、11、13、14、15、17、18、19、21、22、23、25、26、27、29、30、31、33、34、35、37、38、39</summary>

|算子|次数|合计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|tensor_cast.grouped_rmsnorm.default|4|18008.573|—|74.97|
|aten.t.default|32|0.000|—|—|
|aten.view.default|48|0.000|—|—|
|aten.mm.default|32|47708.989|63.97|25.67|
|aten._unsafe_view.default|28|0.000|—|—|
|aten.div.Tensor|8|206.436|—|69.19|
|aten.silu.default|6|387.012|—|72.67|
|tensor_cast.hc_gated_stream_mean.default|4|6758.208|—|74.91|
|aten.sigmoid.default|6|15.296|—|16.16|
|aten.mul.Tensor|14|10815.625|—|74.81|
|aten.transpose.int|4|0.000|—|—|
|tensor_cast.linear_attn_causal_conv.default|2|3004.129|—|74.90|
|aten.split_with_sizes.default|2|0.000|—|—|
|tensor_cast.linear_attn_fused_gdn_gating.default|2|2283.367|—|74.87|
|tensor_cast.linear_attn_chunk_gated_delta_rule.default|2|21179.706|18.13|74.68|
|tensor_cast.linear_attn_gated_rmsnorm.default|2|2254.069|—|74.87|
|aten.unsqueeze.default|10|0.000|—|—|
|aten.add.Tensor|6|10137.312|—|74.91|
|aten._to_copy.default|4|153.024|—|71.08|
|aten._softmax.default|2|191.506|—|73.43|
|aten.topk.default|2|106.542|—|72.18|
|aten.sum.dim_IntList|4|3386.400|—|74.82|
|aten.div_.Tensor|2|10.226|—|45.66|
|tensor_cast.init_routing_v2.default|2|3384.964|—|74.91|
|tensor_cast.dynamic_quantize_symmetric.default|4|6646.527|—|63.54|
|tensor_cast.grouped_matmul_fp8_swiglu.default|2|8094.248|69.04|23.64|
|tensor_cast.grouped_matmul_fp8.default|2|4001.749|69.83|66.13|
|tensor_cast.unpermute_tokens.default|2|6010.044|—|74.95|

</details>


<details><summary>层 2</summary>

|算子|次数|合计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|tensor_cast.qwen4_ngram_hash.default|2|16.452|—|56.76|
|aten.embedding.default|2|765.742|—|74.61|
|aten.view.default|58|0.000|—|—|
|aten.t.default|36|0.000|—|—|
|aten.mm.default|36|67687.736|65.73|21.03|
|aten._unsafe_view.default|32|0.000|—|—|
|tensor_cast.grouped_rmsnorm.default|10|45021.432|—|74.97|
|tensor_cast.qwen4_ple_gate.default|2|4879.150|—|74.94|
|tensor_cast.qwen4_ple_short_conv.default|2|3004.129|—|74.90|
|aten.add.Tensor|10|19145.589|—|74.92|
|aten.div.Tensor|8|206.436|—|69.19|
|aten.silu.default|6|387.012|—|72.67|
|tensor_cast.hc_gated_stream_mean.default|4|6758.208|—|74.91|
|aten.sigmoid.default|6|15.296|—|16.16|
|aten.mul.Tensor|14|10815.625|—|74.81|
|aten.transpose.int|4|0.000|—|—|
|tensor_cast.linear_attn_causal_conv.default|2|3004.129|—|74.90|
|aten.split_with_sizes.default|2|0.000|—|—|
|tensor_cast.linear_attn_fused_gdn_gating.default|2|2283.367|—|74.87|
|tensor_cast.linear_attn_chunk_gated_delta_rule.default|2|21179.706|18.13|74.68|
|tensor_cast.linear_attn_gated_rmsnorm.default|2|2254.069|—|74.87|
|aten.unsqueeze.default|10|0.000|—|—|
|aten._to_copy.default|4|153.024|—|71.08|
|aten._softmax.default|2|191.506|—|73.43|
|aten.topk.default|2|106.542|—|72.18|
|aten.sum.dim_IntList|4|3386.400|—|74.82|
|aten.div_.Tensor|2|10.226|—|45.66|
|tensor_cast.init_routing_v2.default|2|3384.964|—|74.91|
|tensor_cast.dynamic_quantize_symmetric.default|4|6646.527|—|63.54|
|tensor_cast.grouped_matmul_fp8_swiglu.default|2|8094.248|69.04|23.64|
|tensor_cast.grouped_matmul_fp8.default|2|4001.749|69.83|66.13|
|tensor_cast.unpermute_tokens.default|2|6010.044|—|74.95|

</details>


<details><summary>层 4、8、12、16、20、24、28、32、36、40</summary>

|算子|次数|合计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|tensor_cast.grouped_rmsnorm.default|4|18008.573|—|74.97|
|aten.t.default|32|0.000|—|—|
|aten.view.default|80|0.000|—|—|
|aten.mm.default|32|42206.899|64.24|28.20|
|aten._unsafe_view.default|32|0.000|—|—|
|aten.div.Tensor|8|206.436|—|69.19|
|aten.silu.default|6|387.012|—|72.67|
|tensor_cast.hc_gated_stream_mean.default|4|6758.208|—|74.91|
|aten.sigmoid.default|8|1519.342|—|74.21|
|aten.mul.Tensor|16|13069.694|—|74.82|
|aten.split.Tensor|2|0.000|—|—|
|aten.clone.default|2|1504.046|—|74.80|
|aten.cat.default|4|101.753|—|69.10|
|tensor_cast.qsa_qk_norm_rope.default|2|1714.991|—|74.83|
|tensor_cast.reshape_and_cache.default|2|379.744|—|74.21|
|aten.slice.Tensor|4|0.000|—|—|
|tensor_cast.qsa_indexer_q_norm_rope.default|2|214.944|—|73.60|
|tensor_cast.qsa_indexer_k_pool_cache.default|2|34.030|—|66.18|
|tensor_cast.qsa_indexer.default|2|58987.562|18.50|74.99|
|aten.select.int|4|0.000|—|—|
|tensor_cast.qsa_sparse_attention.default|2|16680.051|67.06|28.70|
|aten.unsqueeze.default|10|0.000|—|—|
|aten.add.Tensor|6|10137.312|—|74.91|
|aten._to_copy.default|4|153.024|—|71.08|
|aten._softmax.default|2|191.506|—|73.43|
|aten.topk.default|2|106.542|—|72.18|
|aten.sum.dim_IntList|4|3386.400|—|74.82|
|aten.div_.Tensor|2|10.226|—|45.66|
|tensor_cast.init_routing_v2.default|2|3384.964|—|74.91|
|tensor_cast.dynamic_quantize_symmetric.default|4|6646.527|—|63.54|
|tensor_cast.grouped_matmul_fp8_swiglu.default|2|8094.248|69.04|23.64|
|tensor_cast.grouped_matmul_fp8.default|2|4001.749|69.83|66.13|
|tensor_cast.unpermute_tokens.default|2|6010.044|—|74.95|

</details>
