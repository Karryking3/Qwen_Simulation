# A3-P1-4card-replay

归档成员 `auditP/210/A3/ops.gz`。单步模型时长 1409.3017 ms。

|段|类型|事件范围 [起,止)|累计 ms|MFU %|MBU %|
|---|---|---|---:|---:|---:|
|输入准备|—|0,11|0.6322|—|59.24|
|1|GDN|11,265|40.1490|13.03|47.37|
|2|GDN|265,501|28.5035|13.34|45.60|
|3|GDN|501,737|28.5035|13.34|45.60|
|4|QSA|737,1029|30.5542|13.73|44.40|
|5|GDN|1029,1265|28.5035|13.34|45.60|
|6|GDN|1265,1501|28.5035|13.34|45.60|
|7|GDN|1501,1737|28.5035|13.34|45.60|
|8|QSA|1737,2029|30.5542|13.73|44.40|
|9|GDN|2029,2265|28.5035|13.34|45.60|
|10|GDN|2265,2501|28.5035|13.34|45.60|
|11|GDN|2501,2737|28.5035|13.34|45.60|
|12|QSA|2737,3029|30.5542|13.73|44.40|
|13|GDN|3029,3265|28.5035|13.34|45.60|
|14|GDN|3265,3501|28.5035|13.34|45.60|
|15|GDN|3501,3737|28.5035|13.34|45.60|
|16|QSA|3737,4029|30.5542|13.73|44.40|
|17|GDN|4029,4265|28.5035|13.34|45.60|
|18|GDN|4265,4501|28.5035|13.34|45.60|
|19|GDN|4501,4737|28.5035|13.34|45.60|
|20|QSA|4737,5029|30.5542|13.73|44.40|
|21|GDN|5029,5265|28.5035|13.34|45.60|
|22|GDN|5265,5501|28.5035|13.34|45.60|
|23|GDN|5501,5737|28.5035|13.34|45.60|
|24|QSA|5737,6029|30.5542|13.73|44.40|
|25|GDN|6029,6265|28.5035|13.34|45.60|
|26|GDN|6265,6501|28.5035|13.34|45.60|
|27|GDN|6501,6737|28.5035|13.34|45.60|
|28|QSA|6737,7029|30.5542|13.73|44.40|
|29|GDN|7029,7265|28.5035|13.34|45.60|
|30|GDN|7265,7501|28.5035|13.34|45.60|
|31|GDN|7501,7737|28.5035|13.34|45.60|
|32|QSA|7737,8029|30.5542|13.73|44.40|
|33|GDN|8029,8265|28.5035|13.34|45.60|
|34|GDN|8265,8501|28.5035|13.34|45.60|
|35|GDN|8501,8737|28.5035|13.34|45.60|
|36|QSA|8737,9029|30.5542|13.73|44.40|
|37|GDN|9029,9265|28.5035|13.34|45.60|
|38|GDN|9265,9501|28.5035|13.34|45.60|
|39|GDN|9501,9737|28.5035|13.34|45.60|
|40|QSA|9737,10029|30.5542|13.73|44.40|
|41|GDN|10029,10265|28.5035|13.34|45.60|
|42|GDN|10265,10501|28.5035|13.34|45.60|
|43|GDN|10501,10737|28.5035|13.34|45.60|
|44|QSA|10737,11029|30.5542|13.73|44.40|
|45|GDN|11029,11265|28.5035|13.34|45.60|
|46|GDN|11265,11501|28.5035|13.34|45.60|
|47|GDN|11501,11737|28.5035|13.34|45.60|
|48|QSA|11737,12029|30.5542|13.73|44.40|
|输出及 MTP 尾段|—|12029,12047|4.2480|14.33|56.68|

## 全模型 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.all_to_all.default`|96|261308.669|—|17.63|
|`tensor_cast.grouped_rmsnorm.default`|100|190936.804|—|59.94|
|`tensor_cast.static_quant_linear_int4.default`|385|145780.467|63.52|29.83|
|`tensor_cast.dynamic_quantize_symmetric.default`|481|100690.631|—|59.43|
|`aten.add.Tensor`|182|99568.481|—|59.78|
|`tensor_cast.linear_attn_chunk_gated_delta_rule.default`|36|98206.347|26.11|59.01|
|`aten.mul.Tensor`|372|95022.186|—|59.53|
|`tensor_cast.hc_gated_stream_mean.default`|97|69573.807|—|59.83|
|`tensor_cast.grouped_matmul_quant_int4_swiglu.default`|48|52311.384|66.38|22.09|
|`aten.cat.default`|60|38868.980|—|59.81|
|`tensor_cast.unpermute_tokens.default`|48|38272.775|—|59.85|
|`tensor_cast.all_reduce.default`|48|26178.612|—|17.49|
|`tensor_cast.grouped_matmul_quant_int4.default`|48|25696.145|67.57|56.34|
|`aten.sum.dim_IntList`|144|22049.656|—|59.22|
|`tensor_cast.init_routing_v2.default`|48|21106.637|—|59.73|

## 输入准备 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`aten.repeat.default`|1|399.364|—|59.70|
|`aten.embedding.default`|1|161.070|—|59.25|
|`aten.index.Tensor`|2|71.800|—|56.66|
|`aten.unsqueeze.default`|1|0.000|—|—|
|`aten.expand.default`|1|0.000|—|—|
|`aten.slice.Tensor`|1|0.000|—|—|
|`aten.select.int`|1|0.000|—|—|
|`aten.view.default`|3|0.000|—|—|

## 1 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.grouped_rmsnorm.default`|5|9546.840|—|59.94|
|`tensor_cast.all_to_all.default`|2|5443.931|—|17.63|
|`tensor_cast.static_quant_linear_int4.default`|9|5102.382|66.08|23.12|
|`aten.add.Tensor`|5|3943.907|—|59.85|
|`tensor_cast.linear_attn_chunk_gated_delta_rule.default`|1|2727.954|26.11|59.01|
|`tensor_cast.dynamic_quantize_symmetric.default`|11|2216.406|—|59.40|
|`aten.mul.Tensor`|6|1681.846|—|59.57|
|`tensor_cast.hc_gated_stream_mean.default`|2|1434.511|—|59.83|
|`tensor_cast.grouped_matmul_quant_int4_swiglu.default`|1|1089.821|66.38|22.09|
|`tensor_cast.qwen4_ple_gate.default`|1|1035.147|—|59.88|
|`aten.cat.default`|1|807.284|—|59.85|
|`tensor_cast.unpermute_tokens.default`|1|797.349|—|59.85|
|`tensor_cast.qwen4_ple_short_conv.default`|1|637.860|—|59.81|
|`tensor_cast.all_reduce.default`|1|545.388|—|17.49|
|`tensor_cast.grouped_matmul_quant_int4.default`|1|535.336|67.57|56.34|

## 2 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.all_to_all.default`|2|5443.931|—|17.63|
|`tensor_cast.grouped_rmsnorm.default`|2|3818.736|—|59.94|
|`tensor_cast.static_quant_linear_int4.default`|8|3057.599|63.57|29.69|
|`tensor_cast.linear_attn_chunk_gated_delta_rule.default`|1|2727.954|26.11|59.01|
|`tensor_cast.dynamic_quantize_symmetric.default`|10|2095.196|—|59.43|
|`aten.add.Tensor`|3|2032.558|—|59.82|
|`aten.mul.Tensor`|6|1681.846|—|59.57|
|`tensor_cast.hc_gated_stream_mean.default`|2|1434.511|—|59.83|
|`tensor_cast.grouped_matmul_quant_int4_swiglu.default`|1|1089.821|66.38|22.09|
|`aten.cat.default`|1|807.284|—|59.85|
|`tensor_cast.unpermute_tokens.default`|1|797.349|—|59.85|
|`tensor_cast.all_reduce.default`|1|545.388|—|17.49|
|`tensor_cast.grouped_matmul_quant_int4.default`|1|535.336|67.57|56.34|
|`aten.sum.dim_IntList`|3|459.368|—|59.22|
|`tensor_cast.init_routing_v2.default`|1|439.722|—|59.73|

