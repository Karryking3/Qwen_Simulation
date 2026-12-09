
# A5_950DT-P3 分层耗时


满载 · A5_950DT · 每副本 BS 21 · 2 个采样步 · 平均时延 6751.011 ms


[索引](README.md) · [逐次调用与完整 shape](A5_950DT-P3.zip) · [部署校准](../部署校准.md)


原仿真边界点。A3 双 die 和 950 的部署配置另见校准表，不能将本页算子耗时直接用于校准后的 BS。


## 循环与各层耗时（ms）

|循环|层号|GDN ①|GDN ②|GDN ③|QSA ④|合计|
|---|---|---:|---:|---:|---:|---:|
|1|1–4|157.0452|225.3448|157.0452|194.5282|733.9634|
|2|5–8|157.0452|157.0452|157.0452|194.5282|665.6638|
|3|9–12|157.0452|157.0452|157.0452|194.5282|665.6638|
|4|13–16|157.0452|157.0452|157.0452|194.5282|665.6638|
|5|17–20|157.0452|157.0452|157.0452|194.5282|665.6638|
|6|21–24|157.0452|157.0452|157.0452|194.5282|665.6638|
|7|25–28|157.0452|157.0452|157.0452|194.5282|665.6638|
|8|29–32|157.0452|157.0452|157.0452|194.5282|665.6638|
|9|33–36|157.0452|157.0452|157.0452|194.5282|665.6638|
|10|37–40|157.0452|157.0452|157.0452|194.5282|665.6638|

未标层事件（含输入输出） 19.7347 ms，附加层 0.0000 ms。


## 全程 Top 15

|算子|次数|合计 ms|占比|MFU|MBU|
|---|---:|---:|---:|---:|---:|
| aten.mm.default | 31 | 460.405816 | 6.8262% | 89.9697% | 5.4452% |
| tensor_cast.grouped_rmsnorm.default | 84 | 403.91595 | 5.9887% | — | 79.9667% |
| tensor_cast.linear_attn_chunk_gated_delta_rule.default | 30 | 339.23234 | 5.0296% | 40.6202% | 79.6816% |
| tensor_cast.qsa_indexer.default | 10 | 310.264638 | 4.6001% | 20.6894% | 79.9871% |
| aten.mm.default | 40 | 297.136011 | 4.4055% | 89.9394% | 6.5218% |
| aten.mm.default | 31 | 280.620341 | 4.1606% | 89.9503% | 5.4770% |
| tensor_cast.grouped_rmsnorm.default | 84 | 246.20206 | 3.6503% | — | 79.9454% |
| aten.mm.default | 30 | 222.852008 | 3.3041% | 89.9394% | 6.5218% |
| tensor_cast.linear_attn_chunk_gated_delta_rule.default | 30 | 207.254036 | 3.0729% | 40.5155% | 79.4789% |
| aten.add.Tensor | 82 | 197.231261 | 2.9243% | — | 79.9335% |
| tensor_cast.qsa_indexer.default | 10 | 196.731289 | 2.9168% | 20.6707% | 79.9797% |
| aten.mm.default | 40 | 181.145381 | 2.6858% | 89.9006% | 6.5519% |
| tensor_cast.qsa_sparse_attention.default | 10 | 155.591282 | 2.3069% | 85.9425% | 16.2884% |
| tensor_cast.grouped_matmul_mxfp4_swiglu_quant.default | 40 | 153.734068 | 2.2793% | 86.8166% | 12.7604% |
| aten.mm.default | 81 | 150.728855 | 2.2348% | 89.7582% | 35.5671% |

## 各层调用


展开查看按首次调用排序的算子汇总。利用率按耗时加权，缺失项显示 —。完全相同的层合并。


<details><summary>层 未标层</summary>

