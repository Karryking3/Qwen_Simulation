
# A5_950DT_C4-D1 分层耗时


MTP3 · TP1 · 每副本 BS 128 · 展示中间步 · 平均 TPOT 11.449 ms


[索引](README.md) · [逐次调用与完整 shape](A5_950DT_C4-D1.zip) · [部署校准](../部署校准.md)


[最新部署仿真](../kv_review.md)。表中为中间步，时延来自三点回放。C4/C8 按流量近似，附件 shape 与 dtype 来自底层 BF16 图。


## 循环与各层耗时（ms）

|循环|层号|GDN ①|GDN ②|GDN ③|QSA ④|合计|
|---|---|---:|---:|---:|---:|---:|
|1|1–4|0.6107|0.7649|0.6107|0.6321|2.6185|
|2|5–8|0.6107|0.6107|0.6107|0.6321|2.4642|
|3|9–12|0.6107|0.6107|0.6107|0.6321|2.4642|
|4|13–16|0.6107|0.6107|0.6107|0.6321|2.4642|
|5|17–20|0.6107|0.6107|0.6107|0.6321|2.4642|
|6|21–24|0.6107|0.6107|0.6107|0.6321|2.4642|
|7|25–28|0.6107|0.6107|0.6107|0.6321|2.4642|
|8|29–32|0.6107|0.6107|0.6107|0.6321|2.4642|
|9|33–36|0.6107|0.6107|0.6107|0.6321|2.4642|
|10|37–40|0.6107|0.6107|0.6107|0.6321|2.4642|

未标层事件（含输入输出） 2.6423 ms，附加层 3.5544 ms。


## 全程 Top 15

|算子|次数|合计 ms|占比|MFU|MBU|
|---|---:|---:|---:|---:|---:|
| tensor_cast.grouped_matmul_mxfp4_swiglu_quant.default | 40 | 3.505823 | 11.3116% | 11.3304% | 75.4362% |
| tensor_cast.linear_attn_chunk_gated_delta_rule.default | 30 | 2.37343 | 7.6579% | 17.2792% | 34.4962% |
| tensor_cast.grouped_matmul_mxfp4.default | 40 | 2.024647 | 6.5326% | 9.8097% | 72.0974% |
| aten.mm.default | 34 | 1.672355 | 5.3959% | 80.8512% | 20.3582% |
| tensor_cast.grouped_rmsnorm.default | 90 | 1.467879 | 4.7362% | — | 70.1899% |
| aten.mm.default | 1 | 1.344416 | 4.3378% | 89.6653% | 21.5379% |
| aten.mm.default | 46 | 1.246299 | 4.0212% | 73.3908% | 19.3597% |
| tensor_cast.qsa_sparse_attention.default | 13 | 1.05054 | 3.3896% | 100.0000% | 40.8687% |
| aten.mm.default | 3 | 1.019562 | 3.2896% | 88.6759% | 72.3368% |
| tensor_cast.grouped_matmul_swiglu.default | 3 | 0.948409 | 3.0601% | 12.5795% | 78.7347% |
| aten.mm.default | 90 | 0.947103 | 3.0559% | 47.2380% | 27.7537% |
| aten.mm.default | 90 | 0.947103 | 3.0559% | 47.2380% | 27.7537% |
| aten.mm.default | 30 | 0.812804 | 2.6225% | 73.3908% | 19.3597% |
| aten.add.Tensor | 88 | 0.805425 | 2.5987% | — | 62.5185% |
| aten.mm.default | 92 | 0.714075 | 2.3040% | 32.0229% | 13.8228% |

## 各层调用


展开查看按首次调用排序的算子汇总。利用率按耗时加权，缺失项显示 —。完全相同的层合并。


<details><summary>层 未标层</summary>

|算子|次数|合计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|aten.embedding.default|4|12.773|—|29.89|
|aten.unsqueeze.default|2|0.000|—|—|
|aten.expand.default|3|0.000|—|—|
|aten.slice.Tensor|10|0.000|—|—|
|aten.arange.start|1|2.001|—|0.05|
|aten.detach.default|2|0.000|—|—|
|aten.add.Tensor|2|4.005|—|0.09|
|aten.select.int|19|0.000|—|—|
|aten.view.default|17|0.000|—|—|
|aten.index_select.default|6|14.165|—|12.23|
|aten.repeat.default|1|4.980|—|47.87|
|tensor_cast.grouped_rmsnorm.default|1|16.310|—|70.19|
|aten.t.default|6|0.000|—|—|
|aten.mm.default|6|2385.024|88.87|43.31|
|aten._unsafe_view.default|2|0.000|—|—|
|aten.div.Tensor|1|2.149|—|5.55|
|aten.silu.default|1|2.149|—|5.55|
|tensor_cast.hc_gated_stream_mean.default|1|7.364|—|58.27|
|aten._to_copy.default|7|14.121|—|0.69|
|aten.argmax.default|5|136.476|—|74.14|
|aten.cat.default|3|6.151|—|1.97|
|aten.empty.memory_format|1|2.001|—|0.05|
|aten.copy_.default|8|16.077|—|0.38|
|aten.mul.Tensor|3|6.281|—|3.58|
|aten.cos.default|1|2.112|—|4.23|
|aten.sin.default|1|2.112|—|4.23|
|tensor_cast.shift_and_update_input_ids.default|3|6.010|—|0.13|

