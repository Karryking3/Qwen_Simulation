
# A3_dual_C8-D1 分层耗时


MTP3 · DP2+EP2 · 每副本 BS 32 · 展示中间步 · 平均 TPOT 13.745 ms


[索引](README.md) · [逐次调用与完整 shape](A3_dual_C8-D1.zip) · [部署校准](../部署校准.md)


[最新部署仿真](../kv_review.md)。表中为中间步，时延来自三点回放。C4/C8 按流量近似，附件 shape 与 dtype 来自底层 BF16 图。


## 循环与各层耗时（ms）

|循环|层号|GDN ①|GDN ②|GDN ③|QSA ④|合计|
|---|---|---:|---:|---:|---:|---:|
|1|1–4|0.6960|0.8264|0.6960|0.7464|2.9647|
|2|5–8|0.6960|0.6960|0.6960|0.7464|2.8343|
|3|9–12|0.6960|0.6960|0.6960|0.7464|2.8343|
|4|13–16|0.6960|0.6960|0.6960|0.7464|2.8343|
|5|17–20|0.6960|0.6960|0.6960|0.7464|2.8343|
|6|21–24|0.6960|0.6960|0.6960|0.7464|2.8343|
|7|25–28|0.6960|0.6960|0.6960|0.7464|2.8343|
|8|29–32|0.6960|0.6960|0.6960|0.7464|2.8343|
|9|33–36|0.6960|0.6960|0.6960|0.7464|2.8343|
|10|37–40|0.6960|0.6960|0.6960|0.7464|2.8343|

未标层事件（含输入输出） 4.2338 ms，附加层 4.4990 ms。


## 全程 Top 15

|算子|次数|合计 ms|占比|MFU|MBU|
|---|---:|---:|---:|---:|---:|
| tensor_cast.grouped_matmul_quant_int4_swiglu.default | 40 | 5.427827 | 14.5886% | 4.2912% | 57.7892% |
| tensor_cast.grouped_matmul_quant_int4.default | 40 | 2.965333 | 7.9701% | 3.9273% | 55.9532% |
| aten.mm.default | 3 | 2.951367 | 7.9325% | 9.3484% | 59.6951% |
| tensor_cast.linear_attn_chunk_gated_delta_rule.default | 30 | 2.247562 | 6.0409% | 9.9028% | 23.9610% |
| tensor_cast.grouped_matmul_swiglu.default | 3 | 1.556071 | 4.1823% | 2.3855% | 59.4216% |
| aten.mm.default | 34 | 1.335271 | 3.5889% | 30.9022% | 52.3611% |
| tensor_cast.qsa_sparse_attention.default | 13 | 1.25866 | 3.3830% | 25.4711% | 41.3656% |
| tensor_cast.grouped_rmsnorm.default | 90 | 1.254281 | 3.3712% | — | 51.3895% |
| aten.mm.default | 46 | 1.029696 | 2.7676% | 27.1080% | 46.5980% |
| aten.mm.default | 1 | 1.029331 | 2.7666% | 35.7393% | 59.7085% |
| tensor_cast.all_to_all.default | 43 | 1.024944 | 2.7548% | — | 20.2003% |
| tensor_cast.all_to_all.default | 43 | 1.024944 | 2.7548% | — | 20.2003% |
| aten.mm.default | 90 | 0.99203 | 2.6663% | 13.7628% | 32.7831% |
| aten.mm.default | 90 | 0.99203 | 2.6663% | 13.7628% | 32.7831% |
| tensor_cast.grouped_matmul.default | 3 | 0.793132 | 2.1317% | 2.3401% | 58.8653% |

## 各层调用


展开查看按首次调用排序的算子汇总。利用率按耗时加权，缺失项显示 —。完全相同的层合并。


<details><summary>层 未标层</summary>

