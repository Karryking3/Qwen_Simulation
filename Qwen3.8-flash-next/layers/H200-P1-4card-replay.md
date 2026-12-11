# H200-P1-4card-replay

归档成员 `auditP/210/H200/ops.gz`。单步模型时长 1446.7938 ms。

|段|类型|事件范围 [起,止)|累计 ms|MFU %|MBU %|
|---|---|---|---:|---:|---:|
|输入准备|—|0,11|0.3554|—|73.31|
|1|GDN|11,395|36.5073|16.15|51.19|
|2|GDN|395,761|29.3139|16.41|48.70|
|3|GDN|761,1127|29.3139|16.41|48.70|
|4|QSA|1127,1549|31.7782|18.19|46.47|
|5|GDN|1549,1915|29.3139|16.41|48.70|
|6|GDN|1915,2281|29.3139|16.41|48.70|
|7|GDN|2281,2647|29.3139|16.41|48.70|
|8|QSA|2647,3069|31.7782|18.19|46.47|
|9|GDN|3069,3435|29.3139|16.41|48.70|
|10|GDN|3435,3801|29.3139|16.41|48.70|
|11|GDN|3801,4167|29.3139|16.41|48.70|
|12|QSA|4167,4589|31.7782|18.19|46.47|
|13|GDN|4589,4955|29.3139|16.41|48.70|
|14|GDN|4955,5321|29.3139|16.41|48.70|
|15|GDN|5321,5687|29.3139|16.41|48.70|
|16|QSA|5687,6109|31.7782|18.19|46.47|
|17|GDN|6109,6475|29.3139|16.41|48.70|
|18|GDN|6475,6841|29.3139|16.41|48.70|
|19|GDN|6841,7207|29.3139|16.41|48.70|
|20|QSA|7207,7629|31.7782|18.19|46.47|
|21|GDN|7629,7995|29.3139|16.41|48.70|
|22|GDN|7995,8361|29.3139|16.41|48.70|
|23|GDN|8361,8727|29.3139|16.41|48.70|
|24|QSA|8727,9149|31.7782|18.19|46.47|
|25|GDN|9149,9515|29.3139|16.41|48.70|
|26|GDN|9515,9881|29.3139|16.41|48.70|
|27|GDN|9881,10247|29.3139|16.41|48.70|
|28|QSA|10247,10669|31.7782|18.19|46.47|
|29|GDN|10669,11035|29.3139|16.41|48.70|
|30|GDN|11035,11401|29.3139|16.41|48.70|
|31|GDN|11401,11767|29.3139|16.41|48.70|
|32|QSA|11767,12189|31.7782|18.19|46.47|
|33|GDN|12189,12555|29.3139|16.41|48.70|
|34|GDN|12555,12921|29.3139|16.41|48.70|
|35|GDN|12921,13287|29.3139|16.41|48.70|
|36|QSA|13287,13709|31.7782|18.19|46.47|
|37|GDN|13709,14075|29.3139|16.41|48.70|
|38|GDN|14075,14441|29.3139|16.41|48.70|
|39|GDN|14441,14807|29.3139|16.41|48.70|
|40|QSA|14807,15229|31.7782|18.19|46.47|
|41|GDN|15229,15595|29.3139|16.41|48.70|
|42|GDN|15595,15961|29.3139|16.41|48.70|
|43|GDN|15961,16327|29.3139|16.41|48.70|
|44|QSA|16327,16749|31.7782|18.19|46.47|
|45|GDN|16749,17115|29.3139|16.41|48.70|
|46|GDN|17115,17481|29.3139|16.41|48.70|
|47|GDN|17481,17847|29.3139|16.41|48.70|
|48|QSA|17847,18269|31.7782|18.19|46.47|
|输出及 MTP 尾段|—|18269,18285|2.6063|16.75|67.61|

## 全模型 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.all_to_all.default`|96|385853.001|—|17.42|
|`tensor_cast.fp8_linear.default`|385|174887.364|67.88|22.92|
|`tensor_cast.linear_attn_chunk_gated_delta_rule.default`|36|114866.208|17.95|73.94|
|`tensor_cast.grouped_rmsnorm.default`|100|112048.676|—|74.87|
|`aten.mul.Tensor`|372|88924.007|—|74.37|
|`tensor_cast.dynamic_quantize_symmetric.default`|481|86393.795|—|74.16|
|`tensor_cast.grouped_matmul_fp8_swiglu.default`|48|75639.991|69.08|22.23|
|`aten.add.Tensor`|182|61906.673|—|74.56|
|`aten.cat.default`|60|45057.708|—|74.80|
|`tensor_cast.unpermute_tokens.default`|48|44870.195|—|74.84|
|`tensor_cast.hc_gated_stream_mean.default`|97|40878.749|—|74.64|
|`tensor_cast.grouped_matmul_fp8.default`|48|37563.190|69.55|55.99|
|`tensor_cast.qsa_sparse_attention.default`|12|28026.388|66.95|10.39|
|`aten.sum.dim_IntList`|144|25810.340|—|74.16|
|`tensor_cast.init_routing_v2.default`|48|24737.536|—|74.71|

## 输入准备 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`aten.repeat.default`|1|235.017|—|74.36|
|`aten.embedding.default`|1|95.280|—|73.43|
|`aten.index.Tensor`|2|25.117|—|63.06|
|`aten.unsqueeze.default`|1|0.000|—|—|
|`aten.expand.default`|1|0.000|—|—|
|`aten.slice.Tensor`|1|0.000|—|—|
|`aten.select.int`|1|0.000|—|—|
|`aten.view.default`|3|0.000|—|—|

## 1 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.all_to_all.default`|2|8038.604|—|17.42|
|`tensor_cast.grouped_rmsnorm.default`|5|5602.434|—|74.87|
|`tensor_cast.fp8_linear.default`|9|5262.199|68.46|19.79|
|`tensor_cast.linear_attn_chunk_gated_delta_rule.default`|1|3190.728|17.95|73.94|
|`aten.add.Tensor`|5|2386.772|—|74.69|
|`tensor_cast.dynamic_quantize_symmetric.default`|11|1870.278|—|74.12|
|`tensor_cast.grouped_matmul_fp8_swiglu.default`|1|1575.833|69.08|22.23|
|`aten.mul.Tensor`|6|1503.945|—|74.40|
|`aten.cat.default`|1|937.037|—|74.84|
|`tensor_cast.unpermute_tokens.default`|1|934.796|—|74.84|
|`tensor_cast.hc_gated_stream_mean.default`|2|842.861|—|74.64|
|`tensor_cast.grouped_matmul_fp8.default`|1|782.566|69.55|55.99|
|`tensor_cast.qwen4_ple_gate.default`|1|607.844|—|74.75|
|`aten.sum.dim_IntList`|3|537.715|—|74.16|
|`tensor_cast.init_routing_v2.default`|1|515.365|—|74.71|

## 2 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.all_to_all.default`|2|8038.604|—|17.42|
|`tensor_cast.fp8_linear.default`|8|3707.005|67.91|22.72|
|`tensor_cast.linear_attn_chunk_gated_delta_rule.default`|1|3190.728|17.95|73.94|
|`tensor_cast.grouped_rmsnorm.default`|2|2240.974|—|74.87|
|`tensor_cast.dynamic_quantize_symmetric.default`|10|1798.373|—|74.17|
|`tensor_cast.grouped_matmul_fp8_swiglu.default`|1|1575.833|69.08|22.23|
|`aten.mul.Tensor`|6|1503.945|—|74.40|
|`aten.add.Tensor`|3|1264.291|—|74.64|
|`aten.cat.default`|1|937.037|—|74.84|
|`tensor_cast.unpermute_tokens.default`|1|934.796|—|74.84|
|`tensor_cast.hc_gated_stream_mean.default`|2|842.861|—|74.64|
|`tensor_cast.grouped_matmul_fp8.default`|1|782.566|69.55|55.99|
|`aten.sum.dim_IntList`|3|537.715|—|74.16|
|`tensor_cast.init_routing_v2.default`|1|515.365|—|74.71|
|`tensor_cast.linear_attn_causal_conv.default`|1|374.850|—|74.60|

