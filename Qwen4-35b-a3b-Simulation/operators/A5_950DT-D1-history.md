
# A5_950DT-D1 分层耗时


MTP3 · A5_950DT · 每副本 BS 159 · 1 个采样步 · 平均时延 13.442 ms


[索引](README.md) · [逐次调用与完整 shape](A5_950DT-D1.zip) · [部署校准](../部署校准.md)


原仿真边界点。A3 双 die 和 950 的部署配置另见校准表，不能将本页算子耗时直接用于校准后的 BS。


## 循环与各层耗时（ms）

|循环|层号|GDN ①|GDN ②|GDN ③|QSA ④|合计|
|---|---|---:|---:|---:|---:|---:|
|1|1–4|0.6786|0.8634|0.6786|0.8326|3.0532|
|2|5–8|0.6786|0.6786|0.6786|0.8326|2.8684|
|3|9–12|0.6786|0.6786|0.6786|0.8326|2.8684|
|4|13–16|0.6786|0.6786|0.6786|0.8326|2.8684|
|5|17–20|0.6786|0.6786|0.6786|0.8326|2.8684|
|6|21–24|0.6786|0.6786|0.6786|0.8326|2.8684|
|7|25–28|0.6786|0.6786|0.6786|0.8326|2.8684|
|8|29–32|0.6786|0.6786|0.6786|0.8326|2.8684|
|9|33–36|0.6786|0.6786|0.6786|0.8326|2.8684|
|10|37–40|0.6786|0.6786|0.6786|0.8326|2.8684|

未标层事件（含输入输出） 3.2507 ms，附加层 4.2629 ms。


## 全程 Top 15

|算子|次数|合计 ms|占比|MFU|MBU|
|---|---:|---:|---:|---:|---:|
| tensor_cast.grouped_matmul_mxfp4_swiglu_quant.default | 40 | 3.52116 | 9.6783% | 14.0131% | 75.4560% |
| tensor_cast.linear_attn_chunk_gated_delta_rule.default | 30 | 2.623693 | 7.2115% | 19.5388% | 38.8367% |
| tensor_cast.qsa_sparse_attention.default | 13 | 2.573004 | 7.0722% | 50.7177% | 77.9790% |
| tensor_cast.grouped_matmul_mxfp4.default | 40 | 2.073908 | 5.7004% | 11.8960% | 72.2851% |
| aten.mm.default | 34 | 2.036206 | 5.5968% | 82.4860% | 17.6846% |
| tensor_cast.grouped_rmsnorm.default | 90 | 1.779686 | 4.8917% | — | 71.9087% |
| aten.mm.default | 1 | 1.668805 | 4.5869% | 89.7303% | 18.1973% |
| aten.mm.default | 46 | 1.492434 | 4.1021% | 76.1300% | 17.2347% |
| aten.mm.default | 3 | 1.262854 | 3.4711% | 88.9310% | 59.2394% |
| aten.mm.default | 90 | 1.067495 | 2.9341% | 52.0607% | 28.6399% |
| aten.mm.default | 90 | 1.067495 | 2.9341% | 52.0607% | 28.6399% |
| aten.mm.default | 30 | 0.973326 | 2.6753% | 76.1300% | 17.2347% |
| aten.add.Tensor | 88 | 0.957864 | 2.6328% | — | 65.3006% |
| tensor_cast.grouped_matmul_swiglu.default | 3 | 0.952739 | 2.6187% | 15.5550% | 78.7405% |
| aten.mm.default | 92 | 0.775608 | 2.1319% | 36.6225% | 14.4385% |

## 各层调用


展开查看按首次调用排序的算子汇总。利用率按耗时加权，缺失项显示 —。完全相同的层合并。


<details><summary>层 未标层</summary>

|算子|次数|合计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|aten.embedding.default|4|13.929|—|34.05|
|aten.unsqueeze.default|2|0.000|—|—|
|aten.expand.default|3|0.000|—|—|
|aten.slice.Tensor|10|0.000|—|—|
|aten.arange.start|1|2.001|—|0.06|
|aten.detach.default|2|0.000|—|—|
|aten.add.Tensor|2|4.006|—|0.12|
|aten.select.int|19|0.000|—|—|
|aten.view.default|17|0.000|—|—|
|aten.index_select.default|6|14.689|—|14.65|
|aten.repeat.default|1|5.702|—|51.94|
|tensor_cast.grouped_rmsnorm.default|1|19.774|—|71.91|
|aten.t.default|6|0.000|—|—|
|aten.mm.default|6|2955.381|89.09|35.82|
|aten._unsafe_view.default|2|0.000|—|—|
|aten.div.Tensor|1|2.185|—|6.78|
|aten.silu.default|1|2.185|—|6.78|
|tensor_cast.hc_gated_stream_mean.default|1|8.664|—|61.53|
|aten._to_copy.default|7|14.150|—|0.85|
|aten.argmax.default|5|167.106|—|75.21|
|aten.cat.default|3|6.188|—|2.43|
|aten.empty.memory_format|1|2.001|—|0.06|
|aten.copy_.default|8|16.095|—|0.47|
|aten.mul.Tensor|3|6.349|—|4.40|
|aten.cos.default|1|2.139|—|5.19|
|aten.sin.default|1|2.139|—|5.19|
|tensor_cast.shift_and_update_input_ids.default|3|6.012|—|0.16|

