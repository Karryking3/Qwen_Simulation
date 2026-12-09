
# A3_single-P1 分层耗时


满载 · A3_single · 每副本 BS 2 · 1 个采样步 · 平均时延 1979.465 ms


[索引](README.md) · [逐次调用与完整 shape](A3_single-P1.zip) · [部署校准](../部署校准.md)


原仿真边界点。A3 双 die 和 950 的部署配置另见校准表，不能将本页算子耗时直接用于校准后的 BS。


## 循环与各层耗时（ms）

|循环|层号|GDN ①|GDN ②|GDN ③|QSA ④|合计|
|---|---|---:|---:|---:|---:|---:|
|1|1–4|49.6473|70.3632|49.6473|46.0846|215.7424|
|2|5–8|49.6473|49.6473|49.6473|46.0846|195.0265|
|3|9–12|49.6473|49.6473|49.6473|46.0846|195.0265|
|4|13–16|49.6473|49.6473|49.6473|46.0846|195.0265|
|5|17–20|49.6473|49.6473|49.6473|46.0846|195.0265|
|6|21–24|49.6473|49.6473|49.6473|46.0846|195.0265|
|7|25–28|49.6473|49.6473|49.6473|46.0846|195.0265|
|8|29–32|49.6473|49.6473|49.6473|46.0846|195.0265|
|9|33–36|49.6473|49.6473|49.6473|46.0846|195.0265|
|10|37–40|49.6473|49.6473|49.6473|46.0846|195.0265|

未标层事件（含输入输出） 7.2809 ms，附加层 0.0000 ms。


## 全程 Top 15

|算子|次数|合计 ms|占比|MFU|MBU|
|---|---:|---:|---:|---:|---:|
| tensor_cast.grouped_rmsnorm.default | 84 | 256.51696 | 12.9668% | — | 59.9607% |
| tensor_cast.linear_attn_chunk_gated_delta_rule.default | 30 | 215.926721 | 10.9150% | 26.3879% | 59.6249% |
| aten.mm.default | 31 | 137.743748 | 6.9629% | 69.9212% | 9.0144% |
| aten.add.Tensor | 82 | 125.28607 | 6.3331% | — | 59.9215% |
| tensor_cast.hc_gated_stream_mean.default | 81 | 92.859144 | 4.6940% | — | 59.8953% |
| tensor_cast.grouped_matmul_quant_int4_swiglu.default | 40 | 88.978778 | 4.4978% | 65.7288% | 27.4917% |
| aten.mm.default | 40 | 88.966934 | 4.4972% | 69.8426% | 10.7194% |
| tensor_cast.dynamic_quantize_symmetric.default | 40 | 83.466411 | 4.2192% | — | 43.9038% |
| tensor_cast.unpermute_tokens.default | 40 | 81.539681 | 4.1218% | — | 59.9411% |
| aten.mul.Tensor | 40 | 81.480077 | 4.1188% | — | 59.9411% |
| aten.mm.default | 30 | 66.7252 | 3.3729% | 69.8426% | 10.7194% |
| tensor_cast.grouped_matmul_quant_int4.default | 40 | 51.181839 | 2.5872% | 57.1342% | 59.7655% |
| aten.mul.Tensor | 80 | 51.042498 | 2.5802% | — | 59.8119% |
| tensor_cast.init_routing_v2.default | 40 | 45.93584 | 2.3220% | — | 59.8955% |
| aten.sum.dim_IntList | 40 | 45.856367 | 2.3180% | — | 59.8953% |

## 各层调用


展开查看按首次调用排序的算子汇总。利用率按耗时加权，缺失项显示 —。完全相同的层合并。


<details><summary>层 未标层</summary>