## 3 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.all_to_all.default`|2|8038.604|—|17.42|
|`tensor_cast.fp8_linear.default`|8|3707.005|67.91|22.72|
|`tensor_cast.linear_attn_chunk_gated_delta_rule.default`|1|3190.728|17.95|73.94|
|`tensor_cast.grouped_rmsnorm.default`|2|2240.974|—|74.87|
|`tensor_cast.dynamic_quantize_symmetric.default`|10|1798.373|—|74.17|
|`tensor_cast.grouped_matmul_fp8_swiglu.default`|1|1575.833|69.08|22.23|
|`aten.mul.Tensor`|6|1503.945|—|74.40|
|`aten.add.Tensor`|3|1264.291|—|74.64|
|`aten.cat.default`|1|937.037|—|74.84|
|`tensor_cast.unpermute_tokens.default`|1|934.796|—|74.84|
|`tensor_cast.hc_gated_stream_mean.default`|2|842.861|—|74.64|
|`tensor_cast.grouped_matmul_fp8.default`|1|782.566|69.55|55.99|
|`aten.sum.dim_IntList`|3|537.715|—|74.16|
|`tensor_cast.init_routing_v2.default`|1|515.365|—|74.71|
|`tensor_cast.linear_attn_causal_conv.default`|1|374.850|—|74.60|

## 4 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.all_to_all.default`|2|8038.604|—|17.42|
|`tensor_cast.fp8_linear.default`|8|3323.332|67.67|23.99|
|`aten.mul.Tensor`|13|2898.498|—|74.33|
|`tensor_cast.qsa_sparse_attention.default`|1|2335.532|66.95|10.39|
|`tensor_cast.grouped_rmsnorm.default`|2|2240.974|—|74.87|
|`tensor_cast.dynamic_quantize_symmetric.default`|10|1798.373|—|74.17|
|`tensor_cast.grouped_matmul_fp8_swiglu.default`|1|1575.833|69.08|22.23|
|`aten.add.Tensor`|6|1272.476|—|74.29|
|`aten.cat.default`|2|943.697|—|74.68|
|`tensor_cast.unpermute_tokens.default`|1|934.796|—|74.84|
|`tensor_cast.hc_gated_stream_mean.default`|2|842.861|—|74.64|
|`prims.convert_element_type.default`|8|827.445|—|73.55|
|`tensor_cast.grouped_matmul_fp8.default`|1|782.566|69.55|55.99|
|`tensor_cast.qsa_indexer.default`|1|779.782|17.81|74.52|
|`aten.sum.dim_IntList`|3|537.715|—|74.16|

## 5 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.all_to_all.default`|2|8038.604|—|17.42|
|`tensor_cast.fp8_linear.default`|8|3707.005|67.91|22.72|
|`tensor_cast.linear_attn_chunk_gated_delta_rule.default`|1|3190.728|17.95|73.94|
|`tensor_cast.grouped_rmsnorm.default`|2|2240.974|—|74.87|
|`tensor_cast.dynamic_quantize_symmetric.default`|10|1798.373|—|74.17|
|`tensor_cast.grouped_matmul_fp8_swiglu.default`|1|1575.833|69.08|22.23|
|`aten.mul.Tensor`|6|1503.945|—|74.40|
|`aten.add.Tensor`|3|1264.291|—|74.64|
|`aten.cat.default`|1|937.037|—|74.84|
|`tensor_cast.unpermute_tokens.default`|1|934.796|—|74.84|
|`tensor_cast.hc_gated_stream_mean.default`|2|842.861|—|74.64|
|`tensor_cast.grouped_matmul_fp8.default`|1|782.566|69.55|55.99|
|`aten.sum.dim_IntList`|3|537.715|—|74.16|
|`tensor_cast.init_routing_v2.default`|1|515.365|—|74.71|
|`tensor_cast.linear_attn_causal_conv.default`|1|374.850|—|74.60|

## 6 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.all_to_all.default`|2|8038.604|—|17.42|
|`tensor_cast.fp8_linear.default`|8|3707.005|67.91|22.72|
|`tensor_cast.linear_attn_chunk_gated_delta_rule.default`|1|3190.728|17.95|73.94|
|`tensor_cast.grouped_rmsnorm.default`|2|2240.974|—|74.87|
|`tensor_cast.dynamic_quantize_symmetric.default`|10|1798.373|—|74.17|
|`tensor_cast.grouped_matmul_fp8_swiglu.default`|1|1575.833|69.08|22.23|
|`aten.mul.Tensor`|6|1503.945|—|74.40|
|`aten.add.Tensor`|3|1264.291|—|74.64|
|`aten.cat.default`|1|937.037|—|74.84|
|`tensor_cast.unpermute_tokens.default`|1|934.796|—|74.84|
|`tensor_cast.hc_gated_stream_mean.default`|2|842.861|—|74.64|
|`tensor_cast.grouped_matmul_fp8.default`|1|782.566|69.55|55.99|
|`aten.sum.dim_IntList`|3|537.715|—|74.16|
|`tensor_cast.init_routing_v2.default`|1|515.365|—|74.71|
|`tensor_cast.linear_attn_causal_conv.default`|1|374.850|—|74.60|

## 7 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.all_to_all.default`|2|8038.604|—|17.42|
|`tensor_cast.fp8_linear.default`|8|3707.005|67.91|22.72|
|`tensor_cast.linear_attn_chunk_gated_delta_rule.default`|1|3190.728|17.95|73.94|
|`tensor_cast.grouped_rmsnorm.default`|2|2240.974|—|74.87|
|`tensor_cast.dynamic_quantize_symmetric.default`|10|1798.373|—|74.17|
|`tensor_cast.grouped_matmul_fp8_swiglu.default`|1|1575.833|69.08|22.23|
|`aten.mul.Tensor`|6|1503.945|—|74.40|
|`aten.add.Tensor`|3|1264.291|—|74.64|
|`aten.cat.default`|1|937.037|—|74.84|
|`tensor_cast.unpermute_tokens.default`|1|934.796|—|74.84|
|`tensor_cast.hc_gated_stream_mean.default`|2|842.861|—|74.64|
|`tensor_cast.grouped_matmul_fp8.default`|1|782.566|69.55|55.99|
|`aten.sum.dim_IntList`|3|537.715|—|74.16|
|`tensor_cast.init_routing_v2.default`|1|515.365|—|74.71|
|`tensor_cast.linear_attn_causal_conv.default`|1|374.850|—|74.60|

## 8 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.all_to_all.default`|2|8038.604|—|17.42|
|`tensor_cast.fp8_linear.default`|8|3323.332|67.67|23.99|
|`aten.mul.Tensor`|13|2898.498|—|74.33|
|`tensor_cast.qsa_sparse_attention.default`|1|2335.532|66.95|10.39|
|`tensor_cast.grouped_rmsnorm.default`|2|2240.974|—|74.87|
|`tensor_cast.dynamic_quantize_symmetric.default`|10|1798.373|—|74.17|
|`tensor_cast.grouped_matmul_fp8_swiglu.default`|1|1575.833|69.08|22.23|
|`aten.add.Tensor`|6|1272.476|—|74.29|
|`aten.cat.default`|2|943.697|—|74.68|
|`tensor_cast.unpermute_tokens.default`|1|934.796|—|74.84|
|`tensor_cast.hc_gated_stream_mean.default`|2|842.861|—|74.64|
|`prims.convert_element_type.default`|8|827.445|—|73.55|
|`tensor_cast.grouped_matmul_fp8.default`|1|782.566|69.55|55.99|
|`tensor_cast.qsa_indexer.default`|1|779.782|17.81|74.52|
|`aten.sum.dim_IntList`|3|537.715|—|74.16|

## 9 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.all_to_all.default`|2|8038.604|—|17.42|
|`tensor_cast.fp8_linear.default`|8|3707.005|67.91|22.72|
|`tensor_cast.linear_attn_chunk_gated_delta_rule.default`|1|3190.728|17.95|73.94|
|`tensor_cast.grouped_rmsnorm.default`|2|2240.974|—|74.87|
|`tensor_cast.dynamic_quantize_symmetric.default`|10|1798.373|—|74.17|
|`tensor_cast.grouped_matmul_fp8_swiglu.default`|1|1575.833|69.08|22.23|
|`aten.mul.Tensor`|6|1503.945|—|74.40|
|`aten.add.Tensor`|3|1264.291|—|74.64|
|`aten.cat.default`|1|937.037|—|74.84|
|`tensor_cast.unpermute_tokens.default`|1|934.796|—|74.84|
|`tensor_cast.hc_gated_stream_mean.default`|2|842.861|—|74.64|
|`tensor_cast.grouped_matmul_fp8.default`|1|782.566|69.55|55.99|
|`aten.sum.dim_IntList`|3|537.715|—|74.16|
|`tensor_cast.init_routing_v2.default`|1|515.365|—|74.71|
|`tensor_cast.linear_attn_causal_conv.default`|1|374.850|—|74.60|

