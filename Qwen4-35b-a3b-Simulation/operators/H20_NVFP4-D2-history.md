
# H20_NVFP4-D2 分层耗时


MTP3 · TP1 · 每副本 BS 55 · 展示中间步 · 平均 TPOT 15.766 ms


[索引](README.md) · [逐次调用与完整 shape](H20_NVFP4-D2.zip) · [部署校准](../部署校准.md)


[最新部署仿真](../decode.md)。表中为中间步，时延来自三点回放。NVFP4 页按流量近似，附件 shape 与 dtype 来自底层 BF16 图。


## 循环与各层耗时（ms）

|循环|层号|GDN ①|GDN ②|GDN ③|QSA ④|合计|
|---|---|---:|---:|---:|---:|---:|
|1|1–4|0.7241|0.8636|0.7241|1.2913|3.6031|
|2|5–8|0.7241|0.7241|0.7241|1.2913|3.4636|
|3|9–12|0.7241|0.7241|0.7241|1.2913|3.4636|
|4|13–16|0.7241|0.7241|0.7241|1.2913|3.4636|
|5|17–20|0.7241|0.7241|0.7241|1.2913|3.4636|
|6|21–24|0.7241|0.7241|0.7241|1.2913|3.4636|
|7|25–28|0.7241|0.7241|0.7241|1.2913|3.4636|
|8|29–32|0.7241|0.7241|0.7241|1.2913|3.4636|
|9|33–36|0.7241|0.7241|0.7241|1.2913|3.4636|
|10|37–40|0.7241|0.7241|0.7241|1.2913|3.4636|

未标层事件（含输入输出） 3.5272 ms，附加层 4.3818 ms。


## 全程 Top 15

|算子|次数|合计 ms|占比|MFU|MBU|
|---|---:|---:|---:|---:|---:|
| tensor_cast.grouped_matmul_fp8_swiglu.default | 43 | 7.516041 | 17.6082% | 14.2679% | 77.7116% |
| tensor_cast.qsa_sparse_attention.default | 13 | 6.853304 | 16.0556% | 85.4555% | 3.1524% |
| tensor_cast.grouped_matmul_fp8.default | 43 | 3.959356 | 9.2758% | 13.5424% | 75.6559% |
| aten.mm.default | 44 | 2.963302 | 6.9423% | 74.0607% | 14.1282% |
| tensor_cast.linear_attn_chunk_gated_delta_rule.default | 30 | 2.164836 | 5.0717% | 27.6482% | 20.7440% |
| aten.mm.default | 1 | 1.894917 | 4.4393% | 79.7889% | 14.8724% |
| aten.mm.default | 46 | 1.663999 | 3.8983% | 68.9423% | 13.4632% |
| aten.mm.default | 3 | 1.432437 | 3.3558% | 79.1623% | 54.6966% |
| tensor_cast.qsa_indexer.default | 10 | 1.192566 | 2.7939% | 41.9889% | 63.8874% |
| aten.mm.default | 90 | 1.151412 | 2.6975% | 48.7341% | 15.4599% |
| aten.mm.default | 90 | 1.151412 | 2.6975% | 48.7341% | 15.4599% |
| aten.mm.default | 30 | 1.085216 | 2.5424% | 68.9423% | 13.4632% |
| aten.mm.default | 112 | 0.996434 | 2.3344% | 35.0397% | 9.0582% |
| tensor_cast.grouped_rmsnorm.default | 90 | 0.788717 | 1.8478% | — | 61.7425% |
| aten.mm.default | 86 | 0.528679 | 1.2386% | 1.5847% | 14.9322% |

## 各层调用


展开查看按首次调用排序的算子汇总。利用率按耗时加权，缺失项显示 —。完全相同的层合并。


<details><summary>层 未标层</summary>

|算子|次数|合计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|aten.embedding.default|4|10.255|—|17.59|
|aten.unsqueeze.default|2|0.000|—|—|
|aten.expand.default|3|0.000|—|—|
|aten.slice.Tensor|10|0.000|—|—|
|aten.arange.start|1|2.001|—|0.02|
|aten.detach.default|2|0.000|—|—|
|aten.add.Tensor|2|4.002|—|0.04|
|aten.select.int|19|0.000|—|—|
|aten.view.default|17|0.000|—|—|
|aten.index_select.default|6|13.023|—|6.28|
|aten.repeat.default|1|3.408|—|33.05|
|tensor_cast.grouped_rmsnorm.default|1|8.764|—|61.74|
|aten.t.default|6|0.000|—|—|
|aten.mm.default|6|3352.941|79.28|31.89|
|aten._unsafe_view.default|2|0.000|—|—|
|aten.div.Tensor|1|2.070|—|2.72|
|aten.silu.default|1|2.070|—|2.72|
|tensor_cast.hc_gated_stream_mean.default|1|4.534|—|44.71|
|aten._to_copy.default|7|14.057|—|0.33|
|aten.argmax.default|5|69.753|—|68.53|
|aten.cat.default|3|6.072|—|0.94|
|aten.empty.memory_format|1|2.001|—|0.02|
|aten.copy_.default|8|16.036|—|0.18|
|aten.mul.Tensor|3|6.133|—|1.73|
|aten.cos.default|1|2.053|—|2.06|
|aten.sin.default|1|2.053|—|2.06|
|tensor_cast.shift_and_update_input_ids.default|3|6.005|—|0.06|