|算子|次数|合计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|aten.embedding.default|1|256.562|—|59.53|
|aten.unsqueeze.default|1|0.000|—|—|
|aten.expand.default|2|0.000|—|—|
|aten.slice.Tensor|1|0.000|—|—|
|aten.arange.start|1|2.248|—|6.63|
|aten.detach.default|1|0.000|—|—|
|aten.add.Tensor|2|4.993|—|11.94|
|aten.select.int|1|0.000|—|—|
|aten.view.default|6|0.000|—|—|
|aten.index_select.default|3|22.407|—|43.93|
|aten.repeat.default|1|637.783|—|59.81|
|tensor_cast.grouped_rmsnorm.default|1|3053.773|—|59.96|
|aten.t.default|3|0.000|—|—|
|aten.mm.default|3|2089.144|37.45|58.06|
|aten._unsafe_view.default|3|0.000|—|—|
|aten.div.Tensor|1|33.789|—|56.45|
|aten.silu.default|1|33.789|—|56.45|
|tensor_cast.hc_gated_stream_mean.default|1|1146.409|—|59.90|

</details>


<details><summary>层 1、3、5、6、7、9、10、11、13、14、15、17、18、19、21、22、23、25、26、27、29、30、31、33、34、35、37、38、39</summary>

|算子|次数|合计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|tensor_cast.grouped_rmsnorm.default|2|6107.547|—|59.96|
|aten.t.default|16|0.000|—|—|
|aten.view.default|24|0.000|—|—|
|aten.mm.default|16|13555.732|62.58|24.82|
|aten._unsafe_view.default|14|0.000|—|—|
|aten.div.Tensor|4|72.572|—|53.39|
|aten.silu.default|3|133.157|—|57.30|
|tensor_cast.hc_gated_stream_mean.default|2|2292.818|—|59.90|
|aten.sigmoid.default|3|7.118|—|9.42|
|aten.mul.Tensor|7|3671.800|—|59.77|
|aten.transpose.int|2|0.000|—|—|
|tensor_cast.linear_attn_causal_conv.default|1|1019.315|—|59.88|
|aten.split_with_sizes.default|1|0.000|—|—|
|tensor_cast.linear_attn_fused_gdn_gating.default|1|774.874|—|59.85|
|tensor_cast.linear_attn_chunk_gated_delta_rule.default|1|7197.557|26.39|59.62|
|tensor_cast.linear_attn_gated_rmsnorm.default|1|764.940|—|59.84|
|aten.unsqueeze.default|5|0.000|—|—|
|aten.add.Tensor|3|3439.228|—|59.90|
|aten._to_copy.default|2|53.174|—|55.49|
|aten._softmax.default|1|65.578|—|58.17|
|aten.topk.default|1|36.769|—|56.74|
|aten.sum.dim_IntList|2|1149.527|—|59.79|
|aten.div_.Tensor|1|4.111|—|30.81|
|tensor_cast.init_routing_v2.default|1|1148.396|—|59.90|
|tensor_cast.dynamic_quantize_symmetric.default|2|2610.570|—|43.88|
|tensor_cast.grouped_matmul_quant_int4_swiglu.default|1|2224.469|65.73|27.49|
|tensor_cast.grouped_matmul_quant_int4.default|1|1279.546|57.13|59.77|
|tensor_cast.unpermute_tokens.default|1|2038.492|—|59.94|

</details>


<details><summary>层 2</summary>