## 10 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.all_to_all.default`|2|8038.604|—|17.42|
|`tensor_cast.fp8_linear.default`|8|3707.005|67.91|22.72|
|`tensor_cast.linear_attn_chunk_gated_delta_rule.default`|1|3190.728|17.95|73.94|
|`tensor_cast.grouped_rmsnorm.default`|2|2240.974|—|74.87|
|`tensor_cast.dynamic_quantize_symmetric.default`|10|1798.373|—|74.17|
|`tensor_cast.grouped_matmul_fp8_swiglu.default`|1|1575.833|69.08|22.23|
|`aten.mul.Tensor`|6|1503.945|—|74.40|
|`aten.add.Tensor`|3|1264.291|—|74.64|
|`aten.cat.default`|1|937.037|—|74.84|
|`tensor_cast.unpermute_tokens.default`|1|934.796|—|74.84|
|`tensor_cast.hc_gated_stream_mean.default`|2|842.861|—|74.64|
|`tensor_cast.grouped_matmul_fp8.default`|1|782.566|69.55|55.99|
|`aten.sum.dim_IntList`|3|537.715|—|74.16|
|`tensor_cast.init_routing_v2.default`|1|515.365|—|74.71|
|`tensor_cast.linear_attn_causal_conv.default`|1|374.850|—|74.60|

## 11 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.all_to_all.default`|2|8038.604|—|17.42|
|`tensor_cast.fp8_linear.default`|8|3707.005|67.91|22.72|
|`tensor_cast.linear_attn_chunk_gated_delta_rule.default`|1|3190.728|17.95|73.94|
|`tensor_cast.grouped_rmsnorm.default`|2|2240.974|—|74.87|
|`tensor_cast.dynamic_quantize_symmetric.default`|10|1798.373|—|74.17|
|`tensor_cast.grouped_matmul_fp8_swiglu.default`|1|1575.833|69.08|22.23|
|`aten.mul.Tensor`|6|1503.945|—|74.40|
|`aten.add.Tensor`|3|1264.291|—|74.64|
|`aten.cat.default`|1|937.037|—|74.84|
|`tensor_cast.unpermute_tokens.default`|1|934.796|—|74.84|
|`tensor_cast.hc_gated_stream_mean.default`|2|842.861|—|74.64|
|`tensor_cast.grouped_matmul_fp8.default`|1|782.566|69.55|55.99|
|`aten.sum.dim_IntList`|3|537.715|—|74.16|
|`tensor_cast.init_routing_v2.default`|1|515.365|—|74.71|
|`tensor_cast.linear_attn_causal_conv.default`|1|374.850|—|74.60|

## 12 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.all_to_all.default`|2|8038.604|—|17.42|
|`tensor_cast.fp8_linear.default`|8|3323.332|67.67|23.99|
|`aten.mul.Tensor`|13|2898.498|—|74.33|
|`tensor_cast.qsa_sparse_attention.default`|1|2335.532|66.95|10.39|
|`tensor_cast.grouped_rmsnorm.default`|2|2240.974|—|74.87|
|`tensor_cast.dynamic_quantize_symmetric.default`|10|1798.373|—|74.17|
|`tensor_cast.grouped_matmul_fp8_swiglu.default`|1|1575.833|69.08|22.23|
|`aten.add.Tensor`|6|1272.476|—|74.29|
|`aten.cat.default`|2|943.697|—|74.68|
|`tensor_cast.unpermute_tokens.default`|1|934.796|—|74.84|
|`tensor_cast.hc_gated_stream_mean.default`|2|842.861|—|74.64|
|`prims.convert_element_type.default`|8|827.445|—|73.55|
|`tensor_cast.grouped_matmul_fp8.default`|1|782.566|69.55|55.99|
|`tensor_cast.qsa_indexer.default`|1|779.782|17.81|74.52|
|`aten.sum.dim_IntList`|3|537.715|—|74.16|

## 13 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.all_to_all.default`|2|8038.604|—|17.42|
|`tensor_cast.fp8_linear.default`|8|3707.005|67.91|22.72|
|`tensor_cast.linear_attn_chunk_gated_delta_rule.default`|1|3190.728|17.95|73.94|
|`tensor_cast.grouped_rmsnorm.default`|2|2240.974|—|74.87|
|`tensor_cast.dynamic_quantize_symmetric.default`|10|1798.373|—|74.17|
|`tensor_cast.grouped_matmul_fp8_swiglu.default`|1|1575.833|69.08|22.23|
|`aten.mul.Tensor`|6|1503.945|—|74.40|
|`aten.add.Tensor`|3|1264.291|—|74.64|
|`aten.cat.default`|1|937.037|—|74.84|
|`tensor_cast.unpermute_tokens.default`|1|934.796|—|74.84|
|`tensor_cast.hc_gated_stream_mean.default`|2|842.861|—|74.64|
|`tensor_cast.grouped_matmul_fp8.default`|1|782.566|69.55|55.99|
|`aten.sum.dim_IntList`|3|537.715|—|74.16|
|`tensor_cast.init_routing_v2.default`|1|515.365|—|74.71|
|`tensor_cast.linear_attn_causal_conv.default`|1|374.850|—|74.60|

## 14 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.all_to_all.default`|2|8038.604|—|17.42|
|`tensor_cast.fp8_linear.default`|8|3707.005|67.91|22.72|
|`tensor_cast.linear_attn_chunk_gated_delta_rule.default`|1|3190.728|17.95|73.94|
|`tensor_cast.grouped_rmsnorm.default`|2|2240.974|—|74.87|
|`tensor_cast.dynamic_quantize_symmetric.default`|10|1798.373|—|74.17|
|`tensor_cast.grouped_matmul_fp8_swiglu.default`|1|1575.833|69.08|22.23|
|`aten.mul.Tensor`|6|1503.945|—|74.40|
|`aten.add.Tensor`|3|1264.291|—|74.64|
|`aten.cat.default`|1|937.037|—|74.84|
|`tensor_cast.unpermute_tokens.default`|1|934.796|—|74.84|
|`tensor_cast.hc_gated_stream_mean.default`|2|842.861|—|74.64|
|`tensor_cast.grouped_matmul_fp8.default`|1|782.566|69.55|55.99|
|`aten.sum.dim_IntList`|3|537.715|—|74.16|
|`tensor_cast.init_routing_v2.default`|1|515.365|—|74.71|
|`tensor_cast.linear_attn_causal_conv.default`|1|374.850|—|74.60|

## 15 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.all_to_all.default`|2|8038.604|—|17.42|
|`tensor_cast.fp8_linear.default`|8|3707.005|67.91|22.72|
|`tensor_cast.linear_attn_chunk_gated_delta_rule.default`|1|3190.728|17.95|73.94|
|`tensor_cast.grouped_rmsnorm.default`|2|2240.974|—|74.87|
|`tensor_cast.dynamic_quantize_symmetric.default`|10|1798.373|—|74.17|
|`tensor_cast.grouped_matmul_fp8_swiglu.default`|1|1575.833|69.08|22.23|
|`aten.mul.Tensor`|6|1503.945|—|74.40|
|`aten.add.Tensor`|3|1264.291|—|74.64|
|`aten.cat.default`|1|937.037|—|74.84|
|`tensor_cast.unpermute_tokens.default`|1|934.796|—|74.84|
|`tensor_cast.hc_gated_stream_mean.default`|2|842.861|—|74.64|
|`tensor_cast.grouped_matmul_fp8.default`|1|782.566|69.55|55.99|
|`aten.sum.dim_IntList`|3|537.715|—|74.16|
|`tensor_cast.init_routing_v2.default`|1|515.365|—|74.71|
|`tensor_cast.linear_attn_causal_conv.default`|1|374.850|—|74.60|

