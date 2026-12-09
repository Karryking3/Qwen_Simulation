
# H20-P1 分层耗时


满载 · H20 · 每副本 BS 2 · 1 个采样步 · 平均时延 1851.198 ms


[索引](README.md) · [逐次调用与完整 shape](H20-P1.zip) · [部署校准](../部署校准.md)


原仿真边界点。A3 双 die 和 950 的部署配置另见校准表，不能将本页算子耗时直接用于校准后的 BS。


## 循环与各层耗时（ms）

|循环|层号|GDN ①|GDN ②|GDN ③|QSA ④|合计|
|---|---|---:|---:|---:|---:|---:|
|1|1–4|44.7807|61.4107|44.7807|48.5448|199.5168|
|2|5–8|44.7807|44.7807|44.7807|48.5448|182.8869|
|3|9–12|44.7807|44.7807|44.7807|48.5448|182.8869|
|4|13–16|44.7807|44.7807|44.7807|48.5448|182.8869|
|5|17–20|44.7807|44.7807|44.7807|48.5448|182.8869|
|6|21–24|44.7807|44.7807|44.7807|48.5448|182.8869|
|7|25–28|44.7807|44.7807|44.7807|48.5448|182.8869|
|8|29–32|44.7807|44.7807|44.7807|48.5448|182.8869|
|9|33–36|44.7807|44.7807|44.7807|48.5448|182.8869|
|10|37–40|44.7807|44.7807|44.7807|48.5448|182.8869|

未标层事件（含输入输出） 4.3834 ms，附加层 0.0000 ms。


## 全程 Top 15

|算子|次数|合计 ms|占比|MFU|MBU|
|---|---:|---:|---:|---:|---:|
| aten.mm.default | 41 | 380.948047 | 20.5931% | 79.9570% | 1.8960% |
| tensor_cast.grouped_matmul_fp8_swiglu.default | 40 | 186.995957 | 10.1085% | 79.4577% | 7.1888% |
| aten.mm.default | 40 | 185.928316 | 10.0508% | 79.9139% | 2.2559% |
| aten.mm.default | 30 | 139.446237 | 7.5381% | 79.9139% | 2.2559% |
| tensor_cast.linear_attn_chunk_gated_delta_rule.default | 30 | 105.777667 | 5.7181% | 72.4283% | 53.5303% |
| aten.mm.default | 81 | 94.42996 | 5.1046% | 79.6569% | 11.9626% |
| aten.mm.default | 81 | 94.42996 | 5.1046% | 79.6569% | 11.9626% |
| tensor_cast.grouped_matmul_fp8.default | 40 | 93.064158 | 5.0308% | 79.8281% | 15.8981% |
| tensor_cast.qsa_sparse_attention.default | 10 | 88.889576 | 4.8051% | 78.4096% | 4.6237% |
| tensor_cast.grouped_rmsnorm.default | 84 | 84.725599 | 4.5801% | — | 79.8414% |
| aten.mm.default | 100 | 58.540099 | 3.1645% | 79.3167% | 7.2544% |
| aten.add.Tensor | 82 | 41.435951 | 2.2399% | — | 79.6834% |
| tensor_cast.hc_gated_stream_mean.default | 81 | 30.738476 | 1.6616% | — | 79.5784% |
| tensor_cast.dynamic_quantize_symmetric.default | 40 | 28.766895 | 1.5551% | — | 56.0249% |
| tensor_cast.unpermute_tokens.default | 40 | 26.94976 | 1.4568% | — | 79.7625% |

## 各层调用


展开查看按首次调用排序的算子汇总。利用率按耗时加权，缺失项显示 —。完全相同的层合并。


<details><summary>层 未标层</summary>

