
# A5_950DT-P1 分层耗时


满载 · A5_950DT · 每副本 BS 5 · 1 个采样步 · 平均时延 1866.223 ms


[索引](README.md) · [逐次调用与完整 shape](A5_950DT-P1.zip) · [部署校准](../部署校准.md)


原仿真边界点。A3 双 die 和 950 的部署配置另见校准表，不能将本页算子耗时直接用于校准后的 BS。


## 循环与各层耗时（ms）

|循环|层号|GDN ①|GDN ②|GDN ③|QSA ④|合计|
|---|---|---:|---:|---:|---:|---:|
|1|1–4|46.5530|66.7733|46.5530|44.1563|204.0356|
|2|5–8|46.5530|46.5530|46.5530|44.1563|183.8153|
|3|9–12|46.5530|46.5530|46.5530|44.1563|183.8153|
|4|13–16|46.5530|46.5530|46.5530|44.1563|183.8153|
|5|17–20|46.5530|46.5530|46.5530|44.1563|183.8153|
|6|21–24|46.5530|46.5530|46.5530|44.1563|183.8153|
|7|25–28|46.5530|46.5530|46.5530|44.1563|183.8153|
|8|29–32|46.5530|46.5530|46.5530|44.1563|183.8153|
|9|33–36|46.5530|46.5530|46.5530|44.1563|183.8153|
|10|37–40|46.5530|46.5530|46.5530|44.1563|183.8153|

未标层事件（含输入输出） 5.9721 ms，附加层 0.0000 ms。


## 全程 Top 15

|算子|次数|合计 ms|占比|MFU|MBU|
|---|---:|---:|---:|---:|---:|
| aten.mm.default | 31 | 219.322055 | 11.7640% | 89.9364% | 5.4997% |
| tensor_cast.grouped_rmsnorm.default | 84 | 192.429133 | 10.3215% | — | 79.9302% |
| tensor_cast.linear_attn_chunk_gated_delta_rule.default | 30 | 162.255719 | 8.7031% | 40.4408% | 79.3344% |
| aten.mm.default | 40 | 141.5981 | 7.5951% | 89.8729% | 6.5734% |
| aten.mm.default | 30 | 106.198575 | 5.6963% | 89.8729% | 6.5734% |
| aten.add.Tensor | 82 | 94.005553 | 5.0423% | — | 79.8604% |
| tensor_cast.grouped_matmul_mxfp4_swiglu_quant.default | 40 | 73.311461 | 3.9323% | 86.6926% | 14.5956% |
| aten.mm.default | 81 | 71.987788 | 3.8613% | 89.4937% | 35.5185% |
| aten.mm.default | 81 | 71.987788 | 3.8613% | 89.4937% | 35.5185% |
| tensor_cast.hc_gated_stream_mean.default | 81 | 69.684858 | 3.7378% | — | 79.8140% |
| tensor_cast.qsa_sparse_attention.default | 10 | 69.486943 | 3.7271% | 85.9083% | 13.4487% |
| tensor_cast.unpermute_tokens.default | 40 | 61.174761 | 3.2813% | — | 79.8954% |
| aten.mul.Tensor | 40 | 61.130057 | 3.2789% | — | 79.8953% |
| tensor_cast.dynamic_quantize_mxfp4.default | 40 | 38.70381 | 2.0760% | — | 79.8346% |
| aten.mul.Tensor | 80 | 38.321874 | 2.0555% | — | 79.6660% |

## 各层调用


展开查看按首次调用排序的算子汇总。利用率按耗时加权，缺失项显示 —。完全相同的层合并。


<details><summary>层 未标层</summary>

