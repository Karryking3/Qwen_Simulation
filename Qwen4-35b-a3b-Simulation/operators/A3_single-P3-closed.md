
# A3_single-P3 分层耗时


满载 · A3_single · 每副本 BS 8 · 1 个采样步 · 平均时延 6916.160 ms


[索引](README.md) · [逐次调用与完整 shape](A3_single-P3.zip) · [部署校准](../部署校准.md)


原仿真边界点。A3 双 die 和 950 的部署配置另见校准表，不能将本页算子耗时直接用于校准后的 BS。


## 循环与各层耗时（ms）

|循环|层号|GDN ①|GDN ②|GDN ③|QSA ④|合计|
|---|---|---:|---:|---:|---:|---:|
|1|1–4|158.8852|225.5020|158.8852|205.7914|749.0638|
|2|5–8|158.8852|158.8852|158.8852|205.7914|682.4469|
|3|9–12|158.8852|158.8852|158.8852|205.7914|682.4469|
|4|13–16|158.8852|158.8852|158.8852|205.7914|682.4469|
|5|17–20|158.8852|158.8852|158.8852|205.7914|682.4469|
|6|21–24|158.8852|158.8852|158.8852|205.7914|682.4469|
|7|25–28|158.8852|158.8852|158.8852|205.7914|682.4469|
|8|29–32|158.8852|158.8852|158.8852|205.7914|682.4469|
|9|33–36|158.8852|158.8852|158.8852|205.7914|682.4469|
|10|37–40|158.8852|158.8852|158.8852|205.7914|682.4469|

未标层事件（含输入输出） 21.2116 ms，附加层 0.0000 ms。


## 全程 Top 15

|算子|次数|合计 ms|占比|MFU|MBU|
|---|---:|---:|---:|---:|---:|
| tensor_cast.grouped_rmsnorm.default | 84 | 825.288322 | 11.9394% | — | 59.9878% |
| tensor_cast.linear_attn_chunk_gated_delta_rule.default | 30 | 691.886574 | 10.0095% | 26.5072% | 59.8829% |
| tensor_cast.qsa_indexer.default | 10 | 658.612408 | 9.5281% | 7.1456% | 59.9954% |
| aten.mm.default | 31 | 443.018782 | 6.4091% | 69.9755% | 8.7253% |
| aten.add.Tensor | 82 | 402.900664 | 5.8288% | — | 59.9756% |
| tensor_cast.hc_gated_stream_mean.default | 81 | 298.530931 | 4.3188% | — | 59.9674% |
| aten.mm.default | 40 | 285.918569 | 4.1364% | 69.9510% | 10.4400% |
| tensor_cast.grouped_matmul_quant_int4_swiglu.default | 40 | 279.768731 | 4.0474% | 67.2868% | 23.2839% |
| tensor_cast.dynamic_quantize_symmetric.default | 40 | 268.480011 | 3.8841% | — | 43.9328% |
| tensor_cast.unpermute_tokens.default | 40 | 262.278349 | 3.7944% | — | 59.9817% |
| aten.mul.Tensor | 40 | 262.086496 | 3.7916% | — | 59.9817% |
| aten.mm.default | 30 | 214.438927 | 3.1023% | 69.9510% | 10.4400% |
| aten.mul.Tensor | 80 | 163.938042 | 2.3717% | — | 59.9414% |
| tensor_cast.qsa_sparse_attention.default | 10 | 156.48913 | 2.2639% | 63.9500% | 21.0619% |
| tensor_cast.grouped_matmul_quant_int4.default | 40 | 152.836319 | 2.2111% | 61.5847% | 59.9215% |

## 各层调用


展开查看按首次调用排序的算子汇总。利用率按耗时加权，缺失项显示 —。完全相同的层合并。


<details><summary>层 未标层</summary>