</details>


<details><summary>层 1、3、5、6、7、9、10、11、13、14、15、17、18、19、21、22、23、25、26、27、29、30、31、33、34、35、37、38、39</summary>

|算子|次数|合计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|tensor_cast.grouped_rmsnorm.default|2|39.549|—|71.91|
|aten.t.default|16|0.000|—|—|
|aten.view.default|24|0.000|—|—|
|aten.mm.default|16|237.512|56.79|19.60|
|aten._unsafe_view.default|14|0.000|—|—|
|aten.div.Tensor|4|8.376|—|3.59|
|aten.silu.default|3|6.740|—|8.79|
|tensor_cast.hc_gated_stream_mean.default|2|17.327|—|61.53|
|aten.sigmoid.default|3|6.007|—|0.09|
|aten.mul.Tensor|7|35.298|—|48.27|
|aten.transpose.int|2|0.000|—|—|
|tensor_cast.linear_attn_causal_conv.default|1|7.942|—|59.85|
|aten.split_with_sizes.default|1|0.000|—|—|
|tensor_cast.linear_attn_fused_gdn_gating.default|1|6.500|—|55.39|
|tensor_cast.linear_attn_chunk_gated_delta_rule.default|1|87.456|19.54|38.84|
|tensor_cast.linear_attn_gated_rmsnorm.default|1|6.442|—|55.16|
|aten.unsqueeze.default|5|0.000|—|—|
|aten.add.Tensor|3|25.991|—|61.53|
|aten._to_copy.default|2|4.286|—|5.34|
|aten._softmax.default|1|2.370|—|12.50|
|aten.topk.default|1|2.202|—|7.35|
|aten.sum.dim_IntList|2|10.670|—|50.01|
|aten.div_.Tensor|1|2.012|—|0.49|
|tensor_cast.init_routing_v2.default|1|8.675|—|61.56|
|tensor_cast.dynamic_quantize_mxfp4.default|1|9.497|—|63.15|
|tensor_cast.grouped_matmul_mxfp4_swiglu_quant.default|1|88.029|14.01|75.46|
|tensor_cast.grouped_matmul_mxfp4.default|1|51.848|11.90|72.29|
|tensor_cast.unpermute_tokens.default|1|13.858|—|68.45|

</details>


<details><summary>层 2</summary>

|算子|次数|合计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|tensor_cast.qwen4_ngram_hash.default|1|2.025|—|0.97|
|aten.embedding.default|1|3.504|—|34.34|
|aten.view.default|29|0.000|—|—|
|aten.t.default|18|0.000|—|—|
|aten.mm.default|18|316.122|62.20|19.05|
|aten._unsafe_view.default|16|0.000|—|—|
|tensor_cast.grouped_rmsnorm.default|5|98.871|—|71.91|
|tensor_cast.qwen4_ple_gate.default|1|11.625|—|66.24|
|tensor_cast.qwen4_ple_short_conv.default|1|7.942|—|59.85|
|aten.add.Tensor|5|47.760|—|63.25|
|aten.div.Tensor|4|8.376|—|3.59|
|aten.silu.default|3|6.740|—|8.79|
|tensor_cast.hc_gated_stream_mean.default|2|17.327|—|61.53|
|aten.sigmoid.default|3|6.007|—|0.09|
|aten.mul.Tensor|7|35.298|—|48.27|
|aten.transpose.int|2|0.000|—|—|
|tensor_cast.linear_attn_causal_conv.default|1|7.942|—|59.85|
|aten.split_with_sizes.default|1|0.000|—|—|
|tensor_cast.linear_attn_fused_gdn_gating.default|1|6.500|—|55.39|
|tensor_cast.linear_attn_chunk_gated_delta_rule.default|1|87.456|19.54|38.84|
|tensor_cast.linear_attn_gated_rmsnorm.default|1|6.442|—|55.16|
|aten.unsqueeze.default|5|0.000|—|—|
|aten._to_copy.default|2|4.286|—|5.34|
|aten._softmax.default|1|2.370|—|12.50|
|aten.topk.default|1|2.202|—|7.35|
|aten.sum.dim_IntList|2|10.670|—|50.01|
|aten.div_.Tensor|1|2.012|—|0.49|
|tensor_cast.init_routing_v2.default|1|8.675|—|61.56|
|tensor_cast.dynamic_quantize_mxfp4.default|1|9.497|—|63.15|
|tensor_cast.grouped_matmul_mxfp4_swiglu_quant.default|1|88.029|14.01|75.46|
|tensor_cast.grouped_matmul_mxfp4.default|1|51.848|11.90|72.29|
|tensor_cast.unpermute_tokens.default|1|13.858|—|68.45|

</details>


<details><summary>层 4、8、12、16、20、24、28、32、36、40</summary>