## 3 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.all_to_all.default`|2|5443.931|—|17.63|
|`tensor_cast.grouped_rmsnorm.default`|2|3818.736|—|59.94|
|`tensor_cast.static_quant_linear_int4.default`|8|3057.599|63.57|29.69|
|`tensor_cast.linear_attn_chunk_gated_delta_rule.default`|1|2727.954|26.11|59.01|
|`tensor_cast.dynamic_quantize_symmetric.default`|10|2095.196|—|59.43|
|`aten.add.Tensor`|3|2032.558|—|59.82|
|`aten.mul.Tensor`|6|1681.846|—|59.57|
|`tensor_cast.hc_gated_stream_mean.default`|2|1434.511|—|59.83|
|`tensor_cast.grouped_matmul_quant_int4_swiglu.default`|1|1089.821|66.38|22.09|
|`aten.cat.default`|1|807.284|—|59.85|
|`tensor_cast.unpermute_tokens.default`|1|797.349|—|59.85|
|`tensor_cast.all_reduce.default`|1|545.388|—|17.49|
|`tensor_cast.grouped_matmul_quant_int4.default`|1|535.336|67.57|56.34|
|`aten.sum.dim_IntList`|3|459.368|—|59.22|
|`tensor_cast.init_routing_v2.default`|1|439.722|—|59.73|

## 4 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.all_to_all.default`|2|5443.931|—|17.63|
|`tensor_cast.grouped_rmsnorm.default`|2|3818.736|—|59.94|
|`aten.mul.Tensor`|13|2872.978|—|59.46|
|`tensor_cast.static_quant_linear_int4.default`|8|2805.176|62.99|31.27|
|`tensor_cast.dynamic_quantize_symmetric.default`|10|2095.196|—|59.43|
|`aten.add.Tensor`|6|2040.421|—|59.65|
|`tensor_cast.qsa_sparse_attention.default`|1|1713.652|63.78|16.42|
|`tensor_cast.hc_gated_stream_mean.default`|2|1434.511|—|59.83|
|`tensor_cast.grouped_matmul_quant_int4_swiglu.default`|1|1089.821|66.38|22.09|
|`aten.cat.default`|2|817.231|—|59.71|
|`tensor_cast.qsa_indexer.default`|1|811.651|11.96|59.63|
|`tensor_cast.unpermute_tokens.default`|1|797.349|—|59.85|
|`prims.convert_element_type.default`|8|707.880|—|58.64|
|`tensor_cast.all_reduce.default`|1|545.388|—|17.49|
|`tensor_cast.grouped_matmul_quant_int4.default`|1|535.336|67.57|56.34|

## 5 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.all_to_all.default`|2|5443.931|—|17.63|
|`tensor_cast.grouped_rmsnorm.default`|2|3818.736|—|59.94|
|`tensor_cast.static_quant_linear_int4.default`|8|3057.599|63.57|29.69|
|`tensor_cast.linear_attn_chunk_gated_delta_rule.default`|1|2727.954|26.11|59.01|
|`tensor_cast.dynamic_quantize_symmetric.default`|10|2095.196|—|59.43|
|`aten.add.Tensor`|3|2032.558|—|59.82|
|`aten.mul.Tensor`|6|1681.846|—|59.57|
|`tensor_cast.hc_gated_stream_mean.default`|2|1434.511|—|59.83|
|`tensor_cast.grouped_matmul_quant_int4_swiglu.default`|1|1089.821|66.38|22.09|
|`aten.cat.default`|1|807.284|—|59.85|
|`tensor_cast.unpermute_tokens.default`|1|797.349|—|59.85|
|`tensor_cast.all_reduce.default`|1|545.388|—|17.49|
|`tensor_cast.grouped_matmul_quant_int4.default`|1|535.336|67.57|56.34|
|`aten.sum.dim_IntList`|3|459.368|—|59.22|
|`tensor_cast.init_routing_v2.default`|1|439.722|—|59.73|

## 6 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.all_to_all.default`|2|5443.931|—|17.63|
|`tensor_cast.grouped_rmsnorm.default`|2|3818.736|—|59.94|
|`tensor_cast.static_quant_linear_int4.default`|8|3057.599|63.57|29.69|
|`tensor_cast.linear_attn_chunk_gated_delta_rule.default`|1|2727.954|26.11|59.01|
|`tensor_cast.dynamic_quantize_symmetric.default`|10|2095.196|—|59.43|
|`aten.add.Tensor`|3|2032.558|—|59.82|
|`aten.mul.Tensor`|6|1681.846|—|59.57|
|`tensor_cast.hc_gated_stream_mean.default`|2|1434.511|—|59.83|
|`tensor_cast.grouped_matmul_quant_int4_swiglu.default`|1|1089.821|66.38|22.09|
|`aten.cat.default`|1|807.284|—|59.85|
|`tensor_cast.unpermute_tokens.default`|1|797.349|—|59.85|
|`tensor_cast.all_reduce.default`|1|545.388|—|17.49|
|`tensor_cast.grouped_matmul_quant_int4.default`|1|535.336|67.57|56.34|
|`aten.sum.dim_IntList`|3|459.368|—|59.22|
|`tensor_cast.init_routing_v2.default`|1|439.722|—|59.73|

## 7 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.all_to_all.default`|2|5443.931|—|17.63|
|`tensor_cast.grouped_rmsnorm.default`|2|3818.736|—|59.94|
|`tensor_cast.static_quant_linear_int4.default`|8|3057.599|63.57|29.69|
|`tensor_cast.linear_attn_chunk_gated_delta_rule.default`|1|2727.954|26.11|59.01|
|`tensor_cast.dynamic_quantize_symmetric.default`|10|2095.196|—|59.43|
|`aten.add.Tensor`|3|2032.558|—|59.82|
|`aten.mul.Tensor`|6|1681.846|—|59.57|
|`tensor_cast.hc_gated_stream_mean.default`|2|1434.511|—|59.83|
|`tensor_cast.grouped_matmul_quant_int4_swiglu.default`|1|1089.821|66.38|22.09|
|`aten.cat.default`|1|807.284|—|59.85|
|`tensor_cast.unpermute_tokens.default`|1|797.349|—|59.85|
|`tensor_cast.all_reduce.default`|1|545.388|—|17.49|
|`tensor_cast.grouped_matmul_quant_int4.default`|1|535.336|67.57|56.34|
|`aten.sum.dim_IntList`|3|459.368|—|59.22|
|`tensor_cast.init_routing_v2.default`|1|439.722|—|59.73|

## 8 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.all_to_all.default`|2|5443.931|—|17.63|
|`tensor_cast.grouped_rmsnorm.default`|2|3818.736|—|59.94|
|`aten.mul.Tensor`|13|2872.978|—|59.46|
|`tensor_cast.static_quant_linear_int4.default`|8|2805.176|62.99|31.27|
|`tensor_cast.dynamic_quantize_symmetric.default`|10|2095.196|—|59.43|
|`aten.add.Tensor`|6|2040.421|—|59.65|
|`tensor_cast.qsa_sparse_attention.default`|1|1713.652|63.78|16.42|
|`tensor_cast.hc_gated_stream_mean.default`|2|1434.511|—|59.83|
|`tensor_cast.grouped_matmul_quant_int4_swiglu.default`|1|1089.821|66.38|22.09|
|`aten.cat.default`|2|817.231|—|59.71|
|`tensor_cast.qsa_indexer.default`|1|811.651|11.96|59.63|
|`tensor_cast.unpermute_tokens.default`|1|797.349|—|59.85|
|`prims.convert_element_type.default`|8|707.880|—|58.64|
|`tensor_cast.all_reduce.default`|1|545.388|—|17.49|
|`tensor_cast.grouped_matmul_quant_int4.default`|1|535.336|67.57|56.34|

## 9 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.all_to_all.default`|2|5443.931|—|17.63|
|`tensor_cast.grouped_rmsnorm.default`|2|3818.736|—|59.94|
|`tensor_cast.static_quant_linear_int4.default`|8|3057.599|63.57|29.69|
|`tensor_cast.linear_attn_chunk_gated_delta_rule.default`|1|2727.954|26.11|59.01|
|`tensor_cast.dynamic_quantize_symmetric.default`|10|2095.196|—|59.43|
|`aten.add.Tensor`|3|2032.558|—|59.82|
|`aten.mul.Tensor`|6|1681.846|—|59.57|
|`tensor_cast.hc_gated_stream_mean.default`|2|1434.511|—|59.83|
|`tensor_cast.grouped_matmul_quant_int4_swiglu.default`|1|1089.821|66.38|22.09|
|`aten.cat.default`|1|807.284|—|59.85|
|`tensor_cast.unpermute_tokens.default`|1|797.349|—|59.85|
|`tensor_cast.all_reduce.default`|1|545.388|—|17.49|
|`tensor_cast.grouped_matmul_quant_int4.default`|1|535.336|67.57|56.34|
|`aten.sum.dim_IntList`|3|459.368|—|59.22|
|`tensor_cast.init_routing_v2.default`|1|439.722|—|59.73|