</details>


<details><summary>层 1、3、5、6、7、9、10、11、13、14、15、17、18、19、21、22、23、25、26、27、29、30、31、33、34、35、37、38、39</summary>

|算子|次数|合计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|tensor_cast.grouped_rmsnorm.default|2|17.527|—|61.74|
|aten.t.default|16|0.000|—|—|
|aten.view.default|24|0.000|—|—|
|aten.mm.default|16|252.740|53.89|12.93|
|aten._unsafe_view.default|14|0.000|—|—|
|aten.div.Tensor|4|8.143|—|1.40|
|aten.silu.default|3|6.282|—|3.59|
|tensor_cast.hc_gated_stream_mean.default|2|9.069|—|44.71|
|aten.sigmoid.default|3|6.002|—|0.03|
|aten.mul.Tensor|7|22.101|—|29.32|
|aten.transpose.int|2|0.000|—|—|
|tensor_cast.linear_attn_causal_conv.default|1|4.273|—|42.56|
|aten.split_with_sizes.default|1|0.000|—|—|
|tensor_cast.linear_attn_fused_gdn_gating.default|1|3.712|—|36.89|
|tensor_cast.linear_attn_chunk_gated_delta_rule.default|1|72.161|27.65|20.74|
|tensor_cast.linear_attn_gated_rmsnorm.default|1|3.690|—|36.64|
|aten.unsqueeze.default|5|0.000|—|—|
|aten.add.Tensor|3|13.603|—|44.71|
|aten._to_copy.default|2|4.109|—|2.12|
|aten._softmax.default|1|2.141|—|5.26|
|aten.topk.default|1|2.077|—|2.97|
|aten.sum.dim_IntList|2|6.537|—|31.05|
|aten.div_.Tensor|1|2.005|—|0.19|
|tensor_cast.init_routing_v2.default|1|4.539|—|44.75|
|tensor_cast.dynamic_quantize_symmetric.default|2|10.020|—|33.76|
|tensor_cast.grouped_matmul_fp8_swiglu.default|1|174.792|14.27|77.71|
|tensor_cast.grouped_matmul_fp8.default|1|92.078|13.54|75.66|
|tensor_cast.unpermute_tokens.default|1|6.510|—|55.42|

</details>


<details><summary>层 2</summary>

|算子|次数|合计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|tensor_cast.qwen4_ngram_hash.default|1|2.009|—|0.38|
|aten.embedding.default|1|2.572|—|17.79|
|aten.view.default|29|0.000|—|—|
|aten.t.default|18|0.000|—|—|
|aten.mm.default|18|340.674|58.28|13.14|
|aten._unsafe_view.default|16|0.000|—|—|
|tensor_cast.grouped_rmsnorm.default|5|43.818|—|61.74|
|tensor_cast.qwen4_ple_gate.default|1|5.661|—|51.74|
|tensor_cast.qwen4_ple_short_conv.default|1|4.273|—|42.56|
|aten.add.Tensor|5|24.362|—|47.16|
|aten.div.Tensor|4|8.143|—|1.40|
|aten.silu.default|3|6.282|—|3.59|
|tensor_cast.hc_gated_stream_mean.default|2|9.069|—|44.71|
|aten.sigmoid.default|3|6.002|—|0.03|
|aten.mul.Tensor|7|22.101|—|29.32|
|aten.transpose.int|2|0.000|—|—|
|tensor_cast.linear_attn_causal_conv.default|1|4.273|—|42.56|
|aten.split_with_sizes.default|1|0.000|—|—|
|tensor_cast.linear_attn_fused_gdn_gating.default|1|3.712|—|36.89|
|tensor_cast.linear_attn_chunk_gated_delta_rule.default|1|72.161|27.65|20.74|
|tensor_cast.linear_attn_gated_rmsnorm.default|1|3.690|—|36.64|
|aten.unsqueeze.default|5|0.000|—|—|
|aten._to_copy.default|2|4.109|—|2.12|
|aten._softmax.default|1|2.141|—|5.26|
|aten.topk.default|1|2.077|—|2.97|
|aten.sum.dim_IntList|2|6.537|—|31.05|
|aten.div_.Tensor|1|2.005|—|0.19|
|tensor_cast.init_routing_v2.default|1|4.539|—|44.75|
|tensor_cast.dynamic_quantize_symmetric.default|2|10.020|—|33.76|
|tensor_cast.grouped_matmul_fp8_swiglu.default|1|174.792|14.27|77.71|
|tensor_cast.grouped_matmul_fp8.default|1|92.078|13.54|75.66|
|tensor_cast.unpermute_tokens.default|1|6.510|—|55.42|

</details>


