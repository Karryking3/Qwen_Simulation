
# H20-P2 分层耗时


满载 · H20 · 每副本 BS 1 · 4 个采样步 · 平均时延 7619.184 ms


[索引](README.md) · [逐次调用与完整 shape](H20-P2.zip) · [部署校准](../部署校准.md)


原仿真边界点。A3 双 die 和 950 的部署配置另见校准表，不能将本页算子耗时直接用于校准后的 BS。


## 循环与各层耗时（ms）

|循环|层号|GDN ①|GDN ②|GDN ③|QSA ④|合计|
|---|---|---:|---:|---:|---:|---:|
|1|1–4|179.1228|245.6427|179.1228|215.6185|819.5068|
|2|5–8|179.1228|179.1228|179.1228|215.6185|752.9868|
|3|9–12|179.1228|179.1228|179.1228|215.6185|752.9868|
|4|13–16|179.1228|179.1228|179.1228|215.6185|752.9868|
|5|17–20|179.1228|179.1228|179.1228|215.6185|752.9868|
|6|21–24|179.1228|179.1228|179.1228|215.6185|752.9868|
|7|25–28|179.1228|179.1228|179.1228|215.6185|752.9868|
|8|29–32|179.1228|179.1228|179.1228|215.6185|752.9868|
|9|33–36|179.1228|179.1228|179.1228|215.6185|752.9868|
|10|37–40|179.1228|179.1228|179.1228|215.6185|752.9868|

未标层事件（含输入输出） 17.5328 ms，附加层 0.0000 ms。


## 全程 Top 15

|算子|次数|合计 ms|占比|MFU|MBU|
|---|---:|---:|---:|---:|---:|
| aten.mm.default | 164 | 1523.792187 | 20.0132% | 79.9570% | 1.8960% |
| tensor_cast.grouped_matmul_fp8_swiglu.default | 160 | 747.983826 | 9.8239% | 79.4577% | 7.1888% |
| aten.mm.default | 160 | 743.713262 | 9.7678% | 79.9139% | 2.2559% |
| aten.mm.default | 120 | 557.784947 | 7.3259% | 79.9139% | 2.2559% |
| tensor_cast.linear_attn_chunk_gated_delta_rule.default | 120 | 423.110667 | 5.5571% | 72.4283% | 53.5303% |
| aten.mm.default | 324 | 377.719839 | 4.9609% | 79.6569% | 11.9626% |
| aten.mm.default | 324 | 377.719839 | 4.9609% | 79.6569% | 11.9626% |
| tensor_cast.grouped_matmul_fp8.default | 160 | 372.256631 | 4.8892% | 79.8281% | 15.8981% |
| tensor_cast.grouped_rmsnorm.default | 336 | 338.902395 | 4.4511% | — | 79.8414% |
| aten.mm.default | 400 | 234.160394 | 3.0754% | 79.3167% | 7.2544% |
| aten.add.Tensor | 328 | 165.743805 | 2.1769% | — | 79.6834% |
| tensor_cast.hc_gated_stream_mean.default | 324 | 122.953905 | 1.6149% | — | 79.5784% |
| tensor_cast.dynamic_quantize_symmetric.default | 160 | 115.067578 | 1.5113% | — | 56.0249% |
| tensor_cast.unpermute_tokens.default | 160 | 107.79904 | 1.4158% | — | 79.7625% |
| aten.mul.Tensor | 160 | 107.720397 | 1.4148% | — | 79.7623% |

## 各层调用


展开查看按首次调用排序的算子汇总。利用率按耗时加权，缺失项显示 —。完全相同的层合并。


<details><summary>层 未标层</summary>

