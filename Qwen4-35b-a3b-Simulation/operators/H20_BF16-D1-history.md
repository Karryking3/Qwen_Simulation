
# H20_BF16-D1 分层耗时


MTP3 · TP1 · 每副本 BS 114 · 展示中间步 · 平均 TPOT 19.906 ms


[索引](README.md) · [逐次调用与完整 shape](H20_BF16-D1.zip) · [部署校准](../部署校准.md)


[最新部署仿真](../decode.md)。表中为中间步，时延来自三点回放。NVFP4 页按流量近似，附件 shape 与 dtype 来自底层 BF16 图。


## 循环与各层耗时（ms）

|循环|层号|GDN ①|GDN ②|GDN ③|QSA ④|合计|
|---|---|---:|---:|---:|---:|---:|
|1|1–4|1.0014|1.2605|1.0014|1.2008|4.4641|
|2|5–8|1.0014|1.0014|1.0014|1.2008|4.2050|
|3|9–12|1.0014|1.0014|1.0014|1.2008|4.2050|
|4|13–16|1.0014|1.0014|1.0014|1.2008|4.2050|
|5|17–20|1.0014|1.0014|1.0014|1.2008|4.2050|
|6|21–24|1.0014|1.0014|1.0014|1.2008|4.2050|
|7|25–28|1.0014|1.0014|1.0014|1.2008|4.2050|
|8|29–32|1.0014|1.0014|1.0014|1.2008|4.2050|
|9|33–36|1.0014|1.0014|1.0014|1.2008|4.2050|
|10|37–40|1.0014|1.0014|1.0014|1.2008|4.2050|

未标层事件（含输入输出） 7.1715 ms，附加层 4.4008 ms。


## 全程 Top 15

|算子|次数|合计 ms|占比|MFU|MBU|
|---|---:|---:|---:|---:|---:|
| tensor_cast.grouped_matmul_fp8_swiglu.default | 43 | 7.594079 | 14.0940% | 29.2696% | 77.7351% |
| aten.mm.default | 44 | 5.906116 | 10.9613% | 77.0200% | 7.9888% |
| tensor_cast.grouped_matmul_fp8.default | 43 | 4.076362 | 7.5654% | 27.2639% | 75.7806% |
| aten.mm.default | 1 | 3.922282 | 7.2795% | 79.8980% | 7.9383% |
| tensor_cast.qsa_sparse_attention.default | 13 | 3.511945 | 6.5179% | 77.7645% | 45.0379% |
| aten.mm.default | 46 | 3.202288 | 5.9432% | 74.2541% | 8.0373% |
| tensor_cast.linear_attn_chunk_gated_delta_rule.default | 30 | 2.980118 | 5.5309% | 40.1688% | 29.7430% |
| aten.mm.default | 3 | 2.952961 | 5.4805% | 79.5936% | 27.2828% |
| aten.mm.default | 30 | 2.088449 | 3.8760% | 74.2541% | 8.0373% |
| aten.mm.default | 90 | 1.903836 | 3.5334% | 61.0908% | 14.0624% |
| aten.mm.default | 90 | 1.903836 | 3.5334% | 61.0908% | 14.0624% |
| aten.mm.default | 112 | 1.464609 | 2.7182% | 49.4116% | 8.4727% |
| tensor_cast.grouped_rmsnorm.default | 90 | 1.44121 | 2.6748% | — | 70.0084% |
| aten.add.Tensor | 88 | 0.792366 | 1.4706% | — | 62.2304% |
| aten.mm.default | 86 | 0.632645 | 1.1741% | 2.7449% | 25.6251% |

## 各层调用


展开查看按首次调用排序的算子汇总。利用率按耗时加权，缺失项显示 —。完全相同的层合并。


<details><summary>层 未标层</summary>

|算子|次数|合计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|aten.embedding.default|4|12.674|—|29.50|
|aten.unsqueeze.default|2|0.000|—|—|
|aten.expand.default|3|0.000|—|—|
|aten.slice.Tensor|10|0.000|—|—|
|aten.arange.start|1|2.001|—|0.05|
|aten.detach.default|2|0.000|—|—|
|aten.add.Tensor|2|4.005|—|0.09|
|aten.select.int|19|0.000|—|—|
|aten.view.default|17|0.000|—|—|
|aten.index_select.default|6|14.120|—|12.01|
|aten.repeat.default|1|4.918|—|47.47|
|tensor_cast.grouped_rmsnorm.default|1|16.013|—|70.01|
|aten.t.default|6|0.000|—|—|
|aten.mm.default|6|6917.550|79.65|16.23|
|aten._unsafe_view.default|2|0.000|—|—|
|aten.div.Tensor|1|2.146|—|5.44|
|aten.silu.default|1|2.146|—|5.44|
|tensor_cast.hc_gated_stream_mean.default|1|7.253|—|57.94|
|aten._to_copy.default|7|14.119|—|0.67|
|aten.argmax.default|5|133.852|—|74.02|
|aten.cat.default|3|6.148|—|1.93|
|aten.empty.memory_format|1|2.001|—|0.05|
|aten.copy_.default|8|16.075|—|0.37|
|aten.mul.Tensor|3|6.275|—|3.51|
|aten.cos.default|1|2.109|—|4.15|
|aten.sin.default|1|2.109|—|4.15|
|tensor_cast.shift_and_update_input_ids.default|3|6.009|—|0.13|