|算子|次数|合计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|aten.embedding.default|4|11.978|—|19.92|
|aten.unsqueeze.default|2|0.000|—|—|
|aten.expand.default|3|0.000|—|—|
|aten.slice.Tensor|10|0.000|—|—|
|aten.arange.start|1|2.001|—|0.03|
|aten.detach.default|2|0.000|—|—|
|aten.add.Tensor|2|4.004|—|0.06|
|aten.select.int|19|0.000|—|—|
|aten.view.default|17|0.000|—|—|
|aten.index_select.default|6|13.804|—|7.84|
|aten.repeat.default|1|4.484|—|33.24|
|tensor_cast.grouped_rmsnorm.default|1|13.936|—|51.39|
|aten.t.default|6|0.000|—|—|
|aten.mm.default|6|4002.743|16.16|59.55|
|aten._unsafe_view.default|2|0.000|—|—|
|aten.div.Tensor|1|2.124|—|3.51|
|aten.silu.default|1|2.124|—|3.51|
|tensor_cast.hc_gated_stream_mean.default|1|6.470|—|41.45|
|aten._to_copy.default|7|14.101|—|0.43|
|aten.argmax.default|5|115.396|—|54.80|
|aten.cat.default|3|6.126|—|1.24|
|aten.empty.memory_format|1|2.001|—|0.03|
|aten.copy_.default|8|16.064|—|0.24|
|aten.mul.Tensor|3|6.234|—|2.26|
|aten.cos.default|1|2.093|—|2.67|
|aten.sin.default|1|2.093|—|2.67|
|tensor_cast.shift_and_update_input_ids.default|3|6.008|—|0.08|

</details>


<details><summary>层 1、3、5、6、7、9、10、11、13、14、15、17、18、19、21、22、23、25、26、27、29、30、31、33、34、35、37、38、39</summary>

|算子|次数|合计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|tensor_cast.grouped_rmsnorm.default|2|27.873|—|51.39|
|aten.t.default|16|0.000|—|—|
|aten.view.default|24|0.000|—|—|
|aten.mm.default|16|188.365|17.59|34.52|
|aten._unsafe_view.default|14|0.000|—|—|
|aten.div.Tensor|4|8.252|—|1.83|
|aten.silu.default|3|6.497|—|4.59|
|tensor_cast.hc_gated_stream_mean.default|2|12.941|—|41.45|
|aten.sigmoid.default|3|6.004|—|0.04|
|aten.mul.Tensor|7|28.288|—|30.31|
|aten.transpose.int|2|0.000|—|—|
|tensor_cast.linear_attn_causal_conv.default|1|6.036|—|40.12|
|aten.split_with_sizes.default|1|0.000|—|—|
|tensor_cast.linear_attn_fused_gdn_gating.default|1|5.019|—|36.09|
|tensor_cast.linear_attn_chunk_gated_delta_rule.default|1|74.919|9.90|23.96|
|tensor_cast.linear_attn_gated_rmsnorm.default|1|4.980|—|35.91|
|aten.unsqueeze.default|5|0.000|—|—|
|aten.add.Tensor|3|19.411|—|41.45|
|aten._to_copy.default|2|4.192|—|2.75|
|aten._softmax.default|1|2.248|—|6.63|
|aten.topk.default|1|2.136|—|3.82|
|aten.sum.dim_IntList|2|8.475|—|31.68|
|aten.div_.Tensor|1|2.008|—|0.25|
|tensor_cast.init_routing_v2.default|1|6.478|—|41.48|
|tensor_cast.all_to_all.default|2|47.672|—|20.20|
|tensor_cast.dynamic_quantize_symmetric.default|2|14.381|—|31.73|
|tensor_cast.grouped_matmul_quant_int4_swiglu.default|1|135.696|4.29|57.79|
|tensor_cast.grouped_matmul_quant_int4.default|1|74.133|3.93|55.95|
|tensor_cast.unpermute_tokens.default|1|9.955|—|47.95|