|算子|次数|合计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|aten.embedding.default|4|343.872|—|78.14|
|aten.unsqueeze.default|4|0.000|—|—|
|aten.expand.default|8|0.000|—|—|
|aten.slice.Tensor|4|0.000|—|—|
|aten.arange.start|4|8.328|—|3.15|
|aten.detach.default|4|0.000|—|—|
|aten.add.Tensor|8|17.311|—|6.06|
|aten.select.int|4|0.000|—|—|
|aten.view.default|24|0.000|—|—|
|aten.index_select.default|12|45.637|—|37.93|
|aten.repeat.default|4|846.861|—|79.24|
|tensor_cast.grouped_rmsnorm.default|4|4034.552|—|79.84|
|aten.t.default|12|0.000|—|—|
|aten.mm.default|12|10618.440|70.22|20.09|
|aten._unsafe_view.default|12|0.000|—|—|
|aten.div.Tensor|4|49.943|—|67.19|
|aten.silu.default|4|49.943|—|67.19|
|tensor_cast.hc_gated_stream_mean.default|4|1517.949|—|79.58|

</details>


<details><summary>层 1、3、5、6、7、9、10、11、13、14、15、17、18、19、21、22、23、25、26、27、29、30、31、33、34、35、37、38、39</summary>

|算子|次数|合计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|tensor_cast.grouped_rmsnorm.default|8|8069.105|—|79.84|
|aten.t.default|64|0.000|—|—|
|aten.view.default|96|0.000|—|—|
|aten.mm.default|64|103161.742|78.66|5.74|
|aten._unsafe_view.default|56|0.000|—|—|
|aten.div.Tensor|16|117.197|—|58.16|
|aten.silu.default|12|191.772|—|69.99|
|tensor_cast.hc_gated_stream_mean.default|8|3035.899|—|79.58|
|aten.sigmoid.default|12|25.475|—|4.63|
|aten.mul.Tensor|28|4882.153|—|79.08|
|aten.transpose.int|8|0.000|—|—|
|tensor_cast.linear_attn_causal_conv.default|4|1350.259|—|79.53|
|aten.split_with_sizes.default|4|0.000|—|—|
|tensor_cast.linear_attn_fused_gdn_gating.default|4|1027.740|—|79.38|
|tensor_cast.linear_attn_chunk_gated_delta_rule.default|4|14103.689|72.43|53.53|
|tensor_cast.linear_attn_gated_rmsnorm.default|4|1014.633|—|79.37|
|aten.unsqueeze.default|20|0.000|—|—|
|aten.add.Tensor|12|4553.848|—|79.58|
|aten._to_copy.default|8|80.881|—|64.17|
|aten._softmax.default|4|91.886|—|73.03|
|aten.topk.default|4|53.875|—|68.12|
|aten.sum.dim_IntList|8|1527.424|—|79.16|
|aten.div_.Tensor|4|10.785|—|20.66|
|tensor_cast.init_routing_v2.default|4|1520.571|—|79.58|
|tensor_cast.dynamic_quantize_symmetric.default|8|3602.845|—|55.94|
|tensor_cast.grouped_matmul_fp8_swiglu.default|4|18699.596|79.46|7.19|
|tensor_cast.grouped_matmul_fp8.default|4|9306.416|79.83|15.90|
|tensor_cast.unpermute_tokens.default|4|2694.976|—|79.76|

</details>


<details><summary>层 2</summary>

