
# H20_NVFP4-1M 分层耗时


MTP3 · TP1 · 每副本 BS 7 · 展示中间步 · 平均 TPOT 11.077 ms


[索引](README.md) · [逐次调用与完整 shape](H20_NVFP4-1M.zip) · [部署校准](../部署校准.md)


[最新部署仿真](../decode.md)。表中为中间步，时延来自三点回放。NVFP4 页按流量近似，附件 shape 与 dtype 来自底层 BF16 图。


## 循环与各层耗时（ms）

|循环|层号|GDN ①|GDN ②|GDN ③|QSA ④|合计|
|---|---|---:|---:|---:|---:|---:|
|1|1–4|0.4767|0.5224|0.4767|1.0698|2.5457|
|2|5–8|0.4767|0.4767|0.4767|1.0698|2.5000|
|3|9–12|0.4767|0.4767|0.4767|1.0698|2.5000|
|4|13–16|0.4767|0.4767|0.4767|1.0698|2.5000|
|5|17–20|0.4767|0.4767|0.4767|1.0698|2.5000|
|6|21–24|0.4767|0.4767|0.4767|1.0698|2.5000|
|7|25–28|0.4767|0.4767|0.4767|1.0698|2.5000|
|8|29–32|0.4767|0.4767|0.4767|1.0698|2.5000|
|9|33–36|0.4767|0.4767|0.4767|1.0698|2.5000|
|10|37–40|0.4767|0.4767|0.4767|1.0698|2.5000|

未标层事件（含输入输出） 1.4214 ms，附加层 3.4879 ms。


## 全程 Top 15

|算子|次数|合计 ms|占比|MFU|MBU|
|---|---:|---:|---:|---:|---:|
| tensor_cast.qsa_sparse_attention.default | 13 | 6.699322 | 22.3644% | 80.0329% | 0.4299% |
| tensor_cast.grouped_matmul_fp8_swiglu.default | 43 | 6.549015 | 21.8626% | 2.0841% | 77.3737% |
| tensor_cast.grouped_matmul_fp8.default | 43 | 3.409754 | 11.3828% | 2.0014% | 74.9556% |
| tensor_cast.linear_attn_chunk_gated_delta_rule.default | 30 | 1.552955 | 5.1842% | 9.6355% | 7.5592% |
| tensor_cast.qsa_indexer.default | 10 | 1.20709 | 4.0296% | 42.0520% | 63.9210% |
| aten.mm.default | 3 | 0.971835 | 3.2443% | 14.8504% | 78.7652% |
| aten.mm.default | 44 | 0.689258 | 2.3010% | 40.5244% | 54.4653% |
| aten.mm.default | 112 | 0.638418 | 2.1312% | 6.9605% | 9.8265% |
| aten.mm.default | 90 | 0.58127 | 1.9405% | 12.2863% | 18.0667% |
| aten.mm.default | 90 | 0.58127 | 1.9405% | 12.2863% | 18.0667% |
| aten.mm.default | 46 | 0.476118 | 1.5894% | 30.6661% | 41.3542% |
| aten.mm.default | 86 | 0.444096 | 1.4825% | 0.2401% | 2.5393% |
| tensor_cast.qsa_indexer.default | 3 | 0.362127 | 1.2089% | 42.0520% | 63.9210% |
| aten.mm.default | 1 | 0.327231 | 1.0924% | 58.8049% | 78.7776% |
| aten.mm.default | 30 | 0.310512 | 1.0366% | 30.6661% | 41.3542% |

## 各层调用


展开查看按首次调用排序的算子汇总。利用率按耗时加权，缺失项显示 —。完全相同的层合并。


<details><summary>层 未标层</summary>

|算子|次数|合计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|aten.embedding.default|4|8.287|—|2.77|
|aten.unsqueeze.default|2|0.000|—|—|
|aten.expand.default|3|0.000|—|—|
|aten.slice.Tensor|10|0.000|—|—|
|aten.arange.start|1|2.000|—|0.00|
|aten.detach.default|2|0.000|—|—|
|aten.add.Tensor|2|4.000|—|0.01|
|aten.select.int|19|0.000|—|—|
|aten.view.default|17|0.000|—|—|
|aten.index_select.default|6|12.130|—|0.86|
|aten.repeat.default|1|2.179|—|6.58|
|tensor_cast.grouped_rmsnorm.default|1|2.865|—|24.16|
|aten.t.default|6|0.000|—|—|
|aten.mm.default|6|1311.983|25.79|78.17|
|aten._unsafe_view.default|2|0.000|—|—|
|aten.div.Tensor|1|2.009|—|0.36|
|aten.silu.default|1|2.009|—|0.36|
|tensor_cast.hc_gated_stream_mean.default|1|2.323|—|11.11|
|aten._to_copy.default|7|14.007|—|0.04|
|aten.argmax.default|5|17.605|—|34.56|
|aten.cat.default|3|6.009|—|0.12|
|aten.empty.memory_format|1|2.000|—|0.00|
|aten.copy_.default|8|16.005|—|0.02|
|aten.mul.Tensor|3|6.017|—|0.23|
|aten.cos.default|1|2.007|—|0.27|
|aten.sin.default|1|2.007|—|0.27|
|tensor_cast.shift_and_update_input_ids.default|3|6.001|—|0.01|