|算子|次数|合计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|aten.embedding.default|1|192.921|—|79.17|
|aten.unsqueeze.default|1|0.000|—|—|
|aten.expand.default|2|0.000|—|—|
|aten.slice.Tensor|1|0.000|—|—|
|aten.arange.start|1|2.186|—|6.82|
|aten.detach.default|1|0.000|—|—|
|aten.add.Tensor|2|4.745|—|12.56|
|aten.select.int|1|0.000|—|—|
|aten.view.default|6|0.000|—|—|
|aten.index_select.default|3|18.305|—|53.78|
|aten.repeat.default|1|478.837|—|79.67|
|tensor_cast.grouped_rmsnorm.default|1|2290.823|—|79.93|
|aten.t.default|3|0.000|—|—|
|aten.mm.default|3|2072.270|77.33|41.65|
|aten._unsafe_view.default|3|0.000|—|—|
|aten.div.Tensor|1|25.842|—|73.81|
|aten.silu.default|1|25.842|—|73.81|
|tensor_cast.hc_gated_stream_mean.default|1|860.307|—|79.81|

</details>


<details><summary>层 1、3、5、6、7、9、10、11、13、14、15、17、18、19、21、22、23、25、26、27、29、30、31、33、34、35、37、38、39</summary>

|算子|次数|合计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|tensor_cast.grouped_rmsnorm.default|2|4581.646|—|79.93|
|aten.t.default|16|0.000|—|—|
|aten.view.default|24|0.000|—|—|
|aten.mm.default|16|20353.858|85.36|16.37|
|aten._unsafe_view.default|14|0.000|—|—|
|aten.div.Tensor|4|56.429|—|68.66|
|aten.silu.default|3|101.367|—|75.26|
|tensor_cast.hc_gated_stream_mean.default|2|1720.614|—|79.81|
|aten.sigmoid.default|3|6.838|—|9.81|
|aten.mul.Tensor|7|2757.350|—|79.59|
|aten.transpose.int|2|0.000|—|—|
|tensor_cast.linear_attn_causal_conv.default|1|764.958|—|79.79|
|aten.split_with_sizes.default|1|0.000|—|—|
|tensor_cast.linear_attn_fused_gdn_gating.default|1|581.655|—|79.72|
|tensor_cast.linear_attn_chunk_gated_delta_rule.default|1|5408.524|40.44|79.33|
|tensor_cast.linear_attn_gated_rmsnorm.default|1|574.205|—|79.72|
|aten.unsqueeze.default|5|0.000|—|—|
|aten.add.Tensor|3|2580.921|—|79.81|
|aten._to_copy.default|2|40.880|—|72.17|
|aten._softmax.default|1|49.684|—|76.78|
|aten.topk.default|1|28.077|—|74.30|
|aten.sum.dim_IntList|2|863.145|—|79.63|
|aten.div_.Tensor|1|3.583|—|35.35|
|tensor_cast.init_routing_v2.default|1|861.797|—|79.81|
|tensor_cast.dynamic_quantize_mxfp4.default|1|967.595|—|79.83|
|tensor_cast.grouped_matmul_mxfp4_swiglu_quant.default|1|1832.787|86.69|14.60|
|tensor_cast.grouped_matmul_mxfp4.default|1|887.716|89.49|76.97|
|tensor_cast.unpermute_tokens.default|1|1529.369|—|79.90|

</details>


<details><summary>层 2</summary>