|算子|次数|合计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|tensor_cast.qwen4_ngram_hash.default|1|6.222|—|40.71|
|aten.embedding.default|1|260.287|—|59.54|
|aten.view.default|29|0.000|—|—|
|aten.t.default|18|0.000|—|—|
|aten.mm.default|18|19113.666|64.70|20.52|
|aten._unsafe_view.default|16|0.000|—|—|
|tensor_cast.grouped_rmsnorm.default|5|15268.867|—|59.96|
|tensor_cast.qwen4_ple_gate.default|1|1655.035|—|59.93|
|tensor_cast.qwen4_ple_short_conv.default|1|1019.315|—|59.88|
|aten.add.Tensor|5|6494.985|—|59.91|
|aten.div.Tensor|4|72.572|—|53.39|
|aten.silu.default|3|133.157|—|57.30|
|tensor_cast.hc_gated_stream_mean.default|2|2292.818|—|59.90|
|aten.sigmoid.default|3|7.118|—|9.42|
|aten.mul.Tensor|7|3671.800|—|59.77|
|aten.transpose.int|2|0.000|—|—|
|tensor_cast.linear_attn_causal_conv.default|1|1019.315|—|59.88|
|aten.split_with_sizes.default|1|0.000|—|—|
|tensor_cast.linear_attn_fused_gdn_gating.default|1|774.874|—|59.85|
|tensor_cast.linear_attn_chunk_gated_delta_rule.default|1|7197.557|26.39|59.62|
|tensor_cast.linear_attn_gated_rmsnorm.default|1|764.940|—|59.84|
|aten.unsqueeze.default|5|0.000|—|—|
|aten._to_copy.default|2|53.174|—|55.49|
|aten._softmax.default|1|65.578|—|58.17|
|aten.topk.default|1|36.769|—|56.74|
|aten.sum.dim_IntList|2|1149.527|—|59.79|
|aten.div_.Tensor|1|4.111|—|30.81|
|tensor_cast.init_routing_v2.default|1|1148.396|—|59.90|
|tensor_cast.dynamic_quantize_symmetric.default|2|2610.570|—|43.88|
|tensor_cast.grouped_matmul_quant_int4_swiglu.default|1|2224.469|65.73|27.49|
|tensor_cast.grouped_matmul_quant_int4.default|1|1279.546|57.13|59.77|
|tensor_cast.unpermute_tokens.default|1|2038.492|—|59.94|

</details>


<details><summary>层 4、8、12、16、20、24、28、32、36、40</summary>

|算子|次数|合计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|tensor_cast.grouped_rmsnorm.default|2|6107.547|—|59.96|
|aten.t.default|12|0.000|—|—|
|aten.view.default|44|0.000|—|—|
|aten.mm.default|12|6619.677|57.39|38.82|
|aten._unsafe_view.default|12|0.000|—|—|
|aten.div.Tensor|4|72.572|—|53.39|
|aten.silu.default|3|133.157|—|57.30|
|tensor_cast.hc_gated_stream_mean.default|2|2292.818|—|59.90|
|aten.sigmoid.default|4|517.744|—|59.07|
|aten.mul.Tensor|8|4436.740|—|59.78|
|aten.transpose.int|4|0.000|—|—|
|tensor_cast.dynamic_quantize_symmetric.default|6|3381.510|—|47.42|
|tensor_cast.static_quant_linear.default|4|2533.013|69.45|20.97|
|aten.split.Tensor|1|0.000|—|—|
|aten.clone.default|1|510.626|—|59.76|
|aten.cat.default|2|35.789|—|53.29|
|tensor_cast.qsa_qk_norm_rope.default|1|582.153|—|59.79|
|tensor_cast.reshape_and_cache.default|1|129.405|—|59.07|
|aten.slice.Tensor|2|0.000|—|—|
|tensor_cast.qsa_indexer_q_norm_rope.default|1|73.526|—|58.37|
|tensor_cast.qsa_indexer_k_pool_cache.default|1|12.182|—|50.15|
|tensor_cast.qsa_indexer.default|1|2645.488|6.91|59.89|
|aten.select.int|2|0.000|—|—|
|tensor_cast.qsa_sparse_attention.default|1|4561.405|63.90|20.49|
|aten.unsqueeze.default|5|0.000|—|—|
|aten.add.Tensor|3|3439.228|—|59.90|
|aten._to_copy.default|2|53.174|—|55.49|
|aten._softmax.default|1|65.578|—|58.17|
|aten.topk.default|1|36.769|—|56.74|
|aten.sum.dim_IntList|2|1149.527|—|59.79|
|aten.div_.Tensor|1|4.111|—|30.81|
|tensor_cast.init_routing_v2.default|1|1148.396|—|59.90|
|tensor_cast.grouped_matmul_quant_int4_swiglu.default|1|2224.469|65.73|27.49|
|tensor_cast.grouped_matmul_quant_int4.default|1|1279.546|57.13|59.77|
|tensor_cast.unpermute_tokens.default|1|2038.492|—|59.94|

</details>