</details>


<details><summary>层 1、3、5、6、7、9、10、11、13、14、15、17、18、19、21、22、23、25、26、27、29、30、31、33、34、35、37、38、39</summary>

|算子|次数|合计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|tensor_cast.grouped_rmsnorm.default|2|5.731|—|24.16|
|aten.t.default|16|0.000|—|—|
|aten.view.default|24|0.000|—|—|
|aten.mm.default|16|110.188|15.73|21.92|
|aten._unsafe_view.default|14|0.000|—|—|
|aten.div.Tensor|4|8.018|—|0.18|
|aten.silu.default|3|6.036|—|0.48|
|tensor_cast.hc_gated_stream_mean.default|2|4.645|—|11.11|
|aten.sigmoid.default|3|6.000|—|0.00|
|aten.mul.Tensor|7|15.031|—|5.49|
|aten.transpose.int|2|0.000|—|—|
|tensor_cast.linear_attn_causal_conv.default|1|2.307|—|10.65|
|aten.split_with_sizes.default|1|0.000|—|—|
|tensor_cast.linear_attn_fused_gdn_gating.default|1|2.218|—|7.86|
|tensor_cast.linear_attn_chunk_gated_delta_rule.default|1|51.765|9.64|7.56|
|tensor_cast.linear_attn_gated_rmsnorm.default|1|2.215|—|7.77|
|aten.unsqueeze.default|5|0.000|—|—|
|aten.add.Tensor|3|6.968|—|11.11|
|aten._to_copy.default|2|4.014|—|0.28|
|aten._softmax.default|1|2.018|—|0.71|
|aten.topk.default|1|2.010|—|0.39|
|aten.sum.dim_IntList|2|4.323|—|5.98|
|aten.div_.Tensor|1|2.001|—|0.02|
|tensor_cast.init_routing_v2.default|1|2.323|—|11.13|
|tensor_cast.dynamic_quantize_symmetric.default|2|4.766|—|9.03|
|tensor_cast.grouped_matmul_fp8_swiglu.default|1|152.303|2.08|77.37|
|tensor_cast.grouped_matmul_fp8.default|1|79.297|2.00|74.96|
|tensor_cast.unpermute_tokens.default|1|2.574|—|17.84|

</details>


<details><summary>层 2</summary>

|算子|次数|合计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|tensor_cast.qwen4_ngram_hash.default|1|2.001|—|0.05|
|aten.embedding.default|1|2.073|—|2.81|
|aten.view.default|29|0.000|—|—|
|aten.t.default|18|0.000|—|—|
|aten.mm.default|18|133.546|18.92|26.09|
|aten._unsafe_view.default|16|0.000|—|—|
|tensor_cast.grouped_rmsnorm.default|5|14.326|—|24.16|
|tensor_cast.qwen4_ple_gate.default|1|2.466|—|15.12|
|tensor_cast.qwen4_ple_short_conv.default|1|2.307|—|10.65|
|aten.add.Tensor|5|11.828|—|12.36|
|aten.div.Tensor|4|8.018|—|0.18|
|aten.silu.default|3|6.036|—|0.48|
|tensor_cast.hc_gated_stream_mean.default|2|4.645|—|11.11|
|aten.sigmoid.default|3|6.000|—|0.00|
|aten.mul.Tensor|7|15.031|—|5.49|
|aten.transpose.int|2|0.000|—|—|
|tensor_cast.linear_attn_causal_conv.default|1|2.307|—|10.65|
|aten.split_with_sizes.default|1|0.000|—|—|
|tensor_cast.linear_attn_fused_gdn_gating.default|1|2.218|—|7.86|
|tensor_cast.linear_attn_chunk_gated_delta_rule.default|1|51.765|9.64|7.56|
|tensor_cast.linear_attn_gated_rmsnorm.default|1|2.215|—|7.77|
|aten.unsqueeze.default|5|0.000|—|—|
|aten._to_copy.default|2|4.014|—|0.28|
|aten._softmax.default|1|2.018|—|0.71|
|aten.topk.default|1|2.010|—|0.39|
|aten.sum.dim_IntList|2|4.323|—|5.98|
|aten.div_.Tensor|1|2.001|—|0.02|
|tensor_cast.init_routing_v2.default|1|2.323|—|11.13|
|tensor_cast.dynamic_quantize_symmetric.default|2|4.766|—|9.03|
|tensor_cast.grouped_matmul_fp8_swiglu.default|1|152.303|2.08|77.37|
|tensor_cast.grouped_matmul_fp8.default|1|79.297|2.00|74.96|
|tensor_cast.unpermute_tokens.default|1|2.574|—|17.84|

</details>


<details><summary>层 4、8、12、16、20、24、28、32、36、40</summary>

