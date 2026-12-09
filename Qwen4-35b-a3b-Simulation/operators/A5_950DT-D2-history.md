
# A5_950DT-D2 分层耗时


MTP3 · TP1 · 每副本 BS 17 · 展示中间步 · 平均 TPOT 7.449 ms


[索引](README.md) · [逐次调用与完整 shape](A5_950DT-D2.zip) · [部署校准](../部署校准.md)


[最新部署仿真](../decode.md)。表中为中间步，时延来自三点回放。NVFP4 页按流量近似，附件 shape 与 dtype 来自底层 BF16 图。


## 循环与各层耗时（ms）

|循环|层号|GDN ①|GDN ②|GDN ③|QSA ④|合计|
|---|---|---:|---:|---:|---:|---:|
|1|1–4|0.3843|0.4343|0.3843|0.4593|1.6622|
|2|5–8|0.3843|0.3843|0.3843|0.4593|1.6123|
|3|9–12|0.3843|0.3843|0.3843|0.4593|1.6123|
|4|13–16|0.3843|0.3843|0.3843|0.4593|1.6123|
|5|17–20|0.3843|0.3843|0.3843|0.4593|1.6123|
|6|21–24|0.3843|0.3843|0.3843|0.4593|1.6123|
|7|25–28|0.3843|0.3843|0.3843|0.4593|1.6123|
|8|29–32|0.3843|0.3843|0.3843|0.4593|1.6123|
|9|33–36|0.3843|0.3843|0.3843|0.4593|1.6123|
|10|37–40|0.3843|0.3843|0.3843|0.4593|1.6123|

未标层事件（含输入输出） 1.3272 ms，附加层 2.6703 ms。


## 全程 Top 15

|算子|次数|合计 ms|占比|MFU|MBU|
|---|---:|---:|---:|---:|---:|
| tensor_cast.grouped_matmul_mxfp4_swiglu_quant.default | 40 | 3.450904 | 17.1087% | 1.5288% | 75.3635% |
| tensor_cast.grouped_matmul_mxfp4.default | 40 | 1.848261 | 9.1632% | 1.4272% | 71.3432% |
| tensor_cast.linear_attn_chunk_gated_delta_rule.default | 30 | 1.602407 | 7.9443% | 6.3983% | 12.6014% |
| tensor_cast.grouped_matmul_swiglu.default | 3 | 0.932902 | 4.6251% | 1.6985% | 78.7137% |
| aten.mm.default | 3 | 0.889506 | 4.4099% | 13.4992% | 78.6509% |
| tensor_cast.qsa_sparse_attention.default | 13 | 0.757647 | 3.7562% | 81.8536% | 28.3617% |
| aten.mm.default | 90 | 0.586677 | 2.9086% | 10.1281% | 18.6375% |
| aten.mm.default | 90 | 0.586677 | 2.9086% | 10.1281% | 18.6375% |
| tensor_cast.qsa_indexer.default | 10 | 0.585058 | 2.9006% | 4.5264% | 73.1631% |
| aten.mm.default | 92 | 0.52394 | 2.5976% | 5.7964% | 9.7629% |
| aten.mm.default | 34 | 0.507707 | 2.5171% | 35.3705% | 53.2129% |
| tensor_cast.grouped_matmul.default | 3 | 0.475139 | 2.3556% | 1.6674% | 77.4744% |
| aten.mm.default | 46 | 0.46027 | 2.2819% | 26.3931% | 40.0234% |
| aten.mm.default | 86 | 0.458847 | 2.2748% | 0.1933% | 5.0295% |
| tensor_cast.grouped_rmsnorm.default | 90 | 0.35141 | 1.7422% | — | 39.0222% |

## 各层调用


展开查看按首次调用排序的算子汇总。利用率按耗时加权，缺失项显示 —。完全相同的层合并。


<details><summary>层 未标层</summary>

|算子|次数|合计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|aten.embedding.default|4|8.634|—|5.87|
|aten.unsqueeze.default|2|0.000|—|—|
|aten.expand.default|3|0.000|—|—|
|aten.slice.Tensor|10|0.000|—|—|
|aten.arange.start|1|2.000|—|0.01|
|aten.detach.default|2|0.000|—|—|
|aten.add.Tensor|2|4.001|—|0.01|
|aten.select.int|19|0.000|—|—|
|aten.view.default|17|0.000|—|—|
|aten.index_select.default|6|12.288|—|1.87|
|aten.repeat.default|1|2.396|—|13.22|
|tensor_cast.grouped_rmsnorm.default|1|3.905|—|39.02|
|aten.t.default|6|0.000|—|—|
|aten.mm.default|6|1206.303|23.34|78.01|
|aten._unsafe_view.default|2|0.000|—|—|
|aten.div.Tensor|1|2.020|—|0.78|
|aten.silu.default|1|2.020|—|0.78|
|tensor_cast.hc_gated_stream_mean.default|1|2.712|—|21.01|
|aten._to_copy.default|7|14.016|—|0.09|
|aten.argmax.default|5|26.798|—|50.15|
|aten.cat.default|3|6.020|—|0.27|
|aten.empty.memory_format|1|2.000|—|0.01|
|aten.copy_.default|8|16.010|—|0.05|
|aten.mul.Tensor|3|6.037|—|0.50|
|aten.cos.default|1|2.015|—|0.59|
|aten.sin.default|1|2.015|—|0.59|
|tensor_cast.shift_and_update_input_ids.default|3|6.001|—|0.02|

