
# H200-P2 分层耗时


满载 · H200 · 每副本 BS 5 · 8 个采样步 · 平均时延 13015.533 ms


[索引](README.md) · [逐次调用与完整 shape](H200-P2.zip) · [部署校准](../部署校准.md)


原仿真边界点。A3 双 die 和 950 的部署配置另见校准表，不能将本页算子耗时直接用于校准后的 BS。


## 循环与各层耗时（ms）

|循环|层号|GDN ①|GDN ②|GDN ③|QSA ④|合计|
|---|---|---:|---:|---:|---:|---:|
|1|1–4|308.5369|437.2270|308.5369|356.3663|1410.6670|
|2|5–8|308.5369|308.5369|308.5369|356.3663|1281.9769|
|3|9–12|308.5369|308.5369|308.5369|356.3663|1281.9769|
|4|13–16|308.5369|308.5369|308.5369|356.3663|1281.9769|
|5|17–20|308.5369|308.5369|308.5369|356.3663|1281.9769|
|6|21–24|308.5369|308.5369|308.5369|356.3663|1281.9769|
|7|25–28|308.5369|308.5369|308.5369|356.3663|1281.9769|
|8|29–32|308.5369|308.5369|308.5369|356.3663|1281.9769|
|9|33–36|308.5369|308.5369|308.5369|356.3663|1281.9769|
|10|37–40|308.5369|308.5369|308.5369|356.3663|1281.9769|

未标层事件（含输入输出） 40.8188 ms，附加层 0.0000 ms。


## 全程 Top 15

|算子|次数|合计 ms|占比|MFU|MBU|
|---|---:|---:|---:|---:|---:|
| tensor_cast.grouped_rmsnorm.default | 672 | 1504.585612 | 11.5833% | — | 74.9330% |
| aten.mm.default | 328 | 1303.306837 | 10.0337% | 69.9119% | 8.9723% |
| tensor_cast.linear_attn_chunk_gated_delta_rule.default | 240 | 1268.881485 | 9.7687% | 18.0525% | 74.3616% |
| aten.add.Tensor | 656 | 735.03558 | 5.6588% | — | 74.8661% |
| tensor_cast.grouped_matmul_fp8_swiglu.default | 320 | 644.572431 | 4.9623% | 68.9560% | 26.4134% |
| aten.mm.default | 320 | 636.559433 | 4.9007% | 69.8241% | 10.7181% |
| tensor_cast.hc_gated_stream_mean.default | 648 | 544.877798 | 4.1948% | — | 74.8216% |
| tensor_cast.unpermute_tokens.default | 320 | 478.324622 | 3.6825% | — | 74.8996% |
| aten.mul.Tensor | 320 | 477.975097 | 3.6798% | — | 74.8996% |
| aten.mm.default | 240 | 477.419575 | 3.6755% | 69.8241% | 10.7181% |
| tensor_cast.dynamic_quantize_symmetric.default | 320 | 422.890948 | 3.2557% | — | 63.5176% |
| aten.mm.default | 648 | 324.688213 | 2.4997% | 69.3015% | 57.7238% |
| aten.mm.default | 648 | 324.688213 | 2.4997% | 69.3015% | 57.7238% |
| tensor_cast.grouped_matmul_fp8.default | 320 | 319.079716 | 2.4565% | 69.6490% | 68.8031% |
| aten.mul.Tensor | 640 | 299.658126 | 2.3070% | — | 74.6796% |

## 各层调用


展开查看按首次调用排序的算子汇总。利用率按耗时加权，缺失项显示 —。完全相同的层合并。


<details><summary>层 未标层</summary>