## 10 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.all_to_all.default`|2|5443.931|—|17.63|
|`tensor_cast.grouped_rmsnorm.default`|2|3818.736|—|59.94|
|`tensor_cast.static_quant_linear_int4.default`|8|3057.599|63.57|29.69|
|`tensor_cast.linear_attn_chunk_gated_delta_rule.default`|1|2727.954|26.11|59.01|
|`tensor_cast.dynamic_quantize_symmetric.default`|10|2095.196|—|59.43|
|`aten.add.Tensor`|3|2032.558|—|59.82|
|`aten.mul.Tensor`|6|1681.846|—|59.57|
|`tensor_cast.hc_gated_stream_mean.default`|2|1434.511|—|59.83|
|`tensor_cast.grouped_matmul_quant_int4_swiglu.default`|1|1089.821|66.38|22.09|
|`aten.cat.default`|1|807.284|—|59.85|
|`tensor_cast.unpermute_tokens.default`|1|797.349|—|59.85|
|`tensor_cast.all_reduce.default`|1|545.388|—|17.49|
|`tensor_cast.grouped_matmul_quant_int4.default`|1|535.336|67.57|56.34|
|`aten.sum.dim_IntList`|3|459.368|—|59.22|
|`tensor_cast.init_routing_v2.default`|1|439.722|—|59.73|

## 11 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.all_to_all.default`|2|5443.931|—|17.63|
|`tensor_cast.grouped_rmsnorm.default`|2|3818.736|—|59.94|
|`tensor_cast.static_quant_linear_int4.default`|8|3057.599|63.57|29.69|
|`tensor_cast.linear_attn_chunk_gated_delta_rule.default`|1|2727.954|26.11|59.01|
|`tensor_cast.dynamic_quantize_symmetric.default`|10|2095.196|—|59.43|
|`aten.add.Tensor`|3|2032.558|—|59.82|
|`aten.mul.Tensor`|6|1681.846|—|59.57|
|`tensor_cast.hc_gated_stream_mean.default`|2|1434.511|—|59.83|
|`tensor_cast.grouped_matmul_quant_int4_swiglu.default`|1|1089.821|66.38|22.09|
|`aten.cat.default`|1|807.284|—|59.85|
|`tensor_cast.unpermute_tokens.default`|1|797.349|—|59.85|
|`tensor_cast.all_reduce.default`|1|545.388|—|17.49|
|`tensor_cast.grouped_matmul_quant_int4.default`|1|535.336|67.57|56.34|
|`aten.sum.dim_IntList`|3|459.368|—|59.22|
|`tensor_cast.init_routing_v2.default`|1|439.722|—|59.73|

## 12 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.all_to_all.default`|2|5443.931|—|17.63|
|`tensor_cast.grouped_rmsnorm.default`|2|3818.736|—|59.94|
|`aten.mul.Tensor`|13|2872.978|—|59.46|
|`tensor_cast.static_quant_linear_int4.default`|8|2805.176|62.99|31.27|
|`tensor_cast.dynamic_quantize_symmetric.default`|10|2095.196|—|59.43|
|`aten.add.Tensor`|6|2040.421|—|59.65|
|`tensor_cast.qsa_sparse_attention.default`|1|1713.652|63.78|16.42|
|`tensor_cast.hc_gated_stream_mean.default`|2|1434.511|—|59.83|
|`tensor_cast.grouped_matmul_quant_int4_swiglu.default`|1|1089.821|66.38|22.09|
|`aten.cat.default`|2|817.231|—|59.71|
|`tensor_cast.qsa_indexer.default`|1|811.651|11.96|59.63|
|`tensor_cast.unpermute_tokens.default`|1|797.349|—|59.85|
|`prims.convert_element_type.default`|8|707.880|—|58.64|
|`tensor_cast.all_reduce.default`|1|545.388|—|17.49|
|`tensor_cast.grouped_matmul_quant_int4.default`|1|535.336|67.57|56.34|

## 13 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.all_to_all.default`|2|5443.931|—|17.63|
|`tensor_cast.grouped_rmsnorm.default`|2|3818.736|—|59.94|
|`tensor_cast.static_quant_linear_int4.default`|8|3057.599|63.57|29.69|
|`tensor_cast.linear_attn_chunk_gated_delta_rule.default`|1|2727.954|26.11|59.01|
|`tensor_cast.dynamic_quantize_symmetric.default`|10|2095.196|—|59.43|
|`aten.add.Tensor`|3|2032.558|—|59.82|
|`aten.mul.Tensor`|6|1681.846|—|59.57|
|`tensor_cast.hc_gated_stream_mean.default`|2|1434.511|—|59.83|
|`tensor_cast.grouped_matmul_quant_int4_swiglu.default`|1|1089.821|66.38|22.09|
|`aten.cat.default`|1|807.284|—|59.85|
|`tensor_cast.unpermute_tokens.default`|1|797.349|—|59.85|
|`tensor_cast.all_reduce.default`|1|545.388|—|17.49|
|`tensor_cast.grouped_matmul_quant_int4.default`|1|535.336|67.57|56.34|
|`aten.sum.dim_IntList`|3|459.368|—|59.22|
|`tensor_cast.init_routing_v2.default`|1|439.722|—|59.73|

## 14 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.all_to_all.default`|2|5443.931|—|17.63|
|`tensor_cast.grouped_rmsnorm.default`|2|3818.736|—|59.94|
|`tensor_cast.static_quant_linear_int4.default`|8|3057.599|63.57|29.69|
|`tensor_cast.linear_attn_chunk_gated_delta_rule.default`|1|2727.954|26.11|59.01|
|`tensor_cast.dynamic_quantize_symmetric.default`|10|2095.196|—|59.43|
|`aten.add.Tensor`|3|2032.558|—|59.82|
|`aten.mul.Tensor`|6|1681.846|—|59.57|
|`tensor_cast.hc_gated_stream_mean.default`|2|1434.511|—|59.83|
|`tensor_cast.grouped_matmul_quant_int4_swiglu.default`|1|1089.821|66.38|22.09|
|`aten.cat.default`|1|807.284|—|59.85|
|`tensor_cast.unpermute_tokens.default`|1|797.349|—|59.85|
|`tensor_cast.all_reduce.default`|1|545.388|—|17.49|
|`tensor_cast.grouped_matmul_quant_int4.default`|1|535.336|67.57|56.34|
|`aten.sum.dim_IntList`|3|459.368|—|59.22|
|`tensor_cast.init_routing_v2.default`|1|439.722|—|59.73|

## 15 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.all_to_all.default`|2|5443.931|—|17.63|
|`tensor_cast.grouped_rmsnorm.default`|2|3818.736|—|59.94|
|`tensor_cast.static_quant_linear_int4.default`|8|3057.599|63.57|29.69|
|`tensor_cast.linear_attn_chunk_gated_delta_rule.default`|1|2727.954|26.11|59.01|
|`tensor_cast.dynamic_quantize_symmetric.default`|10|2095.196|—|59.43|
|`aten.add.Tensor`|3|2032.558|—|59.82|
|`aten.mul.Tensor`|6|1681.846|—|59.57|
|`tensor_cast.hc_gated_stream_mean.default`|2|1434.511|—|59.83|
|`tensor_cast.grouped_matmul_quant_int4_swiglu.default`|1|1089.821|66.38|22.09|
|`aten.cat.default`|1|807.284|—|59.85|
|`tensor_cast.unpermute_tokens.default`|1|797.349|—|59.85|
|`tensor_cast.all_reduce.default`|1|545.388|—|17.49|
|`tensor_cast.grouped_matmul_quant_int4.default`|1|535.336|67.57|56.34|
|`aten.sum.dim_IntList`|3|459.368|—|59.22|
|`tensor_cast.init_routing_v2.default`|1|439.722|—|59.73|

## 16 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.all_to_all.default`|2|5443.931|—|17.63|
|`tensor_cast.grouped_rmsnorm.default`|2|3818.736|—|59.94|
|`aten.mul.Tensor`|13|2872.978|—|59.46|
|`tensor_cast.static_quant_linear_int4.default`|8|2805.176|62.99|31.27|
|`tensor_cast.dynamic_quantize_symmetric.default`|10|2095.196|—|59.43|
|`aten.add.Tensor`|6|2040.421|—|59.65|
|`tensor_cast.qsa_sparse_attention.default`|1|1713.652|63.78|16.42|
|`tensor_cast.hc_gated_stream_mean.default`|2|1434.511|—|59.83|
|`tensor_cast.grouped_matmul_quant_int4_swiglu.default`|1|1089.821|66.38|22.09|
|`aten.cat.default`|2|817.231|—|59.71|
|`tensor_cast.qsa_indexer.default`|1|811.651|11.96|59.63|
|`tensor_cast.unpermute_tokens.default`|1|797.349|—|59.85|
|`prims.convert_element_type.default`|8|707.880|—|58.64|
|`tensor_cast.all_reduce.default`|1|545.388|—|17.49|
|`tensor_cast.grouped_matmul_quant_int4.default`|1|535.336|67.57|56.34|