|算子|次数|合计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|aten.embedding.default|1|85.968|—|78.14|
|aten.unsqueeze.default|1|0.000|—|—|
|aten.expand.default|2|0.000|—|—|
|aten.slice.Tensor|1|0.000|—|—|
|aten.arange.start|1|2.082|—|3.15|
|aten.detach.default|1|0.000|—|—|
|aten.add.Tensor|2|4.328|—|6.06|
|aten.select.int|1|0.000|—|—|
|aten.view.default|6|0.000|—|—|
|aten.index_select.default|3|11.412|—|37.94|
|aten.repeat.default|1|211.715|—|79.24|
|tensor_cast.grouped_rmsnorm.default|1|1008.638|—|79.84|
|aten.t.default|3|0.000|—|—|
|aten.mm.default|3|2654.767|70.48|20.09|
|aten._unsafe_view.default|3|0.000|—|—|
|aten.div.Tensor|1|12.486|—|67.19|
|aten.silu.default|1|12.486|—|67.19|
|tensor_cast.hc_gated_stream_mean.default|1|379.487|—|79.58|

</details>


<details><summary>层 1、3、5、6、7、9、10、11、13、14、15、17、18、19、21、22、23、25、26、27、29、30、31、33、34、35、37、38、39</summary>

|算子|次数|合计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|tensor_cast.grouped_rmsnorm.default|2|2017.276|—|79.84|
|aten.t.default|16|0.000|—|—|
|aten.view.default|24|0.000|—|—|
|aten.mm.default|16|25790.436|78.66|5.74|
|aten._unsafe_view.default|14|0.000|—|—|
|aten.div.Tensor|4|29.299|—|58.16|
|aten.silu.default|3|47.943|—|69.99|
|tensor_cast.hc_gated_stream_mean.default|2|758.975|—|79.58|
|aten.sigmoid.default|3|6.369|—|4.63|
|aten.mul.Tensor|7|1220.538|—|79.08|
|aten.transpose.int|2|0.000|—|—|
|tensor_cast.linear_attn_causal_conv.default|1|337.565|—|79.53|
|aten.split_with_sizes.default|1|0.000|—|—|
|tensor_cast.linear_attn_fused_gdn_gating.default|1|256.935|—|79.38|
|tensor_cast.linear_attn_chunk_gated_delta_rule.default|1|3525.922|72.43|53.53|
|tensor_cast.linear_attn_gated_rmsnorm.default|1|253.658|—|79.37|
|aten.unsqueeze.default|5|0.000|—|—|
|aten.add.Tensor|3|1138.462|—|79.58|
|aten._to_copy.default|2|20.220|—|64.17|
|aten._softmax.default|1|22.972|—|73.03|
|aten.topk.default|1|13.469|—|68.12|
|aten.sum.dim_IntList|2|381.856|—|79.16|
|aten.div_.Tensor|1|2.696|—|20.66|
|tensor_cast.init_routing_v2.default|1|380.143|—|79.58|
|tensor_cast.dynamic_quantize_symmetric.default|2|900.711|—|55.94|
|tensor_cast.grouped_matmul_fp8_swiglu.default|1|4674.899|79.46|7.19|
|tensor_cast.grouped_matmul_fp8.default|1|2326.604|79.83|15.90|
|tensor_cast.unpermute_tokens.default|1|673.744|—|79.76|

</details>


<details><summary>层 2</summary>