|算子|次数|合计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|aten.embedding.default|8|1508.764|—|74.20|
|aten.unsqueeze.default|8|0.000|—|—|
|aten.expand.default|16|0.000|—|—|
|aten.slice.Tensor|8|0.000|—|—|
|aten.arange.start|8|17.456|—|6.26|
|aten.detach.default|8|0.000|—|—|
|aten.add.Tensor|16|37.825|—|11.55|
|aten.select.int|8|0.000|—|—|
|aten.view.default|48|0.000|—|—|
|aten.index_select.default|24|144.211|—|50.04|
|aten.repeat.default|8|3744.270|—|74.68|
|tensor_cast.grouped_rmsnorm.default|8|17911.733|—|74.93|
|aten.t.default|24|0.000|—|—|
|aten.mm.default|24|10322.820|54.22|61.29|
|aten._unsafe_view.default|24|0.000|—|—|
|aten.div.Tensor|8|202.414|—|69.07|
|aten.silu.default|8|202.414|—|69.07|
|tensor_cast.hc_gated_stream_mean.default|8|6726.886|—|74.82|

</details>


<details><summary>层 1、3、5、6、7、9、10、11、13、14、15、17、18、19、21、22、23、25、26、27、29、30、31、33、34、35、37、38、39</summary>

|算子|次数|合计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|tensor_cast.grouped_rmsnorm.default|16|35823.467|—|74.93|
|aten.t.default|128|0.000|—|—|
|aten.view.default|192|0.000|—|—|
|aten.mm.default|128|95184.454|63.75|25.67|
|aten._unsafe_view.default|112|0.000|—|—|
|aten.div.Tensor|32|442.652|—|64.16|
|aten.silu.default|24|793.654|—|70.46|
|tensor_cast.hc_gated_stream_mean.default|16|13453.773|—|74.82|
|aten.sigmoid.default|24|54.554|—|9.01|
|aten.mul.Tensor|56|21561.569|—|74.61|
|aten.transpose.int|16|0.000|—|—|
|tensor_cast.linear_attn_causal_conv.default|8|5981.378|—|74.80|
|aten.split_with_sizes.default|8|0.000|—|—|
|tensor_cast.linear_attn_fused_gdn_gating.default|8|4548.179|—|74.74|
|tensor_cast.linear_attn_chunk_gated_delta_rule.default|8|42296.049|18.05|74.36|
|tensor_cast.linear_attn_gated_rmsnorm.default|8|4489.925|—|74.73|
|aten.unsqueeze.default|40|0.000|—|—|
|aten.add.Tensor|24|20180.659|—|74.82|
|aten._to_copy.default|16|320.358|—|67.51|
|aten._softmax.default|8|388.827|—|71.91|
|aten.topk.default|8|219.890|—|69.54|
|aten.sum.dim_IntList|16|6749.440|—|74.64|
|aten.div_.Tensor|8|28.379|—|32.72|
|tensor_cast.init_routing_v2.default|8|6738.537|—|74.82|
|tensor_cast.dynamic_quantize_symmetric.default|16|13231.711|—|63.46|
|tensor_cast.grouped_matmul_fp8_swiglu.default|8|16114.311|68.96|26.41|
|tensor_cast.grouped_matmul_fp8.default|8|7976.993|69.65|68.80|
|tensor_cast.unpermute_tokens.default|8|11958.116|—|74.90|

</details>


<details><summary>层 2</summary>

