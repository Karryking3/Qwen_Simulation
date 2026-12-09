
# H200-P1 分层耗时


满载 · H200 · 每副本 BS 6 · 1 个采样步 · 平均时延 1869.538 ms


[索引](README.md) · [逐次调用与完整 shape](H200-P1.zip) · [部署校准](../部署校准.md)


原仿真边界点。A3 双 die 和 950 的部署配置另见校准表，不能将本页算子耗时直接用于校准后的 BS。


## 循环与各层耗时（ms）

|循环|层号|GDN ①|GDN ②|GDN ③|QSA ④|合计|
|---|---|---:|---:|---:|---:|---:|
|1|1–4|46.2382|65.5361|46.2382|45.3099|203.3224|
|2|5–8|46.2382|46.2382|46.2382|45.3099|184.0244|
|3|9–12|46.2382|46.2382|46.2382|45.3099|184.0244|
|4|13–16|46.2382|46.2382|46.2382|45.3099|184.0244|
|5|17–20|46.2382|46.2382|46.2382|45.3099|184.0244|
|6|21–24|46.2382|46.2382|46.2382|45.3099|184.0244|
|7|25–28|46.2382|46.2382|46.2382|45.3099|184.0244|
|8|29–32|46.2382|46.2382|46.2382|45.3099|184.0244|
|9|33–36|46.2382|46.2382|46.2382|45.3099|184.0244|
|10|37–40|46.2382|46.2382|46.2382|45.3099|184.0244|

未标层事件（含输入输出） 6.0585 ms，附加层 0.0000 ms。


## 全程 Top 15

|算子|次数|合计 ms|占比|MFU|MBU|
|---|---:|---:|---:|---:|---:|
| tensor_cast.grouped_rmsnorm.default | 84 | 225.654165 | 12.0955% | — | 74.9442% |
| aten.mm.default | 41 | 195.455026 | 10.4768% | 69.9266% | 8.9449% |
| tensor_cast.linear_attn_chunk_gated_delta_rule.default | 30 | 190.058727 | 10.1875% | 18.0785% | 74.4673% |
| aten.add.Tensor | 82 | 110.222537 | 5.9082% | — | 74.8884% |
| tensor_cast.grouped_matmul_fp8_swiglu.default | 40 | 96.645865 | 5.1804% | 68.9846% | 25.4967% |
| aten.mm.default | 40 | 95.443915 | 5.1160% | 69.8533% | 10.6933% |
| tensor_cast.hc_gated_stream_mean.default | 81 | 81.69927 | 4.3792% | — | 74.8513% |
| tensor_cast.unpermute_tokens.default | 40 | 71.732693 | 3.8450% | — | 74.9164% |
| aten.mul.Tensor | 40 | 71.680265 | 3.8422% | — | 74.9163% |
| aten.mm.default | 30 | 71.582936 | 3.8370% | 69.8533% | 10.6933% |
| tensor_cast.dynamic_quantize_symmetric.default | 40 | 63.417642 | 3.3993% | — | 63.5336% |
| aten.mm.default | 81 | 48.622232 | 2.6063% | 69.4169% | 57.7909% |
| aten.mm.default | 81 | 48.622232 | 2.6063% | 69.4169% | 57.7909% |
| tensor_cast.grouped_matmul_fp8.default | 40 | 47.821957 | 2.5634% | 69.7072% | 67.9178% |
| tensor_cast.qsa_sparse_attention.default | 10 | 46.660646 | 2.5011% | 67.0250% | 22.0207% |

## 各层调用


展开查看按首次调用排序的算子汇总。利用率按耗时加权，缺失项显示 —。完全相同的层合并。


<details><summary>层 未标层</summary>