|算子|次数|合计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|aten.embedding.default|2|649.254|—|79.51|
|aten.unsqueeze.default|2|0.000|—|—|
|aten.expand.default|4|0.000|—|—|
|aten.slice.Tensor|2|0.000|—|—|
|aten.arange.start|2|4.630|—|10.88|
|aten.detach.default|2|0.000|—|—|
|aten.add.Tensor|4|10.518|—|19.15|
|aten.select.int|2|0.000|—|—|
|aten.view.default|12|0.000|—|—|
|aten.index_select.default|6|53.646|—|62.10|
|aten.repeat.default|2|1615.561|—|79.80|
|tensor_cast.grouped_rmsnorm.default|2|7739.500|—|79.96|
|aten.t.default|6|0.000|—|—|
|aten.mm.default|6|6587.660|83.11|39.44|
|aten._unsafe_view.default|6|0.000|—|—|
|aten.div.Tensor|2|84.578|—|76.22|
|aten.silu.default|2|84.578|—|76.22|
|tensor_cast.hc_gated_stream_mean.default|2|2904.809|—|79.89|

</details>


<details><summary>层 1、3、5、6、7、9、10、11、13、14、15、17、18、19、21、22、23、25、26、27、29、30、31、33、34、35、37、38、39</summary>

|算子|次数|合计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|tensor_cast.grouped_rmsnorm.default|4|15479.000|—|79.96|
|aten.t.default|32|0.000|—|—|
|aten.view.default|48|0.000|—|—|
|aten.mm.default|32|68679.150|85.50|16.36|
|aten._unsafe_view.default|28|0.000|—|—|
|aten.div.Tensor|8|179.674|—|72.88|
|aten.silu.default|6|334.312|—|77.13|
|tensor_cast.hc_gated_stream_mean.default|4|5809.618|—|79.89|
|aten.sigmoid.default|6|14.833|—|15.28|
|aten.mul.Tensor|14|9299.667|—|79.76|
|aten.transpose.int|4|0.000|—|—|
|tensor_cast.linear_attn_causal_conv.default|2|2582.534|—|79.88|
|aten.split_with_sizes.default|2|0.000|—|—|
|tensor_cast.linear_attn_fused_gdn_gating.default|2|1963.053|—|79.84|
|tensor_cast.linear_attn_chunk_gated_delta_rule.default|2|18216.213|40.58|79.60|
|tensor_cast.linear_attn_gated_rmsnorm.default|2|1937.873|—|79.83|
|aten.unsqueeze.default|10|0.000|—|—|
|aten.add.Tensor|6|8714.427|—|79.89|
|aten._to_copy.default|4|132.644|—|75.18|
|aten._softmax.default|2|165.156|—|78.06|
|aten.topk.default|2|92.132|—|76.53|
|aten.sum.dim_IntList|4|2911.642|—|79.78|
|aten.div_.Tensor|2|9.351|—|45.78|
|tensor_cast.init_routing_v2.default|2|2909.845|—|79.89|
|tensor_cast.dynamic_quantize_mxfp4.default|2|3267.410|—|79.90|
|tensor_cast.grouped_matmul_mxfp4_swiglu_quant.default|2|6187.347|86.79|13.17|
|tensor_cast.grouped_matmul_mxfp4.default|2|2993.306|89.70|75.66|
|tensor_cast.unpermute_tokens.default|2|5166.030|—|79.94|

</details>


<details><summary>层 2</summary>

