
# A3_dual-D1 分层耗时


MTP3 · DP2 · 每副本 BS 60 · 1 个采样步 · 平均时延 19.894 ms


[索引](README.md) · [逐次调用与完整 shape](A3_dual-D1.zip) · [部署校准](../部署校准.md)


原仿真边界点。A3 双 die 和 950 的部署配置另见校准表，不能将本页算子耗时直接用于校准后的 BS。


## 循环与各层耗时（ms）

|循环|层号|GDN ①|GDN ②|GDN ③|QSA ④|合计|
|---|---|---:|---:|---:|---:|---:|
|1|1–4|0.9795|1.1648|0.9795|1.2054|4.3292|
|2|5–8|0.9795|0.9795|0.9795|1.2054|4.1439|
|3|9–12|0.9795|0.9795|0.9795|1.2054|4.1439|
|4|13–16|0.9795|0.9795|0.9795|1.2054|4.1439|
|5|17–20|0.9795|0.9795|0.9795|1.2054|4.1439|
|6|21–24|0.9795|0.9795|0.9795|1.2054|4.1439|
|7|25–28|0.9795|0.9795|0.9795|1.2054|4.1439|
|8|29–32|0.9795|0.9795|0.9795|1.2054|4.1439|
|9|33–36|0.9795|0.9795|0.9795|1.2054|4.1439|
|10|37–40|0.9795|0.9795|0.9795|1.2054|4.1439|

未标层事件（含输入输出） 4.4450 ms，附加层 7.7792 ms。


## 全程 Top 15

|算子|次数|合计 ms|占比|MFU|MBU|
|---|---:|---:|---:|---:|---:|
| tensor_cast.grouped_matmul_quant_int4_swiglu.default | 40 | 10.636071 | 19.7518% | 4.0274% | 58.8718% |
| tensor_cast.grouped_matmul_quant_int4.default | 40 | 5.701303 | 10.5877% | 3.7566% | 57.8952% |
| tensor_cast.qsa_sparse_attention.default | 13 | 3.219722 | 5.9792% | 18.6698% | 58.7887% |
| tensor_cast.grouped_matmul_swiglu.default | 3 | 3.094697 | 5.7470% | 2.2059% | 59.7092% |
| tensor_cast.linear_attn_chunk_gated_delta_rule.default | 30 | 3.070531 | 5.7022% | 14.4973% | 33.6202% |
| aten.mm.default | 3 | 2.991216 | 5.5549% | 17.2948% | 59.6991% |
| tensor_cast.grouped_rmsnorm.default | 90 | 2.193054 | 4.0726% | — | 55.0754% |
| tensor_cast.grouped_matmul.default | 3 | 1.568819 | 2.9134% | 2.1757% | 59.4263% |
| aten.mm.default | 34 | 1.409156 | 2.6169% | 54.9036% | 52.7616% |
| aten.add.Tensor | 88 | 1.159477 | 2.1532% | — | 50.8924% |
| aten.mm.default | 90 | 1.153381 | 2.1419% | 22.1953% | 36.5906% |
| aten.mm.default | 90 | 1.153381 | 2.1419% | 22.1953% | 36.5906% |
| aten.mm.default | 46 | 1.089673 | 2.0236% | 48.0300% | 47.3356% |
| aten.mm.default | 1 | 1.082463 | 2.0102% | 63.7220% | 59.7229% |
| tensor_cast.hc_gated_stream_mean.default | 87 | 0.903226 | 1.6773% | — | 48.4414% |

## 各层调用


展开查看按首次调用排序的算子汇总。利用率按耗时加权，缺失项显示 —。完全相同的层合并。


<details><summary>层 未标层</summary>

|算子|次数|合计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|aten.embedding.default|4|15.458|—|28.95|
|aten.unsqueeze.default|2|0.000|—|—|
|aten.expand.default|3|0.000|—|—|
|aten.slice.Tensor|10|0.000|—|—|
|aten.arange.start|1|2.002|—|0.05|
|aten.detach.default|2|0.000|—|—|
|aten.add.Tensor|2|4.007|—|0.11|
|aten.select.int|19|0.000|—|—|
|aten.view.default|17|0.000|—|—|
|aten.index_select.default|6|15.383|—|13.19|
|aten.repeat.default|1|6.657|—|41.97|
|tensor_cast.grouped_rmsnorm.default|1|24.367|—|55.08|
|aten.t.default|6|0.000|—|—|
|aten.mm.default|6|4099.309|29.59|59.56|
|aten._unsafe_view.default|2|0.000|—|—|
|aten.div.Tensor|1|2.233|—|6.26|
|aten.silu.default|1|2.233|—|6.26|
|tensor_cast.hc_gated_stream_mean.default|1|10.382|—|48.44|
|aten._to_copy.default|7|14.189|—|0.80|
|aten.argmax.default|5|207.618|—|57.11|
|aten.cat.default|3|6.236|—|2.28|
|aten.empty.memory_format|1|2.002|—|0.05|
|aten.copy_.default|8|16.120|—|0.45|
|aten.mul.Tensor|3|6.439|—|4.09|
|aten.cos.default|1|2.175|—|4.82|
|aten.sin.default|1|2.175|—|4.82|
|tensor_cast.shift_and_update_input_ids.default|3|6.015|—|0.15|