</details>


<details><summary>层 1、3、5、6、7、9、10、11、13、14、15、17、18、19、21、22、23、25、26、27、29、30、31、33、34、35、37、38、39</summary>

|算子|次数|合计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|tensor_cast.grouped_rmsnorm.default|2|32.620|—|70.19|
|aten.t.default|16|0.000|—|—|
|aten.view.default|24|0.000|—|—|
|aten.mm.default|16|206.824|52.50|20.08|
|aten._unsafe_view.default|14|0.000|—|—|
|aten.div.Tensor|4|8.303|—|2.92|
|aten.silu.default|3|6.596|—|7.23|
|tensor_cast.hc_gated_stream_mean.default|2|14.729|—|58.27|
|aten.sigmoid.default|3|6.005|—|0.07|
|aten.mul.Tensor|7|31.146|—|44.04|
|aten.transpose.int|2|0.000|—|—|
|tensor_cast.linear_attn_causal_conv.default|1|6.787|—|56.43|
|aten.split_with_sizes.default|1|0.000|—|—|
|tensor_cast.linear_attn_fused_gdn_gating.default|1|5.623|—|51.54|
|tensor_cast.linear_attn_chunk_gated_delta_rule.default|1|79.114|17.28|34.50|
|tensor_cast.linear_attn_gated_rmsnorm.default|1|5.576|—|51.31|
|aten.unsqueeze.default|5|0.000|—|—|
|aten.add.Tensor|3|22.093|—|58.27|
|aten._to_copy.default|2|4.231|—|4.36|
|aten._softmax.default|1|2.298|—|10.37|
|aten.topk.default|1|2.163|—|6.03|
|aten.sum.dim_IntList|2|9.370|—|45.85|
|aten.div_.Tensor|1|2.010|—|0.39|
|tensor_cast.init_routing_v2.default|1|7.374|—|58.30|
|tensor_cast.dynamic_quantize_mxfp4.default|1|8.035|—|60.09|
|tensor_cast.grouped_matmul_mxfp4_swiglu_quant.default|1|87.646|11.33|75.44|
|tensor_cast.grouped_matmul_mxfp4.default|1|50.616|9.81|72.10|
|tensor_cast.unpermute_tokens.default|1|11.546|—|66.14|

</details>


<details><summary>层 2</summary>

|算子|次数|合计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|tensor_cast.qwen4_ngram_hash.default|1|2.020|—|0.79|
|aten.embedding.default|1|3.211|—|30.17|
|aten.view.default|29|0.000|—|—|
|aten.t.default|18|0.000|—|—|
|aten.mm.default|18|272.057|58.19|20.00|
|aten._unsafe_view.default|16|0.000|—|—|
|tensor_cast.grouped_rmsnorm.default|5|81.549|—|70.19|
|tensor_cast.qwen4_ple_gate.default|1|9.749|—|63.59|
|tensor_cast.qwen4_ple_short_conv.default|1|6.787|—|56.43|
|aten.add.Tensor|5|40.398|—|60.20|
|aten.div.Tensor|4|8.303|—|2.92|
|aten.silu.default|3|6.596|—|7.23|
|tensor_cast.hc_gated_stream_mean.default|2|14.729|—|58.27|
|aten.sigmoid.default|3|6.005|—|0.07|
|aten.mul.Tensor|7|31.146|—|44.04|
|aten.transpose.int|2|0.000|—|—|
|tensor_cast.linear_attn_causal_conv.default|1|6.787|—|56.43|
|aten.split_with_sizes.default|1|0.000|—|—|
|tensor_cast.linear_attn_fused_gdn_gating.default|1|5.623|—|51.54|
|tensor_cast.linear_attn_chunk_gated_delta_rule.default|1|79.114|17.28|34.50|
|tensor_cast.linear_attn_gated_rmsnorm.default|1|5.576|—|51.31|
|aten.unsqueeze.default|5|0.000|—|—|
|aten._to_copy.default|2|4.231|—|4.36|
|aten._softmax.default|1|2.298|—|10.37|
|aten.topk.default|1|2.163|—|6.03|
|aten.sum.dim_IntList|2|9.370|—|45.85|
|aten.div_.Tensor|1|2.010|—|0.39|
|tensor_cast.init_routing_v2.default|1|7.374|—|58.30|
|tensor_cast.dynamic_quantize_mxfp4.default|1|8.035|—|60.09|
|tensor_cast.grouped_matmul_mxfp4_swiglu_quant.default|1|87.646|11.33|75.44|
|tensor_cast.grouped_matmul_mxfp4.default|1|50.616|9.81|72.10|
|tensor_cast.unpermute_tokens.default|1|11.546|—|66.14|

</details>


<details><summary>层 4、8、12、16、20、24、28、32、36、40</summary>

