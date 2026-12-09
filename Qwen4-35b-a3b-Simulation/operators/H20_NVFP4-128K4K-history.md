
# H20_NVFP4-128K4K 分层耗时


MTP3 · TP1 · 每副本 BS 54 · 展示中间步 · 平均 TPOT 15.645 ms


[索引](README.md) · [逐次调用与完整 shape](H20_NVFP4-128K4K.zip) · [部署校准](../部署校准.md)


[最新部署仿真](../decode.md)。表中为中间步，时延来自三点回放。NVFP4 页按流量近似，附件 shape 与 dtype 来自底层 BF16 图。


## 循环与各层耗时（ms）

|循环|层号|GDN ①|GDN ②|GDN ③|QSA ④|合计|
|---|---|---:|---:|---:|---:|---:|
|1|1–4|0.7199|0.8573|0.7199|1.2829|3.5800|
|2|5–8|0.7199|0.7199|0.7199|1.2829|3.4425|
|3|9–12|0.7199|0.7199|0.7199|1.2829|3.4425|
|4|13–16|0.7199|0.7199|0.7199|1.2829|3.4425|
|5|17–20|0.7199|0.7199|0.7199|1.2829|3.4425|
|6|21–24|0.7199|0.7199|0.7199|1.2829|3.4425|
|7|25–28|0.7199|0.7199|0.7199|1.2829|3.4425|
|8|29–32|0.7199|0.7199|0.7199|1.2829|3.4425|
|9|33–36|0.7199|0.7199|0.7199|1.2829|3.4425|
|10|37–40|0.7199|0.7199|0.7199|1.2829|3.4425|

未标层事件（含输入输出） 3.4655 ms，附加层 4.3516 ms。


## 全程 Top 15

|算子|次数|合计 ms|占比|MFU|MBU|
|---|---:|---:|---:|---:|---:|
| tensor_cast.grouped_matmul_fp8_swiglu.default | 43 | 7.514718 | 17.7320% | 14.0110% | 77.7112% |
| tensor_cast.qsa_sparse_attention.default | 13 | 6.804485 | 16.0561% | 85.3809% | 3.1175% |
| tensor_cast.grouped_matmul_fp8.default | 43 | 3.957373 | 9.3380% | 13.3028% | 75.6537% |
| aten.mm.default | 44 | 2.913423 | 6.8746% | 73.9590% | 14.3391% |
| tensor_cast.linear_attn_chunk_gated_delta_rule.default | 30 | 2.164724 | 5.1080% | 27.6496% | 20.6994% |
| aten.mm.default | 1 | 1.860554 | 4.3902% | 79.7850% | 15.1202% |
| aten.mm.default | 46 | 1.637926 | 3.8649% | 68.7663% | 13.6429% |
| aten.mm.default | 3 | 1.406666 | 3.3192% | 79.1469% | 55.6720% |
| tensor_cast.qsa_indexer.default | 10 | 1.184872 | 2.7959% | 41.9775% | 63.8693% |
| aten.mm.default | 90 | 1.138659 | 2.6868% | 48.3839% | 15.4995% |
| aten.mm.default | 90 | 1.138659 | 2.6868% | 48.3839% | 15.4995% |
| aten.mm.default | 30 | 1.068212 | 2.5206% | 68.7663% | 13.6429% |
| aten.mm.default | 112 | 0.988499 | 2.3325% | 34.6788% | 9.0729% |
| tensor_cast.grouped_rmsnorm.default | 90 | 0.777658 | 1.8350% | — | 61.4829% |
| aten.mm.default | 86 | 0.526917 | 1.2433% | 1.5611% | 14.7146% |

## 各层调用


展开查看按首次调用排序的算子汇总。利用率按耗时加权，缺失项显示 —。完全相同的层合并。


<details><summary>层 未标层</summary>

|算子|次数|合计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|aten.embedding.default|4|10.214|—|17.34|
|aten.unsqueeze.default|2|0.000|—|—|
|aten.expand.default|3|0.000|—|—|
|aten.slice.Tensor|10|0.000|—|—|
|aten.arange.start|1|2.001|—|0.02|
|aten.detach.default|2|0.000|—|—|
|aten.add.Tensor|2|4.002|—|0.04|
|aten.select.int|19|0.000|—|—|
|aten.view.default|17|0.000|—|—|
|aten.index_select.default|6|13.004|—|6.18|
|aten.repeat.default|1|3.382|—|32.70|
|tensor_cast.grouped_rmsnorm.default|1|8.641|—|61.48|
|aten.t.default|6|0.000|—|—|
|aten.mm.default|6|3292.524|79.27|32.45|
|aten._unsafe_view.default|2|0.000|—|—|
|aten.div.Tensor|1|2.069|—|2.67|
|aten.silu.default|1|2.069|—|2.67|
|tensor_cast.hc_gated_stream_mean.default|1|4.488|—|44.35|
|aten._to_copy.default|7|14.056|—|0.32|
|aten.argmax.default|5|68.667|—|68.35|
|aten.cat.default|3|6.070|—|0.93|
|aten.empty.memory_format|1|2.001|—|0.02|
|aten.copy_.default|8|16.036|—|0.18|
|aten.mul.Tensor|3|6.130|—|1.70|
|aten.cos.default|1|2.052|—|2.02|
|aten.sin.default|1|2.052|—|2.02|
|tensor_cast.shift_and_update_input_ids.default|3|6.004|—|0.06|