## 17 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.all_to_all.default`|2|5443.931|—|17.63|
|`tensor_cast.grouped_rmsnorm.default`|2|3818.736|—|59.94|
|`tensor_cast.static_quant_linear_int4.default`|8|3057.599|63.57|29.69|
|`tensor_cast.linear_attn_chunk_gated_delta_rule.default`|1|2727.954|26.11|59.01|
|`tensor_cast.dynamic_quantize_symmetric.default`|10|2095.196|—|59.43|
|`aten.add.Tensor`|3|2032.558|—|59.82|
|`aten.mul.Tensor`|6|1681.846|—|59.57|
|`tensor_cast.hc_gated_stream_mean.default`|2|1434.511|—|59.83|
|`tensor_cast.grouped_matmul_quant_int4_swiglu.default`|1|1089.821|66.38|22.09|
|`aten.cat.default`|1|807.284|—|59.85|
|`tensor_cast.unpermute_tokens.default`|1|797.349|—|59.85|
|`tensor_cast.all_reduce.default`|1|545.388|—|17.49|
|`tensor_cast.grouped_matmul_quant_int4.default`|1|535.336|67.57|56.34|
|`aten.sum.dim_IntList`|3|459.368|—|59.22|
|`tensor_cast.init_routing_v2.default`|1|439.722|—|59.73|

## 18 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.all_to_all.default`|2|5443.931|—|17.63|
|`tensor_cast.grouped_rmsnorm.default`|2|3818.736|—|59.94|
|`tensor_cast.static_quant_linear_int4.default`|8|3057.599|63.57|29.69|
|`tensor_cast.linear_attn_chunk_gated_delta_rule.default`|1|2727.954|26.11|59.01|
|`tensor_cast.dynamic_quantize_symmetric.default`|10|2095.196|—|59.43|
|`aten.add.Tensor`|3|2032.558|—|59.82|
|`aten.mul.Tensor`|6|1681.846|—|59.57|
|`tensor_cast.hc_gated_stream_mean.default`|2|1434.511|—|59.83|
|`tensor_cast.grouped_matmul_quant_int4_swiglu.default`|1|1089.821|66.38|22.09|
|`aten.cat.default`|1|807.284|—|59.85|
|`tensor_cast.unpermute_tokens.default`|1|797.349|—|59.85|
|`tensor_cast.all_reduce.default`|1|545.388|—|17.49|
|`tensor_cast.grouped_matmul_quant_int4.default`|1|535.336|67.57|56.34|
|`aten.sum.dim_IntList`|3|459.368|—|59.22|
|`tensor_cast.init_routing_v2.default`|1|439.722|—|59.73|

## 19 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.all_to_all.default`|2|5443.931|—|17.63|
|`tensor_cast.grouped_rmsnorm.default`|2|3818.736|—|59.94|
|`tensor_cast.static_quant_linear_int4.default`|8|3057.599|63.57|29.69|
|`tensor_cast.linear_attn_chunk_gated_delta_rule.default`|1|2727.954|26.11|59.01|
|`tensor_cast.dynamic_quantize_symmetric.default`|10|2095.196|—|59.43|
|`aten.add.Tensor`|3|2032.558|—|59.82|
|`aten.mul.Tensor`|6|1681.846|—|59.57|
|`tensor_cast.hc_gated_stream_mean.default`|2|1434.511|—|59.83|
|`tensor_cast.grouped_matmul_quant_int4_swiglu.default`|1|1089.821|66.38|22.09|
|`aten.cat.default`|1|807.284|—|59.85|
|`tensor_cast.unpermute_tokens.default`|1|797.349|—|59.85|
|`tensor_cast.all_reduce.default`|1|545.388|—|17.49|
|`tensor_cast.grouped_matmul_quant_int4.default`|1|535.336|67.57|56.34|
|`aten.sum.dim_IntList`|3|459.368|—|59.22|
|`tensor_cast.init_routing_v2.default`|1|439.722|—|59.73|

## 20 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.all_to_all.default`|2|5443.931|—|17.63|
|`tensor_cast.grouped_rmsnorm.default`|2|3818.736|—|59.94|
|`aten.mul.Tensor`|13|2872.978|—|59.46|
|`tensor_cast.static_quant_linear_int4.default`|8|2805.176|62.99|31.27|
|`tensor_cast.dynamic_quantize_symmetric.default`|10|2095.196|—|59.43|
|`aten.add.Tensor`|6|2040.421|—|59.65|
|`tensor_cast.qsa_sparse_attention.default`|1|1713.652|63.78|16.42|
|`tensor_cast.hc_gated_stream_mean.default`|2|1434.511|—|59.83|
|`tensor_cast.grouped_matmul_quant_int4_swiglu.default`|1|1089.821|66.38|22.09|
|`aten.cat.default`|2|817.231|—|59.71|
|`tensor_cast.qsa_indexer.default`|1|811.651|11.96|59.63|
|`tensor_cast.unpermute_tokens.default`|1|797.349|—|59.85|
|`prims.convert_element_type.default`|8|707.880|—|58.64|
|`tensor_cast.all_reduce.default`|1|545.388|—|17.49|
|`tensor_cast.grouped_matmul_quant_int4.default`|1|535.336|67.57|56.34|

## 21 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.all_to_all.default`|2|5443.931|—|17.63|
|`tensor_cast.grouped_rmsnorm.default`|2|3818.736|—|59.94|
|`tensor_cast.static_quant_linear_int4.default`|8|3057.599|63.57|29.69|
|`tensor_cast.linear_attn_chunk_gated_delta_rule.default`|1|2727.954|26.11|59.01|
|`tensor_cast.dynamic_quantize_symmetric.default`|10|2095.196|—|59.43|
|`aten.add.Tensor`|3|2032.558|—|59.82|
|`aten.mul.Tensor`|6|1681.846|—|59.57|
|`tensor_cast.hc_gated_stream_mean.default`|2|1434.511|—|59.83|
|`tensor_cast.grouped_matmul_quant_int4_swiglu.default`|1|1089.821|66.38|22.09|
|`aten.cat.default`|1|807.284|—|59.85|
|`tensor_cast.unpermute_tokens.default`|1|797.349|—|59.85|
|`tensor_cast.all_reduce.default`|1|545.388|—|17.49|
|`tensor_cast.grouped_matmul_quant_int4.default`|1|535.336|67.57|56.34|
|`aten.sum.dim_IntList`|3|459.368|—|59.22|
|`tensor_cast.init_routing_v2.default`|1|439.722|—|59.73|

## 22 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.all_to_all.default`|2|5443.931|—|17.63|
|`tensor_cast.grouped_rmsnorm.default`|2|3818.736|—|59.94|
|`tensor_cast.static_quant_linear_int4.default`|8|3057.599|63.57|29.69|
|`tensor_cast.linear_attn_chunk_gated_delta_rule.default`|1|2727.954|26.11|59.01|
|`tensor_cast.dynamic_quantize_symmetric.default`|10|2095.196|—|59.43|
|`aten.add.Tensor`|3|2032.558|—|59.82|
|`aten.mul.Tensor`|6|1681.846|—|59.57|
|`tensor_cast.hc_gated_stream_mean.default`|2|1434.511|—|59.83|
|`tensor_cast.grouped_matmul_quant_int4_swiglu.default`|1|1089.821|66.38|22.09|
|`aten.cat.default`|1|807.284|—|59.85|
|`tensor_cast.unpermute_tokens.default`|1|797.349|—|59.85|
|`tensor_cast.all_reduce.default`|1|545.388|—|17.49|
|`tensor_cast.grouped_matmul_quant_int4.default`|1|535.336|67.57|56.34|
|`aten.sum.dim_IntList`|3|459.368|—|59.22|
|`tensor_cast.init_routing_v2.default`|1|439.722|—|59.73|