## 16 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.all_to_all.default`|2|8038.604|—|17.42|
|`tensor_cast.fp8_linear.default`|8|3323.332|67.67|23.99|
|`aten.mul.Tensor`|13|2898.498|—|74.33|
|`tensor_cast.qsa_sparse_attention.default`|1|2335.532|66.95|10.39|
|`tensor_cast.grouped_rmsnorm.default`|2|2240.974|—|74.87|
|`tensor_cast.dynamic_quantize_symmetric.default`|10|1798.373|—|74.17|
|`tensor_cast.grouped_matmul_fp8_swiglu.default`|1|1575.833|69.08|22.23|
|`aten.add.Tensor`|6|1272.476|—|74.29|
|`aten.cat.default`|2|943.697|—|74.68|
|`tensor_cast.unpermute_tokens.default`|1|934.796|—|74.84|
|`tensor_cast.hc_gated_stream_mean.default`|2|842.861|—|74.64|
|`prims.convert_element_type.default`|8|827.445|—|73.55|
|`tensor_cast.grouped_matmul_fp8.default`|1|782.566|69.55|55.99|
|`tensor_cast.qsa_indexer.default`|1|779.782|17.81|74.52|
|`aten.sum.dim_IntList`|3|537.715|—|74.16|

## 17 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.all_to_all.default`|2|8038.604|—|17.42|
|`tensor_cast.fp8_linear.default`|8|3707.005|67.91|22.72|
|`tensor_cast.linear_attn_chunk_gated_delta_rule.default`|1|3190.728|17.95|73.94|
|`tensor_cast.grouped_rmsnorm.default`|2|2240.974|—|74.87|
|`tensor_cast.dynamic_quantize_symmetric.default`|10|1798.373|—|74.17|
|`tensor_cast.grouped_matmul_fp8_swiglu.default`|1|1575.833|69.08|22.23|
|`aten.mul.Tensor`|6|1503.945|—|74.40|
|`aten.add.Tensor`|3|1264.291|—|74.64|
|`aten.cat.default`|1|937.037|—|74.84|
|`tensor_cast.unpermute_tokens.default`|1|934.796|—|74.84|
|`tensor_cast.hc_gated_stream_mean.default`|2|842.861|—|74.64|
|`tensor_cast.grouped_matmul_fp8.default`|1|782.566|69.55|55.99|
|`aten.sum.dim_IntList`|3|537.715|—|74.16|
|`tensor_cast.init_routing_v2.default`|1|515.365|—|74.71|
|`tensor_cast.linear_attn_causal_conv.default`|1|374.850|—|74.60|

## 18 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.all_to_all.default`|2|8038.604|—|17.42|
|`tensor_cast.fp8_linear.default`|8|3707.005|67.91|22.72|
|`tensor_cast.linear_attn_chunk_gated_delta_rule.default`|1|3190.728|17.95|73.94|
|`tensor_cast.grouped_rmsnorm.default`|2|2240.974|—|74.87|
|`tensor_cast.dynamic_quantize_symmetric.default`|10|1798.373|—|74.17|
|`tensor_cast.grouped_matmul_fp8_swiglu.default`|1|1575.833|69.08|22.23|
|`aten.mul.Tensor`|6|1503.945|—|74.40|
|`aten.add.Tensor`|3|1264.291|—|74.64|
|`aten.cat.default`|1|937.037|—|74.84|
|`tensor_cast.unpermute_tokens.default`|1|934.796|—|74.84|
|`tensor_cast.hc_gated_stream_mean.default`|2|842.861|—|74.64|
|`tensor_cast.grouped_matmul_fp8.default`|1|782.566|69.55|55.99|
|`aten.sum.dim_IntList`|3|537.715|—|74.16|
|`tensor_cast.init_routing_v2.default`|1|515.365|—|74.71|
|`tensor_cast.linear_attn_causal_conv.default`|1|374.850|—|74.60|

## 19 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.all_to_all.default`|2|8038.604|—|17.42|
|`tensor_cast.fp8_linear.default`|8|3707.005|67.91|22.72|
|`tensor_cast.linear_attn_chunk_gated_delta_rule.default`|1|3190.728|17.95|73.94|
|`tensor_cast.grouped_rmsnorm.default`|2|2240.974|—|74.87|
|`tensor_cast.dynamic_quantize_symmetric.default`|10|1798.373|—|74.17|
|`tensor_cast.grouped_matmul_fp8_swiglu.default`|1|1575.833|69.08|22.23|
|`aten.mul.Tensor`|6|1503.945|—|74.40|
|`aten.add.Tensor`|3|1264.291|—|74.64|
|`aten.cat.default`|1|937.037|—|74.84|
|`tensor_cast.unpermute_tokens.default`|1|934.796|—|74.84|
|`tensor_cast.hc_gated_stream_mean.default`|2|842.861|—|74.64|
|`tensor_cast.grouped_matmul_fp8.default`|1|782.566|69.55|55.99|
|`aten.sum.dim_IntList`|3|537.715|—|74.16|
|`tensor_cast.init_routing_v2.default`|1|515.365|—|74.71|
|`tensor_cast.linear_attn_causal_conv.default`|1|374.850|—|74.60|

## 20 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.all_to_all.default`|2|8038.604|—|17.42|
|`tensor_cast.fp8_linear.default`|8|3323.332|67.67|23.99|
|`aten.mul.Tensor`|13|2898.498|—|74.33|
|`tensor_cast.qsa_sparse_attention.default`|1|2335.532|66.95|10.39|
|`tensor_cast.grouped_rmsnorm.default`|2|2240.974|—|74.87|
|`tensor_cast.dynamic_quantize_symmetric.default`|10|1798.373|—|74.17|
|`tensor_cast.grouped_matmul_fp8_swiglu.default`|1|1575.833|69.08|22.23|
|`aten.add.Tensor`|6|1272.476|—|74.29|
|`aten.cat.default`|2|943.697|—|74.68|
|`tensor_cast.unpermute_tokens.default`|1|934.796|—|74.84|
|`tensor_cast.hc_gated_stream_mean.default`|2|842.861|—|74.64|
|`prims.convert_element_type.default`|8|827.445|—|73.55|
|`tensor_cast.grouped_matmul_fp8.default`|1|782.566|69.55|55.99|
|`tensor_cast.qsa_indexer.default`|1|779.782|17.81|74.52|
|`aten.sum.dim_IntList`|3|537.715|—|74.16|

## 21 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.all_to_all.default`|2|8038.604|—|17.42|
|`tensor_cast.fp8_linear.default`|8|3707.005|67.91|22.72|
|`tensor_cast.linear_attn_chunk_gated_delta_rule.default`|1|3190.728|17.95|73.94|
|`tensor_cast.grouped_rmsnorm.default`|2|2240.974|—|74.87|
|`tensor_cast.dynamic_quantize_symmetric.default`|10|1798.373|—|74.17|
|`tensor_cast.grouped_matmul_fp8_swiglu.default`|1|1575.833|69.08|22.23|
|`aten.mul.Tensor`|6|1503.945|—|74.40|
|`aten.add.Tensor`|3|1264.291|—|74.64|
|`aten.cat.default`|1|937.037|—|74.84|
|`tensor_cast.unpermute_tokens.default`|1|934.796|—|74.84|
|`tensor_cast.hc_gated_stream_mean.default`|2|842.861|—|74.64|
|`tensor_cast.grouped_matmul_fp8.default`|1|782.566|69.55|55.99|
|`aten.sum.dim_IntList`|3|537.715|—|74.16|
|`tensor_cast.init_routing_v2.default`|1|515.365|—|74.71|
|`tensor_cast.linear_attn_causal_conv.default`|1|374.850|—|74.60|

## 22 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.all_to_all.default`|2|8038.604|—|17.42|
|`tensor_cast.fp8_linear.default`|8|3707.005|67.91|22.72|
|`tensor_cast.linear_attn_chunk_gated_delta_rule.default`|1|3190.728|17.95|73.94|
|`tensor_cast.grouped_rmsnorm.default`|2|2240.974|—|74.87|
|`tensor_cast.dynamic_quantize_symmetric.default`|10|1798.373|—|74.17|
|`tensor_cast.grouped_matmul_fp8_swiglu.default`|1|1575.833|69.08|22.23|
|`aten.mul.Tensor`|6|1503.945|—|74.40|
|`aten.add.Tensor`|3|1264.291|—|74.64|
|`aten.cat.default`|1|937.037|—|74.84|
|`tensor_cast.unpermute_tokens.default`|1|934.796|—|74.84|
|`tensor_cast.hc_gated_stream_mean.default`|2|842.861|—|74.64|
|`tensor_cast.grouped_matmul_fp8.default`|1|782.566|69.55|55.99|
|`aten.sum.dim_IntList`|3|537.715|—|74.16|
|`tensor_cast.init_routing_v2.default`|1|515.365|—|74.71|
|`tensor_cast.linear_attn_causal_conv.default`|1|374.850|—|74.60|