</details>


<details><summary>层 1、3、5、6、7、9、10、11、13、14、15、17、18、19、21、22、23、25、26、27、29、30、31、33、34、35、37、38、39</summary>

|算子|次数|合计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|tensor_cast.grouped_rmsnorm.default|2|48.735|—|55.08|
|aten.t.default|16|0.000|—|—|
|aten.view.default|24|0.000|—|—|
|aten.mm.default|16|207.232|29.98|36.84|
|aten._unsafe_view.default|14|0.000|—|—|
|aten.div.Tensor|4|8.473|—|3.35|
|aten.silu.default|3|6.931|—|8.06|
|tensor_cast.hc_gated_stream_mean.default|2|20.764|—|48.44|
|aten.sigmoid.default|3|6.008|—|0.08|
|aten.mul.Tensor|7|40.791|—|39.41|
|aten.transpose.int|2|0.000|—|—|
|tensor_cast.linear_attn_causal_conv.default|1|9.513|—|47.39|
|aten.split_with_sizes.default|1|0.000|—|—|
|tensor_cast.linear_attn_fused_gdn_gating.default|1|7.661|—|44.34|
|tensor_cast.linear_attn_chunk_gated_delta_rule.default|1|102.351|14.50|33.62|
|tensor_cast.linear_attn_gated_rmsnorm.default|1|7.588|—|44.19|
|aten.unsqueeze.default|5|0.000|—|—|
|aten.add.Tensor|3|31.146|—|48.44|
|aten._to_copy.default|2|4.360|—|4.96|
|aten._softmax.default|1|2.466|—|11.33|
|aten.topk.default|1|2.255|—|6.78|
|aten.sum.dim_IntList|2|12.390|—|40.63|
|aten.div_.Tensor|1|2.015|—|0.46|
|tensor_cast.init_routing_v2.default|1|10.396|—|48.46|
|tensor_cast.dynamic_quantize_symmetric.default|2|23.091|—|36.34|
|tensor_cast.grouped_matmul_quant_int4_swiglu.default|1|265.902|4.03|58.87|
|tensor_cast.grouped_matmul_quant_int4.default|1|142.533|3.76|57.90|
|tensor_cast.unpermute_tokens.default|1|16.916|—|52.91|

</details>


<details><summary>层 2</summary>

|算子|次数|合计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|tensor_cast.qwen4_ngram_hash.default|1|2.031|—|0.92|
|aten.embedding.default|1|3.892|—|29.17|
|aten.view.default|29|0.000|—|—|
|aten.t.default|18|0.000|—|—|
|aten.mm.default|18|263.488|34.38|39.51|
|aten._unsafe_view.default|16|0.000|—|—|
|tensor_cast.grouped_rmsnorm.default|5|121.836|—|55.08|
|tensor_cast.qwen4_ple_gate.default|1|14.107|—|51.49|
|tensor_cast.qwen4_ple_short_conv.default|1|9.513|—|47.39|
|aten.add.Tensor|5|57.497|—|49.56|
|aten.div.Tensor|4|8.473|—|3.35|
|aten.silu.default|3|6.931|—|8.06|
|tensor_cast.hc_gated_stream_mean.default|2|20.764|—|48.44|
|aten.sigmoid.default|3|6.008|—|0.08|
|aten.mul.Tensor|7|40.791|—|39.41|
|aten.transpose.int|2|0.000|—|—|
|tensor_cast.linear_attn_causal_conv.default|1|9.513|—|47.39|
|aten.split_with_sizes.default|1|0.000|—|—|
|tensor_cast.linear_attn_fused_gdn_gating.default|1|7.661|—|44.34|
|tensor_cast.linear_attn_chunk_gated_delta_rule.default|1|102.351|14.50|33.62|
|tensor_cast.linear_attn_gated_rmsnorm.default|1|7.588|—|44.19|
|aten.unsqueeze.default|5|0.000|—|—|
|aten._to_copy.default|2|4.360|—|4.96|
|aten._softmax.default|1|2.466|—|11.33|
|aten.topk.default|1|2.255|—|6.78|
|aten.sum.dim_IntList|2|12.390|—|40.63|
|aten.div_.Tensor|1|2.015|—|0.46|
|tensor_cast.init_routing_v2.default|1|10.396|—|48.46|
|tensor_cast.dynamic_quantize_symmetric.default|2|23.091|—|36.34|
|tensor_cast.grouped_matmul_quant_int4_swiglu.default|1|265.902|4.03|58.87|
|tensor_cast.grouped_matmul_quant_int4.default|1|142.533|3.76|57.90|
|tensor_cast.unpermute_tokens.default|1|16.916|—|52.91|

</details>


<details><summary>层 4、8、12、16、20、24、28、32、36、40</summary>