|算子|次数|合计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|aten.embedding.default|1|225.915|—|74.34|
|aten.unsqueeze.default|1|0.000|—|—|
|aten.expand.default|2|0.000|—|—|
|aten.slice.Tensor|1|0.000|—|—|
|aten.arange.start|1|2.218|—|7.39|
|aten.detach.default|1|0.000|—|—|
|aten.add.Tensor|2|4.874|—|13.45|
|aten.select.int|1|0.000|—|—|
|aten.view.default|6|0.000|—|—|
|aten.index_select.default|3|20.432|—|52.98|
|aten.repeat.default|1|561.241|—|74.73|
|tensor_cast.grouped_rmsnorm.default|1|2686.359|—|74.94|
|aten.t.default|3|0.000|—|—|
|aten.mm.default|3|1488.916|56.39|60.87|
|aten._unsafe_view.default|3|0.000|—|—|
|aten.div.Tensor|1|29.962|—|69.99|
|aten.silu.default|1|29.962|—|69.99|
|tensor_cast.hc_gated_stream_mean.default|1|1008.633|—|74.85|

</details>


<details><summary>层 1、3、5、6、7、9、10、11、13、14、15、17、18、19、21、22、23、25、26、27、29、30、31、33、34、35、37、38、39</summary>

|算子|次数|合计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|tensor_cast.grouped_rmsnorm.default|2|5372.718|—|74.94|
|aten.t.default|16|0.000|—|—|
|aten.view.default|24|0.000|—|—|
|aten.mm.default|16|14261.646|63.83|25.67|
|aten._unsafe_view.default|14|0.000|—|—|
|aten.div.Tensor|4|64.798|—|65.74|
|aten.silu.default|3|117.848|—|71.18|
|tensor_cast.hc_gated_stream_mean.default|2|2017.266|—|74.85|
|aten.sigmoid.default|3|6.983|—|10.56|
|aten.mul.Tensor|7|3231.435|—|74.68|
|aten.transpose.int|2|0.000|—|—|
|tensor_cast.linear_attn_causal_conv.default|1|896.803|—|74.83|
|aten.split_with_sizes.default|1|0.000|—|—|
|tensor_cast.linear_attn_fused_gdn_gating.default|1|681.827|—|74.78|
|tensor_cast.linear_attn_chunk_gated_delta_rule.default|1|6335.291|18.08|74.47|
|tensor_cast.linear_attn_gated_rmsnorm.default|1|673.089|—|74.78|
|aten.unsqueeze.default|5|0.000|—|—|
|aten.add.Tensor|3|3025.899|—|74.85|
|aten._to_copy.default|2|47.254|—|68.65|
|aten._softmax.default|1|57.924|—|72.41|
|aten.topk.default|1|32.583|—|70.40|
|aten.sum.dim_IntList|2|1011.616|—|74.70|
|aten.div_.Tensor|1|3.857|—|36.11|
|tensor_cast.init_routing_v2.default|1|1010.381|—|74.85|
|tensor_cast.dynamic_quantize_symmetric.default|2|1983.957|—|63.49|
|tensor_cast.grouped_matmul_fp8_swiglu.default|1|2416.147|68.98|25.50|
|tensor_cast.grouped_matmul_fp8.default|1|1195.549|69.71|67.92|
|tensor_cast.unpermute_tokens.default|1|1793.317|—|74.92|

</details>


<details><summary>层 2</summary>