## 23 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.all_to_all.default`|2|5443.931|—|17.63|
|`tensor_cast.grouped_rmsnorm.default`|2|3818.736|—|59.94|
|`tensor_cast.static_quant_linear_int4.default`|8|3057.599|63.57|29.69|
|`tensor_cast.linear_attn_chunk_gated_delta_rule.default`|1|2727.954|26.11|59.01|
|`tensor_cast.dynamic_quantize_symmetric.default`|10|2095.196|—|59.43|
|`aten.add.Tensor`|3|2032.558|—|59.82|
|`aten.mul.Tensor`|6|1681.846|—|59.57|
|`tensor_cast.hc_gated_stream_mean.default`|2|1434.511|—|59.83|
|`tensor_cast.grouped_matmul_quant_int4_swiglu.default`|1|1089.821|66.38|22.09|
|`aten.cat.default`|1|807.284|—|59.85|
|`tensor_cast.unpermute_tokens.default`|1|797.349|—|59.85|
|`tensor_cast.all_reduce.default`|1|545.388|—|17.49|
|`tensor_cast.grouped_matmul_quant_int4.default`|1|535.336|67.57|56.34|
|`aten.sum.dim_IntList`|3|459.368|—|59.22|
|`tensor_cast.init_routing_v2.default`|1|439.722|—|59.73|

## 24 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.all_to_all.default`|2|5443.931|—|17.63|
|`tensor_cast.grouped_rmsnorm.default`|2|3818.736|—|59.94|
|`aten.mul.Tensor`|13|2872.978|—|59.46|
|`tensor_cast.static_quant_linear_int4.default`|8|2805.176|62.99|31.27|
|`tensor_cast.dynamic_quantize_symmetric.default`|10|2095.196|—|59.43|
|`aten.add.Tensor`|6|2040.421|—|59.65|
|`tensor_cast.qsa_sparse_attention.default`|1|1713.652|63.78|16.42|
|`tensor_cast.hc_gated_stream_mean.default`|2|1434.511|—|59.83|
|`tensor_cast.grouped_matmul_quant_int4_swiglu.default`|1|1089.821|66.38|22.09|
|`aten.cat.default`|2|817.231|—|59.71|
|`tensor_cast.qsa_indexer.default`|1|811.651|11.96|59.63|
|`tensor_cast.unpermute_tokens.default`|1|797.349|—|59.85|
|`prims.convert_element_type.default`|8|707.880|—|58.64|
|`tensor_cast.all_reduce.default`|1|545.388|—|17.49|
|`tensor_cast.grouped_matmul_quant_int4.default`|1|535.336|67.57|56.34|

## 25 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.all_to_all.default`|2|5443.931|—|17.63|
|`tensor_cast.grouped_rmsnorm.default`|2|3818.736|—|59.94|
|`tensor_cast.static_quant_linear_int4.default`|8|3057.599|63.57|29.69|
|`tensor_cast.linear_attn_chunk_gated_delta_rule.default`|1|2727.954|26.11|59.01|
|`tensor_cast.dynamic_quantize_symmetric.default`|10|2095.196|—|59.43|
|`aten.add.Tensor`|3|2032.558|—|59.82|
|`aten.mul.Tensor`|6|1681.846|—|59.57|
|`tensor_cast.hc_gated_stream_mean.default`|2|1434.511|—|59.83|
|`tensor_cast.grouped_matmul_quant_int4_swiglu.default`|1|1089.821|66.38|22.09|
|`aten.cat.default`|1|807.284|—|59.85|
|`tensor_cast.unpermute_tokens.default`|1|797.349|—|59.85|
|`tensor_cast.all_reduce.default`|1|545.388|—|17.49|
|`tensor_cast.grouped_matmul_quant_int4.default`|1|535.336|67.57|56.34|
|`aten.sum.dim_IntList`|3|459.368|—|59.22|
|`tensor_cast.init_routing_v2.default`|1|439.722|—|59.73|

## 26 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.all_to_all.default`|2|5443.931|—|17.63|
|`tensor_cast.grouped_rmsnorm.default`|2|3818.736|—|59.94|
|`tensor_cast.static_quant_linear_int4.default`|8|3057.599|63.57|29.69|
|`tensor_cast.linear_attn_chunk_gated_delta_rule.default`|1|2727.954|26.11|59.01|
|`tensor_cast.dynamic_quantize_symmetric.default`|10|2095.196|—|59.43|
|`aten.add.Tensor`|3|2032.558|—|59.82|
|`aten.mul.Tensor`|6|1681.846|—|59.57|
|`tensor_cast.hc_gated_stream_mean.default`|2|1434.511|—|59.83|
|`tensor_cast.grouped_matmul_quant_int4_swiglu.default`|1|1089.821|66.38|22.09|
|`aten.cat.default`|1|807.284|—|59.85|
|`tensor_cast.unpermute_tokens.default`|1|797.349|—|59.85|
|`tensor_cast.all_reduce.default`|1|545.388|—|17.49|
|`tensor_cast.grouped_matmul_quant_int4.default`|1|535.336|67.57|56.34|
|`aten.sum.dim_IntList`|3|459.368|—|59.22|
|`tensor_cast.init_routing_v2.default`|1|439.722|—|59.73|

## 27 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.all_to_all.default`|2|5443.931|—|17.63|
|`tensor_cast.grouped_rmsnorm.default`|2|3818.736|—|59.94|
|`tensor_cast.static_quant_linear_int4.default`|8|3057.599|63.57|29.69|
|`tensor_cast.linear_attn_chunk_gated_delta_rule.default`|1|2727.954|26.11|59.01|
|`tensor_cast.dynamic_quantize_symmetric.default`|10|2095.196|—|59.43|
|`aten.add.Tensor`|3|2032.558|—|59.82|
|`aten.mul.Tensor`|6|1681.846|—|59.57|
|`tensor_cast.hc_gated_stream_mean.default`|2|1434.511|—|59.83|
|`tensor_cast.grouped_matmul_quant_int4_swiglu.default`|1|1089.821|66.38|22.09|
|`aten.cat.default`|1|807.284|—|59.85|
|`tensor_cast.unpermute_tokens.default`|1|797.349|—|59.85|
|`tensor_cast.all_reduce.default`|1|545.388|—|17.49|
|`tensor_cast.grouped_matmul_quant_int4.default`|1|535.336|67.57|56.34|
|`aten.sum.dim_IntList`|3|459.368|—|59.22|
|`tensor_cast.init_routing_v2.default`|1|439.722|—|59.73|

## 28 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.all_to_all.default`|2|5443.931|—|17.63|
|`tensor_cast.grouped_rmsnorm.default`|2|3818.736|—|59.94|
|`aten.mul.Tensor`|13|2872.978|—|59.46|
|`tensor_cast.static_quant_linear_int4.default`|8|2805.176|62.99|31.27|
|`tensor_cast.dynamic_quantize_symmetric.default`|10|2095.196|—|59.43|
|`aten.add.Tensor`|6|2040.421|—|59.65|
|`tensor_cast.qsa_sparse_attention.default`|1|1713.652|63.78|16.42|
|`tensor_cast.hc_gated_stream_mean.default`|2|1434.511|—|59.83|
|`tensor_cast.grouped_matmul_quant_int4_swiglu.default`|1|1089.821|66.38|22.09|
|`aten.cat.default`|2|817.231|—|59.71|
|`tensor_cast.qsa_indexer.default`|1|811.651|11.96|59.63|
|`tensor_cast.unpermute_tokens.default`|1|797.349|—|59.85|
|`prims.convert_element_type.default`|8|707.880|—|58.64|
|`tensor_cast.all_reduce.default`|1|545.388|—|17.49|
|`tensor_cast.grouped_matmul_quant_int4.default`|1|535.336|67.57|56.34|

## 29 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.all_to_all.default`|2|5443.931|—|17.63|
|`tensor_cast.grouped_rmsnorm.default`|2|3818.736|—|59.94|
|`tensor_cast.static_quant_linear_int4.default`|8|3057.599|63.57|29.69|
|`tensor_cast.linear_attn_chunk_gated_delta_rule.default`|1|2727.954|26.11|59.01|
|`tensor_cast.dynamic_quantize_symmetric.default`|10|2095.196|—|59.43|
|`aten.add.Tensor`|3|2032.558|—|59.82|
|`aten.mul.Tensor`|6|1681.846|—|59.57|
|`tensor_cast.hc_gated_stream_mean.default`|2|1434.511|—|59.83|
|`tensor_cast.grouped_matmul_quant_int4_swiglu.default`|1|1089.821|66.38|22.09|
|`aten.cat.default`|1|807.284|—|59.85|
|`tensor_cast.unpermute_tokens.default`|1|797.349|—|59.85|
|`tensor_cast.all_reduce.default`|1|545.388|—|17.49|
|`tensor_cast.grouped_matmul_quant_int4.default`|1|535.336|67.57|56.34|
|`aten.sum.dim_IntList`|3|459.368|—|59.22|
|`tensor_cast.init_routing_v2.default`|1|439.722|—|59.73|