|算子|次数|合计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|tensor_cast.grouped_rmsnorm.default|2|32.620|—|70.19|
|aten.t.default|12|0.000|—|—|
|aten.view.default|44|0.000|—|—|
|aten.mm.default|12|119.258|40.78|21.17|
|aten._unsafe_view.default|12|0.000|—|—|
|aten.div.Tensor|4|8.303|—|2.92|
|aten.silu.default|3|6.596|—|7.23|
|tensor_cast.hc_gated_stream_mean.default|2|14.729|—|58.27|
|aten.sigmoid.default|4|10.389|—|18.40|
|aten.mul.Tensor|8|36.722|—|45.14|
|aten.transpose.int|4|0.000|—|—|
|tensor_cast.dynamic_quantize_symmetric.default|4|11.576|—|24.71|
|tensor_cast.fp8_linear.default|4|46.550|51.33|16.84|
|aten.split.Tensor|1|0.000|—|—|
|aten.clone.default|1|4.384|—|43.51|
|aten.cat.default|2|4.149|—|2.87|
|tensor_cast.qsa_qk_norm_rope.default|1|4.720|—|46.10|
|tensor_cast.reshape_and_cache.default|1|2.597|—|18.40|
|aten.slice.Tensor|2|0.000|—|—|
|tensor_cast.qsa_indexer_q_norm_rope.default|1|2.335|—|11.49|
|tensor_cast.qsa_indexer_k_pool_cache.default|1|2.048|—|1.86|
|tensor_cast.qsa_indexer.default|1|36.946|6.93|58.25|
|aten.select.int|2|0.000|—|—|
|tensor_cast.qsa_sparse_attention.default|1|80.811|100.00|40.87|
|aten.unsqueeze.default|5|0.000|—|—|
|aten.add.Tensor|3|22.093|—|58.27|
|aten._to_copy.default|2|4.231|—|4.36|
|aten._softmax.default|1|2.298|—|10.37|
|aten.topk.default|1|2.163|—|6.03|
|aten.sum.dim_IntList|2|9.370|—|45.85|
|aten.div_.Tensor|1|2.010|—|0.39|
|tensor_cast.init_routing_v2.default|1|7.374|—|58.30|
|tensor_cast.dynamic_quantize_mxfp4.default|1|8.035|—|60.09|
|tensor_cast.grouped_matmul_mxfp4_swiglu_quant.default|1|87.646|11.33|75.44|
|tensor_cast.grouped_matmul_mxfp4.default|1|50.616|9.81|72.10|
|tensor_cast.unpermute_tokens.default|1|11.546|—|66.14|

</details>


<details><summary>层 41、42、43</summary>

|算子|次数|合计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|aten._to_copy.default|9|39.702|—|43.73|
|aten.pow.Tensor_Scalar|3|20.305|—|56.36|
|aten.mean.dim|4|18.136|—|44.71|
|aten.add_.Scalar|2|4.002|—|0.05|
|aten.rsqrt.default|3|6.007|—|0.09|
|aten.mul.Tensor|15|86.500|—|52.25|
|aten.cat.default|3|8.533|—|23.75|
|aten.t.default|19|0.000|—|—|
|aten.view.default|47|0.000|—|—|
|aten.mm.default|19|240.561|52.50|20.67|
|aten._unsafe_view.default|19|0.000|—|—|
|aten.repeat.default|1|4.980|—|47.87|
|tensor_cast.grouped_rmsnorm.default|2|32.620|—|70.19|
|aten.div.Tensor|5|10.452|—|3.46|
|aten.silu.default|4|8.745|—|6.82|
|tensor_cast.hc_gated_stream_mean.default|2|14.729|—|58.27|
|aten.sigmoid.default|5|17.158|—|33.37|
|aten.split.Tensor|1|0.000|—|—|
|aten.clone.default|1|4.384|—|43.51|
|tensor_cast.qsa_qk_norm_rope.default|1|4.720|—|46.10|
|tensor_cast.reshape_and_cache.default|1|2.597|—|18.40|
|aten.slice.Tensor|2|0.000|—|—|
|tensor_cast.qsa_indexer_q_norm_rope.default|1|2.335|—|11.49|
|tensor_cast.qsa_indexer.default|1|36.946|13.88|58.25|
|aten.select.int|2|0.000|—|—|
|tensor_cast.qsa_sparse_attention.default|1|80.811|100.00|40.87|
|aten.unsqueeze.default|5|0.000|—|—|
|aten.add.Tensor|5|26.117|—|49.37|
|aten._softmax.default|1|2.298|—|10.37|
|aten.topk.default|1|2.163|—|6.03|
|aten.sum.dim_IntList|2|9.370|—|45.85|
|aten.div_.Tensor|1|2.010|—|0.39|
|tensor_cast.init_routing_v2.default|1|7.374|—|58.30|
|tensor_cast.grouped_matmul_swiglu.default|1|316.136|12.58|78.73|
|tensor_cast.grouped_matmul.default|1|163.548|12.16|77.55|
|tensor_cast.unpermute_tokens.default|1|11.546|—|66.14|

</details>