|算子|次数|合计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|tensor_cast.qwen4_ngram_hash.default|2|14.702|—|58.23|
|aten.embedding.default|2|658.696|—|79.51|
|aten.view.default|58|0.000|—|—|
|aten.t.default|36|0.000|—|—|
|aten.mm.default|36|98566.737|86.85|13.25|
|aten._unsafe_view.default|32|0.000|—|—|
|tensor_cast.grouped_rmsnorm.default|10|38697.501|—|79.96|
|tensor_cast.qwen4_ple_gate.default|2|4194.058|—|79.92|
|tensor_cast.qwen4_ple_short_conv.default|2|2582.534|—|79.88|
|aten.add.Tensor|10|16457.918|—|79.90|
|aten.div.Tensor|8|179.674|—|72.88|
|aten.silu.default|6|334.312|—|77.13|
|tensor_cast.hc_gated_stream_mean.default|4|5809.618|—|79.89|
|aten.sigmoid.default|6|14.833|—|15.28|
|aten.mul.Tensor|14|9299.667|—|79.76|
|aten.transpose.int|4|0.000|—|—|
|tensor_cast.linear_attn_causal_conv.default|2|2582.534|—|79.88|
|aten.split_with_sizes.default|2|0.000|—|—|
|tensor_cast.linear_attn_fused_gdn_gating.default|2|1963.053|—|79.84|
|tensor_cast.linear_attn_chunk_gated_delta_rule.default|2|18216.213|40.58|79.60|
|tensor_cast.linear_attn_gated_rmsnorm.default|2|1937.873|—|79.83|
|aten.unsqueeze.default|10|0.000|—|—|
|aten._to_copy.default|4|132.644|—|75.18|
|aten._softmax.default|2|165.156|—|78.06|
|aten.topk.default|2|92.132|—|76.53|
|aten.sum.dim_IntList|4|2911.642|—|79.78|
|aten.div_.Tensor|2|9.351|—|45.78|
|tensor_cast.init_routing_v2.default|2|2909.845|—|79.89|
|tensor_cast.dynamic_quantize_mxfp4.default|2|3267.410|—|79.90|
|tensor_cast.grouped_matmul_mxfp4_swiglu_quant.default|2|6187.347|86.79|13.17|
|tensor_cast.grouped_matmul_mxfp4.default|2|2993.306|89.70|75.66|
|tensor_cast.unpermute_tokens.default|2|5166.030|—|79.94|

</details>


<details><summary>层 4、8、12、16、20、24、28、32、36、40</summary>

|算子|次数|合计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|tensor_cast.grouped_rmsnorm.default|4|15479.000|—|79.96|
|aten.t.default|24|0.000|—|—|
|aten.view.default|88|0.000|—|—|
|aten.mm.default|24|32143.200|81.81|26.83|
|aten._unsafe_view.default|24|0.000|—|—|
|aten.div.Tensor|8|179.674|—|72.88|
|aten.silu.default|6|334.312|—|77.13|
|tensor_cast.hc_gated_stream_mean.default|4|5809.618|—|79.89|
|aten.sigmoid.default|8|1308.081|—|79.02|
|aten.mul.Tensor|16|11237.540|—|79.77|
|aten.transpose.int|8|0.000|—|—|
|tensor_cast.dynamic_quantize_symmetric.default|8|1949.873|—|79.34|
|tensor_cast.fp8_linear.default|8|14397.159|89.75|12.26|
|aten.split.Tensor|2|0.000|—|—|
|aten.clone.default|2|1293.248|—|79.75|
|aten.cat.default|4|88.578|—|72.77|
|tensor_cast.qsa_qk_norm_rope.default|2|1474.550|—|79.78|
|tensor_cast.reshape_and_cache.default|2|326.942|—|79.02|
|aten.slice.Tensor|4|0.000|—|—|
|tensor_cast.qsa_indexer_q_norm_rope.default|2|185.301|—|78.27|
|tensor_cast.qsa_indexer_k_pool_cache.default|2|29.810|—|69.27|
|tensor_cast.qsa_indexer.default|2|50699.593|20.68|79.98|
|aten.select.int|4|0.000|—|—|
|tensor_cast.qsa_sparse_attention.default|2|25042.425|85.94|17.53|
|aten.unsqueeze.default|10|0.000|—|—|
|aten.add.Tensor|6|8714.427|—|79.89|
|aten._to_copy.default|4|132.644|—|75.18|
|aten._softmax.default|2|165.156|—|78.06|
|aten.topk.default|2|92.132|—|76.53|
|aten.sum.dim_IntList|4|2911.642|—|79.78|
|aten.div_.Tensor|2|9.351|—|45.78|
|tensor_cast.init_routing_v2.default|2|2909.845|—|79.89|
|tensor_cast.dynamic_quantize_mxfp4.default|2|3267.410|—|79.90|
|tensor_cast.grouped_matmul_mxfp4_swiglu_quant.default|2|6187.347|86.79|13.17|
|tensor_cast.grouped_matmul_mxfp4.default|2|2993.306|89.70|75.66|
|tensor_cast.unpermute_tokens.default|2|5166.030|—|79.94|

</details>