</details>


<details><summary>层 1、3、5、6、7、9、10、11、13、14、15、17、18、19、21、22、23、25、26、27、29、30、31、33、34、35、37、38、39</summary>

|算子|次数|合计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|tensor_cast.grouped_rmsnorm.default|2|32.027|—|70.01|
|aten.t.default|16|0.000|—|—|
|aten.view.default|24|0.000|—|—|
|aten.mm.default|16|437.909|64.47|9.86|
|aten._unsafe_view.default|14|0.000|—|—|
|aten.div.Tensor|4|8.296|—|2.86|
|aten.silu.default|3|6.584|—|7.09|
|tensor_cast.hc_gated_stream_mean.default|2|14.506|—|57.94|
|aten.sigmoid.default|3|6.005|—|0.07|
|aten.mul.Tensor|7|30.790|—|43.62|
|aten.transpose.int|2|0.000|—|—|
|tensor_cast.linear_attn_causal_conv.default|1|6.690|—|56.08|
|aten.split_with_sizes.default|1|0.000|—|—|
|tensor_cast.linear_attn_fused_gdn_gating.default|1|5.548|—|51.16|
|tensor_cast.linear_attn_chunk_gated_delta_rule.default|1|99.337|40.17|29.74|
|tensor_cast.linear_attn_gated_rmsnorm.default|1|5.502|—|50.92|
|aten.unsqueeze.default|5|0.000|—|—|
|aten.add.Tensor|3|21.759|—|57.94|
|aten._to_copy.default|2|4.226|—|4.27|
|aten._softmax.default|1|2.292|—|10.19|
|aten.topk.default|1|2.160|—|5.91|
|aten.sum.dim_IntList|2|9.258|—|45.44|
|aten.div_.Tensor|1|2.010|—|0.39|
|tensor_cast.init_routing_v2.default|1|7.262|—|57.97|
|tensor_cast.dynamic_quantize_symmetric.default|2|16.479|—|42.55|
|tensor_cast.grouped_matmul_fp8_swiglu.default|1|176.606|29.27|77.74|
|tensor_cast.grouped_matmul_fp8.default|1|94.799|27.26|75.78|
|tensor_cast.unpermute_tokens.default|1|11.348|—|65.90|

</details>


<details><summary>层 2</summary>

|算子|次数|合计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|tensor_cast.qwen4_ngram_hash.default|1|2.019|—|0.77|
|aten.embedding.default|1|3.186|—|29.77|
|aten.view.default|29|0.000|—|—|
|aten.t.default|18|0.000|—|—|
|aten.mm.default|18|609.447|67.53|9.34|
|aten._unsafe_view.default|16|0.000|—|—|
|tensor_cast.grouped_rmsnorm.default|5|80.067|—|70.01|
|tensor_cast.qwen4_ple_gate.default|1|9.588|—|63.31|
|tensor_cast.qwen4_ple_short_conv.default|1|6.690|—|56.08|
|aten.add.Tensor|5|39.768|—|59.88|
|aten.div.Tensor|4|8.296|—|2.86|
|aten.silu.default|3|6.584|—|7.09|
|tensor_cast.hc_gated_stream_mean.default|2|14.506|—|57.94|
|aten.sigmoid.default|3|6.005|—|0.07|
|aten.mul.Tensor|7|30.790|—|43.62|
|aten.transpose.int|2|0.000|—|—|
|tensor_cast.linear_attn_causal_conv.default|1|6.690|—|56.08|
|aten.split_with_sizes.default|1|0.000|—|—|
|tensor_cast.linear_attn_fused_gdn_gating.default|1|5.548|—|51.16|
|tensor_cast.linear_attn_chunk_gated_delta_rule.default|1|99.337|40.17|29.74|
|tensor_cast.linear_attn_gated_rmsnorm.default|1|5.502|—|50.92|
|aten.unsqueeze.default|5|0.000|—|—|
|aten._to_copy.default|2|4.226|—|4.27|
|aten._softmax.default|1|2.292|—|10.19|
|aten.topk.default|1|2.160|—|5.91|
|aten.sum.dim_IntList|2|9.258|—|45.44|
|aten.div_.Tensor|1|2.010|—|0.39|
|tensor_cast.init_routing_v2.default|1|7.262|—|57.97|
|tensor_cast.dynamic_quantize_symmetric.default|2|16.479|—|42.55|
|tensor_cast.grouped_matmul_fp8_swiglu.default|1|176.606|29.27|77.74|
|tensor_cast.grouped_matmul_fp8.default|1|94.799|27.26|75.78|
|tensor_cast.unpermute_tokens.default|1|11.348|—|65.90|

</details>