</details>


<details><summary>层 2</summary>

|算子|次数|合计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|tensor_cast.qwen4_ngram_hash.default|1|2.017|—|0.50|
|aten.embedding.default|1|3.009|—|20.12|
|aten.view.default|29|0.000|—|—|
|aten.t.default|18|0.000|—|—|
|aten.mm.default|18|241.579|20.00|37.65|
|aten._unsafe_view.default|16|0.000|—|—|
|tensor_cast.grouped_rmsnorm.default|5|69.682|—|51.39|
|tensor_cast.qwen4_ple_gate.default|1|8.457|—|45.81|
|tensor_cast.qwen4_ple_short_conv.default|1|6.036|—|40.12|
|aten.add.Tensor|5|35.332|—|43.02|
|aten.div.Tensor|4|8.252|—|1.83|
|aten.silu.default|3|6.497|—|4.59|
|tensor_cast.hc_gated_stream_mean.default|2|12.941|—|41.45|
|aten.sigmoid.default|3|6.004|—|0.04|
|aten.mul.Tensor|7|28.288|—|30.31|
|aten.transpose.int|2|0.000|—|—|
|tensor_cast.linear_attn_causal_conv.default|1|6.036|—|40.12|
|aten.split_with_sizes.default|1|0.000|—|—|
|tensor_cast.linear_attn_fused_gdn_gating.default|1|5.019|—|36.09|
|tensor_cast.linear_attn_chunk_gated_delta_rule.default|1|74.919|9.90|23.96|
|tensor_cast.linear_attn_gated_rmsnorm.default|1|4.980|—|35.91|
|aten.unsqueeze.default|5|0.000|—|—|
|aten._to_copy.default|2|4.192|—|2.75|
|aten._softmax.default|1|2.248|—|6.63|
|aten.topk.default|1|2.136|—|3.82|
|aten.sum.dim_IntList|2|8.475|—|31.68|
|aten.div_.Tensor|1|2.008|—|0.25|
|tensor_cast.init_routing_v2.default|1|6.478|—|41.48|
|tensor_cast.all_to_all.default|2|47.672|—|20.20|
|tensor_cast.dynamic_quantize_symmetric.default|2|14.381|—|31.73|
|tensor_cast.grouped_matmul_quant_int4_swiglu.default|1|135.696|4.29|57.79|
|tensor_cast.grouped_matmul_quant_int4.default|1|74.133|3.93|55.95|
|tensor_cast.unpermute_tokens.default|1|9.955|—|47.95|

</details>


<details><summary>层 4、8、12、16、20、24、28、32、36、40</summary>

|算子|次数|合计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|tensor_cast.grouped_rmsnorm.default|2|27.873|—|51.39|
|aten.t.default|12|0.000|—|—|
|aten.view.default|44|0.000|—|—|
|aten.mm.default|12|115.451|12.85|28.82|
|aten._unsafe_view.default|12|0.000|—|—|
|aten.div.Tensor|4|8.252|—|1.83|
|aten.silu.default|3|6.497|—|4.59|
|tensor_cast.hc_gated_stream_mean.default|2|12.941|—|41.45|
|aten.sigmoid.default|4|9.991|—|11.96|
|aten.mul.Tensor|8|33.269|—|31.14|
|aten.transpose.int|4|0.000|—|—|
|tensor_cast.dynamic_quantize_symmetric.default|6|25.361|—|25.04|
|tensor_cast.static_quant_linear.default|4|42.507|16.17|31.77|
|aten.split.Tensor|1|0.000|—|—|
|aten.clone.default|1|3.987|—|29.90|
|aten.cat.default|2|4.124|—|1.81|
|tensor_cast.qsa_qk_norm_rope.default|1|4.267|—|31.88|
|tensor_cast.reshape_and_cache.default|1|2.498|—|11.96|
|aten.slice.Tensor|2|0.000|—|—|
|tensor_cast.qsa_indexer_q_norm_rope.default|1|2.280|—|7.36|
|tensor_cast.qsa_indexer_k_pool_cache.default|1|2.040|—|1.17|
|tensor_cast.qsa_indexer.default|1|35.827|2.06|37.54|
|aten.select.int|2|0.000|—|—|
|tensor_cast.qsa_sparse_attention.default|1|96.820|25.47|41.37|
|aten.unsqueeze.default|5|0.000|—|—|
|aten.add.Tensor|3|19.411|—|41.45|
|aten._to_copy.default|2|4.192|—|2.75|
|aten._softmax.default|1|2.248|—|6.63|
|aten.topk.default|1|2.136|—|3.82|
|aten.sum.dim_IntList|2|8.475|—|31.68|
|aten.div_.Tensor|1|2.008|—|0.25|
|tensor_cast.init_routing_v2.default|1|6.478|—|41.48|
|tensor_cast.all_to_all.default|2|47.672|—|20.20|
|tensor_cast.grouped_matmul_quant_int4_swiglu.default|1|135.696|4.29|57.79|
|tensor_cast.grouped_matmul_quant_int4.default|1|74.133|3.93|55.95|
|tensor_cast.unpermute_tokens.default|1|9.955|—|47.95|