|算子|次数|合计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|tensor_cast.grouped_rmsnorm.default|2|5.731|—|24.16|
|aten.t.default|16|0.000|—|—|
|aten.view.default|40|0.000|—|—|
|aten.mm.default|16|106.950|14.40|20.16|
|aten._unsafe_view.default|16|0.000|—|—|
|aten.div.Tensor|4|8.018|—|0.18|
|aten.silu.default|3|6.036|—|0.48|
|tensor_cast.hc_gated_stream_mean.default|2|4.645|—|11.11|
|aten.sigmoid.default|4|8.144|—|1.41|
|aten.mul.Tensor|8|17.246|—|5.78|
|aten.split.Tensor|1|0.000|—|—|
|aten.clone.default|1|2.143|—|5.35|
|aten.cat.default|2|4.009|—|0.18|
|tensor_cast.qsa_qk_norm_rope.default|1|2.164|—|6.06|
|tensor_cast.reshape_and_cache.default|1|2.036|—|1.41|
|aten.slice.Tensor|2|0.000|—|—|
|tensor_cast.qsa_indexer_q_norm_rope.default|1|2.020|—|0.80|
|tensor_cast.qsa_indexer_k_pool_cache.default|1|2.003|—|0.11|
|tensor_cast.qsa_indexer.default|1|120.709|42.05|63.92|
|aten.select.int|2|0.000|—|—|
|tensor_cast.qsa_sparse_attention.default|1|515.332|80.03|0.43|
|aten.unsqueeze.default|5|0.000|—|—|
|aten.add.Tensor|3|6.968|—|11.11|
|aten._to_copy.default|2|4.014|—|0.28|
|aten._softmax.default|1|2.018|—|0.71|
|aten.topk.default|1|2.010|—|0.39|
|aten.sum.dim_IntList|2|4.323|—|5.98|
|aten.div_.Tensor|1|2.001|—|0.02|
|tensor_cast.init_routing_v2.default|1|2.323|—|11.13|
|tensor_cast.dynamic_quantize_symmetric.default|2|4.766|—|9.03|
|tensor_cast.grouped_matmul_fp8_swiglu.default|1|152.303|2.08|77.37|
|tensor_cast.grouped_matmul_fp8.default|1|79.297|2.00|74.96|
|tensor_cast.unpermute_tokens.default|1|2.574|—|17.84|

</details>


<details><summary>层 41、42、43</summary>

|算子|次数|合计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|aten._to_copy.default|9|19.319|—|5.46|
|aten.pow.Tensor_Scalar|3|6.860|—|10.03|
|aten.mean.dim|4|8.609|—|5.66|
|aten.add_.Scalar|2|4.000|—|0.00|
|aten.rsqrt.default|3|6.000|—|0.01|
|aten.mul.Tensor|15|33.409|—|8.16|
|aten.cat.default|3|6.152|—|1.98|
|aten.t.default|19|0.000|—|—|
|aten.view.default|47|0.000|—|—|
|aten.mm.default|19|130.217|15.48|21.64|
|aten._unsafe_view.default|19|0.000|—|—|
|aten.repeat.default|1|2.179|—|6.58|
|tensor_cast.grouped_rmsnorm.default|2|5.731|—|24.16|
|aten.div.Tensor|5|10.027|—|0.22|
|aten.silu.default|4|8.045|—|0.45|
|tensor_cast.hc_gated_stream_mean.default|2|4.645|—|11.11|
|aten.sigmoid.default|5|10.430|—|3.30|
|aten.split.Tensor|1|0.000|—|—|
|aten.clone.default|1|2.143|—|5.35|
|tensor_cast.qsa_qk_norm_rope.default|1|2.164|—|6.06|
|tensor_cast.reshape_and_cache.default|1|2.036|—|1.41|
|aten.slice.Tensor|2|0.000|—|—|
|tensor_cast.qsa_indexer_q_norm_rope.default|1|2.020|—|0.80|
|tensor_cast.qsa_indexer.default|1|120.709|42.05|63.92|
|aten.select.int|2|0.000|—|—|
|tensor_cast.qsa_sparse_attention.default|1|515.332|80.03|0.43|
|aten.unsqueeze.default|5|0.000|—|—|
|aten.add.Tensor|5|10.988|—|7.20|
|aten._softmax.default|1|2.018|—|0.71|
|aten.topk.default|1|2.010|—|0.39|
|aten.sum.dim_IntList|2|4.323|—|5.98|
|aten.div_.Tensor|1|2.001|—|0.02|
|tensor_cast.init_routing_v2.default|1|2.323|—|11.13|
|tensor_cast.dynamic_quantize_symmetric.default|2|4.766|—|9.03|
|tensor_cast.grouped_matmul_fp8_swiglu.default|1|152.303|2.08|77.37|
|tensor_cast.grouped_matmul_fp8.default|1|79.297|2.00|74.96|
|tensor_cast.unpermute_tokens.default|1|2.574|—|17.84|

</details>