<details><summary>层 4、8、12、16、20、24、28、32、36、40</summary>

|算子|次数|合计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|tensor_cast.grouped_rmsnorm.default|2|32.027|—|70.01|
|aten.t.default|16|0.000|—|—|
|aten.view.default|40|0.000|—|—|
|aten.mm.default|16|398.277|62.97|10.06|
|aten._unsafe_view.default|16|0.000|—|—|
|aten.div.Tensor|4|8.296|—|2.86|
|aten.silu.default|3|6.584|—|7.09|
|tensor_cast.hc_gated_stream_mean.default|2|14.506|—|57.94|
|aten.sigmoid.default|4|10.340|—|18.10|
|aten.mul.Tensor|8|36.292|—|44.73|
|aten.split.Tensor|1|0.000|—|—|
|aten.clone.default|1|4.335|—|43.09|
|aten.cat.default|2|4.146|—|2.82|
|tensor_cast.qsa_qk_norm_rope.default|1|4.663|—|45.69|
|tensor_cast.reshape_and_cache.default|1|2.585|—|18.10|
|aten.slice.Tensor|2|0.000|—|—|
|tensor_cast.qsa_indexer_q_norm_rope.default|1|2.328|—|11.28|
|tensor_cast.qsa_indexer_k_pool_cache.default|1|2.047|—|1.83|
|tensor_cast.qsa_indexer.default|1|56.049|23.78|72.86|
|aten.select.int|2|0.000|—|—|
|tensor_cast.qsa_sparse_attention.default|1|270.150|77.76|45.04|
|aten.unsqueeze.default|5|0.000|—|—|
|aten.add.Tensor|3|21.759|—|57.94|
|aten._to_copy.default|2|4.226|—|4.27|
|aten._softmax.default|1|2.292|—|10.19|
|aten.topk.default|1|2.160|—|5.91|
|aten.sum.dim_IntList|2|9.258|—|45.44|
|aten.div_.Tensor|1|2.010|—|0.39|
|tensor_cast.init_routing_v2.default|1|7.262|—|57.97|
|tensor_cast.dynamic_quantize_symmetric.default|2|16.479|—|42.55|
|tensor_cast.grouped_matmul_fp8_swiglu.default|1|176.606|29.27|77.74|
|tensor_cast.grouped_matmul_fp8.default|1|94.799|27.26|75.78|
|tensor_cast.unpermute_tokens.default|1|11.348|—|65.90|

</details>


<details><summary>层 41、42、43</summary>

|算子|次数|合计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|aten._to_copy.default|9|39.254|—|43.32|
|aten.pow.Tensor_Scalar|3|20.008|—|56.01|
|aten.mean.dim|4|17.926|—|44.30|
|aten.add_.Scalar|2|4.002|—|0.05|
|aten.rsqrt.default|3|6.007|—|0.09|
|aten.mul.Tensor|15|85.329|—|51.87|
|aten.cat.default|3|8.481|—|23.40|
|aten.t.default|19|0.000|—|—|
|aten.view.default|47|0.000|—|—|
|aten.mm.default|19|510.199|64.35|10.11|
|aten._unsafe_view.default|19|0.000|—|—|
|aten.repeat.default|1|4.918|—|47.47|
|tensor_cast.grouped_rmsnorm.default|2|32.027|—|70.01|
|aten.div.Tensor|5|10.442|—|3.39|
|aten.silu.default|4|8.730|—|6.69|
|tensor_cast.hc_gated_stream_mean.default|2|14.506|—|57.94|
|aten.sigmoid.default|5|17.009|—|32.97|
|aten.split.Tensor|1|0.000|—|—|
|aten.clone.default|1|4.335|—|43.09|
|tensor_cast.qsa_qk_norm_rope.default|1|4.663|—|45.69|
|tensor_cast.reshape_and_cache.default|1|2.585|—|18.10|
|aten.slice.Tensor|2|0.000|—|—|
|tensor_cast.qsa_indexer_q_norm_rope.default|1|2.328|—|11.28|
|tensor_cast.qsa_indexer.default|1|56.049|23.78|72.86|
|aten.select.int|2|0.000|—|—|
|tensor_cast.qsa_sparse_attention.default|1|270.150|77.76|45.04|
|aten.unsqueeze.default|5|0.000|—|—|
|aten.add.Tensor|5|25.784|—|48.97|
|aten._softmax.default|1|2.292|—|10.19|
|aten.topk.default|1|2.160|—|5.91|
|aten.sum.dim_IntList|2|9.258|—|45.44|
|aten.div_.Tensor|1|2.010|—|0.39|
|tensor_cast.init_routing_v2.default|1|7.262|—|57.97|
|tensor_cast.dynamic_quantize_symmetric.default|2|16.479|—|42.55|
|tensor_cast.grouped_matmul_fp8_swiglu.default|1|176.606|29.27|77.74|
|tensor_cast.grouped_matmul_fp8.default|1|94.799|27.26|75.78|
|tensor_cast.unpermute_tokens.default|1|11.348|—|65.90|

</details>