## 23 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.all_to_all.default`|2|8038.604|—|17.42|
|`tensor_cast.fp8_linear.default`|8|3707.005|67.91|22.72|
|`tensor_cast.linear_attn_chunk_gated_delta_rule.default`|1|3190.728|17.95|73.94|
|`tensor_cast.grouped_rmsnorm.default`|2|2240.974|—|74.87|
|`tensor_cast.dynamic_quantize_symmetric.default`|10|1798.373|—|74.17|
|`tensor_cast.grouped_matmul_fp8_swiglu.default`|1|1575.833|69.08|22.23|
|`aten.mul.Tensor`|6|1503.945|—|74.40|
|`aten.add.Tensor`|3|1264.291|—|74.64|
|`aten.cat.default`|1|937.037|—|74.84|
|`tensor_cast.unpermute_tokens.default`|1|934.796|—|74.84|
|`tensor_cast.hc_gated_stream_mean.default`|2|842.861|—|74.64|
|`tensor_cast.grouped_matmul_fp8.default`|1|782.566|69.55|55.99|
|`aten.sum.dim_IntList`|3|537.715|—|74.16|
|`tensor_cast.init_routing_v2.default`|1|515.365|—|74.71|
|`tensor_cast.linear_attn_causal_conv.default`|1|374.850|—|74.60|

## 24 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.all_to_all.default`|2|8038.604|—|17.42|
|`tensor_cast.fp8_linear.default`|8|3323.332|67.67|23.99|
|`aten.mul.Tensor`|13|2898.498|—|74.33|
|`tensor_cast.qsa_sparse_attention.default`|1|2335.532|66.95|10.39|
|`tensor_cast.grouped_rmsnorm.default`|2|2240.974|—|74.87|
|`tensor_cast.dynamic_quantize_symmetric.default`|10|1798.373|—|74.17|
|`tensor_cast.grouped_matmul_fp8_swiglu.default`|1|1575.833|69.08|22.23|
|`aten.add.Tensor`|6|1272.476|—|74.29|
|`aten.cat.default`|2|943.697|—|74.68|
|`tensor_cast.unpermute_tokens.default`|1|934.796|—|74.84|
|`tensor_cast.hc_gated_stream_mean.default`|2|842.861|—|74.64|
|`prims.convert_element_type.default`|8|827.445|—|73.55|
|`tensor_cast.grouped_matmul_fp8.default`|1|782.566|69.55|55.99|
|`tensor_cast.qsa_indexer.default`|1|779.782|17.81|74.52|
|`aten.sum.dim_IntList`|3|537.715|—|74.16|

## 25 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.all_to_all.default`|2|8038.604|—|17.42|
|`tensor_cast.fp8_linear.default`|8|3707.005|67.91|22.72|
|`tensor_cast.linear_attn_chunk_gated_delta_rule.default`|1|3190.728|17.95|73.94|
|`tensor_cast.grouped_rmsnorm.default`|2|2240.974|—|74.87|
|`tensor_cast.dynamic_quantize_symmetric.default`|10|1798.373|—|74.17|
|`tensor_cast.grouped_matmul_fp8_swiglu.default`|1|1575.833|69.08|22.23|
|`aten.mul.Tensor`|6|1503.945|—|74.40|
|`aten.add.Tensor`|3|1264.291|—|74.64|
|`aten.cat.default`|1|937.037|—|74.84|
|`tensor_cast.unpermute_tokens.default`|1|934.796|—|74.84|
|`tensor_cast.hc_gated_stream_mean.default`|2|842.861|—|74.64|
|`tensor_cast.grouped_matmul_fp8.default`|1|782.566|69.55|55.99|
|`aten.sum.dim_IntList`|3|537.715|—|74.16|
|`tensor_cast.init_routing_v2.default`|1|515.365|—|74.71|
|`tensor_cast.linear_attn_causal_conv.default`|1|374.850|—|74.60|

## 26 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.all_to_all.default`|2|8038.604|—|17.42|
|`tensor_cast.fp8_linear.default`|8|3707.005|67.91|22.72|
|`tensor_cast.linear_attn_chunk_gated_delta_rule.default`|1|3190.728|17.95|73.94|
|`tensor_cast.grouped_rmsnorm.default`|2|2240.974|—|74.87|
|`tensor_cast.dynamic_quantize_symmetric.default`|10|1798.373|—|74.17|
|`tensor_cast.grouped_matmul_fp8_swiglu.default`|1|1575.833|69.08|22.23|
|`aten.mul.Tensor`|6|1503.945|—|74.40|
|`aten.add.Tensor`|3|1264.291|—|74.64|
|`aten.cat.default`|1|937.037|—|74.84|
|`tensor_cast.unpermute_tokens.default`|1|934.796|—|74.84|
|`tensor_cast.hc_gated_stream_mean.default`|2|842.861|—|74.64|
|`tensor_cast.grouped_matmul_fp8.default`|1|782.566|69.55|55.99|
|`aten.sum.dim_IntList`|3|537.715|—|74.16|
|`tensor_cast.init_routing_v2.default`|1|515.365|—|74.71|
|`tensor_cast.linear_attn_causal_conv.default`|1|374.850|—|74.60|

## 27 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.all_to_all.default`|2|8038.604|—|17.42|
|`tensor_cast.fp8_linear.default`|8|3707.005|67.91|22.72|
|`tensor_cast.linear_attn_chunk_gated_delta_rule.default`|1|3190.728|17.95|73.94|
|`tensor_cast.grouped_rmsnorm.default`|2|2240.974|—|74.87|
|`tensor_cast.dynamic_quantize_symmetric.default`|10|1798.373|—|74.17|
|`tensor_cast.grouped_matmul_fp8_swiglu.default`|1|1575.833|69.08|22.23|
|`aten.mul.Tensor`|6|1503.945|—|74.40|
|`aten.add.Tensor`|3|1264.291|—|74.64|
|`aten.cat.default`|1|937.037|—|74.84|
|`tensor_cast.unpermute_tokens.default`|1|934.796|—|74.84|
|`tensor_cast.hc_gated_stream_mean.default`|2|842.861|—|74.64|
|`tensor_cast.grouped_matmul_fp8.default`|1|782.566|69.55|55.99|
|`aten.sum.dim_IntList`|3|537.715|—|74.16|
|`tensor_cast.init_routing_v2.default`|1|515.365|—|74.71|
|`tensor_cast.linear_attn_causal_conv.default`|1|374.850|—|74.60|

## 28 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.all_to_all.default`|2|8038.604|—|17.42|
|`tensor_cast.fp8_linear.default`|8|3323.332|67.67|23.99|
|`aten.mul.Tensor`|13|2898.498|—|74.33|
|`tensor_cast.qsa_sparse_attention.default`|1|2335.532|66.95|10.39|
|`tensor_cast.grouped_rmsnorm.default`|2|2240.974|—|74.87|
|`tensor_cast.dynamic_quantize_symmetric.default`|10|1798.373|—|74.17|
|`tensor_cast.grouped_matmul_fp8_swiglu.default`|1|1575.833|69.08|22.23|
|`aten.add.Tensor`|6|1272.476|—|74.29|
|`aten.cat.default`|2|943.697|—|74.68|
|`tensor_cast.unpermute_tokens.default`|1|934.796|—|74.84|
|`tensor_cast.hc_gated_stream_mean.default`|2|842.861|—|74.64|
|`prims.convert_element_type.default`|8|827.445|—|73.55|
|`tensor_cast.grouped_matmul_fp8.default`|1|782.566|69.55|55.99|
|`tensor_cast.qsa_indexer.default`|1|779.782|17.81|74.52|
|`aten.sum.dim_IntList`|3|537.715|—|74.16|

## 29 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.all_to_all.default`|2|8038.604|—|17.42|
|`tensor_cast.fp8_linear.default`|8|3707.005|67.91|22.72|
|`tensor_cast.linear_attn_chunk_gated_delta_rule.default`|1|3190.728|17.95|73.94|
|`tensor_cast.grouped_rmsnorm.default`|2|2240.974|—|74.87|
|`tensor_cast.dynamic_quantize_symmetric.default`|10|1798.373|—|74.17|
|`tensor_cast.grouped_matmul_fp8_swiglu.default`|1|1575.833|69.08|22.23|
|`aten.mul.Tensor`|6|1503.945|—|74.40|
|`aten.add.Tensor`|3|1264.291|—|74.64|
|`aten.cat.default`|1|937.037|—|74.84|
|`tensor_cast.unpermute_tokens.default`|1|934.796|—|74.84|
|`tensor_cast.hc_gated_stream_mean.default`|2|842.861|—|74.64|
|`tensor_cast.grouped_matmul_fp8.default`|1|782.566|69.55|55.99|
|`aten.sum.dim_IntList`|3|537.715|—|74.16|
|`tensor_cast.init_routing_v2.default`|1|515.365|—|74.71|
|`tensor_cast.linear_attn_causal_conv.default`|1|374.850|—|74.60|