|算子|次数|合计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|tensor_cast.grouped_rmsnorm.default|2|39.549|—|71.91|
|aten.t.default|12|0.000|—|—|
|aten.view.default|44|0.000|—|—|
|aten.mm.default|12|133.601|45.21|21.78|
|aten._unsafe_view.default|12|0.000|—|—|
|aten.div.Tensor|4|8.376|—|3.59|
|aten.silu.default|3|6.740|—|8.79|
|tensor_cast.hc_gated_stream_mean.default|2|17.327|—|61.53|
|aten.sigmoid.default|4|10.968|—|21.65|
|aten.mul.Tensor|8|41.741|—|49.33|
|aten.transpose.int|4|0.000|—|—|
|tensor_cast.dynamic_quantize_symmetric.default|4|12.442|—|28.56|
|tensor_cast.fp8_linear.default|4|52.981|56.03|16.28|
|aten.split.Tensor|1|0.000|—|—|
|aten.clone.default|1|4.962|—|47.75|
|aten.cat.default|2|4.185|—|3.54|
|tensor_cast.qsa_qk_norm_rope.default|1|5.378|—|50.25|
|tensor_cast.reshape_and_cache.default|1|2.742|—|21.65|
|aten.slice.Tensor|2|0.000|—|—|
|tensor_cast.qsa_indexer_q_norm_rope.default|1|2.417|—|13.79|
|tensor_cast.qsa_indexer_k_pool_cache.default|1|2.059|—|2.30|
|tensor_cast.qsa_indexer.default|1|69.757|4.56|74.27|
|aten.select.int|2|0.000|—|—|
|tensor_cast.qsa_sparse_attention.default|1|197.923|50.72|77.98|
|aten.unsqueeze.default|5|0.000|—|—|
|aten.add.Tensor|3|25.991|—|61.53|
|aten._to_copy.default|2|4.286|—|5.34|
|aten._softmax.default|1|2.370|—|12.50|
|aten.topk.default|1|2.202|—|7.35|
|aten.sum.dim_IntList|2|10.670|—|50.01|
|aten.div_.Tensor|1|2.012|—|0.49|
|tensor_cast.init_routing_v2.default|1|8.675|—|61.56|
|tensor_cast.dynamic_quantize_mxfp4.default|1|9.497|—|63.15|
|tensor_cast.grouped_matmul_mxfp4_swiglu_quant.default|1|88.029|14.01|75.46|
|tensor_cast.grouped_matmul_mxfp4.default|1|51.848|11.90|72.29|
|tensor_cast.unpermute_tokens.default|1|13.858|—|68.45|

</details>


<details><summary>层 41、42、43</summary>

|算子|次数|合计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|aten._to_copy.default|9|44.955|—|47.97|
|aten.pow.Tensor_Scalar|3|23.770|—|59.81|
|aten.mean.dim|4|20.591|—|48.92|
|aten.add_.Scalar|2|4.003|—|0.06|
|aten.rsqrt.default|3|6.009|—|0.12|
|aten.mul.Tensor|15|100.181|—|56.04|
|aten.cat.default|3|9.147|—|27.52|
|aten.t.default|19|0.000|—|—|
|aten.view.default|47|0.000|—|—|
|aten.mm.default|19|275.804|56.88|20.26|
|aten._unsafe_view.default|19|0.000|—|—|
|aten.repeat.default|1|5.702|—|51.94|
|tensor_cast.grouped_rmsnorm.default|2|39.549|—|71.91|
|aten.div.Tensor|5|10.561|—|4.25|
|aten.silu.default|4|8.926|—|8.30|
|tensor_cast.hc_gated_stream_mean.default|2|17.327|—|61.53|
|aten.sigmoid.default|5|18.891|—|37.65|
|aten.split.Tensor|1|0.000|—|—|
|aten.clone.default|1|4.962|—|47.75|
|tensor_cast.qsa_qk_norm_rope.default|1|5.378|—|50.25|
|tensor_cast.reshape_and_cache.default|1|2.742|—|21.65|
|aten.slice.Tensor|2|0.000|—|—|
|tensor_cast.qsa_indexer_q_norm_rope.default|1|2.417|—|13.79|
|tensor_cast.qsa_indexer.default|1|69.757|9.13|74.27|
|aten.select.int|2|0.000|—|—|
|tensor_cast.qsa_sparse_attention.default|1|197.923|50.72|77.98|
|aten.unsqueeze.default|5|0.000|—|—|
|aten.add.Tensor|5|30.015|—|53.35|
|aten._softmax.default|1|2.370|—|12.50|
|aten.topk.default|1|2.202|—|7.35|
|aten.sum.dim_IntList|2|10.670|—|50.01|
|aten.div_.Tensor|1|2.012|—|0.49|
|tensor_cast.init_routing_v2.default|1|8.675|—|61.56|
|tensor_cast.grouped_matmul_swiglu.default|1|317.580|15.56|78.74|
|tensor_cast.grouped_matmul.default|1|164.992|14.97|77.58|
|tensor_cast.unpermute_tokens.default|1|13.858|—|68.45|

</details>
