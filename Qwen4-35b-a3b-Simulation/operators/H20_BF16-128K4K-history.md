
# H20_BF16-128K4K 分层耗时


MTP3 · TP1 · 每副本 BS 16 · 展示中间步 · 平均 TPOT 10.193 ms


[索引](README.md) · [逐次调用与完整 shape](H20_BF16-128K4K.zip) · [部署校准](../部署校准.md)


[最新部署仿真](../decode.md)。表中为中间步，时延来自三点回放。NVFP4 页按流量近似，附件 shape 与 dtype 来自底层 BF16 图。


## 循环与各层耗时（ms）

|循环|层号|GDN ①|GDN ②|GDN ③|QSA ④|合计|
|---|---|---:|---:|---:|---:|---:|
|1|1–4|0.5384|0.5989|0.5384|0.7249|2.4006|
|2|5–8|0.5384|0.5384|0.5384|0.7249|2.3402|
|3|9–12|0.5384|0.5384|0.5384|0.7249|2.3402|
|4|13–16|0.5384|0.5384|0.5384|0.7249|2.3402|
|5|17–20|0.5384|0.5384|0.5384|0.7249|2.3402|
|6|21–24|0.5384|0.5384|0.5384|0.7249|2.3402|
|7|25–28|0.5384|0.5384|0.5384|0.7249|2.3402|
|8|29–32|0.5384|0.5384|0.5384|0.7249|2.3402|
|9|33–36|0.5384|0.5384|0.5384|0.7249|2.3402|
|10|37–40|0.5384|0.5384|0.5384|0.7249|2.3402|

未标层事件（含输入输出） 1.6670 ms，附加层 2.4906 ms。


## 全程 Top 15

|算子|次数|合计 ms|占比|MFU|MBU|
|---|---:|---:|---:|---:|---:|
| tensor_cast.grouped_matmul_fp8_swiglu.default | 43 | 7.464456 | 27.0259% | 4.1793% | 77.6957% |
| tensor_cast.grouped_matmul_fp8.default | 43 | 3.882012 | 14.0553% | 4.0181% | 75.5693% |
| tensor_cast.qsa_sparse_attention.default | 13 | 2.221402 | 8.0428% | 77.4917% | 10.0104% |
| tensor_cast.linear_attn_chunk_gated_delta_rule.default | 30 | 1.55396 | 5.6263% | 9.6292% | 8.1270% |
| aten.mm.default | 44 | 1.018051 | 3.6860% | 62.7121% | 37.6716% |
| aten.mm.default | 3 | 0.97606 | 3.5339% | 33.7967% | 78.7706% |
| aten.mm.default | 112 | 0.686963 | 2.4872% | 14.7854% | 9.8834% |
| aten.mm.default | 90 | 0.654047 | 2.3681% | 24.9581% | 18.1489% |
| aten.mm.default | 90 | 0.654047 | 2.3681% | 24.9581% | 18.1489% |
| aten.mm.default | 46 | 0.647163 | 2.3431% | 51.5682% | 31.2104% |
| tensor_cast.qsa_indexer.default | 10 | 0.610152 | 2.2091% | 24.1533% | 73.4443% |
| aten.mm.default | 1 | 0.554794 | 2.0087% | 79.2790% | 47.2773% |
| aten.mm.default | 86 | 0.459956 | 1.6653% | 0.5299% | 5.2102% |
| aten.mm.default | 30 | 0.422063 | 1.5281% | 51.5682% | 31.2104% |
| tensor_cast.grouped_rmsnorm.default | 90 | 0.357408 | 1.2940% | — | 39.7099% |

## 各层调用


展开查看按首次调用排序的算子汇总。利用率按耗时加权，缺失项显示 —。完全相同的层合并。


<details><summary>层 未标层</summary>

|算子|次数|合计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|aten.embedding.default|4|8.656|—|6.06|
|aten.unsqueeze.default|2|0.000|—|—|
|aten.expand.default|3|0.000|—|—|
|aten.slice.Tensor|10|0.000|—|—|
|aten.arange.start|1|2.000|—|0.01|
|aten.detach.default|2|0.000|—|—|
|aten.add.Tensor|2|4.001|—|0.01|
|aten.select.int|19|0.000|—|—|
|aten.view.default|17|0.000|—|—|
|aten.index_select.default|6|12.298|—|1.94|
|aten.repeat.default|1|2.410|—|13.60|
|tensor_cast.grouped_rmsnorm.default|1|3.971|—|39.71|
|aten.t.default|6|0.000|—|—|
|aten.mm.default|6|1545.388|50.04|66.89|
|aten._unsafe_view.default|2|0.000|—|—|
|aten.div.Tensor|1|2.020|—|0.81|
|aten.silu.default|1|2.020|—|0.81|
|tensor_cast.hc_gated_stream_mean.default|1|2.737|—|21.55|
|aten._to_copy.default|7|14.017|—|0.09|
|aten.argmax.default|5|27.383|—|50.78|
|aten.cat.default|3|6.021|—|0.28|
|aten.empty.memory_format|1|2.000|—|0.01|
|aten.copy_.default|8|16.011|—|0.05|
|aten.mul.Tensor|3|6.039|—|0.51|
|aten.cos.default|1|2.015|—|0.61|
|aten.sin.default|1|2.015|—|0.61|
|tensor_cast.shift_and_update_input_ids.default|3|6.001|—|0.02|