|算子|次数|合计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|tensor_cast.qwen4_ngram_hash.default|4|13.571|—|32.84|
|aten.embedding.default|4|348.787|—|78.17|
|aten.view.default|116|0.000|—|—|
|aten.t.default|72|0.000|—|—|
|aten.mm.default|72|149633.821|79.05|4.61|
|aten._unsafe_view.default|64|0.000|—|—|
|tensor_cast.grouped_rmsnorm.default|20|20172.762|—|79.84|
|tensor_cast.qwen4_ple_gate.default|4|2189.038|—|79.71|
|tensor_cast.qwen4_ple_short_conv.default|4|1350.259|—|79.53|
|aten.add.Tensor|20|8596.380|—|79.63|
|aten.div.Tensor|16|117.197|—|58.16|
|aten.silu.default|12|191.772|—|69.99|
|tensor_cast.hc_gated_stream_mean.default|8|3035.899|—|79.58|
|aten.sigmoid.default|12|25.475|—|4.63|
|aten.mul.Tensor|28|4882.153|—|79.08|
|aten.transpose.int|8|0.000|—|—|
|tensor_cast.linear_attn_causal_conv.default|4|1350.259|—|79.53|
|aten.split_with_sizes.default|4|0.000|—|—|
|tensor_cast.linear_attn_fused_gdn_gating.default|4|1027.740|—|79.38|
|tensor_cast.linear_attn_chunk_gated_delta_rule.default|4|14103.689|72.43|53.53|
|tensor_cast.linear_attn_gated_rmsnorm.default|4|1014.633|—|79.37|
|aten.unsqueeze.default|20|0.000|—|—|
|aten._to_copy.default|8|80.881|—|64.17|
|aten._softmax.default|4|91.886|—|73.03|
|aten.topk.default|4|53.875|—|68.12|
|aten.sum.dim_IntList|8|1527.424|—|79.16|
|aten.div_.Tensor|4|10.785|—|20.66|
|tensor_cast.init_routing_v2.default|4|1520.571|—|79.58|
|tensor_cast.dynamic_quantize_symmetric.default|8|3602.845|—|55.94|
|tensor_cast.grouped_matmul_fp8_swiglu.default|4|18699.596|79.46|7.19|
|tensor_cast.grouped_matmul_fp8.default|4|9306.416|79.83|15.90|
|tensor_cast.unpermute_tokens.default|4|2694.976|—|79.76|

</details>


<details><summary>层 4、8、12、16、20、24、28、32、36、40</summary>

|算子|次数|合计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|tensor_cast.grouped_rmsnorm.default|8|8069.105|—|79.84|
|aten.t.default|64|0.000|—|—|
|aten.view.default|160|0.000|—|—|
|aten.mm.default|64|91793.009|78.53|6.26|
|aten._unsafe_view.default|64|0.000|—|—|
|aten.div.Tensor|16|117.197|—|58.16|
|aten.silu.default|12|191.772|—|69.99|
|tensor_cast.hc_gated_stream_mean.default|8|3035.899|—|79.58|
|aten.sigmoid.default|16|704.563|—|76.37|
|aten.mul.Tensor|32|5896.786|—|79.13|
|aten.split.Tensor|4|0.000|—|—|
|aten.clone.default|4|679.089|—|79.06|
|aten.cat.default|8|57.943|—|57.91|
|tensor_cast.qsa_qk_norm_rope.default|4|773.462|—|79.17|
|tensor_cast.reshape_and_cache.default|4|176.100|—|76.37|
|aten.slice.Tensor|8|0.000|—|—|
|tensor_cast.qsa_indexer_q_norm_rope.default|4|102.372|—|73.75|
|tensor_cast.qsa_indexer_k_pool_cache.default|4|21.435|—|50.14|
|tensor_cast.qsa_indexer.default|4|24227.420|76.66|55.84|
|aten.select.int|8|0.000|—|—|
|tensor_cast.qsa_sparse_attention.default|4|37629.293|78.41|3.62|
|aten.unsqueeze.default|20|0.000|—|—|
|aten.add.Tensor|12|4553.848|—|79.58|
|aten._to_copy.default|8|80.881|—|64.17|
|aten._softmax.default|4|91.886|—|73.03|
|aten.topk.default|4|53.875|—|68.12|
|aten.sum.dim_IntList|8|1527.424|—|79.16|
|aten.div_.Tensor|4|10.785|—|20.66|
|tensor_cast.init_routing_v2.default|4|1520.571|—|79.58|
|tensor_cast.dynamic_quantize_symmetric.default|8|3602.845|—|55.94|
|tensor_cast.grouped_matmul_fp8_swiglu.default|4|18699.596|79.46|7.19|
|tensor_cast.grouped_matmul_fp8.default|4|9306.416|79.83|15.90|
|tensor_cast.unpermute_tokens.default|4|2694.976|—|79.76|

</details>