## 30 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.all_to_all.default`|2|5443.931|—|17.63|
|`tensor_cast.grouped_rmsnorm.default`|2|3818.736|—|59.94|
|`tensor_cast.static_quant_linear_int4.default`|8|3057.599|63.57|29.69|
|`tensor_cast.linear_attn_chunk_gated_delta_rule.default`|1|2727.954|26.11|59.01|
|`tensor_cast.dynamic_quantize_symmetric.default`|10|2095.196|—|59.43|
|`aten.add.Tensor`|3|2032.558|—|59.82|
|`aten.mul.Tensor`|6|1681.846|—|59.57|
|`tensor_cast.hc_gated_stream_mean.default`|2|1434.511|—|59.83|
|`tensor_cast.grouped_matmul_quant_int4_swiglu.default`|1|1089.821|66.38|22.09|
|`aten.cat.default`|1|807.284|—|59.85|
|`tensor_cast.unpermute_tokens.default`|1|797.349|—|59.85|
|`tensor_cast.all_reduce.default`|1|545.388|—|17.49|
|`tensor_cast.grouped_matmul_quant_int4.default`|1|535.336|67.57|56.34|
|`aten.sum.dim_IntList`|3|459.368|—|59.22|
|`tensor_cast.init_routing_v2.default`|1|439.722|—|59.73|

## 31 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.all_to_all.default`|2|5443.931|—|17.63|
|`tensor_cast.grouped_rmsnorm.default`|2|3818.736|—|59.94|
|`tensor_cast.static_quant_linear_int4.default`|8|3057.599|63.57|29.69|
|`tensor_cast.linear_attn_chunk_gated_delta_rule.default`|1|2727.954|26.11|59.01|
|`tensor_cast.dynamic_quantize_symmetric.default`|10|2095.196|—|59.43|
|`aten.add.Tensor`|3|2032.558|—|59.82|
|`aten.mul.Tensor`|6|1681.846|—|59.57|
|`tensor_cast.hc_gated_stream_mean.default`|2|1434.511|—|59.83|
|`tensor_cast.grouped_matmul_quant_int4_swiglu.default`|1|1089.821|66.38|22.09|
|`aten.cat.default`|1|807.284|—|59.85|
|`tensor_cast.unpermute_tokens.default`|1|797.349|—|59.85|
|`tensor_cast.all_reduce.default`|1|545.388|—|17.49|
|`tensor_cast.grouped_matmul_quant_int4.default`|1|535.336|67.57|56.34|
|`aten.sum.dim_IntList`|3|459.368|—|59.22|
|`tensor_cast.init_routing_v2.default`|1|439.722|—|59.73|

## 32 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.all_to_all.default`|2|5443.931|—|17.63|
|`tensor_cast.grouped_rmsnorm.default`|2|3818.736|—|59.94|
|`aten.mul.Tensor`|13|2872.978|—|59.46|
|`tensor_cast.static_quant_linear_int4.default`|8|2805.176|62.99|31.27|
|`tensor_cast.dynamic_quantize_symmetric.default`|10|2095.196|—|59.43|
|`aten.add.Tensor`|6|2040.421|—|59.65|
|`tensor_cast.qsa_sparse_attention.default`|1|1713.652|63.78|16.42|
|`tensor_cast.hc_gated_stream_mean.default`|2|1434.511|—|59.83|
|`tensor_cast.grouped_matmul_quant_int4_swiglu.default`|1|1089.821|66.38|22.09|
|`aten.cat.default`|2|817.231|—|59.71|
|`tensor_cast.qsa_indexer.default`|1|811.651|11.96|59.63|
|`tensor_cast.unpermute_tokens.default`|1|797.349|—|59.85|
|`prims.convert_element_type.default`|8|707.880|—|58.64|
|`tensor_cast.all_reduce.default`|1|545.388|—|17.49|
|`tensor_cast.grouped_matmul_quant_int4.default`|1|535.336|67.57|56.34|

## 33 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.all_to_all.default`|2|5443.931|—|17.63|
|`tensor_cast.grouped_rmsnorm.default`|2|3818.736|—|59.94|
|`tensor_cast.static_quant_linear_int4.default`|8|3057.599|63.57|29.69|
|`tensor_cast.linear_attn_chunk_gated_delta_rule.default`|1|2727.954|26.11|59.01|
|`tensor_cast.dynamic_quantize_symmetric.default`|10|2095.196|—|59.43|
|`aten.add.Tensor`|3|2032.558|—|59.82|
|`aten.mul.Tensor`|6|1681.846|—|59.57|
|`tensor_cast.hc_gated_stream_mean.default`|2|1434.511|—|59.83|
|`tensor_cast.grouped_matmul_quant_int4_swiglu.default`|1|1089.821|66.38|22.09|
|`aten.cat.default`|1|807.284|—|59.85|
|`tensor_cast.unpermute_tokens.default`|1|797.349|—|59.85|
|`tensor_cast.all_reduce.default`|1|545.388|—|17.49|
|`tensor_cast.grouped_matmul_quant_int4.default`|1|535.336|67.57|56.34|
|`aten.sum.dim_IntList`|3|459.368|—|59.22|
|`tensor_cast.init_routing_v2.default`|1|439.722|—|59.73|

## 34 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.all_to_all.default`|2|5443.931|—|17.63|
|`tensor_cast.grouped_rmsnorm.default`|2|3818.736|—|59.94|
|`tensor_cast.static_quant_linear_int4.default`|8|3057.599|63.57|29.69|
|`tensor_cast.linear_attn_chunk_gated_delta_rule.default`|1|2727.954|26.11|59.01|
|`tensor_cast.dynamic_quantize_symmetric.default`|10|2095.196|—|59.43|
|`aten.add.Tensor`|3|2032.558|—|59.82|
|`aten.mul.Tensor`|6|1681.846|—|59.57|
|`tensor_cast.hc_gated_stream_mean.default`|2|1434.511|—|59.83|
|`tensor_cast.grouped_matmul_quant_int4_swiglu.default`|1|1089.821|66.38|22.09|
|`aten.cat.default`|1|807.284|—|59.85|
|`tensor_cast.unpermute_tokens.default`|1|797.349|—|59.85|
|`tensor_cast.all_reduce.default`|1|545.388|—|17.49|
|`tensor_cast.grouped_matmul_quant_int4.default`|1|535.336|67.57|56.34|
|`aten.sum.dim_IntList`|3|459.368|—|59.22|
|`tensor_cast.init_routing_v2.default`|1|439.722|—|59.73|

## 35 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.all_to_all.default`|2|5443.931|—|17.63|
|`tensor_cast.grouped_rmsnorm.default`|2|3818.736|—|59.94|
|`tensor_cast.static_quant_linear_int4.default`|8|3057.599|63.57|29.69|
|`tensor_cast.linear_attn_chunk_gated_delta_rule.default`|1|2727.954|26.11|59.01|
|`tensor_cast.dynamic_quantize_symmetric.default`|10|2095.196|—|59.43|
|`aten.add.Tensor`|3|2032.558|—|59.82|
|`aten.mul.Tensor`|6|1681.846|—|59.57|
|`tensor_cast.hc_gated_stream_mean.default`|2|1434.511|—|59.83|
|`tensor_cast.grouped_matmul_quant_int4_swiglu.default`|1|1089.821|66.38|22.09|
|`aten.cat.default`|1|807.284|—|59.85|
|`tensor_cast.unpermute_tokens.default`|1|797.349|—|59.85|
|`tensor_cast.all_reduce.default`|1|545.388|—|17.49|
|`tensor_cast.grouped_matmul_quant_int4.default`|1|535.336|67.57|56.34|
|`aten.sum.dim_IntList`|3|459.368|—|59.22|
|`tensor_cast.init_routing_v2.default`|1|439.722|—|59.73|