</details>


<details><summary>层 41、42、43</summary>

|算子|次数|合计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|aten._to_copy.default|9|36.120|—|30.10|
|aten.pow.Tensor_Scalar|3|17.921|—|39.91|
|aten.mean.dim|4|16.447|—|30.82|
|aten.add_.Scalar|2|4.002|—|0.03|
|aten.rsqrt.default|3|6.006|—|0.06|
|aten.mul.Tensor|15|77.113|—|36.66|
|aten.cat.default|3|8.111|—|15.62|
|aten.t.default|19|0.000|—|—|
|aten.view.default|47|0.000|—|—|
|aten.mm.default|19|222.504|17.32|34.38|
|aten._unsafe_view.default|19|0.000|—|—|
|aten.repeat.default|1|4.484|—|33.24|
|tensor_cast.grouped_rmsnorm.default|2|27.873|—|51.39|
|aten.div.Tensor|5|10.376|—|2.18|
|aten.silu.default|4|8.621|—|4.32|
|tensor_cast.hc_gated_stream_mean.default|2|12.941|—|41.45|
|aten.sigmoid.default|5|15.965|—|22.42|
|aten.split.Tensor|1|0.000|—|—|
|aten.clone.default|1|3.987|—|29.90|
|tensor_cast.qsa_qk_norm_rope.default|1|4.267|—|31.88|
|tensor_cast.reshape_and_cache.default|1|2.498|—|11.96|
|aten.slice.Tensor|2|0.000|—|—|
|tensor_cast.qsa_indexer_q_norm_rope.default|1|2.280|—|7.36|
|tensor_cast.qsa_indexer.default|1|35.827|4.37|37.54|
|aten.select.int|2|0.000|—|—|
|tensor_cast.qsa_sparse_attention.default|1|96.820|25.47|41.37|
|aten.unsqueeze.default|5|0.000|—|—|
|aten.add.Tensor|5|23.477|—|34.44|
|aten._softmax.default|1|2.248|—|6.63|
|aten.topk.default|1|2.136|—|3.82|
|aten.sum.dim_IntList|2|8.475|—|31.68|
|aten.div_.Tensor|1|2.008|—|0.25|
|tensor_cast.init_routing_v2.default|1|6.478|—|41.48|
|tensor_cast.all_to_all.default|2|47.672|—|20.20|
|tensor_cast.grouped_matmul_swiglu.default|1|518.690|2.39|59.42|
|tensor_cast.grouped_matmul.default|1|264.377|2.34|58.87|
|tensor_cast.unpermute_tokens.default|1|9.955|—|47.95|

</details>