|算子|次数|合计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|tensor_cast.grouped_rmsnorm.default|2|48.735|—|55.08|
|aten.t.default|12|0.000|—|—|
|aten.view.default|44|0.000|—|—|
|aten.mm.default|12|129.958|21.41|32.30|
|aten._unsafe_view.default|12|0.000|—|—|
|aten.div.Tensor|4|8.473|—|3.35|
|aten.silu.default|3|6.931|—|8.06|
|tensor_cast.hc_gated_stream_mean.default|2|20.764|—|48.44|
|aten.sigmoid.default|4|11.733|—|19.09|
|aten.mul.Tensor|8|48.378|—|40.16|
|aten.transpose.int|4|0.000|—|—|
|tensor_cast.dynamic_quantize_symmetric.default|6|36.679|—|32.02|
|tensor_cast.static_quant_linear.default|4|45.468|28.34|33.61|
|aten.split.Tensor|1|0.000|—|—|
|aten.clone.default|1|5.725|—|39.04|
|aten.cat.default|2|4.233|—|3.30|
|tensor_cast.qsa_qk_norm_rope.default|1|6.250|—|40.80|
|tensor_cast.reshape_and_cache.default|1|2.933|—|19.09|
|aten.slice.Tensor|2|0.000|—|—|
|tensor_cast.qsa_indexer_q_norm_rope.default|1|2.524|—|12.46|
|tensor_cast.qsa_indexer_k_pool_cache.default|1|2.075|—|2.16|
|tensor_cast.qsa_indexer.default|1|86.455|1.60|56.53|
|aten.select.int|2|0.000|—|—|
|tensor_cast.qsa_sparse_attention.default|1|247.671|18.67|58.79|
|aten.unsqueeze.default|5|0.000|—|—|
|aten.add.Tensor|3|31.146|—|48.44|
|aten._to_copy.default|2|4.360|—|4.96|
|aten._softmax.default|1|2.466|—|11.33|
|aten.topk.default|1|2.255|—|6.78|
|aten.sum.dim_IntList|2|12.390|—|40.63|
|aten.div_.Tensor|1|2.015|—|0.46|
|tensor_cast.init_routing_v2.default|1|10.396|—|48.46|
|tensor_cast.grouped_matmul_quant_int4_swiglu.default|1|265.902|4.03|58.87|
|tensor_cast.grouped_matmul_quant_int4.default|1|142.533|3.76|57.90|
|tensor_cast.unpermute_tokens.default|1|16.916|—|52.91|

</details>


<details><summary>层 41、42、43</summary>

|算子|次数|合计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|aten._to_copy.default|9|51.934|—|39.20|
|aten.pow.Tensor_Scalar|3|28.352|—|47.30|
|aten.mean.dim|4|23.838|—|39.86|
|aten.add_.Scalar|2|4.004|—|0.05|
|aten.rsqrt.default|3|6.011|—|0.11|
|aten.mul.Tensor|15|118.302|—|44.78|
|aten.cat.default|3|9.958|—|23.85|
|aten.t.default|19|0.000|—|—|
|aten.view.default|47|0.000|—|—|
|aten.mm.default|19|245.731|29.41|36.80|
|aten._unsafe_view.default|19|0.000|—|—|
|aten.repeat.default|1|6.657|—|41.97|
|tensor_cast.grouped_rmsnorm.default|2|48.735|—|55.08|
|aten.div.Tensor|5|10.706|—|3.96|
|aten.silu.default|4|9.164|—|7.62|
|tensor_cast.hc_gated_stream_mean.default|2|20.764|—|48.44|
|aten.sigmoid.default|5|21.184|—|31.68|
|aten.split.Tensor|1|0.000|—|—|
|aten.clone.default|1|5.725|—|39.04|
|tensor_cast.qsa_qk_norm_rope.default|1|6.250|—|40.80|
|tensor_cast.reshape_and_cache.default|1|2.933|—|19.09|
|aten.slice.Tensor|2|0.000|—|—|
|tensor_cast.qsa_indexer_q_norm_rope.default|1|2.524|—|12.46|
|tensor_cast.qsa_indexer.default|1|86.455|3.39|56.53|
|aten.select.int|2|0.000|—|—|
|tensor_cast.qsa_sparse_attention.default|1|247.671|18.67|58.79|
|aten.unsqueeze.default|5|0.000|—|—|
|aten.add.Tensor|5|35.215|—|42.96|
|aten._softmax.default|1|2.466|—|11.33|
|aten.topk.default|1|2.255|—|6.78|
|aten.sum.dim_IntList|2|12.390|—|40.63|
|aten.div_.Tensor|1|2.015|—|0.46|
|tensor_cast.init_routing_v2.default|1|10.396|—|48.46|
|tensor_cast.grouped_matmul_swiglu.default|1|1031.566|2.21|59.71|
|tensor_cast.grouped_matmul.default|1|522.940|2.18|59.43|
|tensor_cast.unpermute_tokens.default|1|16.916|—|52.91|

</details>