## 36 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.all_to_all.default`|2|5443.931|—|17.63|
|`tensor_cast.grouped_rmsnorm.default`|2|3818.736|—|59.94|
|`aten.mul.Tensor`|13|2872.978|—|59.46|
|`tensor_cast.static_quant_linear_int4.default`|8|2805.176|62.99|31.27|
|`tensor_cast.dynamic_quantize_symmetric.default`|10|2095.196|—|59.43|
|`aten.add.Tensor`|6|2040.421|—|59.65|
|`tensor_cast.qsa_sparse_attention.default`|1|1713.652|63.78|16.42|
|`tensor_cast.hc_gated_stream_mean.default`|2|1434.511|—|59.83|
|`tensor_cast.grouped_matmul_quant_int4_swiglu.default`|1|1089.821|66.38|22.09|
|`aten.cat.default`|2|817.231|—|59.71|
|`tensor_cast.qsa_indexer.default`|1|811.651|11.96|59.63|
|`tensor_cast.unpermute_tokens.default`|1|797.349|—|59.85|
|`prims.convert_element_type.default`|8|707.880|—|58.64|
|`tensor_cast.all_reduce.default`|1|545.388|—|17.49|
|`tensor_cast.grouped_matmul_quant_int4.default`|1|535.336|67.57|56.34|

## 37 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.all_to_all.default`|2|5443.931|—|17.63|
|`tensor_cast.grouped_rmsnorm.default`|2|3818.736|—|59.94|
|`tensor_cast.static_quant_linear_int4.default`|8|3057.599|63.57|29.69|
|`tensor_cast.linear_attn_chunk_gated_delta_rule.default`|1|2727.954|26.11|59.01|
|`tensor_cast.dynamic_quantize_symmetric.default`|10|2095.196|—|59.43|
|`aten.add.Tensor`|3|2032.558|—|59.82|
|`aten.mul.Tensor`|6|1681.846|—|59.57|
|`tensor_cast.hc_gated_stream_mean.default`|2|1434.511|—|59.83|
|`tensor_cast.grouped_matmul_quant_int4_swiglu.default`|1|1089.821|66.38|22.09|
|`aten.cat.default`|1|807.284|—|59.85|
|`tensor_cast.unpermute_tokens.default`|1|797.349|—|59.85|
|`tensor_cast.all_reduce.default`|1|545.388|—|17.49|
|`tensor_cast.grouped_matmul_quant_int4.default`|1|535.336|67.57|56.34|
|`aten.sum.dim_IntList`|3|459.368|—|59.22|
|`tensor_cast.init_routing_v2.default`|1|439.722|—|59.73|

## 38 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.all_to_all.default`|2|5443.931|—|17.63|
|`tensor_cast.grouped_rmsnorm.default`|2|3818.736|—|59.94|
|`tensor_cast.static_quant_linear_int4.default`|8|3057.599|63.57|29.69|
|`tensor_cast.linear_attn_chunk_gated_delta_rule.default`|1|2727.954|26.11|59.01|
|`tensor_cast.dynamic_quantize_symmetric.default`|10|2095.196|—|59.43|
|`aten.add.Tensor`|3|2032.558|—|59.82|
|`aten.mul.Tensor`|6|1681.846|—|59.57|
|`tensor_cast.hc_gated_stream_mean.default`|2|1434.511|—|59.83|
|`tensor_cast.grouped_matmul_quant_int4_swiglu.default`|1|1089.821|66.38|22.09|
|`aten.cat.default`|1|807.284|—|59.85|
|`tensor_cast.unpermute_tokens.default`|1|797.349|—|59.85|
|`tensor_cast.all_reduce.default`|1|545.388|—|17.49|
|`tensor_cast.grouped_matmul_quant_int4.default`|1|535.336|67.57|56.34|
|`aten.sum.dim_IntList`|3|459.368|—|59.22|
|`tensor_cast.init_routing_v2.default`|1|439.722|—|59.73|

## 39 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.all_to_all.default`|2|5443.931|—|17.63|
|`tensor_cast.grouped_rmsnorm.default`|2|3818.736|—|59.94|
|`tensor_cast.static_quant_linear_int4.default`|8|3057.599|63.57|29.69|
|`tensor_cast.linear_attn_chunk_gated_delta_rule.default`|1|2727.954|26.11|59.01|
|`tensor_cast.dynamic_quantize_symmetric.default`|10|2095.196|—|59.43|
|`aten.add.Tensor`|3|2032.558|—|59.82|
|`aten.mul.Tensor`|6|1681.846|—|59.57|
|`tensor_cast.hc_gated_stream_mean.default`|2|1434.511|—|59.83|
|`tensor_cast.grouped_matmul_quant_int4_swiglu.default`|1|1089.821|66.38|22.09|
|`aten.cat.default`|1|807.284|—|59.85|
|`tensor_cast.unpermute_tokens.default`|1|797.349|—|59.85|
|`tensor_cast.all_reduce.default`|1|545.388|—|17.49|
|`tensor_cast.grouped_matmul_quant_int4.default`|1|535.336|67.57|56.34|
|`aten.sum.dim_IntList`|3|459.368|—|59.22|
|`tensor_cast.init_routing_v2.default`|1|439.722|—|59.73|

## 40 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.all_to_all.default`|2|5443.931|—|17.63|
|`tensor_cast.grouped_rmsnorm.default`|2|3818.736|—|59.94|
|`aten.mul.Tensor`|13|2872.978|—|59.46|
|`tensor_cast.static_quant_linear_int4.default`|8|2805.176|62.99|31.27|
|`tensor_cast.dynamic_quantize_symmetric.default`|10|2095.196|—|59.43|
|`aten.add.Tensor`|6|2040.421|—|59.65|
|`tensor_cast.qsa_sparse_attention.default`|1|1713.652|63.78|16.42|
|`tensor_cast.hc_gated_stream_mean.default`|2|1434.511|—|59.83|
|`tensor_cast.grouped_matmul_quant_int4_swiglu.default`|1|1089.821|66.38|22.09|
|`aten.cat.default`|2|817.231|—|59.71|
|`tensor_cast.qsa_indexer.default`|1|811.651|11.96|59.63|
|`tensor_cast.unpermute_tokens.default`|1|797.349|—|59.85|
|`prims.convert_element_type.default`|8|707.880|—|58.64|
|`tensor_cast.all_reduce.default`|1|545.388|—|17.49|
|`tensor_cast.grouped_matmul_quant_int4.default`|1|535.336|67.57|56.34|

## 41 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.all_to_all.default`|2|5443.931|—|17.63|
|`tensor_cast.grouped_rmsnorm.default`|2|3818.736|—|59.94|
|`tensor_cast.static_quant_linear_int4.default`|8|3057.599|63.57|29.69|
|`tensor_cast.linear_attn_chunk_gated_delta_rule.default`|1|2727.954|26.11|59.01|
|`tensor_cast.dynamic_quantize_symmetric.default`|10|2095.196|—|59.43|
|`aten.add.Tensor`|3|2032.558|—|59.82|
|`aten.mul.Tensor`|6|1681.846|—|59.57|
|`tensor_cast.hc_gated_stream_mean.default`|2|1434.511|—|59.83|
|`tensor_cast.grouped_matmul_quant_int4_swiglu.default`|1|1089.821|66.38|22.09|
|`aten.cat.default`|1|807.284|—|59.85|
|`tensor_cast.unpermute_tokens.default`|1|797.349|—|59.85|
|`tensor_cast.all_reduce.default`|1|545.388|—|17.49|
|`tensor_cast.grouped_matmul_quant_int4.default`|1|535.336|67.57|56.34|
|`aten.sum.dim_IntList`|3|459.368|—|59.22|
|`tensor_cast.init_routing_v2.default`|1|439.722|—|59.73|

## 42 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.all_to_all.default`|2|5443.931|—|17.63|
|`tensor_cast.grouped_rmsnorm.default`|2|3818.736|—|59.94|
|`tensor_cast.static_quant_linear_int4.default`|8|3057.599|63.57|29.69|
|`tensor_cast.linear_attn_chunk_gated_delta_rule.default`|1|2727.954|26.11|59.01|
|`tensor_cast.dynamic_quantize_symmetric.default`|10|2095.196|—|59.43|
|`aten.add.Tensor`|3|2032.558|—|59.82|
|`aten.mul.Tensor`|6|1681.846|—|59.57|
|`tensor_cast.hc_gated_stream_mean.default`|2|1434.511|—|59.83|
|`tensor_cast.grouped_matmul_quant_int4_swiglu.default`|1|1089.821|66.38|22.09|
|`aten.cat.default`|1|807.284|—|59.85|
|`tensor_cast.unpermute_tokens.default`|1|797.349|—|59.85|
|`tensor_cast.all_reduce.default`|1|545.388|—|17.49|
|`tensor_cast.grouped_matmul_quant_int4.default`|1|535.336|67.57|56.34|
|`aten.sum.dim_IntList`|3|459.368|—|59.22|
|`tensor_cast.init_routing_v2.default`|1|439.722|—|59.73|