</details>


<details><summary>层 1、3、5、6、7、9、10、11、13、14、15、17、18、19、21、22、23、25、26、27、29、30、31、33、34、35、37、38、39</summary>

|算子|次数|合计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|tensor_cast.grouped_rmsnorm.default|2|17.281|—|61.48|
|aten.t.default|16|0.000|—|—|
|aten.view.default|24|0.000|—|—|
|aten.mm.default|16|249.601|53.57|13.02|
|aten._unsafe_view.default|14|0.000|—|—|
|aten.div.Tensor|4|8.140|—|1.38|
|aten.silu.default|3|6.276|—|3.52|
|tensor_cast.hc_gated_stream_mean.default|2|8.977|—|44.35|
|aten.sigmoid.default|3|6.002|—|0.03|
|aten.mul.Tensor|7|21.953|—|28.98|
|aten.transpose.int|2|0.000|—|—|
|tensor_cast.linear_attn_causal_conv.default|1|4.232|—|42.20|
|aten.split_with_sizes.default|1|0.000|—|—|
|tensor_cast.linear_attn_fused_gdn_gating.default|1|3.681|—|36.53|
|tensor_cast.linear_attn_chunk_gated_delta_rule.default|1|72.157|27.65|20.70|
|tensor_cast.linear_attn_gated_rmsnorm.default|1|3.659|—|36.27|
|aten.unsqueeze.default|5|0.000|—|—|
|aten.add.Tensor|3|13.465|—|44.35|
|aten._to_copy.default|2|4.107|—|2.08|
|aten._softmax.default|1|2.138|—|5.17|
|aten.topk.default|1|2.076|—|2.91|
|aten.sum.dim_IntList|2|6.491|—|30.70|
|aten.div_.Tensor|1|2.005|—|0.18|
|tensor_cast.init_routing_v2.default|1|4.493|—|44.39|
|tensor_cast.dynamic_quantize_symmetric.default|2|9.911|—|33.51|
|tensor_cast.grouped_matmul_fp8_swiglu.default|1|174.761|14.01|77.71|
|tensor_cast.grouped_matmul_fp8.default|1|92.032|13.30|75.65|
|tensor_cast.unpermute_tokens.default|1|6.428|—|55.11|

</details>


<details><summary>层 2</summary>

|算子|次数|合计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|tensor_cast.qwen4_ngram_hash.default|1|2.009|—|0.37|
|aten.embedding.default|1|2.562|—|17.54|
|aten.view.default|29|0.000|—|—|
|aten.t.default|18|0.000|—|—|
|aten.mm.default|18|336.119|58.00|13.25|
|aten._unsafe_view.default|16|0.000|—|—|
|tensor_cast.grouped_rmsnorm.default|5|43.203|—|61.48|
|tensor_cast.qwen4_ple_gate.default|1|5.594|—|51.40|
|tensor_cast.qwen4_ple_short_conv.default|1|4.232|—|42.20|
|aten.add.Tensor|5|24.100|—|46.81|
|aten.div.Tensor|4|8.140|—|1.38|
|aten.silu.default|3|6.276|—|3.52|
|tensor_cast.hc_gated_stream_mean.default|2|8.977|—|44.35|
|aten.sigmoid.default|3|6.002|—|0.03|
|aten.mul.Tensor|7|21.953|—|28.98|
|aten.transpose.int|2|0.000|—|—|
|tensor_cast.linear_attn_causal_conv.default|1|4.232|—|42.20|
|aten.split_with_sizes.default|1|0.000|—|—|
|tensor_cast.linear_attn_fused_gdn_gating.default|1|3.681|—|36.53|
|tensor_cast.linear_attn_chunk_gated_delta_rule.default|1|72.157|27.65|20.70|
|tensor_cast.linear_attn_gated_rmsnorm.default|1|3.659|—|36.27|
|aten.unsqueeze.default|5|0.000|—|—|
|aten._to_copy.default|2|4.107|—|2.08|
|aten._softmax.default|1|2.138|—|5.17|
|aten.topk.default|1|2.076|—|2.91|
|aten.sum.dim_IntList|2|6.491|—|30.70|
|aten.div_.Tensor|1|2.005|—|0.18|
|tensor_cast.init_routing_v2.default|1|4.493|—|44.39|
|tensor_cast.dynamic_quantize_symmetric.default|2|9.911|—|33.51|
|tensor_cast.grouped_matmul_fp8_swiglu.default|1|174.761|14.01|77.71|
|tensor_cast.grouped_matmul_fp8.default|1|92.032|13.30|75.65|
|tensor_cast.unpermute_tokens.default|1|6.428|—|55.11|

</details>