<details><summary>层 4、8、12、16、20、24、28、32、36、40</summary>

|算子|次数|合计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|tensor_cast.grouped_rmsnorm.default|2|17.527|—|61.74|
|aten.t.default|16|0.000|—|—|
|aten.view.default|40|0.000|—|—|
|aten.mm.default|16|233.576|51.80|12.78|
|aten._unsafe_view.default|16|0.000|—|—|
|aten.div.Tensor|4|8.143|—|1.40|
|aten.silu.default|3|6.282|—|3.59|
|tensor_cast.hc_gated_stream_mean.default|2|9.069|—|44.71|
|aten.sigmoid.default|4|9.129|—|9.89|
|aten.mul.Tensor|8|25.790|—|30.37|
|aten.split.Tensor|1|0.000|—|—|
|aten.clone.default|1|3.126|—|28.82|
|aten.cat.default|2|4.070|—|1.38|
|tensor_cast.qsa_qk_norm_rope.default|1|3.285|—|31.30|
|tensor_cast.reshape_and_cache.default|1|2.282|—|9.89|
|aten.slice.Tensor|2|0.000|—|—|
|tensor_cast.qsa_indexer_q_norm_rope.default|1|2.158|—|5.87|
|tensor_cast.qsa_indexer_k_pool_cache.default|1|2.023|—|0.89|
|tensor_cast.qsa_indexer.default|1|119.257|41.99|63.89|
|aten.select.int|2|0.000|—|—|
|tensor_cast.qsa_sparse_attention.default|1|527.177|85.46|3.15|
|aten.unsqueeze.default|5|0.000|—|—|
|aten.add.Tensor|3|13.603|—|44.71|
|aten._to_copy.default|2|4.109|—|2.12|
|aten._softmax.default|1|2.141|—|5.26|
|aten.topk.default|1|2.077|—|2.97|
|aten.sum.dim_IntList|2|6.537|—|31.05|
|aten.div_.Tensor|1|2.005|—|0.19|
|tensor_cast.init_routing_v2.default|1|4.539|—|44.75|
|tensor_cast.dynamic_quantize_symmetric.default|2|10.020|—|33.76|
|tensor_cast.grouped_matmul_fp8_swiglu.default|1|174.792|14.27|77.71|
|tensor_cast.grouped_matmul_fp8.default|1|92.078|13.54|75.66|
|tensor_cast.unpermute_tokens.default|1|6.510|—|55.42|

</details>


<details><summary>层 41、42、43</summary>

|算子|次数|合计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|aten._to_copy.default|9|28.262|—|29.05|
|aten.pow.Tensor_Scalar|3|12.758|—|42.38|
|aten.mean.dim|4|12.789|—|29.96|
|aten.add_.Scalar|2|4.001|—|0.02|
|aten.rsqrt.default|3|6.003|—|0.04|
|aten.mul.Tensor|15|56.701|—|37.67|
|aten.cat.default|3|7.197|—|13.30|
|aten.t.default|19|0.000|—|—|
|aten.view.default|47|0.000|—|—|
|aten.mm.default|19|295.337|53.64|13.10|
|aten._unsafe_view.default|19|0.000|—|—|
|aten.repeat.default|1|3.408|—|33.05|
|tensor_cast.grouped_rmsnorm.default|2|17.527|—|61.74|
|aten.div.Tensor|5|10.213|—|1.67|
|aten.silu.default|4|8.352|—|3.37|
|tensor_cast.hc_gated_stream_mean.default|2|9.069|—|44.71|
|aten.sigmoid.default|5|13.382|—|20.22|
|aten.split.Tensor|1|0.000|—|—|
|aten.clone.default|1|3.126|—|28.82|
|tensor_cast.qsa_qk_norm_rope.default|1|3.285|—|31.30|
|tensor_cast.reshape_and_cache.default|1|2.282|—|9.89|
|aten.slice.Tensor|2|0.000|—|—|
|tensor_cast.qsa_indexer_q_norm_rope.default|1|2.158|—|5.87|
|tensor_cast.qsa_indexer.default|1|119.257|41.99|63.89|
|aten.select.int|2|0.000|—|—|
|tensor_cast.qsa_sparse_attention.default|1|527.177|85.46|3.15|
|aten.unsqueeze.default|5|0.000|—|—|
|aten.add.Tensor|5|17.626|—|34.61|
|aten._softmax.default|1|2.141|—|5.26|
|aten.topk.default|1|2.077|—|2.97|
|aten.sum.dim_IntList|2|6.537|—|31.05|
|aten.div_.Tensor|1|2.005|—|0.19|
|tensor_cast.init_routing_v2.default|1|4.539|—|44.75|
|tensor_cast.dynamic_quantize_symmetric.default|2|10.020|—|33.76|
|tensor_cast.grouped_matmul_fp8_swiglu.default|1|174.792|14.27|77.71|
|tensor_cast.grouped_matmul_fp8.default|1|92.078|13.54|75.66|
|tensor_cast.unpermute_tokens.default|1|6.510|—|55.42|

</details>