## 43 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.all_to_all.default`|2|5443.931|—|17.63|
|`tensor_cast.grouped_rmsnorm.default`|2|3818.736|—|59.94|
|`tensor_cast.static_quant_linear_int4.default`|8|3057.599|63.57|29.69|
|`tensor_cast.linear_attn_chunk_gated_delta_rule.default`|1|2727.954|26.11|59.01|
|`tensor_cast.dynamic_quantize_symmetric.default`|10|2095.196|—|59.43|
|`aten.add.Tensor`|3|2032.558|—|59.82|
|`aten.mul.Tensor`|6|1681.846|—|59.57|
|`tensor_cast.hc_gated_stream_mean.default`|2|1434.511|—|59.83|
|`tensor_cast.grouped_matmul_quant_int4_swiglu.default`|1|1089.821|66.38|22.09|
|`aten.cat.default`|1|807.284|—|59.85|
|`tensor_cast.unpermute_tokens.default`|1|797.349|—|59.85|
|`tensor_cast.all_reduce.default`|1|545.388|—|17.49|
|`tensor_cast.grouped_matmul_quant_int4.default`|1|535.336|67.57|56.34|
|`aten.sum.dim_IntList`|3|459.368|—|59.22|
|`tensor_cast.init_routing_v2.default`|1|439.722|—|59.73|

## 44 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.all_to_all.default`|2|5443.931|—|17.63|
|`tensor_cast.grouped_rmsnorm.default`|2|3818.736|—|59.94|
|`aten.mul.Tensor`|13|2872.978|—|59.46|
|`tensor_cast.static_quant_linear_int4.default`|8|2805.176|62.99|31.27|
|`tensor_cast.dynamic_quantize_symmetric.default`|10|2095.196|—|59.43|
|`aten.add.Tensor`|6|2040.421|—|59.65|
|`tensor_cast.qsa_sparse_attention.default`|1|1713.652|63.78|16.42|
|`tensor_cast.hc_gated_stream_mean.default`|2|1434.511|—|59.83|
|`tensor_cast.grouped_matmul_quant_int4_swiglu.default`|1|1089.821|66.38|22.09|
|`aten.cat.default`|2|817.231|—|59.71|
|`tensor_cast.qsa_indexer.default`|1|811.651|11.96|59.63|
|`tensor_cast.unpermute_tokens.default`|1|797.349|—|59.85|
|`prims.convert_element_type.default`|8|707.880|—|58.64|
|`tensor_cast.all_reduce.default`|1|545.388|—|17.49|
|`tensor_cast.grouped_matmul_quant_int4.default`|1|535.336|67.57|56.34|

## 45 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.all_to_all.default`|2|5443.931|—|17.63|
|`tensor_cast.grouped_rmsnorm.default`|2|3818.736|—|59.94|
|`tensor_cast.static_quant_linear_int4.default`|8|3057.599|63.57|29.69|
|`tensor_cast.linear_attn_chunk_gated_delta_rule.default`|1|2727.954|26.11|59.01|
|`tensor_cast.dynamic_quantize_symmetric.default`|10|2095.196|—|59.43|
|`aten.add.Tensor`|3|2032.558|—|59.82|
|`aten.mul.Tensor`|6|1681.846|—|59.57|
|`tensor_cast.hc_gated_stream_mean.default`|2|1434.511|—|59.83|
|`tensor_cast.grouped_matmul_quant_int4_swiglu.default`|1|1089.821|66.38|22.09|
|`aten.cat.default`|1|807.284|—|59.85|
|`tensor_cast.unpermute_tokens.default`|1|797.349|—|59.85|
|`tensor_cast.all_reduce.default`|1|545.388|—|17.49|
|`tensor_cast.grouped_matmul_quant_int4.default`|1|535.336|67.57|56.34|
|`aten.sum.dim_IntList`|3|459.368|—|59.22|
|`tensor_cast.init_routing_v2.default`|1|439.722|—|59.73|

## 46 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.all_to_all.default`|2|5443.931|—|17.63|
|`tensor_cast.grouped_rmsnorm.default`|2|3818.736|—|59.94|
|`tensor_cast.static_quant_linear_int4.default`|8|3057.599|63.57|29.69|
|`tensor_cast.linear_attn_chunk_gated_delta_rule.default`|1|2727.954|26.11|59.01|
|`tensor_cast.dynamic_quantize_symmetric.default`|10|2095.196|—|59.43|
|`aten.add.Tensor`|3|2032.558|—|59.82|
|`aten.mul.Tensor`|6|1681.846|—|59.57|
|`tensor_cast.hc_gated_stream_mean.default`|2|1434.511|—|59.83|
|`tensor_cast.grouped_matmul_quant_int4_swiglu.default`|1|1089.821|66.38|22.09|
|`aten.cat.default`|1|807.284|—|59.85|
|`tensor_cast.unpermute_tokens.default`|1|797.349|—|59.85|
|`tensor_cast.all_reduce.default`|1|545.388|—|17.49|
|`tensor_cast.grouped_matmul_quant_int4.default`|1|535.336|67.57|56.34|
|`aten.sum.dim_IntList`|3|459.368|—|59.22|
|`tensor_cast.init_routing_v2.default`|1|439.722|—|59.73|

## 47 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.all_to_all.default`|2|5443.931|—|17.63|
|`tensor_cast.grouped_rmsnorm.default`|2|3818.736|—|59.94|
|`tensor_cast.static_quant_linear_int4.default`|8|3057.599|63.57|29.69|
|`tensor_cast.linear_attn_chunk_gated_delta_rule.default`|1|2727.954|26.11|59.01|
|`tensor_cast.dynamic_quantize_symmetric.default`|10|2095.196|—|59.43|
|`aten.add.Tensor`|3|2032.558|—|59.82|
|`aten.mul.Tensor`|6|1681.846|—|59.57|
|`tensor_cast.hc_gated_stream_mean.default`|2|1434.511|—|59.83|
|`tensor_cast.grouped_matmul_quant_int4_swiglu.default`|1|1089.821|66.38|22.09|
|`aten.cat.default`|1|807.284|—|59.85|
|`tensor_cast.unpermute_tokens.default`|1|797.349|—|59.85|
|`tensor_cast.all_reduce.default`|1|545.388|—|17.49|
|`tensor_cast.grouped_matmul_quant_int4.default`|1|535.336|67.57|56.34|
|`aten.sum.dim_IntList`|3|459.368|—|59.22|
|`tensor_cast.init_routing_v2.default`|1|439.722|—|59.73|

## 48 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.all_to_all.default`|2|5443.931|—|17.63|
|`tensor_cast.grouped_rmsnorm.default`|2|3818.736|—|59.94|
|`aten.mul.Tensor`|13|2872.978|—|59.46|
|`tensor_cast.static_quant_linear_int4.default`|8|2805.176|62.99|31.27|
|`tensor_cast.dynamic_quantize_symmetric.default`|10|2095.196|—|59.43|
|`aten.add.Tensor`|6|2040.421|—|59.65|
|`tensor_cast.qsa_sparse_attention.default`|1|1713.652|63.78|16.42|
|`tensor_cast.hc_gated_stream_mean.default`|2|1434.511|—|59.83|
|`tensor_cast.grouped_matmul_quant_int4_swiglu.default`|1|1089.821|66.38|22.09|
|`aten.cat.default`|2|817.231|—|59.71|
|`tensor_cast.qsa_indexer.default`|1|811.651|11.96|59.63|
|`tensor_cast.unpermute_tokens.default`|1|797.349|—|59.85|
|`prims.convert_element_type.default`|8|707.880|—|58.64|
|`tensor_cast.all_reduce.default`|1|545.388|—|17.49|
|`tensor_cast.grouped_matmul_quant_int4.default`|1|535.336|67.57|56.34|

## 输出及 MTP 尾段 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.grouped_rmsnorm.default`|1|1909.368|—|59.94|
|`aten.mm.default`|3|1484.360|41.00|51.36|
|`tensor_cast.hc_gated_stream_mean.default`|1|717.256|—|59.83|
|`aten.index.Tensor`|1|81.478|—|58.53|
|`aten.div.Tensor`|1|21.868|—|54.51|
|`tensor_cast.silu.default`|1|21.868|—|54.51|
|`tensor_cast.all_gather.default`|1|11.784|—|3.59|
|`aten.view.default`|6|0.000|—|—|
|`aten.alias.default`|1|0.000|—|—|
|`aten.copy_.default`|2|0.000|—|—|