|算子|次数|合计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|tensor_cast.qwen4_ngram_hash.default|1|3.393|—|32.84|
|aten.embedding.default|1|87.197|—|78.17|
|aten.view.default|29|0.000|—|—|
|aten.t.default|18|0.000|—|—|
|aten.mm.default|18|37408.455|79.05|4.61|
|aten._unsafe_view.default|16|0.000|—|—|
|tensor_cast.grouped_rmsnorm.default|5|5043.190|—|79.84|
|tensor_cast.qwen4_ple_gate.default|1|547.260|—|79.71|
|tensor_cast.qwen4_ple_short_conv.default|1|337.565|—|79.53|
|aten.add.Tensor|5|2149.095|—|79.63|
|aten.div.Tensor|4|29.299|—|58.16|
|aten.silu.default|3|47.943|—|69.99|
|tensor_cast.hc_gated_stream_mean.default|2|758.975|—|79.58|
|aten.sigmoid.default|3|6.369|—|4.63|
|aten.mul.Tensor|7|1220.538|—|79.08|
|aten.transpose.int|2|0.000|—|—|
|tensor_cast.linear_attn_causal_conv.default|1|337.565|—|79.53|
|aten.split_with_sizes.default|1|0.000|—|—|
|tensor_cast.linear_attn_fused_gdn_gating.default|1|256.935|—|79.38|
|tensor_cast.linear_attn_chunk_gated_delta_rule.default|1|3525.922|72.43|53.53|
|tensor_cast.linear_attn_gated_rmsnorm.default|1|253.658|—|79.37|
|aten.unsqueeze.default|5|0.000|—|—|
|aten._to_copy.default|2|20.220|—|64.17|
|aten._softmax.default|1|22.972|—|73.03|
|aten.topk.default|1|13.469|—|68.12|
|aten.sum.dim_IntList|2|381.856|—|79.16|
|aten.div_.Tensor|1|2.696|—|20.66|
|tensor_cast.init_routing_v2.default|1|380.143|—|79.58|
|tensor_cast.dynamic_quantize_symmetric.default|2|900.711|—|55.94|
|tensor_cast.grouped_matmul_fp8_swiglu.default|1|4674.899|79.46|7.19|
|tensor_cast.grouped_matmul_fp8.default|1|2326.604|79.83|15.90|
|tensor_cast.unpermute_tokens.default|1|673.744|—|79.76|

</details>


<details><summary>层 4、8、12、16、20、24、28、32、36、40</summary>

|算子|次数|合计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|tensor_cast.grouped_rmsnorm.default|2|2017.276|—|79.84|
|aten.t.default|16|0.000|—|—|
|aten.view.default|40|0.000|—|—|
|aten.mm.default|16|22948.252|78.53|6.26|
|aten._unsafe_view.default|16|0.000|—|—|
|aten.div.Tensor|4|29.299|—|58.16|
|aten.silu.default|3|47.943|—|69.99|
|tensor_cast.hc_gated_stream_mean.default|2|758.975|—|79.58|
|aten.sigmoid.default|4|176.141|—|76.37|
|aten.mul.Tensor|8|1474.196|—|79.13|
|aten.split.Tensor|1|0.000|—|—|
|aten.clone.default|1|169.772|—|79.06|
|aten.cat.default|2|14.486|—|57.91|
|tensor_cast.qsa_qk_norm_rope.default|1|193.365|—|79.17|
|tensor_cast.reshape_and_cache.default|1|44.025|—|76.37|
|aten.slice.Tensor|2|0.000|—|—|
|tensor_cast.qsa_indexer_q_norm_rope.default|1|25.593|—|73.75|
|tensor_cast.qsa_indexer_k_pool_cache.default|1|5.359|—|50.14|
|tensor_cast.qsa_indexer.default|1|1215.371|76.41|57.33|
|aten.select.int|2|0.000|—|—|
|tensor_cast.qsa_sparse_attention.default|1|8888.958|78.41|4.62|
|aten.unsqueeze.default|5|0.000|—|—|
|aten.add.Tensor|3|1138.462|—|79.58|
|aten._to_copy.default|2|20.220|—|64.17|
|aten._softmax.default|1|22.972|—|73.03|
|aten.topk.default|1|13.469|—|68.12|
|aten.sum.dim_IntList|2|381.856|—|79.16|
|aten.div_.Tensor|1|2.696|—|20.66|
|tensor_cast.init_routing_v2.default|1|380.143|—|79.58|
|tensor_cast.dynamic_quantize_symmetric.default|2|900.711|—|55.94|
|tensor_cast.grouped_matmul_fp8_swiglu.default|1|4674.899|79.46|7.19|
|tensor_cast.grouped_matmul_fp8.default|1|2326.604|79.83|15.90|
|tensor_cast.unpermute_tokens.default|1|673.744|—|79.76|

</details>