</details>


<details><summary>层 1、3、5、6、7、9、10、11、13、14、15、17、18、19、21、22、23、25、26、27、29、30、31、33、34、35、37、38、39</summary>

|算子|次数|合计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|tensor_cast.grouped_rmsnorm.default|2|7.942|—|39.71|
|aten.t.default|16|0.000|—|—|
|aten.view.default|24|0.000|—|—|
|aten.mm.default|16|130.340|30.40|19.76|
|aten._unsafe_view.default|14|0.000|—|—|
|aten.div.Tensor|4|8.042|—|0.41|
|aten.silu.default|3|6.082|—|1.08|
|tensor_cast.hc_gated_stream_mean.default|2|5.475|—|21.55|
|aten.sigmoid.default|3|6.001|—|0.01|
|aten.mul.Tensor|7|16.357|—|11.53|
|aten.transpose.int|2|0.000|—|—|
|tensor_cast.linear_attn_causal_conv.default|1|2.676|—|20.21|
|aten.split_with_sizes.default|1|0.000|—|—|
|tensor_cast.linear_attn_fused_gdn_gating.default|1|2.498|—|15.95|
|tensor_cast.linear_attn_chunk_gated_delta_rule.default|1|51.799|9.63|8.13|
|tensor_cast.linear_attn_gated_rmsnorm.default|1|2.492|—|15.78|
|aten.unsqueeze.default|5|0.000|—|—|
|aten.add.Tensor|3|8.212|—|21.55|
|aten._to_copy.default|2|4.032|—|0.63|
|aten._softmax.default|1|2.041|—|1.61|
|aten.topk.default|1|2.022|—|0.89|
|aten.sum.dim_IntList|2|4.738|—|12.46|
|aten.div_.Tensor|1|2.001|—|0.05|
|tensor_cast.init_routing_v2.default|1|2.739|—|21.58|
|tensor_cast.dynamic_quantize_symmetric.default|2|5.751|—|17.11|
|tensor_cast.grouped_matmul_fp8_swiglu.default|1|173.592|4.18|77.70|
|tensor_cast.grouped_matmul_fp8.default|1|90.279|4.02|75.57|
|tensor_cast.unpermute_tokens.default|1|3.312|—|31.69|

</details>


<details><summary>层 2</summary>

|算子|次数|合计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|tensor_cast.qwen4_ngram_hash.default|1|2.003|—|0.11|
|aten.embedding.default|1|2.166|—|6.14|
|aten.view.default|29|0.000|—|—|
|aten.t.default|18|0.000|—|—|
|aten.mm.default|18|163.012|35.43|22.51|
|aten._unsafe_view.default|16|0.000|—|—|
|tensor_cast.grouped_rmsnorm.default|5|19.856|—|39.71|
|tensor_cast.qwen4_ple_gate.default|1|3.065|—|27.80|
|tensor_cast.qwen4_ple_short_conv.default|1|2.676|—|20.21|
|aten.add.Tensor|5|14.178|—|23.57|
|aten.div.Tensor|4|8.042|—|0.41|
|aten.silu.default|3|6.082|—|1.08|
|tensor_cast.hc_gated_stream_mean.default|2|5.475|—|21.55|
|aten.sigmoid.default|3|6.001|—|0.01|
|aten.mul.Tensor|7|16.357|—|11.53|
|aten.transpose.int|2|0.000|—|—|
|tensor_cast.linear_attn_causal_conv.default|1|2.676|—|20.21|
|aten.split_with_sizes.default|1|0.000|—|—|
|tensor_cast.linear_attn_fused_gdn_gating.default|1|2.498|—|15.95|
|tensor_cast.linear_attn_chunk_gated_delta_rule.default|1|51.799|9.63|8.13|
|tensor_cast.linear_attn_gated_rmsnorm.default|1|2.492|—|15.78|
|aten.unsqueeze.default|5|0.000|—|—|
|aten._to_copy.default|2|4.032|—|0.63|
|aten._softmax.default|1|2.041|—|1.61|
|aten.topk.default|1|2.022|—|0.89|
|aten.sum.dim_IntList|2|4.738|—|12.46|
|aten.div_.Tensor|1|2.001|—|0.05|
|tensor_cast.init_routing_v2.default|1|2.739|—|21.58|
|tensor_cast.dynamic_quantize_symmetric.default|2|5.751|—|17.11|
|tensor_cast.grouped_matmul_fp8_swiglu.default|1|173.592|4.18|77.70|
|tensor_cast.grouped_matmul_fp8.default|1|90.279|4.02|75.57|
|tensor_cast.unpermute_tokens.default|1|3.312|—|31.69|

</details>