</details>


<details><summary>层 1、3、5、6、7、9、10、11、13、14、15、17、18、19、21、22、23、25、26、27、29、30、31、33、34、35、37、38、39</summary>

|算子|次数|合计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|tensor_cast.grouped_rmsnorm.default|2|7.809|—|39.02|
|aten.t.default|16|0.000|—|—|
|aten.view.default|24|0.000|—|—|
|aten.mm.default|16|109.477|13.17|21.54|
|aten._unsafe_view.default|14|0.000|—|—|
|aten.div.Tensor|4|8.040|—|0.40|
|aten.silu.default|3|6.079|—|1.04|
|tensor_cast.hc_gated_stream_mean.default|2|5.425|—|21.01|
|aten.sigmoid.default|3|6.001|—|0.01|
|aten.mul.Tensor|7|16.277|—|11.19|
|aten.transpose.int|2|0.000|—|—|
|tensor_cast.linear_attn_causal_conv.default|1|2.652|—|19.67|
|aten.split_with_sizes.default|1|0.000|—|—|
|tensor_cast.linear_attn_fused_gdn_gating.default|1|2.481|—|15.51|
|tensor_cast.linear_attn_chunk_gated_delta_rule.default|1|53.414|6.40|12.60|
|tensor_cast.linear_attn_gated_rmsnorm.default|1|2.475|—|15.35|
|aten.unsqueeze.default|5|0.000|—|—|
|aten.add.Tensor|3|8.137|—|21.01|
|aten._to_copy.default|2|4.031|—|0.61|
|aten._softmax.default|1|2.040|—|1.55|
|aten.topk.default|1|2.022|—|0.86|
|aten.sum.dim_IntList|2|4.713|—|12.10|
|aten.div_.Tensor|1|2.001|—|0.05|
|tensor_cast.init_routing_v2.default|1|2.714|—|21.04|
|tensor_cast.dynamic_quantize_mxfp4.default|1|2.802|—|22.89|
|tensor_cast.grouped_matmul_mxfp4_swiglu_quant.default|1|86.273|1.53|75.36|
|tensor_cast.grouped_matmul_mxfp4.default|1|46.207|1.43|71.34|
|tensor_cast.unpermute_tokens.default|1|3.268|—|31.04|

</details>


<details><summary>层 2</summary>

|算子|次数|合计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|tensor_cast.qwen4_ngram_hash.default|1|2.003|—|0.11|
|aten.embedding.default|1|2.161|—|5.95|
|aten.view.default|29|0.000|—|—|
|aten.t.default|18|0.000|—|—|
|aten.mm.default|18|131.953|15.93|25.43|
|aten._unsafe_view.default|16|0.000|—|—|
|tensor_cast.grouped_rmsnorm.default|5|19.523|—|39.02|
|tensor_cast.qwen4_ple_gate.default|1|3.029|—|27.18|
|tensor_cast.qwen4_ple_short_conv.default|1|2.652|—|19.67|
|aten.add.Tensor|5|14.037|—|23.01|
|aten.div.Tensor|4|8.040|—|0.40|
|aten.silu.default|3|6.079|—|1.04|
|tensor_cast.hc_gated_stream_mean.default|2|5.425|—|21.01|
|aten.sigmoid.default|3|6.001|—|0.01|
|aten.mul.Tensor|7|16.277|—|11.19|
|aten.transpose.int|2|0.000|—|—|
|tensor_cast.linear_attn_causal_conv.default|1|2.652|—|19.67|
|aten.split_with_sizes.default|1|0.000|—|—|
|tensor_cast.linear_attn_fused_gdn_gating.default|1|2.481|—|15.51|
|tensor_cast.linear_attn_chunk_gated_delta_rule.default|1|53.414|6.40|12.60|
|tensor_cast.linear_attn_gated_rmsnorm.default|1|2.475|—|15.35|
|aten.unsqueeze.default|5|0.000|—|—|
|aten._to_copy.default|2|4.031|—|0.61|
|aten._softmax.default|1|2.040|—|1.55|
|aten.topk.default|1|2.022|—|0.86|
|aten.sum.dim_IntList|2|4.713|—|12.10|
|aten.div_.Tensor|1|2.001|—|0.05|
|tensor_cast.init_routing_v2.default|1|2.714|—|21.04|
|tensor_cast.dynamic_quantize_mxfp4.default|1|2.802|—|22.89|
|tensor_cast.grouped_matmul_mxfp4_swiglu_quant.default|1|86.273|1.53|75.36|
|tensor_cast.grouped_matmul_mxfp4.default|1|46.207|1.43|71.34|
|tensor_cast.unpermute_tokens.default|1|3.268|—|31.04|

</details>


<details><summary>层 4、8、12、16、20、24、28、32、36、40</summary>