|算子|次数|合计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|aten.embedding.default|1|821.370|—|59.85|
|aten.unsqueeze.default|1|0.000|—|—|
|aten.expand.default|2|0.000|—|—|
|aten.slice.Tensor|1|0.000|—|—|
|aten.arange.start|1|2.799|—|17.13|
|aten.detach.default|1|0.000|—|—|
|aten.add.Tensor|2|7.198|—|26.66|
|aten.select.int|1|0.000|—|—|
|aten.view.default|6|0.000|—|—|
|aten.index_select.default|3|58.822|—|53.88|
|aten.repeat.default|1|2048.426|—|59.94|
|tensor_cast.grouped_rmsnorm.default|1|9824.861|—|59.99|
|aten.t.default|3|0.000|—|—|
|aten.mm.default|3|4553.886|55.40|57.34|
|aten._unsafe_view.default|3|0.000|—|—|
|aten.div.Tensor|1|104.321|—|58.85|
|aten.silu.default|1|104.321|—|58.85|
|tensor_cast.hc_gated_stream_mean.default|1|3685.567|—|59.97|

</details>


<details><summary>层 1、3、5、6、7、9、10、11、13、14、15、17、18、19、21、22、23、25、26、27、29、30、31、33、34、35、37、38、39</summary>

|算子|次数|合计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|tensor_cast.grouped_rmsnorm.default|2|19649.722|—|59.99|
|aten.t.default|16|0.000|—|—|
|aten.view.default|24|0.000|—|—|
|aten.mm.default|16|43451.975|62.84|24.65|
|aten._unsafe_view.default|14|0.000|—|—|
|aten.div.Tensor|4|215.840|—|57.78|
|aten.silu.default|3|415.285|—|59.13|
|tensor_cast.hc_gated_stream_mean.default|2|7371.134|—|59.97|
|aten.sigmoid.default|3|9.597|—|22.49|
|aten.mul.Tensor|7|11787.545|—|59.93|
|aten.transpose.int|2|0.000|—|—|
|tensor_cast.linear_attn_causal_conv.default|1|3276.344|—|59.96|
|aten.split_with_sizes.default|1|0.000|—|—|
|tensor_cast.linear_attn_fused_gdn_gating.default|1|2489.687|—|59.95|
|tensor_cast.linear_attn_chunk_gated_delta_rule.default|1|23062.886|26.51|59.88|
|tensor_cast.linear_attn_gated_rmsnorm.default|1|2457.712|—|59.95|
|aten.unsqueeze.default|5|0.000|—|—|
|aten.add.Tensor|3|11056.701|—|59.97|
|aten._to_copy.default|2|162.278|—|58.52|
|aten._softmax.default|1|206.643|—|59.42|
|aten.topk.default|1|113.914|—|58.95|
|aten.sum.dim_IntList|2|3691.164|—|59.93|
|aten.div_.Tensor|1|8.795|—|46.36|
|tensor_cast.init_routing_v2.default|1|3691.962|—|59.97|
|tensor_cast.dynamic_quantize_symmetric.default|2|8393.898|—|43.93|
|tensor_cast.grouped_matmul_quant_int4_swiglu.default|1|6994.218|67.29|23.28|
|tensor_cast.grouped_matmul_quant_int4.default|1|3820.908|61.58|59.92|
|tensor_cast.unpermute_tokens.default|1|6556.959|—|59.98|

</details>


<details><summary>层 2</summary>