|算子|次数|合计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|tensor_cast.qwen4_ngram_hash.default|8|40.759|—|45.56|
|aten.embedding.default|8|1530.610|—|74.22|
|aten.view.default|232|0.000|—|—|
|aten.t.default|144|0.000|—|—|
|aten.mm.default|144|134949.418|65.55|21.06|
|aten._unsafe_view.default|128|0.000|—|—|
|tensor_cast.grouped_rmsnorm.default|40|89558.667|—|74.93|
|tensor_cast.qwen4_ple_gate.default|8|9709.503|—|74.88|
|tensor_cast.qwen4_ple_short_conv.default|8|5981.378|—|74.80|
|aten.add.Tensor|40|38108.356|—|74.84|
|aten.div.Tensor|32|442.652|—|64.16|
|aten.silu.default|24|793.654|—|70.46|
|tensor_cast.hc_gated_stream_mean.default|16|13453.773|—|74.82|
|aten.sigmoid.default|24|54.554|—|9.01|
|aten.mul.Tensor|56|21561.569|—|74.61|
|aten.transpose.int|16|0.000|—|—|
|tensor_cast.linear_attn_causal_conv.default|8|5981.378|—|74.80|
|aten.split_with_sizes.default|8|0.000|—|—|
|tensor_cast.linear_attn_fused_gdn_gating.default|8|4548.179|—|74.74|
|tensor_cast.linear_attn_chunk_gated_delta_rule.default|8|42296.049|18.05|74.36|
|tensor_cast.linear_attn_gated_rmsnorm.default|8|4489.925|—|74.73|
|aten.unsqueeze.default|40|0.000|—|—|
|aten._to_copy.default|16|320.358|—|67.51|
|aten._softmax.default|8|388.827|—|71.91|
|aten.topk.default|8|219.890|—|69.54|
|aten.sum.dim_IntList|16|6749.440|—|74.64|
|aten.div_.Tensor|8|28.379|—|32.72|
|tensor_cast.init_routing_v2.default|8|6738.537|—|74.82|
|tensor_cast.dynamic_quantize_symmetric.default|16|13231.711|—|63.46|
|tensor_cast.grouped_matmul_fp8_swiglu.default|8|16114.311|68.96|26.41|
|tensor_cast.grouped_matmul_fp8.default|8|7976.993|69.65|68.80|
|tensor_cast.unpermute_tokens.default|8|11958.116|—|74.90|

</details>


<details><summary>层 4、8、12、16、20、24、28、32、36、40</summary>

|算子|次数|合计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|tensor_cast.grouped_rmsnorm.default|16|35823.467|—|74.93|
|aten.t.default|128|0.000|—|—|
|aten.view.default|320|0.000|—|—|
|aten.mm.default|128|84244.082|64.00|28.17|
|aten._unsafe_view.default|128|0.000|—|—|
|aten.div.Tensor|32|442.652|—|64.16|
|aten.silu.default|24|793.654|—|70.46|
|tensor_cast.hc_gated_stream_mean.default|16|13453.773|—|74.82|
|aten.sigmoid.default|32|3053.170|—|73.43|
|aten.mul.Tensor|64|26051.493|—|74.63|
|aten.split.Tensor|8|0.000|—|—|
|aten.clone.default|8|2998.616|—|74.60|
|aten.cat.default|16|218.414|—|64.01|
|tensor_cast.qsa_qk_norm_rope.default|8|3418.049|—|74.65|
|tensor_cast.reshape_and_cache.default|8|763.110|—|73.43|
|aten.slice.Tensor|16|0.000|—|—|
|tensor_cast.qsa_indexer_q_norm_rope.default|8|435.431|—|72.24|
|tensor_cast.qsa_indexer_k_pool_cache.default|8|75.711|—|59.15|
|tensor_cast.qsa_indexer.default|8|67760.585|18.45|74.96|
|aten.select.int|16|0.000|—|—|
|tensor_cast.qsa_sparse_attention.default|8|32926.872|67.02|21.18|
|aten.unsqueeze.default|40|0.000|—|—|
|aten.add.Tensor|24|20180.659|—|74.82|
|aten._to_copy.default|16|320.358|—|67.51|
|aten._softmax.default|8|388.827|—|71.91|
|aten.topk.default|8|219.890|—|69.54|
|aten.sum.dim_IntList|16|6749.440|—|74.64|
|aten.div_.Tensor|8|28.379|—|32.72|
|tensor_cast.init_routing_v2.default|8|6738.537|—|74.82|
|tensor_cast.dynamic_quantize_symmetric.default|16|13231.711|—|63.46|
|tensor_cast.grouped_matmul_fp8_swiglu.default|8|16114.311|68.96|26.41|
|tensor_cast.grouped_matmul_fp8.default|8|7976.993|69.65|68.80|
|tensor_cast.unpermute_tokens.default|8|11958.116|—|74.90|

</details>