|算子|次数|合计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|tensor_cast.qwen4_ngram_hash.default|1|5.714|—|48.75|
|aten.embedding.default|1|229.191|—|74.35|
|aten.view.default|29|0.000|—|—|
|aten.t.default|18|0.000|—|—|
|aten.mm.default|18|20224.391|65.61|21.05|
|aten._unsafe_view.default|16|0.000|—|—|
|tensor_cast.grouped_rmsnorm.default|5|13431.796|—|74.94|
|tensor_cast.qwen4_ple_gate.default|1|1456.025|—|74.90|
|tensor_cast.qwen4_ple_short_conv.default|1|896.803|—|74.83|
|aten.add.Tensor|5|5714.253|—|74.87|
|aten.div.Tensor|4|64.798|—|65.74|
|aten.silu.default|3|117.848|—|71.18|
|tensor_cast.hc_gated_stream_mean.default|2|2017.266|—|74.85|
|aten.sigmoid.default|3|6.983|—|10.56|
|aten.mul.Tensor|7|3231.435|—|74.68|
|aten.transpose.int|2|0.000|—|—|
|tensor_cast.linear_attn_causal_conv.default|1|896.803|—|74.83|
|aten.split_with_sizes.default|1|0.000|—|—|
|tensor_cast.linear_attn_fused_gdn_gating.default|1|681.827|—|74.78|
|tensor_cast.linear_attn_chunk_gated_delta_rule.default|1|6335.291|18.08|74.47|
|tensor_cast.linear_attn_gated_rmsnorm.default|1|673.089|—|74.78|
|aten.unsqueeze.default|5|0.000|—|—|
|aten._to_copy.default|2|47.254|—|68.65|
|aten._softmax.default|1|57.924|—|72.41|
|aten.topk.default|1|32.583|—|70.40|
|aten.sum.dim_IntList|2|1011.616|—|74.70|
|aten.div_.Tensor|1|3.857|—|36.11|
|tensor_cast.init_routing_v2.default|1|1010.381|—|74.85|
|tensor_cast.dynamic_quantize_symmetric.default|2|1983.957|—|63.49|
|tensor_cast.grouped_matmul_fp8_swiglu.default|1|2416.147|68.98|25.50|
|tensor_cast.grouped_matmul_fp8.default|1|1195.549|69.71|67.92|
|tensor_cast.unpermute_tokens.default|1|1793.317|—|74.92|

</details>


<details><summary>层 4、8、12、16、20、24、28、32、36、40</summary>

|算子|次数|合计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|tensor_cast.grouped_rmsnorm.default|2|5372.718|—|74.94|
|aten.t.default|16|0.000|—|—|
|aten.view.default|40|0.000|—|—|
|aten.mm.default|16|12620.605|64.08|28.18|
|aten._unsafe_view.default|16|0.000|—|—|
|aten.div.Tensor|4|64.798|—|65.74|
|aten.silu.default|3|117.848|—|71.18|
|tensor_cast.hc_gated_stream_mean.default|2|2017.266|—|74.85|
|aten.sigmoid.default|4|456.375|—|73.69|
|aten.mul.Tensor|8|3904.524|—|74.69|
|aten.split.Tensor|1|0.000|—|—|
|aten.clone.default|1|449.392|—|74.67|
|aten.cat.default|2|31.962|—|65.61|
|tensor_cast.qsa_qk_norm_rope.default|1|512.307|—|74.71|
|tensor_cast.reshape_and_cache.default|1|114.067|—|73.68|
|aten.slice.Tensor|2|0.000|—|—|
|tensor_cast.qsa_indexer_q_norm_rope.default|1|64.915|—|72.69|
|tensor_cast.qsa_indexer_k_pool_cache.default|1|10.957|—|61.31|
|tensor_cast.qsa_indexer.default|1|2327.598|17.90|74.84|
|aten.select.int|2|0.000|—|—|
|tensor_cast.qsa_sparse_attention.default|1|4666.065|67.02|22.02|
|aten.unsqueeze.default|5|0.000|—|—|
|aten.add.Tensor|3|3025.899|—|74.85|
|aten._to_copy.default|2|47.254|—|68.65|
|aten._softmax.default|1|57.924|—|72.41|
|aten.topk.default|1|32.583|—|70.40|
|aten.sum.dim_IntList|2|1011.616|—|74.70|
|aten.div_.Tensor|1|3.857|—|36.11|
|tensor_cast.init_routing_v2.default|1|1010.381|—|74.85|
|tensor_cast.dynamic_quantize_symmetric.default|2|1983.957|—|63.49|
|tensor_cast.grouped_matmul_fp8_swiglu.default|1|2416.147|68.98|25.50|
|tensor_cast.grouped_matmul_fp8.default|1|1195.549|69.71|67.92|
|tensor_cast.unpermute_tokens.default|1|1793.317|—|74.92|

</details>