## 30 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.all_to_all.default`|2|8038.604|—|17.42|
|`tensor_cast.fp8_linear.default`|8|3707.005|67.91|22.72|
|`tensor_cast.linear_attn_chunk_gated_delta_rule.default`|1|3190.728|17.95|73.94|
|`tensor_cast.grouped_rmsnorm.default`|2|2240.974|—|74.87|
|`tensor_cast.dynamic_quantize_symmetric.default`|10|1798.373|—|74.17|
|`tensor_cast.grouped_matmul_fp8_swiglu.default`|1|1575.833|69.08|22.23|
|`aten.mul.Tensor`|6|1503.945|—|74.40|
|`aten.add.Tensor`|3|1264.291|—|74.64|
|`aten.cat.default`|1|937.037|—|74.84|
|`tensor_cast.unpermute_tokens.default`|1|934.796|—|74.84|
|`tensor_cast.hc_gated_stream_mean.default`|2|842.861|—|74.64|
|`tensor_cast.grouped_matmul_fp8.default`|1|782.566|69.55|55.99|
|`aten.sum.dim_IntList`|3|537.715|—|74.16|
|`tensor_cast.init_routing_v2.default`|1|515.365|—|74.71|
|`tensor_cast.linear_attn_causal_conv.default`|1|374.850|—|74.60|

## 31 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.all_to_all.default`|2|8038.604|—|17.42|
|`tensor_cast.fp8_linear.default`|8|3707.005|67.91|22.72|
|`tensor_cast.linear_attn_chunk_gated_delta_rule.default`|1|3190.728|17.95|73.94|
|`tensor_cast.grouped_rmsnorm.default`|2|2240.974|—|74.87|
|`tensor_cast.dynamic_quantize_symmetric.default`|10|1798.373|—|74.17|
|`tensor_cast.grouped_matmul_fp8_swiglu.default`|1|1575.833|69.08|22.23|
|`aten.mul.Tensor`|6|1503.945|—|74.40|
|`aten.add.Tensor`|3|1264.291|—|74.64|
|`aten.cat.default`|1|937.037|—|74.84|
|`tensor_cast.unpermute_tokens.default`|1|934.796|—|74.84|
|`tensor_cast.hc_gated_stream_mean.default`|2|842.861|—|74.64|
|`tensor_cast.grouped_matmul_fp8.default`|1|782.566|69.55|55.99|
|`aten.sum.dim_IntList`|3|537.715|—|74.16|
|`tensor_cast.init_routing_v2.default`|1|515.365|—|74.71|
|`tensor_cast.linear_attn_causal_conv.default`|1|374.850|—|74.60|

## 32 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.all_to_all.default`|2|8038.604|—|17.42|
|`tensor_cast.fp8_linear.default`|8|3323.332|67.67|23.99|
|`aten.mul.Tensor`|13|2898.498|—|74.33|
|`tensor_cast.qsa_sparse_attention.default`|1|2335.532|66.95|10.39|
|`tensor_cast.grouped_rmsnorm.default`|2|2240.974|—|74.87|
|`tensor_cast.dynamic_quantize_symmetric.default`|10|1798.373|—|74.17|
|`tensor_cast.grouped_matmul_fp8_swiglu.default`|1|1575.833|69.08|22.23|
|`aten.add.Tensor`|6|1272.476|—|74.29|
|`aten.cat.default`|2|943.697|—|74.68|
|`tensor_cast.unpermute_tokens.default`|1|934.796|—|74.84|
|`tensor_cast.hc_gated_stream_mean.default`|2|842.861|—|74.64|
|`prims.convert_element_type.default`|8|827.445|—|73.55|
|`tensor_cast.grouped_matmul_fp8.default`|1|782.566|69.55|55.99|
|`tensor_cast.qsa_indexer.default`|1|779.782|17.81|74.52|
|`aten.sum.dim_IntList`|3|537.715|—|74.16|

## 33 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.all_to_all.default`|2|8038.604|—|17.42|
|`tensor_cast.fp8_linear.default`|8|3707.005|67.91|22.72|
|`tensor_cast.linear_attn_chunk_gated_delta_rule.default`|1|3190.728|17.95|73.94|
|`tensor_cast.grouped_rmsnorm.default`|2|2240.974|—|74.87|
|`tensor_cast.dynamic_quantize_symmetric.default`|10|1798.373|—|74.17|
|`tensor_cast.grouped_matmul_fp8_swiglu.default`|1|1575.833|69.08|22.23|
|`aten.mul.Tensor`|6|1503.945|—|74.40|
|`aten.add.Tensor`|3|1264.291|—|74.64|
|`aten.cat.default`|1|937.037|—|74.84|
|`tensor_cast.unpermute_tokens.default`|1|934.796|—|74.84|
|`tensor_cast.hc_gated_stream_mean.default`|2|842.861|—|74.64|
|`tensor_cast.grouped_matmul_fp8.default`|1|782.566|69.55|55.99|
|`aten.sum.dim_IntList`|3|537.715|—|74.16|
|`tensor_cast.init_routing_v2.default`|1|515.365|—|74.71|
|`tensor_cast.linear_attn_causal_conv.default`|1|374.850|—|74.60|

## 34 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.all_to_all.default`|2|8038.604|—|17.42|
|`tensor_cast.fp8_linear.default`|8|3707.005|67.91|22.72|
|`tensor_cast.linear_attn_chunk_gated_delta_rule.default`|1|3190.728|17.95|73.94|
|`tensor_cast.grouped_rmsnorm.default`|2|2240.974|—|74.87|
|`tensor_cast.dynamic_quantize_symmetric.default`|10|1798.373|—|74.17|
|`tensor_cast.grouped_matmul_fp8_swiglu.default`|1|1575.833|69.08|22.23|
|`aten.mul.Tensor`|6|1503.945|—|74.40|
|`aten.add.Tensor`|3|1264.291|—|74.64|
|`aten.cat.default`|1|937.037|—|74.84|
|`tensor_cast.unpermute_tokens.default`|1|934.796|—|74.84|
|`tensor_cast.hc_gated_stream_mean.default`|2|842.861|—|74.64|
|`tensor_cast.grouped_matmul_fp8.default`|1|782.566|69.55|55.99|
|`aten.sum.dim_IntList`|3|537.715|—|74.16|
|`tensor_cast.init_routing_v2.default`|1|515.365|—|74.71|
|`tensor_cast.linear_attn_causal_conv.default`|1|374.850|—|74.60|

## 35 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.all_to_all.default`|2|8038.604|—|17.42|
|`tensor_cast.fp8_linear.default`|8|3707.005|67.91|22.72|
|`tensor_cast.linear_attn_chunk_gated_delta_rule.default`|1|3190.728|17.95|73.94|
|`tensor_cast.grouped_rmsnorm.default`|2|2240.974|—|74.87|
|`tensor_cast.dynamic_quantize_symmetric.default`|10|1798.373|—|74.17|
|`tensor_cast.grouped_matmul_fp8_swiglu.default`|1|1575.833|69.08|22.23|
|`aten.mul.Tensor`|6|1503.945|—|74.40|
|`aten.add.Tensor`|3|1264.291|—|74.64|
|`aten.cat.default`|1|937.037|—|74.84|
|`tensor_cast.unpermute_tokens.default`|1|934.796|—|74.84|
|`tensor_cast.hc_gated_stream_mean.default`|2|842.861|—|74.64|
|`tensor_cast.grouped_matmul_fp8.default`|1|782.566|69.55|55.99|
|`aten.sum.dim_IntList`|3|537.715|—|74.16|
|`tensor_cast.init_routing_v2.default`|1|515.365|—|74.71|
|`tensor_cast.linear_attn_causal_conv.default`|1|374.850|—|74.60|