|算子|次数|合计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|tensor_cast.qwen4_ngram_hash.default|1|15.590|—|52.30|
|aten.embedding.default|1|833.361|—|59.86|
|aten.view.default|29|0.000|—|—|
|aten.t.default|18|0.000|—|—|
|aten.mm.default|18|61319.385|64.92|20.31|
|aten._unsafe_view.default|16|0.000|—|—|
|tensor_cast.grouped_rmsnorm.default|5|49124.305|—|59.99|
|tensor_cast.qwen4_ple_gate.default|1|5322.708|—|59.98|
|tensor_cast.qwen4_ple_short_conv.default|1|3276.344|—|59.96|
|aten.add.Tensor|5|20883.547|—|59.97|
|aten.div.Tensor|4|215.840|—|57.78|
|aten.silu.default|3|415.285|—|59.13|
|tensor_cast.hc_gated_stream_mean.default|2|7371.134|—|59.97|
|aten.sigmoid.default|3|9.597|—|22.49|
|aten.mul.Tensor|7|11787.545|—|59.93|
|aten.transpose.int|2|0.000|—|—|
|tensor_cast.linear_attn_causal_conv.default|1|3276.344|—|59.96|
|aten.split_with_sizes.default|1|0.000|—|—|
|tensor_cast.linear_attn_fused_gdn_gating.default|1|2489.687|—|59.95|
|tensor_cast.linear_attn_chunk_gated_delta_rule.default|1|23062.886|26.51|59.88|
|tensor_cast.linear_attn_gated_rmsnorm.default|1|2457.712|—|59.95|
|aten.unsqueeze.default|5|0.000|—|—|
|aten._to_copy.default|2|162.278|—|58.52|
|aten._softmax.default|1|206.643|—|59.42|
|aten.topk.default|1|113.914|—|58.95|
|aten.sum.dim_IntList|2|3691.164|—|59.93|
|aten.div_.Tensor|1|8.795|—|46.36|
|tensor_cast.init_routing_v2.default|1|3691.962|—|59.97|
|tensor_cast.dynamic_quantize_symmetric.default|2|8393.898|—|43.93|
|tensor_cast.grouped_matmul_quant_int4_swiglu.default|1|6994.218|67.29|23.28|
|tensor_cast.grouped_matmul_quant_int4.default|1|3820.908|61.58|59.92|
|tensor_cast.unpermute_tokens.default|1|6556.959|—|59.98|

</details>


<details><summary>层 4、8、12、16、20、24、28、32、36、40</summary>

|算子|次数|合计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|tensor_cast.grouped_rmsnorm.default|2|19649.722|—|59.99|
|aten.t.default|12|0.000|—|—|
|aten.view.default|44|0.000|—|—|
|aten.mm.default|12|21171.473|57.76|38.83|
|aten._unsafe_view.default|12|0.000|—|—|
|aten.div.Tensor|4|215.840|—|57.78|
|aten.silu.default|3|415.285|—|59.13|
|tensor_cast.hc_gated_stream_mean.default|2|7371.134|—|59.97|
|aten.sigmoid.default|4|1648.738|—|59.71|
|aten.mul.Tensor|8|14245.257|—|59.93|
|aten.transpose.int|4|0.000|—|—|
|tensor_cast.dynamic_quantize_symmetric.default|6|10857.610|—|47.53|
|tensor_cast.static_quant_linear.default|4|8108.760|69.83|20.77|
|aten.split.Tensor|1|0.000|—|—|
|aten.clone.default|1|1639.141|—|59.93|
|aten.cat.default|2|106.321|—|57.74|
|tensor_cast.qsa_qk_norm_rope.default|1|1869.365|—|59.94|
|tensor_cast.reshape_and_cache.default|1|412.085|—|59.71|
|aten.slice.Tensor|2|0.000|—|—|
|tensor_cast.qsa_indexer_q_norm_rope.default|1|232.223|—|59.48|
|tensor_cast.qsa_indexer_k_pool_cache.default|1|34.775|—|56.55|
|tensor_cast.qsa_indexer.default|1|65861.241|7.15|60.00|
|aten.select.int|2|0.000|—|—|
|tensor_cast.qsa_sparse_attention.default|1|15648.913|63.95|21.06|
|aten.unsqueeze.default|5|0.000|—|—|
|aten.add.Tensor|3|11056.701|—|59.97|
|aten._to_copy.default|2|162.278|—|58.52|
|aten._softmax.default|1|206.643|—|59.42|
|aten.topk.default|1|113.914|—|58.95|
|aten.sum.dim_IntList|2|3691.164|—|59.93|
|aten.div_.Tensor|1|8.795|—|46.36|
|tensor_cast.init_routing_v2.default|1|3691.962|—|59.97|
|tensor_cast.grouped_matmul_quant_int4_swiglu.default|1|6994.218|67.29|23.28|
|tensor_cast.grouped_matmul_quant_int4.default|1|3820.908|61.58|59.92|
|tensor_cast.unpermute_tokens.default|1|6556.959|—|59.98|

</details>