<details><summary>层 4、8、12、16、20、24、28、32、36、40</summary>

|算子|次数|合计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|tensor_cast.grouped_rmsnorm.default|2|7.942|—|39.71|
|aten.t.default|16|0.000|—|—|
|aten.view.default|40|0.000|—|—|
|aten.mm.default|16|124.707|28.23|18.54|
|aten._unsafe_view.default|16|0.000|—|—|
|aten.div.Tensor|4|8.042|—|0.41|
|aten.silu.default|3|6.082|—|1.08|
|tensor_cast.hc_gated_stream_mean.default|2|5.475|—|21.55|
|aten.sigmoid.default|4|8.328|—|3.15|
|aten.mul.Tensor|8|18.848|—|12.09|
|aten.split.Tensor|1|0.000|—|—|
|aten.clone.default|1|2.328|—|11.26|
|aten.cat.default|2|4.020|—|0.41|
|tensor_cast.qsa_qk_norm_rope.default|1|2.374|—|12.61|
|tensor_cast.reshape_and_cache.default|1|2.082|—|3.15|
|aten.slice.Tensor|2|0.000|—|—|
|tensor_cast.qsa_indexer_q_norm_rope.default|1|2.046|—|1.80|
|tensor_cast.qsa_indexer_k_pool_cache.default|1|2.007|—|0.26|
|tensor_cast.qsa_indexer.default|1|61.015|24.15|73.44|
|aten.select.int|2|0.000|—|—|
|tensor_cast.qsa_sparse_attention.default|1|170.877|77.49|10.01|
|aten.unsqueeze.default|5|0.000|—|—|
|aten.add.Tensor|3|8.212|—|21.55|
|aten._to_copy.default|2|4.032|—|0.63|
|aten._softmax.default|1|2.041|—|1.61|
|aten.topk.default|1|2.022|—|0.89|
|aten.sum.dim_IntList|2|4.738|—|12.46|
|aten.div_.Tensor|1|2.001|—|0.05|
|tensor_cast.init_routing_v2.default|1|2.739|—|21.58|
|tensor_cast.dynamic_quantize_symmetric.default|2|5.751|—|17.11|
|tensor_cast.grouped_matmul_fp8_swiglu.default|1|173.592|4.18|77.70|
|tensor_cast.grouped_matmul_fp8.default|1|90.279|4.02|75.57|
|tensor_cast.unpermute_tokens.default|1|3.312|—|31.69|

</details>


<details><summary>层 41、42、43</summary>

|算子|次数|合计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|aten._to_copy.default|9|20.996|—|11.42|
|aten.pow.Tensor_Scalar|3|7.966|—|19.74|
|aten.mean.dim|4|9.393|—|11.87|
|aten.add_.Scalar|2|4.000|—|0.01|
|aten.rsqrt.default|3|6.001|—|0.01|
|aten.mul.Tensor|15|37.777|—|16.47|
|aten.cat.default|3|6.348|—|4.39|
|aten.t.default|19|0.000|—|—|
|aten.view.default|47|0.000|—|—|
|aten.mm.default|19|153.310|30.06|19.66|
|aten._unsafe_view.default|19|0.000|—|—|
|aten.repeat.default|1|2.410|—|13.60|
|tensor_cast.grouped_rmsnorm.default|2|7.942|—|39.71|
|aten.div.Tensor|5|10.062|—|0.49|
|aten.silu.default|4|8.102|—|1.01|
|tensor_cast.hc_gated_stream_mean.default|2|5.475|—|21.55|
|aten.sigmoid.default|5|10.984|—|7.17|
|aten.split.Tensor|1|0.000|—|—|
|aten.clone.default|1|2.328|—|11.26|
|tensor_cast.qsa_qk_norm_rope.default|1|2.374|—|12.61|
|tensor_cast.reshape_and_cache.default|1|2.082|—|3.15|
|aten.slice.Tensor|2|0.000|—|—|
|tensor_cast.qsa_indexer_q_norm_rope.default|1|2.046|—|1.80|
|tensor_cast.qsa_indexer.default|1|61.015|24.15|73.44|
|aten.select.int|2|0.000|—|—|
|tensor_cast.qsa_sparse_attention.default|1|170.877|77.49|10.01|
|aten.unsqueeze.default|5|0.000|—|—|
|aten.add.Tensor|5|12.233|—|14.60|
|aten._softmax.default|1|2.041|—|1.61|
|aten.topk.default|1|2.022|—|0.89|
|aten.sum.dim_IntList|2|4.738|—|12.46|
|aten.div_.Tensor|1|2.001|—|0.05|
|tensor_cast.init_routing_v2.default|1|2.739|—|21.58|
|tensor_cast.dynamic_quantize_symmetric.default|2|5.751|—|17.11|
|tensor_cast.grouped_matmul_fp8_swiglu.default|1|173.592|4.18|77.70|
|tensor_cast.grouped_matmul_fp8.default|1|90.279|4.02|75.57|
|tensor_cast.unpermute_tokens.default|1|3.312|—|31.69|

</details>