|算子|次数|合计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|tensor_cast.grouped_rmsnorm.default|2|7.809|—|39.02|
|aten.t.default|12|0.000|—|—|
|aten.view.default|44|0.000|—|—|
|aten.mm.default|12|74.304|8.69|15.40|
|aten._unsafe_view.default|12|0.000|—|—|
|aten.div.Tensor|4|8.040|—|0.40|
|aten.silu.default|3|6.079|—|1.04|
|tensor_cast.hc_gated_stream_mean.default|2|5.425|—|21.01|
|aten.sigmoid.default|4|8.317|—|3.05|
|aten.mul.Tensor|8|18.752|—|11.74|
|aten.transpose.int|4|0.000|—|—|
|tensor_cast.dynamic_quantize_symmetric.default|4|8.475|—|4.48|
|tensor_cast.fp8_linear.default|4|26.276|12.08|19.11|
|aten.split.Tensor|1|0.000|—|—|
|aten.clone.default|1|2.317|—|10.93|
|aten.cat.default|2|4.020|—|0.39|
|tensor_cast.qsa_qk_norm_rope.default|1|2.361|—|12.25|
|tensor_cast.reshape_and_cache.default|1|2.079|—|3.05|
|aten.slice.Tensor|2|0.000|—|—|
|tensor_cast.qsa_indexer_q_norm_rope.default|1|2.045|—|1.75|
|tensor_cast.qsa_indexer_k_pool_cache.default|1|2.006|—|0.25|
|tensor_cast.qsa_indexer.default|1|58.506|4.53|73.16|
|aten.select.int|2|0.000|—|—|
|tensor_cast.qsa_sparse_attention.default|1|58.281|81.85|28.36|
|aten.unsqueeze.default|5|0.000|—|—|
|aten.add.Tensor|3|8.137|—|21.01|
|aten._to_copy.default|2|4.031|—|0.61|
|aten._softmax.default|1|2.040|—|1.55|
|aten.topk.default|1|2.022|—|0.86|
|aten.sum.dim_IntList|2|4.713|—|12.10|
|aten.div_.Tensor|1|2.001|—|0.05|
|tensor_cast.init_routing_v2.default|1|2.714|—|21.04|
|tensor_cast.dynamic_quantize_mxfp4.default|1|2.802|—|22.89|
|tensor_cast.grouped_matmul_mxfp4_swiglu_quant.default|1|86.273|1.53|75.36|
|tensor_cast.grouped_matmul_mxfp4.default|1|46.207|1.43|71.34|
|tensor_cast.unpermute_tokens.default|1|3.268|—|31.04|

</details>


<details><summary>层 41、42、43</summary>

|算子|次数|合计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|aten._to_copy.default|9|20.894|—|11.08|
|aten.pow.Tensor_Scalar|3|7.900|—|19.24|
|aten.mean.dim|4|9.346|—|11.52|
|aten.add_.Scalar|2|4.000|—|0.01|
|aten.rsqrt.default|3|6.001|—|0.01|
|aten.mul.Tensor|15|37.514|—|16.02|
|aten.cat.default|3|6.336|—|4.25|
|aten.t.default|19|0.000|—|—|
|aten.view.default|47|0.000|—|—|
|aten.mm.default|19|129.518|12.95|21.32|
|aten._unsafe_view.default|19|0.000|—|—|
|aten.repeat.default|1|2.396|—|13.22|
|tensor_cast.grouped_rmsnorm.default|2|7.809|—|39.02|
|aten.div.Tensor|5|10.060|—|0.48|
|aten.silu.default|4|8.099|—|0.98|
|tensor_cast.hc_gated_stream_mean.default|2|5.425|—|21.01|
|aten.sigmoid.default|5|10.951|—|6.94|
|aten.split.Tensor|1|0.000|—|—|
|aten.clone.default|1|2.317|—|10.93|
|tensor_cast.qsa_qk_norm_rope.default|1|2.361|—|12.25|
|tensor_cast.reshape_and_cache.default|1|2.079|—|3.05|
|aten.slice.Tensor|2|0.000|—|—|
|tensor_cast.qsa_indexer_q_norm_rope.default|1|2.045|—|1.75|
|tensor_cast.qsa_indexer.default|1|58.506|9.06|73.16|
|aten.select.int|2|0.000|—|—|
|tensor_cast.qsa_sparse_attention.default|1|58.281|81.85|28.36|
|aten.unsqueeze.default|5|0.000|—|—|
|aten.add.Tensor|5|12.157|—|14.19|
|aten._softmax.default|1|2.040|—|1.55|
|aten.topk.default|1|2.022|—|0.86|
|aten.sum.dim_IntList|2|4.713|—|12.10|
|aten.div_.Tensor|1|2.001|—|0.05|
|tensor_cast.init_routing_v2.default|1|2.714|—|21.04|
|tensor_cast.grouped_matmul_swiglu.default|1|310.967|1.70|78.71|
|tensor_cast.grouped_matmul.default|1|158.380|1.67|77.47|
|tensor_cast.unpermute_tokens.default|1|3.268|—|31.04|

</details>