## 36 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.all_to_all.default`|2|8038.604|—|17.42|
|`tensor_cast.fp8_linear.default`|8|3323.332|67.67|23.99|
|`aten.mul.Tensor`|13|2898.498|—|74.33|
|`tensor_cast.qsa_sparse_attention.default`|1|2335.532|66.95|10.39|
|`tensor_cast.grouped_rmsnorm.default`|2|2240.974|—|74.87|
|`tensor_cast.dynamic_quantize_symmetric.default`|10|1798.373|—|74.17|
|`tensor_cast.grouped_matmul_fp8_swiglu.default`|1|1575.833|69.08|22.23|
|`aten.add.Tensor`|6|1272.476|—|74.29|
|`aten.cat.default`|2|943.697|—|74.68|
|`tensor_cast.unpermute_tokens.default`|1|934.796|—|74.84|
|`tensor_cast.hc_gated_stream_mean.default`|2|842.861|—|74.64|
|`prims.convert_element_type.default`|8|827.445|—|73.55|
|`tensor_cast.grouped_matmul_fp8.default`|1|782.566|69.55|55.99|
|`tensor_cast.qsa_indexer.default`|1|779.782|17.81|74.52|
|`aten.sum.dim_IntList`|3|537.715|—|74.16|

## 37 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.all_to_all.default`|2|8038.604|—|17.42|
|`tensor_cast.fp8_linear.default`|8|3707.005|67.91|22.72|
|`tensor_cast.linear_attn_chunk_gated_delta_rule.default`|1|3190.728|17.95|73.94|
|`tensor_cast.grouped_rmsnorm.default`|2|2240.974|—|74.87|
|`tensor_cast.dynamic_quantize_symmetric.default`|10|1798.373|—|74.17|
|`tensor_cast.grouped_matmul_fp8_swiglu.default`|1|1575.833|69.08|22.23|
|`aten.mul.Tensor`|6|1503.945|—|74.40|
|`aten.add.Tensor`|3|1264.291|—|74.64|
|`aten.cat.default`|1|937.037|—|74.84|
|`tensor_cast.unpermute_tokens.default`|1|934.796|—|74.84|
|`tensor_cast.hc_gated_stream_mean.default`|2|842.861|—|74.64|
|`tensor_cast.grouped_matmul_fp8.default`|1|782.566|69.55|55.99|
|`aten.sum.dim_IntList`|3|537.715|—|74.16|
|`tensor_cast.init_routing_v2.default`|1|515.365|—|74.71|
|`tensor_cast.linear_attn_causal_conv.default`|1|374.850|—|74.60|

## 38 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.all_to_all.default`|2|8038.604|—|17.42|
|`tensor_cast.fp8_linear.default`|8|3707.005|67.91|22.72|
|`tensor_cast.linear_attn_chunk_gated_delta_rule.default`|1|3190.728|17.95|73.94|
|`tensor_cast.grouped_rmsnorm.default`|2|2240.974|—|74.87|
|`tensor_cast.dynamic_quantize_symmetric.default`|10|1798.373|—|74.17|
|`tensor_cast.grouped_matmul_fp8_swiglu.default`|1|1575.833|69.08|22.23|
|`aten.mul.Tensor`|6|1503.945|—|74.40|
|`aten.add.Tensor`|3|1264.291|—|74.64|
|`aten.cat.default`|1|937.037|—|74.84|
|`tensor_cast.unpermute_tokens.default`|1|934.796|—|74.84|
|`tensor_cast.hc_gated_stream_mean.default`|2|842.861|—|74.64|
|`tensor_cast.grouped_matmul_fp8.default`|1|782.566|69.55|55.99|
|`aten.sum.dim_IntList`|3|537.715|—|74.16|
|`tensor_cast.init_routing_v2.default`|1|515.365|—|74.71|
|`tensor_cast.linear_attn_causal_conv.default`|1|374.850|—|74.60|

## 39 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.all_to_all.default`|2|8038.604|—|17.42|
|`tensor_cast.fp8_linear.default`|8|3707.005|67.91|22.72|
|`tensor_cast.linear_attn_chunk_gated_delta_rule.default`|1|3190.728|17.95|73.94|
|`tensor_cast.grouped_rmsnorm.default`|2|2240.974|—|74.87|
|`tensor_cast.dynamic_quantize_symmetric.default`|10|1798.373|—|74.17|
|`tensor_cast.grouped_matmul_fp8_swiglu.default`|1|1575.833|69.08|22.23|
|`aten.mul.Tensor`|6|1503.945|—|74.40|
|`aten.add.Tensor`|3|1264.291|—|74.64|
|`aten.cat.default`|1|937.037|—|74.84|
|`tensor_cast.unpermute_tokens.default`|1|934.796|—|74.84|
|`tensor_cast.hc_gated_stream_mean.default`|2|842.861|—|74.64|
|`tensor_cast.grouped_matmul_fp8.default`|1|782.566|69.55|55.99|
|`aten.sum.dim_IntList`|3|537.715|—|74.16|
|`tensor_cast.init_routing_v2.default`|1|515.365|—|74.71|
|`tensor_cast.linear_attn_causal_conv.default`|1|374.850|—|74.60|

## 40 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.all_to_all.default`|2|8038.604|—|17.42|
|`tensor_cast.fp8_linear.default`|8|3323.332|67.67|23.99|
|`aten.mul.Tensor`|13|2898.498|—|74.33|
|`tensor_cast.qsa_sparse_attention.default`|1|2335.532|66.95|10.39|
|`tensor_cast.grouped_rmsnorm.default`|2|2240.974|—|74.87|
|`tensor_cast.dynamic_quantize_symmetric.default`|10|1798.373|—|74.17|
|`tensor_cast.grouped_matmul_fp8_swiglu.default`|1|1575.833|69.08|22.23|
|`aten.add.Tensor`|6|1272.476|—|74.29|
|`aten.cat.default`|2|943.697|—|74.68|
|`tensor_cast.unpermute_tokens.default`|1|934.796|—|74.84|
|`tensor_cast.hc_gated_stream_mean.default`|2|842.861|—|74.64|
|`prims.convert_element_type.default`|8|827.445|—|73.55|
|`tensor_cast.grouped_matmul_fp8.default`|1|782.566|69.55|55.99|
|`tensor_cast.qsa_indexer.default`|1|779.782|17.81|74.52|
|`aten.sum.dim_IntList`|3|537.715|—|74.16|

## 41 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.all_to_all.default`|2|8038.604|—|17.42|
|`tensor_cast.fp8_linear.default`|8|3707.005|67.91|22.72|
|`tensor_cast.linear_attn_chunk_gated_delta_rule.default`|1|3190.728|17.95|73.94|
|`tensor_cast.grouped_rmsnorm.default`|2|2240.974|—|74.87|
|`tensor_cast.dynamic_quantize_symmetric.default`|10|1798.373|—|74.17|
|`tensor_cast.grouped_matmul_fp8_swiglu.default`|1|1575.833|69.08|22.23|
|`aten.mul.Tensor`|6|1503.945|—|74.40|
|`aten.add.Tensor`|3|1264.291|—|74.64|
|`aten.cat.default`|1|937.037|—|74.84|
|`tensor_cast.unpermute_tokens.default`|1|934.796|—|74.84|
|`tensor_cast.hc_gated_stream_mean.default`|2|842.861|—|74.64|
|`tensor_cast.grouped_matmul_fp8.default`|1|782.566|69.55|55.99|
|`aten.sum.dim_IntList`|3|537.715|—|74.16|
|`tensor_cast.init_routing_v2.default`|1|515.365|—|74.71|
|`tensor_cast.linear_attn_causal_conv.default`|1|374.850|—|74.60|

## 42 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.all_to_all.default`|2|8038.604|—|17.42|
|`tensor_cast.fp8_linear.default`|8|3707.005|67.91|22.72|
|`tensor_cast.linear_attn_chunk_gated_delta_rule.default`|1|3190.728|17.95|73.94|
|`tensor_cast.grouped_rmsnorm.default`|2|2240.974|—|74.87|
|`tensor_cast.dynamic_quantize_symmetric.default`|10|1798.373|—|74.17|
|`tensor_cast.grouped_matmul_fp8_swiglu.default`|1|1575.833|69.08|22.23|
|`aten.mul.Tensor`|6|1503.945|—|74.40|
|`aten.add.Tensor`|3|1264.291|—|74.64|
|`aten.cat.default`|1|937.037|—|74.84|
|`tensor_cast.unpermute_tokens.default`|1|934.796|—|74.84|
|`tensor_cast.hc_gated_stream_mean.default`|2|842.861|—|74.64|
|`tensor_cast.grouped_matmul_fp8.default`|1|782.566|69.55|55.99|
|`aten.sum.dim_IntList`|3|537.715|—|74.16|
|`tensor_cast.init_routing_v2.default`|1|515.365|—|74.71|
|`tensor_cast.linear_attn_causal_conv.default`|1|374.850|—|74.60|