<details><summary>层 4、8、12、16、20、24、28、32、36、40</summary>

|算子|次数|合计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|tensor_cast.grouped_rmsnorm.default|2|17.281|—|61.48|
|aten.t.default|16|0.000|—|—|
|aten.view.default|40|0.000|—|—|
|aten.mm.default|16|230.785|51.48|12.86|
|aten._unsafe_view.default|16|0.000|—|—|
|aten.div.Tensor|4|8.140|—|1.38|
|aten.silu.default|3|6.276|—|3.52|
|tensor_cast.hc_gated_stream_mean.default|2|8.977|—|44.35|
|aten.sigmoid.default|4|9.108|—|9.73|
|aten.mul.Tensor|8|25.612|—|30.02|
|aten.split.Tensor|1|0.000|—|—|
|aten.clone.default|1|3.106|—|28.49|
|aten.cat.default|2|4.069|—|1.36|
|tensor_cast.qsa_qk_norm_rope.default|1|3.262|—|30.95|
|tensor_cast.reshape_and_cache.default|1|2.277|—|9.73|
|aten.slice.Tensor|2|0.000|—|—|
|tensor_cast.qsa_indexer_q_norm_rope.default|1|2.156|—|5.77|
|tensor_cast.qsa_indexer_k_pool_cache.default|1|2.022|—|0.88|
|tensor_cast.qsa_indexer.default|1|118.487|41.98|63.87|
|aten.select.int|2|0.000|—|—|
|tensor_cast.qsa_sparse_attention.default|1|523.422|85.38|3.12|
|aten.unsqueeze.default|5|0.000|—|—|
|aten.add.Tensor|3|13.465|—|44.35|
|aten._to_copy.default|2|4.107|—|2.08|
|aten._softmax.default|1|2.138|—|5.17|
|aten.topk.default|1|2.076|—|2.91|
|aten.sum.dim_IntList|2|6.491|—|30.70|
|aten.div_.Tensor|1|2.005|—|0.18|
|tensor_cast.init_routing_v2.default|1|4.493|—|44.39|
|tensor_cast.dynamic_quantize_symmetric.default|2|9.911|—|33.51|
|tensor_cast.grouped_matmul_fp8_swiglu.default|1|174.761|14.01|77.71|
|tensor_cast.grouped_matmul_fp8.default|1|92.032|13.30|75.65|
|tensor_cast.unpermute_tokens.default|1|6.428|—|55.11|

</details>


<details><summary>层 41、42、43</summary>

|算子|次数|合计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|aten._to_copy.default|9|28.076|—|28.71|
|aten.pow.Tensor_Scalar|3|12.636|—|42.01|
|aten.mean.dim|4|12.702|—|29.61|
|aten.add_.Scalar|2|4.001|—|0.02|
|aten.rsqrt.default|3|6.003|—|0.04|
|aten.mul.Tensor|15|56.215|—|37.31|
|aten.cat.default|3|7.175|—|13.10|
|aten.t.default|19|0.000|—|—|
|aten.view.default|47|0.000|—|—|
|aten.mm.default|19|291.695|53.32|13.19|
|aten._unsafe_view.default|19|0.000|—|—|
|aten.repeat.default|1|3.382|—|32.70|
|tensor_cast.grouped_rmsnorm.default|2|17.281|—|61.48|
|aten.div.Tensor|5|10.210|—|1.64|
|aten.silu.default|4|8.346|—|3.31|
|tensor_cast.hc_gated_stream_mean.default|2|8.977|—|44.35|
|aten.sigmoid.default|5|13.320|—|19.94|
|aten.split.Tensor|1|0.000|—|—|
|aten.clone.default|1|3.106|—|28.49|
|tensor_cast.qsa_qk_norm_rope.default|1|3.262|—|30.95|
|tensor_cast.reshape_and_cache.default|1|2.277|—|9.73|
|aten.slice.Tensor|2|0.000|—|—|
|tensor_cast.qsa_indexer_q_norm_rope.default|1|2.156|—|5.77|
|tensor_cast.qsa_indexer.default|1|118.487|41.98|63.87|
|aten.select.int|2|0.000|—|—|
|tensor_cast.qsa_sparse_attention.default|1|523.422|85.38|3.12|
|aten.unsqueeze.default|5|0.000|—|—|
|aten.add.Tensor|5|17.488|—|34.25|
|aten._softmax.default|1|2.138|—|5.17|
|aten.topk.default|1|2.076|—|2.91|
|aten.sum.dim_IntList|2|6.491|—|30.70|
|aten.div_.Tensor|1|2.005|—|0.18|
|tensor_cast.init_routing_v2.default|1|4.493|—|44.39|
|tensor_cast.dynamic_quantize_symmetric.default|2|9.911|—|33.51|
|tensor_cast.grouped_matmul_fp8_swiglu.default|1|174.761|14.01|77.71|
|tensor_cast.grouped_matmul_fp8.default|1|92.032|13.30|75.65|
|tensor_cast.unpermute_tokens.default|1|6.428|—|55.11|

</details>