|算子|次数|合计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|tensor_cast.qwen4_ngram_hash.default|1|5.167|—|49.03|
|aten.embedding.default|1|195.715|—|79.18|
|aten.view.default|29|0.000|—|—|
|aten.t.default|18|0.000|—|—|
|aten.mm.default|18|29201.240|86.74|13.27|
|aten._unsafe_view.default|16|0.000|—|—|
|tensor_cast.grouped_rmsnorm.default|5|11454.115|—|79.93|
|tensor_cast.qwen4_ple_gate.default|1|1241.777|—|79.87|
|tensor_cast.qwen4_ple_short_conv.default|1|764.958|—|79.79|
|aten.add.Tensor|5|4873.739|—|79.84|
|aten.div.Tensor|4|56.429|—|68.66|
|aten.silu.default|3|101.367|—|75.26|
|tensor_cast.hc_gated_stream_mean.default|2|1720.614|—|79.81|
|aten.sigmoid.default|3|6.838|—|9.81|
|aten.mul.Tensor|7|2757.350|—|79.59|
|aten.transpose.int|2|0.000|—|—|
|tensor_cast.linear_attn_causal_conv.default|1|764.958|—|79.79|
|aten.split_with_sizes.default|1|0.000|—|—|
|tensor_cast.linear_attn_fused_gdn_gating.default|1|581.655|—|79.72|
|tensor_cast.linear_attn_chunk_gated_delta_rule.default|1|5408.524|40.44|79.33|
|tensor_cast.linear_attn_gated_rmsnorm.default|1|574.205|—|79.72|
|aten.unsqueeze.default|5|0.000|—|—|
|aten._to_copy.default|2|40.880|—|72.17|
|aten._softmax.default|1|49.684|—|76.78|
|aten.topk.default|1|28.077|—|74.30|
|aten.sum.dim_IntList|2|863.145|—|79.63|
|aten.div_.Tensor|1|3.583|—|35.35|
|tensor_cast.init_routing_v2.default|1|861.797|—|79.81|
|tensor_cast.dynamic_quantize_mxfp4.default|1|967.595|—|79.83|
|tensor_cast.grouped_matmul_mxfp4_swiglu_quant.default|1|1832.787|86.69|14.60|
|tensor_cast.grouped_matmul_mxfp4.default|1|887.716|89.49|76.97|
|tensor_cast.unpermute_tokens.default|1|1529.369|—|79.90|

</details>


<details><summary>层 4、8、12、16、20、24、28、32、36、40</summary>

|算子|次数|合计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|tensor_cast.grouped_rmsnorm.default|2|4581.646|—|79.93|
|aten.t.default|12|0.000|—|—|
|aten.view.default|44|0.000|—|—|
|aten.mm.default|12|9535.211|81.60|26.81|
|aten._unsafe_view.default|12|0.000|—|—|
|aten.div.Tensor|4|56.429|—|68.66|
|aten.silu.default|3|101.367|—|75.26|
|tensor_cast.hc_gated_stream_mean.default|2|1720.614|—|79.81|
|aten.sigmoid.default|4|390.308|—|78.36|
|aten.mul.Tensor|8|3331.555|—|79.62|
|aten.transpose.int|4|0.000|—|—|
|tensor_cast.dynamic_quantize_symmetric.default|4|580.205|—|78.90|
|tensor_cast.fp8_linear.default|4|4268.073|89.58|12.29|
|aten.split.Tensor|1|0.000|—|—|
|aten.clone.default|1|383.470|—|79.58|
|aten.cat.default|2|27.842|—|68.51|
|tensor_cast.qsa_qk_norm_rope.default|1|437.114|—|79.63|
|tensor_cast.reshape_and_cache.default|1|97.554|—|78.36|
|aten.slice.Tensor|2|0.000|—|—|
|tensor_cast.qsa_indexer_q_norm_rope.default|1|55.644|—|77.12|
|tensor_cast.qsa_indexer_k_pool_cache.default|1|9.637|—|63.40|
|tensor_cast.qsa_indexer.default|1|1985.366|20.01|79.80|
|aten.select.int|2|0.000|—|—|
|tensor_cast.qsa_sparse_attention.default|1|6948.694|85.91|13.45|
|aten.unsqueeze.default|5|0.000|—|—|
|aten.add.Tensor|3|2580.921|—|79.81|
|aten._to_copy.default|2|40.880|—|72.17|
|aten._softmax.default|1|49.684|—|76.78|
|aten.topk.default|1|28.077|—|74.30|
|aten.sum.dim_IntList|2|863.145|—|79.63|
|aten.div_.Tensor|1|3.583|—|35.35|
|tensor_cast.init_routing_v2.default|1|861.797|—|79.81|
|tensor_cast.dynamic_quantize_mxfp4.default|1|967.595|—|79.83|
|tensor_cast.grouped_matmul_mxfp4_swiglu_quant.default|1|1832.787|86.69|14.60|
|tensor_cast.grouped_matmul_mxfp4.default|1|887.716|89.49|76.97|
|tensor_cast.unpermute_tokens.default|1|1529.369|—|79.90|

</details>