## 43 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.all_to_all.default`|2|8038.604|—|17.42|
|`tensor_cast.fp8_linear.default`|8|3707.005|67.91|22.72|
|`tensor_cast.linear_attn_chunk_gated_delta_rule.default`|1|3190.728|17.95|73.94|
|`tensor_cast.grouped_rmsnorm.default`|2|2240.974|—|74.87|
|`tensor_cast.dynamic_quantize_symmetric.default`|10|1798.373|—|74.17|
|`tensor_cast.grouped_matmul_fp8_swiglu.default`|1|1575.833|69.08|22.23|
|`aten.mul.Tensor`|6|1503.945|—|74.40|
|`aten.add.Tensor`|3|1264.291|—|74.64|
|`aten.cat.default`|1|937.037|—|74.84|
|`tensor_cast.unpermute_tokens.default`|1|934.796|—|74.84|
|`tensor_cast.hc_gated_stream_mean.default`|2|842.861|—|74.64|
|`tensor_cast.grouped_matmul_fp8.default`|1|782.566|69.55|55.99|
|`aten.sum.dim_IntList`|3|537.715|—|74.16|
|`tensor_cast.init_routing_v2.default`|1|515.365|—|74.71|
|`tensor_cast.linear_attn_causal_conv.default`|1|374.850|—|74.60|

## 44 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.all_to_all.default`|2|8038.604|—|17.42|
|`tensor_cast.fp8_linear.default`|8|3323.332|67.67|23.99|
|`aten.mul.Tensor`|13|2898.498|—|74.33|
|`tensor_cast.qsa_sparse_attention.default`|1|2335.532|66.95|10.39|
|`tensor_cast.grouped_rmsnorm.default`|2|2240.974|—|74.87|
|`tensor_cast.dynamic_quantize_symmetric.default`|10|1798.373|—|74.17|
|`tensor_cast.grouped_matmul_fp8_swiglu.default`|1|1575.833|69.08|22.23|
|`aten.add.Tensor`|6|1272.476|—|74.29|
|`aten.cat.default`|2|943.697|—|74.68|
|`tensor_cast.unpermute_tokens.default`|1|934.796|—|74.84|
|`tensor_cast.hc_gated_stream_mean.default`|2|842.861|—|74.64|
|`prims.convert_element_type.default`|8|827.445|—|73.55|
|`tensor_cast.grouped_matmul_fp8.default`|1|782.566|69.55|55.99|
|`tensor_cast.qsa_indexer.default`|1|779.782|17.81|74.52|
|`aten.sum.dim_IntList`|3|537.715|—|74.16|

## 45 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.all_to_all.default`|2|8038.604|—|17.42|
|`tensor_cast.fp8_linear.default`|8|3707.005|67.91|22.72|
|`tensor_cast.linear_attn_chunk_gated_delta_rule.default`|1|3190.728|17.95|73.94|
|`tensor_cast.grouped_rmsnorm.default`|2|2240.974|—|74.87|
|`tensor_cast.dynamic_quantize_symmetric.default`|10|1798.373|—|74.17|
|`tensor_cast.grouped_matmul_fp8_swiglu.default`|1|1575.833|69.08|22.23|
|`aten.mul.Tensor`|6|1503.945|—|74.40|
|`aten.add.Tensor`|3|1264.291|—|74.64|
|`aten.cat.default`|1|937.037|—|74.84|
|`tensor_cast.unpermute_tokens.default`|1|934.796|—|74.84|
|`tensor_cast.hc_gated_stream_mean.default`|2|842.861|—|74.64|
|`tensor_cast.grouped_matmul_fp8.default`|1|782.566|69.55|55.99|
|`aten.sum.dim_IntList`|3|537.715|—|74.16|
|`tensor_cast.init_routing_v2.default`|1|515.365|—|74.71|
|`tensor_cast.linear_attn_causal_conv.default`|1|374.850|—|74.60|

## 46 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.all_to_all.default`|2|8038.604|—|17.42|
|`tensor_cast.fp8_linear.default`|8|3707.005|67.91|22.72|
|`tensor_cast.linear_attn_chunk_gated_delta_rule.default`|1|3190.728|17.95|73.94|
|`tensor_cast.grouped_rmsnorm.default`|2|2240.974|—|74.87|
|`tensor_cast.dynamic_quantize_symmetric.default`|10|1798.373|—|74.17|
|`tensor_cast.grouped_matmul_fp8_swiglu.default`|1|1575.833|69.08|22.23|
|`aten.mul.Tensor`|6|1503.945|—|74.40|
|`aten.add.Tensor`|3|1264.291|—|74.64|
|`aten.cat.default`|1|937.037|—|74.84|
|`tensor_cast.unpermute_tokens.default`|1|934.796|—|74.84|
|`tensor_cast.hc_gated_stream_mean.default`|2|842.861|—|74.64|
|`tensor_cast.grouped_matmul_fp8.default`|1|782.566|69.55|55.99|
|`aten.sum.dim_IntList`|3|537.715|—|74.16|
|`tensor_cast.init_routing_v2.default`|1|515.365|—|74.71|
|`tensor_cast.linear_attn_causal_conv.default`|1|374.850|—|74.60|

## 47 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.all_to_all.default`|2|8038.604|—|17.42|
|`tensor_cast.fp8_linear.default`|8|3707.005|67.91|22.72|
|`tensor_cast.linear_attn_chunk_gated_delta_rule.default`|1|3190.728|17.95|73.94|
|`tensor_cast.grouped_rmsnorm.default`|2|2240.974|—|74.87|
|`tensor_cast.dynamic_quantize_symmetric.default`|10|1798.373|—|74.17|
|`tensor_cast.grouped_matmul_fp8_swiglu.default`|1|1575.833|69.08|22.23|
|`aten.mul.Tensor`|6|1503.945|—|74.40|
|`aten.add.Tensor`|3|1264.291|—|74.64|
|`aten.cat.default`|1|937.037|—|74.84|
|`tensor_cast.unpermute_tokens.default`|1|934.796|—|74.84|
|`tensor_cast.hc_gated_stream_mean.default`|2|842.861|—|74.64|
|`tensor_cast.grouped_matmul_fp8.default`|1|782.566|69.55|55.99|
|`aten.sum.dim_IntList`|3|537.715|—|74.16|
|`tensor_cast.init_routing_v2.default`|1|515.365|—|74.71|
|`tensor_cast.linear_attn_causal_conv.default`|1|374.850|—|74.60|

## 48 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.all_to_all.default`|2|8038.604|—|17.42|
|`tensor_cast.fp8_linear.default`|8|3323.332|67.67|23.99|
|`aten.mul.Tensor`|13|2898.498|—|74.33|
|`tensor_cast.qsa_sparse_attention.default`|1|2335.532|66.95|10.39|
|`tensor_cast.grouped_rmsnorm.default`|2|2240.974|—|74.87|
|`tensor_cast.dynamic_quantize_symmetric.default`|10|1798.373|—|74.17|
|`tensor_cast.grouped_matmul_fp8_swiglu.default`|1|1575.833|69.08|22.23|
|`aten.add.Tensor`|6|1272.476|—|74.29|
|`aten.cat.default`|2|943.697|—|74.68|
|`tensor_cast.unpermute_tokens.default`|1|934.796|—|74.84|
|`tensor_cast.hc_gated_stream_mean.default`|2|842.861|—|74.64|
|`prims.convert_element_type.default`|8|827.445|—|73.55|
|`tensor_cast.grouped_matmul_fp8.default`|1|782.566|69.55|55.99|
|`tensor_cast.qsa_indexer.default`|1|779.782|17.81|74.52|
|`aten.sum.dim_IntList`|3|537.715|—|74.16|

## 输出及 MTP 尾段 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.grouped_rmsnorm.default`|1|1120.487|—|74.87|
|`aten.mm.default`|3|988.523|44.17|56.26|
|`tensor_cast.hc_gated_stream_mean.default`|1|421.430|—|74.64|
|`aten.index.Tensor`|1|48.606|—|71.91|
|`aten.div.Tensor`|1|13.651|—|64.01|
|`tensor_cast.silu.default`|1|13.651|—|64.01|
|`aten.view.default`|6|0.000|—|—|
|`aten.copy_.default`|2|0.000|—|—|
