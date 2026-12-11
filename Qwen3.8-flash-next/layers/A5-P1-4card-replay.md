# A5-P1-4card-replay

归档成员 `auditP/210/A5/ops.gz`。单步模型时长 1465.0156 ms。

|段|类型|事件范围 [起,止)|累计 ms|MFU %|MBU %|
|---|---|---|---:|---:|---:|
|输入准备|—|0,11|0.3635|—|78.24|
|1|GDN|11,397|36.3327|20.64|57.04|
|2|GDN|397,765|29.1862|21.45|54.54|
|3|GDN|765,1133|29.1862|21.45|54.54|
|4|QSA|1133,1556|33.6387|26.12|49.37|
|5|GDN|1556,1924|29.1862|21.45|54.54|
|6|GDN|1924,2292|29.1862|21.45|54.54|
|7|GDN|2292,2660|29.1862|21.45|54.54|
|8|QSA|2660,3083|33.6387|26.12|49.37|
|9|GDN|3083,3451|29.1862|21.45|54.54|
|10|GDN|3451,3819|29.1862|21.45|54.54|
|11|GDN|3819,4187|29.1862|21.45|54.54|
|12|QSA|4187,4610|33.6387|26.12|49.37|
|13|GDN|4610,4978|29.1862|21.45|54.54|
|14|GDN|4978,5346|29.1862|21.45|54.54|
|15|GDN|5346,5714|29.1862|21.45|54.54|
|16|QSA|5714,6137|33.6387|26.12|49.37|
|17|GDN|6137,6505|29.1862|21.45|54.54|
|18|GDN|6505,6873|29.1862|21.45|54.54|
|19|GDN|6873,7241|29.1862|21.45|54.54|
|20|QSA|7241,7664|33.6387|26.12|49.37|
|21|GDN|7664,8032|29.1862|21.45|54.54|
|22|GDN|8032,8400|29.1862|21.45|54.54|
|23|GDN|8400,8768|29.1862|21.45|54.54|
|24|QSA|8768,9191|33.6387|26.12|49.37|
|25|GDN|9191,9559|29.1862|21.45|54.54|
|26|GDN|9559,9927|29.1862|21.45|54.54|
|27|GDN|9927,10295|29.1862|21.45|54.54|
|28|QSA|10295,10718|33.6387|26.12|49.37|
|29|GDN|10718,11086|29.1862|21.45|54.54|
|30|GDN|11086,11454|29.1862|21.45|54.54|
|31|GDN|11454,11822|29.1862|21.45|54.54|
|32|QSA|11822,12245|33.6387|26.12|49.37|
|33|GDN|12245,12613|29.1862|21.45|54.54|
|34|GDN|12613,12981|29.1862|21.45|54.54|
|35|GDN|12981,13349|29.1862|21.45|54.54|
|36|QSA|13349,13772|33.6387|26.12|49.37|
|37|GDN|13772,14140|29.1862|21.45|54.54|
|38|GDN|14140,14508|29.1862|21.45|54.54|
|39|GDN|14508,14876|29.1862|21.45|54.54|
|40|QSA|14876,15299|33.6387|26.12|49.37|
|41|GDN|15299,15667|29.1862|21.45|54.54|
|42|GDN|15667,16035|29.1862|21.45|54.54|
|43|GDN|16035,16403|29.1862|21.45|54.54|
|44|QSA|16403,16826|33.6387|26.12|49.37|
|45|GDN|16826,17194|29.1862|21.45|54.54|
|46|GDN|17194,17562|29.1862|21.45|54.54|
|47|GDN|17562,17930|29.1862|21.45|54.54|
|48|QSA|17930,18353|33.6387|26.12|49.37|
|输出及 MTP 尾段|—|18353,18369|3.1364|31.89|61.31|

## 全模型 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.all_to_all.default`|96|396937.336|—|18.48|
|`tensor_cast.mxfp4_linear.default`|614|164678.947|82.46|26.15|
|`tensor_cast.linear_attn_chunk_gated_delta_rule.default`|36|117491.429|40.21|78.90|
|`tensor_cast.grouped_rmsnorm.default`|100|114641.500|—|79.86|
|`aten.mul.Tensor`|372|90968.156|—|79.35|
|`tensor_cast.grouped_matmul_mxfp4_swiglu_quant.default`|48|68531.230|87.22|65.53|
|`tensor_cast.dynamic_quantize_mxfp4.default`|433|67355.036|—|78.97|
|`aten.add.Tensor`|182|63333.327|—|79.54|
|`tensor_cast.qsa_sparse_attention.default`|12|50054.599|85.87|10.42|
|`aten.cat.default`|60|46099.433|—|79.79|
|`tensor_cast.unpermute_tokens.default`|48|45908.130|—|79.83|
|`tensor_cast.hc_gated_stream_mean.default`|97|41821.884|—|79.63|
|`tensor_cast.grouped_matmul_mxfp4.default`|48|37636.647|79.41|79.49|
|`aten.sum.dim_IntList`|144|26401.987|—|79.13|
|`tensor_cast.init_routing_v2.default`|48|25308.765|—|79.70|

## 输入准备 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`aten.repeat.default`|1|240.419|—|79.33|
|`aten.embedding.default`|1|97.442|—|78.36|
|`aten.index.Tensor`|2|25.607|—|67.50|
|`aten.unsqueeze.default`|1|0.000|—|—|
|`aten.expand.default`|1|0.000|—|—|
|`aten.slice.Tensor`|1|0.000|—|—|
|`aten.select.int`|1|0.000|—|—|
|`aten.view.default`|3|0.000|—|—|

## 1 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.all_to_all.default`|2|8269.528|—|18.48|
|`tensor_cast.grouped_rmsnorm.default`|5|5732.075|—|79.86|
|`tensor_cast.mxfp4_linear.default`|15|4878.740|84.47|23.00|
|`tensor_cast.linear_attn_chunk_gated_delta_rule.default`|1|3263.651|40.21|78.90|
|`aten.add.Tensor`|5|2441.870|—|79.67|
|`aten.mul.Tensor`|6|1538.531|—|79.38|
|`tensor_cast.dynamic_quantize_mxfp4.default`|10|1464.281|—|78.91|
|`tensor_cast.grouped_matmul_mxfp4_swiglu_quant.default`|1|1427.734|87.22|65.53|
|`aten.cat.default`|1|958.713|—|79.83|
|`tensor_cast.unpermute_tokens.default`|1|956.419|—|79.83|
|`tensor_cast.hc_gated_stream_mean.default`|2|862.307|—|79.63|
|`tensor_cast.grouped_matmul_mxfp4.default`|1|784.097|79.41|79.49|
|`tensor_cast.qwen4_ple_gate.default`|1|621.888|—|79.74|
|`aten.sum.dim_IntList`|3|550.041|—|79.13|
|`tensor_cast.init_routing_v2.default`|1|527.266|—|79.70|

## 2 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.all_to_all.default`|2|8269.528|—|18.48|
|`tensor_cast.mxfp4_linear.default`|13|3489.496|82.53|26.00|
|`tensor_cast.linear_attn_chunk_gated_delta_rule.default`|1|3263.651|40.21|78.90|
|`tensor_cast.grouped_rmsnorm.default`|2|2292.830|—|79.86|
|`aten.mul.Tensor`|6|1538.531|—|79.38|
|`tensor_cast.grouped_matmul_mxfp4_swiglu_quant.default`|1|1427.734|87.22|65.53|
|`tensor_cast.dynamic_quantize_mxfp4.default`|9|1401.931|—|78.97|
|`aten.add.Tensor`|3|1293.460|—|79.63|
|`aten.cat.default`|1|958.713|—|79.83|
|`tensor_cast.unpermute_tokens.default`|1|956.419|—|79.83|
|`tensor_cast.hc_gated_stream_mean.default`|2|862.307|—|79.63|
|`tensor_cast.grouped_matmul_mxfp4.default`|1|784.097|79.41|79.49|
|`aten.sum.dim_IntList`|3|550.041|—|79.13|
|`tensor_cast.init_routing_v2.default`|1|527.266|—|79.70|
|`tensor_cast.linear_attn_causal_conv.default`|1|383.493|—|79.58|

## 3 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.all_to_all.default`|2|8269.528|—|18.48|
|`tensor_cast.mxfp4_linear.default`|13|3489.496|82.53|26.00|
|`tensor_cast.linear_attn_chunk_gated_delta_rule.default`|1|3263.651|40.21|78.90|
|`tensor_cast.grouped_rmsnorm.default`|2|2292.830|—|79.86|
|`aten.mul.Tensor`|6|1538.531|—|79.38|
|`tensor_cast.grouped_matmul_mxfp4_swiglu_quant.default`|1|1427.734|87.22|65.53|
|`tensor_cast.dynamic_quantize_mxfp4.default`|9|1401.931|—|78.97|
|`aten.add.Tensor`|3|1293.460|—|79.63|
|`aten.cat.default`|1|958.713|—|79.83|
|`tensor_cast.unpermute_tokens.default`|1|956.419|—|79.83|
|`tensor_cast.hc_gated_stream_mean.default`|2|862.307|—|79.63|
|`tensor_cast.grouped_matmul_mxfp4.default`|1|784.097|79.41|79.49|
|`aten.sum.dim_IntList`|3|550.041|—|79.13|
|`tensor_cast.init_routing_v2.default`|1|527.266|—|79.70|
|`tensor_cast.linear_attn_causal_conv.default`|1|383.493|—|79.58|

## 4 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.all_to_all.default`|2|8269.528|—|18.48|
|`tensor_cast.qsa_sparse_attention.default`|1|4171.217|85.87|10.42|
|`tensor_cast.mxfp4_linear.default`|12|3138.987|81.96|27.04|
|`aten.mul.Tensor`|13|2965.087|—|79.30|
|`tensor_cast.grouped_rmsnorm.default`|2|2292.830|—|79.86|
|`tensor_cast.grouped_matmul_mxfp4_swiglu_quant.default`|1|1427.734|87.22|65.53|
|`tensor_cast.dynamic_quantize_mxfp4.default`|9|1401.931|—|78.97|
|`aten.add.Tensor`|6|1301.696|—|79.26|
|`aten.cat.default`|2|965.481|—|79.67|
|`tensor_cast.unpermute_tokens.default`|1|956.419|—|79.83|
|`tensor_cast.hc_gated_stream_mean.default`|2|862.307|—|79.63|
|`prims.convert_element_type.default`|8|846.255|—|78.49|
|`tensor_cast.qsa_indexer.default`|1|798.934|39.82|79.50|
|`tensor_cast.grouped_matmul_mxfp4.default`|1|784.097|79.41|79.49|
|`aten.sum.dim_IntList`|3|550.041|—|79.13|

## 5 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.all_to_all.default`|2|8269.528|—|18.48|
|`tensor_cast.mxfp4_linear.default`|13|3489.496|82.53|26.00|
|`tensor_cast.linear_attn_chunk_gated_delta_rule.default`|1|3263.651|40.21|78.90|
|`tensor_cast.grouped_rmsnorm.default`|2|2292.830|—|79.86|
|`aten.mul.Tensor`|6|1538.531|—|79.38|
|`tensor_cast.grouped_matmul_mxfp4_swiglu_quant.default`|1|1427.734|87.22|65.53|
|`tensor_cast.dynamic_quantize_mxfp4.default`|9|1401.931|—|78.97|
|`aten.add.Tensor`|3|1293.460|—|79.63|
|`aten.cat.default`|1|958.713|—|79.83|
|`tensor_cast.unpermute_tokens.default`|1|956.419|—|79.83|
|`tensor_cast.hc_gated_stream_mean.default`|2|862.307|—|79.63|
|`tensor_cast.grouped_matmul_mxfp4.default`|1|784.097|79.41|79.49|
|`aten.sum.dim_IntList`|3|550.041|—|79.13|
|`tensor_cast.init_routing_v2.default`|1|527.266|—|79.70|
|`tensor_cast.linear_attn_causal_conv.default`|1|383.493|—|79.58|

## 6 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.all_to_all.default`|2|8269.528|—|18.48|
|`tensor_cast.mxfp4_linear.default`|13|3489.496|82.53|26.00|
|`tensor_cast.linear_attn_chunk_gated_delta_rule.default`|1|3263.651|40.21|78.90|
|`tensor_cast.grouped_rmsnorm.default`|2|2292.830|—|79.86|
|`aten.mul.Tensor`|6|1538.531|—|79.38|
|`tensor_cast.grouped_matmul_mxfp4_swiglu_quant.default`|1|1427.734|87.22|65.53|
|`tensor_cast.dynamic_quantize_mxfp4.default`|9|1401.931|—|78.97|
|`aten.add.Tensor`|3|1293.460|—|79.63|
|`aten.cat.default`|1|958.713|—|79.83|
|`tensor_cast.unpermute_tokens.default`|1|956.419|—|79.83|
|`tensor_cast.hc_gated_stream_mean.default`|2|862.307|—|79.63|
|`tensor_cast.grouped_matmul_mxfp4.default`|1|784.097|79.41|79.49|
|`aten.sum.dim_IntList`|3|550.041|—|79.13|
|`tensor_cast.init_routing_v2.default`|1|527.266|—|79.70|
|`tensor_cast.linear_attn_causal_conv.default`|1|383.493|—|79.58|

## 7 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.all_to_all.default`|2|8269.528|—|18.48|
|`tensor_cast.mxfp4_linear.default`|13|3489.496|82.53|26.00|
|`tensor_cast.linear_attn_chunk_gated_delta_rule.default`|1|3263.651|40.21|78.90|
|`tensor_cast.grouped_rmsnorm.default`|2|2292.830|—|79.86|
|`aten.mul.Tensor`|6|1538.531|—|79.38|
|`tensor_cast.grouped_matmul_mxfp4_swiglu_quant.default`|1|1427.734|87.22|65.53|
|`tensor_cast.dynamic_quantize_mxfp4.default`|9|1401.931|—|78.97|
|`aten.add.Tensor`|3|1293.460|—|79.63|
|`aten.cat.default`|1|958.713|—|79.83|
|`tensor_cast.unpermute_tokens.default`|1|956.419|—|79.83|
|`tensor_cast.hc_gated_stream_mean.default`|2|862.307|—|79.63|
|`tensor_cast.grouped_matmul_mxfp4.default`|1|784.097|79.41|79.49|
|`aten.sum.dim_IntList`|3|550.041|—|79.13|
|`tensor_cast.init_routing_v2.default`|1|527.266|—|79.70|
|`tensor_cast.linear_attn_causal_conv.default`|1|383.493|—|79.58|

## 8 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.all_to_all.default`|2|8269.528|—|18.48|
|`tensor_cast.qsa_sparse_attention.default`|1|4171.217|85.87|10.42|
|`tensor_cast.mxfp4_linear.default`|12|3138.987|81.96|27.04|
|`aten.mul.Tensor`|13|2965.087|—|79.30|
|`tensor_cast.grouped_rmsnorm.default`|2|2292.830|—|79.86|
|`tensor_cast.grouped_matmul_mxfp4_swiglu_quant.default`|1|1427.734|87.22|65.53|
|`tensor_cast.dynamic_quantize_mxfp4.default`|9|1401.931|—|78.97|
|`aten.add.Tensor`|6|1301.696|—|79.26|
|`aten.cat.default`|2|965.481|—|79.67|
|`tensor_cast.unpermute_tokens.default`|1|956.419|—|79.83|
|`tensor_cast.hc_gated_stream_mean.default`|2|862.307|—|79.63|
|`prims.convert_element_type.default`|8|846.255|—|78.49|
|`tensor_cast.qsa_indexer.default`|1|798.934|39.82|79.50|
|`tensor_cast.grouped_matmul_mxfp4.default`|1|784.097|79.41|79.49|
|`aten.sum.dim_IntList`|3|550.041|—|79.13|

## 9 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.all_to_all.default`|2|8269.528|—|18.48|
|`tensor_cast.mxfp4_linear.default`|13|3489.496|82.53|26.00|
|`tensor_cast.linear_attn_chunk_gated_delta_rule.default`|1|3263.651|40.21|78.90|
|`tensor_cast.grouped_rmsnorm.default`|2|2292.830|—|79.86|
|`aten.mul.Tensor`|6|1538.531|—|79.38|
|`tensor_cast.grouped_matmul_mxfp4_swiglu_quant.default`|1|1427.734|87.22|65.53|
|`tensor_cast.dynamic_quantize_mxfp4.default`|9|1401.931|—|78.97|
|`aten.add.Tensor`|3|1293.460|—|79.63|
|`aten.cat.default`|1|958.713|—|79.83|
|`tensor_cast.unpermute_tokens.default`|1|956.419|—|79.83|
|`tensor_cast.hc_gated_stream_mean.default`|2|862.307|—|79.63|
|`tensor_cast.grouped_matmul_mxfp4.default`|1|784.097|79.41|79.49|
|`aten.sum.dim_IntList`|3|550.041|—|79.13|
|`tensor_cast.init_routing_v2.default`|1|527.266|—|79.70|
|`tensor_cast.linear_attn_causal_conv.default`|1|383.493|—|79.58|

## 10 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.all_to_all.default`|2|8269.528|—|18.48|
|`tensor_cast.mxfp4_linear.default`|13|3489.496|82.53|26.00|
|`tensor_cast.linear_attn_chunk_gated_delta_rule.default`|1|3263.651|40.21|78.90|
|`tensor_cast.grouped_rmsnorm.default`|2|2292.830|—|79.86|
|`aten.mul.Tensor`|6|1538.531|—|79.38|
|`tensor_cast.grouped_matmul_mxfp4_swiglu_quant.default`|1|1427.734|87.22|65.53|
|`tensor_cast.dynamic_quantize_mxfp4.default`|9|1401.931|—|78.97|
|`aten.add.Tensor`|3|1293.460|—|79.63|
|`aten.cat.default`|1|958.713|—|79.83|
|`tensor_cast.unpermute_tokens.default`|1|956.419|—|79.83|
|`tensor_cast.hc_gated_stream_mean.default`|2|862.307|—|79.63|
|`tensor_cast.grouped_matmul_mxfp4.default`|1|784.097|79.41|79.49|
|`aten.sum.dim_IntList`|3|550.041|—|79.13|
|`tensor_cast.init_routing_v2.default`|1|527.266|—|79.70|
|`tensor_cast.linear_attn_causal_conv.default`|1|383.493|—|79.58|

## 11 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.all_to_all.default`|2|8269.528|—|18.48|
|`tensor_cast.mxfp4_linear.default`|13|3489.496|82.53|26.00|
|`tensor_cast.linear_attn_chunk_gated_delta_rule.default`|1|3263.651|40.21|78.90|
|`tensor_cast.grouped_rmsnorm.default`|2|2292.830|—|79.86|
|`aten.mul.Tensor`|6|1538.531|—|79.38|
|`tensor_cast.grouped_matmul_mxfp4_swiglu_quant.default`|1|1427.734|87.22|65.53|
|`tensor_cast.dynamic_quantize_mxfp4.default`|9|1401.931|—|78.97|
|`aten.add.Tensor`|3|1293.460|—|79.63|
|`aten.cat.default`|1|958.713|—|79.83|
|`tensor_cast.unpermute_tokens.default`|1|956.419|—|79.83|
|`tensor_cast.hc_gated_stream_mean.default`|2|862.307|—|79.63|
|`tensor_cast.grouped_matmul_mxfp4.default`|1|784.097|79.41|79.49|
|`aten.sum.dim_IntList`|3|550.041|—|79.13|
|`tensor_cast.init_routing_v2.default`|1|527.266|—|79.70|
|`tensor_cast.linear_attn_causal_conv.default`|1|383.493|—|79.58|

## 12 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.all_to_all.default`|2|8269.528|—|18.48|
|`tensor_cast.qsa_sparse_attention.default`|1|4171.217|85.87|10.42|
|`tensor_cast.mxfp4_linear.default`|12|3138.987|81.96|27.04|
|`aten.mul.Tensor`|13|2965.087|—|79.30|
|`tensor_cast.grouped_rmsnorm.default`|2|2292.830|—|79.86|
|`tensor_cast.grouped_matmul_mxfp4_swiglu_quant.default`|1|1427.734|87.22|65.53|
|`tensor_cast.dynamic_quantize_mxfp4.default`|9|1401.931|—|78.97|
|`aten.add.Tensor`|6|1301.696|—|79.26|
|`aten.cat.default`|2|965.481|—|79.67|
|`tensor_cast.unpermute_tokens.default`|1|956.419|—|79.83|
|`tensor_cast.hc_gated_stream_mean.default`|2|862.307|—|79.63|
|`prims.convert_element_type.default`|8|846.255|—|78.49|
|`tensor_cast.qsa_indexer.default`|1|798.934|39.82|79.50|
|`tensor_cast.grouped_matmul_mxfp4.default`|1|784.097|79.41|79.49|
|`aten.sum.dim_IntList`|3|550.041|—|79.13|

## 13 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.all_to_all.default`|2|8269.528|—|18.48|
|`tensor_cast.mxfp4_linear.default`|13|3489.496|82.53|26.00|
|`tensor_cast.linear_attn_chunk_gated_delta_rule.default`|1|3263.651|40.21|78.90|
|`tensor_cast.grouped_rmsnorm.default`|2|2292.830|—|79.86|
|`aten.mul.Tensor`|6|1538.531|—|79.38|
|`tensor_cast.grouped_matmul_mxfp4_swiglu_quant.default`|1|1427.734|87.22|65.53|
|`tensor_cast.dynamic_quantize_mxfp4.default`|9|1401.931|—|78.97|
|`aten.add.Tensor`|3|1293.460|—|79.63|
|`aten.cat.default`|1|958.713|—|79.83|
|`tensor_cast.unpermute_tokens.default`|1|956.419|—|79.83|
|`tensor_cast.hc_gated_stream_mean.default`|2|862.307|—|79.63|
|`tensor_cast.grouped_matmul_mxfp4.default`|1|784.097|79.41|79.49|
|`aten.sum.dim_IntList`|3|550.041|—|79.13|
|`tensor_cast.init_routing_v2.default`|1|527.266|—|79.70|
|`tensor_cast.linear_attn_causal_conv.default`|1|383.493|—|79.58|

## 14 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.all_to_all.default`|2|8269.528|—|18.48|
|`tensor_cast.mxfp4_linear.default`|13|3489.496|82.53|26.00|
|`tensor_cast.linear_attn_chunk_gated_delta_rule.default`|1|3263.651|40.21|78.90|
|`tensor_cast.grouped_rmsnorm.default`|2|2292.830|—|79.86|
|`aten.mul.Tensor`|6|1538.531|—|79.38|
|`tensor_cast.grouped_matmul_mxfp4_swiglu_quant.default`|1|1427.734|87.22|65.53|
|`tensor_cast.dynamic_quantize_mxfp4.default`|9|1401.931|—|78.97|
|`aten.add.Tensor`|3|1293.460|—|79.63|
|`aten.cat.default`|1|958.713|—|79.83|
|`tensor_cast.unpermute_tokens.default`|1|956.419|—|79.83|
|`tensor_cast.hc_gated_stream_mean.default`|2|862.307|—|79.63|
|`tensor_cast.grouped_matmul_mxfp4.default`|1|784.097|79.41|79.49|
|`aten.sum.dim_IntList`|3|550.041|—|79.13|
|`tensor_cast.init_routing_v2.default`|1|527.266|—|79.70|
|`tensor_cast.linear_attn_causal_conv.default`|1|383.493|—|79.58|

## 15 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.all_to_all.default`|2|8269.528|—|18.48|
|`tensor_cast.mxfp4_linear.default`|13|3489.496|82.53|26.00|
|`tensor_cast.linear_attn_chunk_gated_delta_rule.default`|1|3263.651|40.21|78.90|
|`tensor_cast.grouped_rmsnorm.default`|2|2292.830|—|79.86|
|`aten.mul.Tensor`|6|1538.531|—|79.38|
|`tensor_cast.grouped_matmul_mxfp4_swiglu_quant.default`|1|1427.734|87.22|65.53|
|`tensor_cast.dynamic_quantize_mxfp4.default`|9|1401.931|—|78.97|
|`aten.add.Tensor`|3|1293.460|—|79.63|
|`aten.cat.default`|1|958.713|—|79.83|
|`tensor_cast.unpermute_tokens.default`|1|956.419|—|79.83|
|`tensor_cast.hc_gated_stream_mean.default`|2|862.307|—|79.63|
|`tensor_cast.grouped_matmul_mxfp4.default`|1|784.097|79.41|79.49|
|`aten.sum.dim_IntList`|3|550.041|—|79.13|
|`tensor_cast.init_routing_v2.default`|1|527.266|—|79.70|
|`tensor_cast.linear_attn_causal_conv.default`|1|383.493|—|79.58|

## 16 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.all_to_all.default`|2|8269.528|—|18.48|
|`tensor_cast.qsa_sparse_attention.default`|1|4171.217|85.87|10.42|
|`tensor_cast.mxfp4_linear.default`|12|3138.987|81.96|27.04|
|`aten.mul.Tensor`|13|2965.087|—|79.30|
|`tensor_cast.grouped_rmsnorm.default`|2|2292.830|—|79.86|
|`tensor_cast.grouped_matmul_mxfp4_swiglu_quant.default`|1|1427.734|87.22|65.53|
|`tensor_cast.dynamic_quantize_mxfp4.default`|9|1401.931|—|78.97|
|`aten.add.Tensor`|6|1301.696|—|79.26|
|`aten.cat.default`|2|965.481|—|79.67|
|`tensor_cast.unpermute_tokens.default`|1|956.419|—|79.83|
|`tensor_cast.hc_gated_stream_mean.default`|2|862.307|—|79.63|
|`prims.convert_element_type.default`|8|846.255|—|78.49|
|`tensor_cast.qsa_indexer.default`|1|798.934|39.82|79.50|
|`tensor_cast.grouped_matmul_mxfp4.default`|1|784.097|79.41|79.49|
|`aten.sum.dim_IntList`|3|550.041|—|79.13|

## 17 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.all_to_all.default`|2|8269.528|—|18.48|
|`tensor_cast.mxfp4_linear.default`|13|3489.496|82.53|26.00|
|`tensor_cast.linear_attn_chunk_gated_delta_rule.default`|1|3263.651|40.21|78.90|
|`tensor_cast.grouped_rmsnorm.default`|2|2292.830|—|79.86|
|`aten.mul.Tensor`|6|1538.531|—|79.38|
|`tensor_cast.grouped_matmul_mxfp4_swiglu_quant.default`|1|1427.734|87.22|65.53|
|`tensor_cast.dynamic_quantize_mxfp4.default`|9|1401.931|—|78.97|
|`aten.add.Tensor`|3|1293.460|—|79.63|
|`aten.cat.default`|1|958.713|—|79.83|
|`tensor_cast.unpermute_tokens.default`|1|956.419|—|79.83|
|`tensor_cast.hc_gated_stream_mean.default`|2|862.307|—|79.63|
|`tensor_cast.grouped_matmul_mxfp4.default`|1|784.097|79.41|79.49|
|`aten.sum.dim_IntList`|3|550.041|—|79.13|
|`tensor_cast.init_routing_v2.default`|1|527.266|—|79.70|
|`tensor_cast.linear_attn_causal_conv.default`|1|383.493|—|79.58|

## 18 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.all_to_all.default`|2|8269.528|—|18.48|
|`tensor_cast.mxfp4_linear.default`|13|3489.496|82.53|26.00|
|`tensor_cast.linear_attn_chunk_gated_delta_rule.default`|1|3263.651|40.21|78.90|
|`tensor_cast.grouped_rmsnorm.default`|2|2292.830|—|79.86|
|`aten.mul.Tensor`|6|1538.531|—|79.38|
|`tensor_cast.grouped_matmul_mxfp4_swiglu_quant.default`|1|1427.734|87.22|65.53|
|`tensor_cast.dynamic_quantize_mxfp4.default`|9|1401.931|—|78.97|
|`aten.add.Tensor`|3|1293.460|—|79.63|
|`aten.cat.default`|1|958.713|—|79.83|
|`tensor_cast.unpermute_tokens.default`|1|956.419|—|79.83|
|`tensor_cast.hc_gated_stream_mean.default`|2|862.307|—|79.63|
|`tensor_cast.grouped_matmul_mxfp4.default`|1|784.097|79.41|79.49|
|`aten.sum.dim_IntList`|3|550.041|—|79.13|
|`tensor_cast.init_routing_v2.default`|1|527.266|—|79.70|
|`tensor_cast.linear_attn_causal_conv.default`|1|383.493|—|79.58|

## 19 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.all_to_all.default`|2|8269.528|—|18.48|
|`tensor_cast.mxfp4_linear.default`|13|3489.496|82.53|26.00|
|`tensor_cast.linear_attn_chunk_gated_delta_rule.default`|1|3263.651|40.21|78.90|
|`tensor_cast.grouped_rmsnorm.default`|2|2292.830|—|79.86|
|`aten.mul.Tensor`|6|1538.531|—|79.38|
|`tensor_cast.grouped_matmul_mxfp4_swiglu_quant.default`|1|1427.734|87.22|65.53|
|`tensor_cast.dynamic_quantize_mxfp4.default`|9|1401.931|—|78.97|
|`aten.add.Tensor`|3|1293.460|—|79.63|
|`aten.cat.default`|1|958.713|—|79.83|
|`tensor_cast.unpermute_tokens.default`|1|956.419|—|79.83|
|`tensor_cast.hc_gated_stream_mean.default`|2|862.307|—|79.63|
|`tensor_cast.grouped_matmul_mxfp4.default`|1|784.097|79.41|79.49|
|`aten.sum.dim_IntList`|3|550.041|—|79.13|
|`tensor_cast.init_routing_v2.default`|1|527.266|—|79.70|
|`tensor_cast.linear_attn_causal_conv.default`|1|383.493|—|79.58|

## 20 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.all_to_all.default`|2|8269.528|—|18.48|
|`tensor_cast.qsa_sparse_attention.default`|1|4171.217|85.87|10.42|
|`tensor_cast.mxfp4_linear.default`|12|3138.987|81.96|27.04|
|`aten.mul.Tensor`|13|2965.087|—|79.30|
|`tensor_cast.grouped_rmsnorm.default`|2|2292.830|—|79.86|
|`tensor_cast.grouped_matmul_mxfp4_swiglu_quant.default`|1|1427.734|87.22|65.53|
|`tensor_cast.dynamic_quantize_mxfp4.default`|9|1401.931|—|78.97|
|`aten.add.Tensor`|6|1301.696|—|79.26|
|`aten.cat.default`|2|965.481|—|79.67|
|`tensor_cast.unpermute_tokens.default`|1|956.419|—|79.83|
|`tensor_cast.hc_gated_stream_mean.default`|2|862.307|—|79.63|
|`prims.convert_element_type.default`|8|846.255|—|78.49|
|`tensor_cast.qsa_indexer.default`|1|798.934|39.82|79.50|
|`tensor_cast.grouped_matmul_mxfp4.default`|1|784.097|79.41|79.49|
|`aten.sum.dim_IntList`|3|550.041|—|79.13|

## 21 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.all_to_all.default`|2|8269.528|—|18.48|
|`tensor_cast.mxfp4_linear.default`|13|3489.496|82.53|26.00|
|`tensor_cast.linear_attn_chunk_gated_delta_rule.default`|1|3263.651|40.21|78.90|
|`tensor_cast.grouped_rmsnorm.default`|2|2292.830|—|79.86|
|`aten.mul.Tensor`|6|1538.531|—|79.38|
|`tensor_cast.grouped_matmul_mxfp4_swiglu_quant.default`|1|1427.734|87.22|65.53|
|`tensor_cast.dynamic_quantize_mxfp4.default`|9|1401.931|—|78.97|
|`aten.add.Tensor`|3|1293.460|—|79.63|
|`aten.cat.default`|1|958.713|—|79.83|
|`tensor_cast.unpermute_tokens.default`|1|956.419|—|79.83|
|`tensor_cast.hc_gated_stream_mean.default`|2|862.307|—|79.63|
|`tensor_cast.grouped_matmul_mxfp4.default`|1|784.097|79.41|79.49|
|`aten.sum.dim_IntList`|3|550.041|—|79.13|
|`tensor_cast.init_routing_v2.default`|1|527.266|—|79.70|
|`tensor_cast.linear_attn_causal_conv.default`|1|383.493|—|79.58|

## 22 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.all_to_all.default`|2|8269.528|—|18.48|
|`tensor_cast.mxfp4_linear.default`|13|3489.496|82.53|26.00|
|`tensor_cast.linear_attn_chunk_gated_delta_rule.default`|1|3263.651|40.21|78.90|
|`tensor_cast.grouped_rmsnorm.default`|2|2292.830|—|79.86|
|`aten.mul.Tensor`|6|1538.531|—|79.38|
|`tensor_cast.grouped_matmul_mxfp4_swiglu_quant.default`|1|1427.734|87.22|65.53|
|`tensor_cast.dynamic_quantize_mxfp4.default`|9|1401.931|—|78.97|
|`aten.add.Tensor`|3|1293.460|—|79.63|
|`aten.cat.default`|1|958.713|—|79.83|
|`tensor_cast.unpermute_tokens.default`|1|956.419|—|79.83|
|`tensor_cast.hc_gated_stream_mean.default`|2|862.307|—|79.63|
|`tensor_cast.grouped_matmul_mxfp4.default`|1|784.097|79.41|79.49|
|`aten.sum.dim_IntList`|3|550.041|—|79.13|
|`tensor_cast.init_routing_v2.default`|1|527.266|—|79.70|
|`tensor_cast.linear_attn_causal_conv.default`|1|383.493|—|79.58|

## 23 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.all_to_all.default`|2|8269.528|—|18.48|
|`tensor_cast.mxfp4_linear.default`|13|3489.496|82.53|26.00|
|`tensor_cast.linear_attn_chunk_gated_delta_rule.default`|1|3263.651|40.21|78.90|
|`tensor_cast.grouped_rmsnorm.default`|2|2292.830|—|79.86|
|`aten.mul.Tensor`|6|1538.531|—|79.38|
|`tensor_cast.grouped_matmul_mxfp4_swiglu_quant.default`|1|1427.734|87.22|65.53|
|`tensor_cast.dynamic_quantize_mxfp4.default`|9|1401.931|—|78.97|
|`aten.add.Tensor`|3|1293.460|—|79.63|
|`aten.cat.default`|1|958.713|—|79.83|
|`tensor_cast.unpermute_tokens.default`|1|956.419|—|79.83|
|`tensor_cast.hc_gated_stream_mean.default`|2|862.307|—|79.63|
|`tensor_cast.grouped_matmul_mxfp4.default`|1|784.097|79.41|79.49|
|`aten.sum.dim_IntList`|3|550.041|—|79.13|
|`tensor_cast.init_routing_v2.default`|1|527.266|—|79.70|
|`tensor_cast.linear_attn_causal_conv.default`|1|383.493|—|79.58|

## 24 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.all_to_all.default`|2|8269.528|—|18.48|
|`tensor_cast.qsa_sparse_attention.default`|1|4171.217|85.87|10.42|
|`tensor_cast.mxfp4_linear.default`|12|3138.987|81.96|27.04|
|`aten.mul.Tensor`|13|2965.087|—|79.30|
|`tensor_cast.grouped_rmsnorm.default`|2|2292.830|—|79.86|
|`tensor_cast.grouped_matmul_mxfp4_swiglu_quant.default`|1|1427.734|87.22|65.53|
|`tensor_cast.dynamic_quantize_mxfp4.default`|9|1401.931|—|78.97|
|`aten.add.Tensor`|6|1301.696|—|79.26|
|`aten.cat.default`|2|965.481|—|79.67|
|`tensor_cast.unpermute_tokens.default`|1|956.419|—|79.83|
|`tensor_cast.hc_gated_stream_mean.default`|2|862.307|—|79.63|
|`prims.convert_element_type.default`|8|846.255|—|78.49|
|`tensor_cast.qsa_indexer.default`|1|798.934|39.82|79.50|
|`tensor_cast.grouped_matmul_mxfp4.default`|1|784.097|79.41|79.49|
|`aten.sum.dim_IntList`|3|550.041|—|79.13|

## 25 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.all_to_all.default`|2|8269.528|—|18.48|
|`tensor_cast.mxfp4_linear.default`|13|3489.496|82.53|26.00|
|`tensor_cast.linear_attn_chunk_gated_delta_rule.default`|1|3263.651|40.21|78.90|
|`tensor_cast.grouped_rmsnorm.default`|2|2292.830|—|79.86|
|`aten.mul.Tensor`|6|1538.531|—|79.38|
|`tensor_cast.grouped_matmul_mxfp4_swiglu_quant.default`|1|1427.734|87.22|65.53|
|`tensor_cast.dynamic_quantize_mxfp4.default`|9|1401.931|—|78.97|
|`aten.add.Tensor`|3|1293.460|—|79.63|
|`aten.cat.default`|1|958.713|—|79.83|
|`tensor_cast.unpermute_tokens.default`|1|956.419|—|79.83|
|`tensor_cast.hc_gated_stream_mean.default`|2|862.307|—|79.63|
|`tensor_cast.grouped_matmul_mxfp4.default`|1|784.097|79.41|79.49|
|`aten.sum.dim_IntList`|3|550.041|—|79.13|
|`tensor_cast.init_routing_v2.default`|1|527.266|—|79.70|
|`tensor_cast.linear_attn_causal_conv.default`|1|383.493|—|79.58|

## 26 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.all_to_all.default`|2|8269.528|—|18.48|
|`tensor_cast.mxfp4_linear.default`|13|3489.496|82.53|26.00|
|`tensor_cast.linear_attn_chunk_gated_delta_rule.default`|1|3263.651|40.21|78.90|
|`tensor_cast.grouped_rmsnorm.default`|2|2292.830|—|79.86|
|`aten.mul.Tensor`|6|1538.531|—|79.38|
|`tensor_cast.grouped_matmul_mxfp4_swiglu_quant.default`|1|1427.734|87.22|65.53|
|`tensor_cast.dynamic_quantize_mxfp4.default`|9|1401.931|—|78.97|
|`aten.add.Tensor`|3|1293.460|—|79.63|
|`aten.cat.default`|1|958.713|—|79.83|
|`tensor_cast.unpermute_tokens.default`|1|956.419|—|79.83|
|`tensor_cast.hc_gated_stream_mean.default`|2|862.307|—|79.63|
|`tensor_cast.grouped_matmul_mxfp4.default`|1|784.097|79.41|79.49|
|`aten.sum.dim_IntList`|3|550.041|—|79.13|
|`tensor_cast.init_routing_v2.default`|1|527.266|—|79.70|
|`tensor_cast.linear_attn_causal_conv.default`|1|383.493|—|79.58|

## 27 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.all_to_all.default`|2|8269.528|—|18.48|
|`tensor_cast.mxfp4_linear.default`|13|3489.496|82.53|26.00|
|`tensor_cast.linear_attn_chunk_gated_delta_rule.default`|1|3263.651|40.21|78.90|
|`tensor_cast.grouped_rmsnorm.default`|2|2292.830|—|79.86|
|`aten.mul.Tensor`|6|1538.531|—|79.38|
|`tensor_cast.grouped_matmul_mxfp4_swiglu_quant.default`|1|1427.734|87.22|65.53|
|`tensor_cast.dynamic_quantize_mxfp4.default`|9|1401.931|—|78.97|
|`aten.add.Tensor`|3|1293.460|—|79.63|
|`aten.cat.default`|1|958.713|—|79.83|
|`tensor_cast.unpermute_tokens.default`|1|956.419|—|79.83|
|`tensor_cast.hc_gated_stream_mean.default`|2|862.307|—|79.63|
|`tensor_cast.grouped_matmul_mxfp4.default`|1|784.097|79.41|79.49|
|`aten.sum.dim_IntList`|3|550.041|—|79.13|
|`tensor_cast.init_routing_v2.default`|1|527.266|—|79.70|
|`tensor_cast.linear_attn_causal_conv.default`|1|383.493|—|79.58|

## 28 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.all_to_all.default`|2|8269.528|—|18.48|
|`tensor_cast.qsa_sparse_attention.default`|1|4171.217|85.87|10.42|
|`tensor_cast.mxfp4_linear.default`|12|3138.987|81.96|27.04|
|`aten.mul.Tensor`|13|2965.087|—|79.30|
|`tensor_cast.grouped_rmsnorm.default`|2|2292.830|—|79.86|
|`tensor_cast.grouped_matmul_mxfp4_swiglu_quant.default`|1|1427.734|87.22|65.53|
|`tensor_cast.dynamic_quantize_mxfp4.default`|9|1401.931|—|78.97|
|`aten.add.Tensor`|6|1301.696|—|79.26|
|`aten.cat.default`|2|965.481|—|79.67|
|`tensor_cast.unpermute_tokens.default`|1|956.419|—|79.83|
|`tensor_cast.hc_gated_stream_mean.default`|2|862.307|—|79.63|
|`prims.convert_element_type.default`|8|846.255|—|78.49|
|`tensor_cast.qsa_indexer.default`|1|798.934|39.82|79.50|
|`tensor_cast.grouped_matmul_mxfp4.default`|1|784.097|79.41|79.49|
|`aten.sum.dim_IntList`|3|550.041|—|79.13|

## 29 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.all_to_all.default`|2|8269.528|—|18.48|
|`tensor_cast.mxfp4_linear.default`|13|3489.496|82.53|26.00|
|`tensor_cast.linear_attn_chunk_gated_delta_rule.default`|1|3263.651|40.21|78.90|
|`tensor_cast.grouped_rmsnorm.default`|2|2292.830|—|79.86|
|`aten.mul.Tensor`|6|1538.531|—|79.38|
|`tensor_cast.grouped_matmul_mxfp4_swiglu_quant.default`|1|1427.734|87.22|65.53|
|`tensor_cast.dynamic_quantize_mxfp4.default`|9|1401.931|—|78.97|
|`aten.add.Tensor`|3|1293.460|—|79.63|
|`aten.cat.default`|1|958.713|—|79.83|
|`tensor_cast.unpermute_tokens.default`|1|956.419|—|79.83|
|`tensor_cast.hc_gated_stream_mean.default`|2|862.307|—|79.63|
|`tensor_cast.grouped_matmul_mxfp4.default`|1|784.097|79.41|79.49|
|`aten.sum.dim_IntList`|3|550.041|—|79.13|
|`tensor_cast.init_routing_v2.default`|1|527.266|—|79.70|
|`tensor_cast.linear_attn_causal_conv.default`|1|383.493|—|79.58|

## 30 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.all_to_all.default`|2|8269.528|—|18.48|
|`tensor_cast.mxfp4_linear.default`|13|3489.496|82.53|26.00|
|`tensor_cast.linear_attn_chunk_gated_delta_rule.default`|1|3263.651|40.21|78.90|
|`tensor_cast.grouped_rmsnorm.default`|2|2292.830|—|79.86|
|`aten.mul.Tensor`|6|1538.531|—|79.38|
|`tensor_cast.grouped_matmul_mxfp4_swiglu_quant.default`|1|1427.734|87.22|65.53|
|`tensor_cast.dynamic_quantize_mxfp4.default`|9|1401.931|—|78.97|
|`aten.add.Tensor`|3|1293.460|—|79.63|
|`aten.cat.default`|1|958.713|—|79.83|
|`tensor_cast.unpermute_tokens.default`|1|956.419|—|79.83|
|`tensor_cast.hc_gated_stream_mean.default`|2|862.307|—|79.63|
|`tensor_cast.grouped_matmul_mxfp4.default`|1|784.097|79.41|79.49|
|`aten.sum.dim_IntList`|3|550.041|—|79.13|
|`tensor_cast.init_routing_v2.default`|1|527.266|—|79.70|
|`tensor_cast.linear_attn_causal_conv.default`|1|383.493|—|79.58|

## 31 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.all_to_all.default`|2|8269.528|—|18.48|
|`tensor_cast.mxfp4_linear.default`|13|3489.496|82.53|26.00|
|`tensor_cast.linear_attn_chunk_gated_delta_rule.default`|1|3263.651|40.21|78.90|
|`tensor_cast.grouped_rmsnorm.default`|2|2292.830|—|79.86|
|`aten.mul.Tensor`|6|1538.531|—|79.38|
|`tensor_cast.grouped_matmul_mxfp4_swiglu_quant.default`|1|1427.734|87.22|65.53|
|`tensor_cast.dynamic_quantize_mxfp4.default`|9|1401.931|—|78.97|
|`aten.add.Tensor`|3|1293.460|—|79.63|
|`aten.cat.default`|1|958.713|—|79.83|
|`tensor_cast.unpermute_tokens.default`|1|956.419|—|79.83|
|`tensor_cast.hc_gated_stream_mean.default`|2|862.307|—|79.63|
|`tensor_cast.grouped_matmul_mxfp4.default`|1|784.097|79.41|79.49|
|`aten.sum.dim_IntList`|3|550.041|—|79.13|
|`tensor_cast.init_routing_v2.default`|1|527.266|—|79.70|
|`tensor_cast.linear_attn_causal_conv.default`|1|383.493|—|79.58|

## 32 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.all_to_all.default`|2|8269.528|—|18.48|
|`tensor_cast.qsa_sparse_attention.default`|1|4171.217|85.87|10.42|
|`tensor_cast.mxfp4_linear.default`|12|3138.987|81.96|27.04|
|`aten.mul.Tensor`|13|2965.087|—|79.30|
|`tensor_cast.grouped_rmsnorm.default`|2|2292.830|—|79.86|
|`tensor_cast.grouped_matmul_mxfp4_swiglu_quant.default`|1|1427.734|87.22|65.53|
|`tensor_cast.dynamic_quantize_mxfp4.default`|9|1401.931|—|78.97|
|`aten.add.Tensor`|6|1301.696|—|79.26|
|`aten.cat.default`|2|965.481|—|79.67|
|`tensor_cast.unpermute_tokens.default`|1|956.419|—|79.83|
|`tensor_cast.hc_gated_stream_mean.default`|2|862.307|—|79.63|
|`prims.convert_element_type.default`|8|846.255|—|78.49|
|`tensor_cast.qsa_indexer.default`|1|798.934|39.82|79.50|
|`tensor_cast.grouped_matmul_mxfp4.default`|1|784.097|79.41|79.49|
|`aten.sum.dim_IntList`|3|550.041|—|79.13|

## 33 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.all_to_all.default`|2|8269.528|—|18.48|
|`tensor_cast.mxfp4_linear.default`|13|3489.496|82.53|26.00|
|`tensor_cast.linear_attn_chunk_gated_delta_rule.default`|1|3263.651|40.21|78.90|
|`tensor_cast.grouped_rmsnorm.default`|2|2292.830|—|79.86|
|`aten.mul.Tensor`|6|1538.531|—|79.38|
|`tensor_cast.grouped_matmul_mxfp4_swiglu_quant.default`|1|1427.734|87.22|65.53|
|`tensor_cast.dynamic_quantize_mxfp4.default`|9|1401.931|—|78.97|
|`aten.add.Tensor`|3|1293.460|—|79.63|
|`aten.cat.default`|1|958.713|—|79.83|
|`tensor_cast.unpermute_tokens.default`|1|956.419|—|79.83|
|`tensor_cast.hc_gated_stream_mean.default`|2|862.307|—|79.63|
|`tensor_cast.grouped_matmul_mxfp4.default`|1|784.097|79.41|79.49|
|`aten.sum.dim_IntList`|3|550.041|—|79.13|
|`tensor_cast.init_routing_v2.default`|1|527.266|—|79.70|
|`tensor_cast.linear_attn_causal_conv.default`|1|383.493|—|79.58|

## 34 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.all_to_all.default`|2|8269.528|—|18.48|
|`tensor_cast.mxfp4_linear.default`|13|3489.496|82.53|26.00|
|`tensor_cast.linear_attn_chunk_gated_delta_rule.default`|1|3263.651|40.21|78.90|
|`tensor_cast.grouped_rmsnorm.default`|2|2292.830|—|79.86|
|`aten.mul.Tensor`|6|1538.531|—|79.38|
|`tensor_cast.grouped_matmul_mxfp4_swiglu_quant.default`|1|1427.734|87.22|65.53|
|`tensor_cast.dynamic_quantize_mxfp4.default`|9|1401.931|—|78.97|
|`aten.add.Tensor`|3|1293.460|—|79.63|
|`aten.cat.default`|1|958.713|—|79.83|
|`tensor_cast.unpermute_tokens.default`|1|956.419|—|79.83|
|`tensor_cast.hc_gated_stream_mean.default`|2|862.307|—|79.63|
|`tensor_cast.grouped_matmul_mxfp4.default`|1|784.097|79.41|79.49|
|`aten.sum.dim_IntList`|3|550.041|—|79.13|
|`tensor_cast.init_routing_v2.default`|1|527.266|—|79.70|
|`tensor_cast.linear_attn_causal_conv.default`|1|383.493|—|79.58|

## 35 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.all_to_all.default`|2|8269.528|—|18.48|
|`tensor_cast.mxfp4_linear.default`|13|3489.496|82.53|26.00|
|`tensor_cast.linear_attn_chunk_gated_delta_rule.default`|1|3263.651|40.21|78.90|
|`tensor_cast.grouped_rmsnorm.default`|2|2292.830|—|79.86|
|`aten.mul.Tensor`|6|1538.531|—|79.38|
|`tensor_cast.grouped_matmul_mxfp4_swiglu_quant.default`|1|1427.734|87.22|65.53|
|`tensor_cast.dynamic_quantize_mxfp4.default`|9|1401.931|—|78.97|
|`aten.add.Tensor`|3|1293.460|—|79.63|
|`aten.cat.default`|1|958.713|—|79.83|
|`tensor_cast.unpermute_tokens.default`|1|956.419|—|79.83|
|`tensor_cast.hc_gated_stream_mean.default`|2|862.307|—|79.63|
|`tensor_cast.grouped_matmul_mxfp4.default`|1|784.097|79.41|79.49|
|`aten.sum.dim_IntList`|3|550.041|—|79.13|
|`tensor_cast.init_routing_v2.default`|1|527.266|—|79.70|
|`tensor_cast.linear_attn_causal_conv.default`|1|383.493|—|79.58|

## 36 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.all_to_all.default`|2|8269.528|—|18.48|
|`tensor_cast.qsa_sparse_attention.default`|1|4171.217|85.87|10.42|
|`tensor_cast.mxfp4_linear.default`|12|3138.987|81.96|27.04|
|`aten.mul.Tensor`|13|2965.087|—|79.30|
|`tensor_cast.grouped_rmsnorm.default`|2|2292.830|—|79.86|
|`tensor_cast.grouped_matmul_mxfp4_swiglu_quant.default`|1|1427.734|87.22|65.53|
|`tensor_cast.dynamic_quantize_mxfp4.default`|9|1401.931|—|78.97|
|`aten.add.Tensor`|6|1301.696|—|79.26|
|`aten.cat.default`|2|965.481|—|79.67|
|`tensor_cast.unpermute_tokens.default`|1|956.419|—|79.83|
|`tensor_cast.hc_gated_stream_mean.default`|2|862.307|—|79.63|
|`prims.convert_element_type.default`|8|846.255|—|78.49|
|`tensor_cast.qsa_indexer.default`|1|798.934|39.82|79.50|
|`tensor_cast.grouped_matmul_mxfp4.default`|1|784.097|79.41|79.49|
|`aten.sum.dim_IntList`|3|550.041|—|79.13|

## 37 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.all_to_all.default`|2|8269.528|—|18.48|
|`tensor_cast.mxfp4_linear.default`|13|3489.496|82.53|26.00|
|`tensor_cast.linear_attn_chunk_gated_delta_rule.default`|1|3263.651|40.21|78.90|
|`tensor_cast.grouped_rmsnorm.default`|2|2292.830|—|79.86|
|`aten.mul.Tensor`|6|1538.531|—|79.38|
|`tensor_cast.grouped_matmul_mxfp4_swiglu_quant.default`|1|1427.734|87.22|65.53|
|`tensor_cast.dynamic_quantize_mxfp4.default`|9|1401.931|—|78.97|
|`aten.add.Tensor`|3|1293.460|—|79.63|
|`aten.cat.default`|1|958.713|—|79.83|
|`tensor_cast.unpermute_tokens.default`|1|956.419|—|79.83|
|`tensor_cast.hc_gated_stream_mean.default`|2|862.307|—|79.63|
|`tensor_cast.grouped_matmul_mxfp4.default`|1|784.097|79.41|79.49|
|`aten.sum.dim_IntList`|3|550.041|—|79.13|
|`tensor_cast.init_routing_v2.default`|1|527.266|—|79.70|
|`tensor_cast.linear_attn_causal_conv.default`|1|383.493|—|79.58|

## 38 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.all_to_all.default`|2|8269.528|—|18.48|
|`tensor_cast.mxfp4_linear.default`|13|3489.496|82.53|26.00|
|`tensor_cast.linear_attn_chunk_gated_delta_rule.default`|1|3263.651|40.21|78.90|
|`tensor_cast.grouped_rmsnorm.default`|2|2292.830|—|79.86|
|`aten.mul.Tensor`|6|1538.531|—|79.38|
|`tensor_cast.grouped_matmul_mxfp4_swiglu_quant.default`|1|1427.734|87.22|65.53|
|`tensor_cast.dynamic_quantize_mxfp4.default`|9|1401.931|—|78.97|
|`aten.add.Tensor`|3|1293.460|—|79.63|
|`aten.cat.default`|1|958.713|—|79.83|
|`tensor_cast.unpermute_tokens.default`|1|956.419|—|79.83|
|`tensor_cast.hc_gated_stream_mean.default`|2|862.307|—|79.63|
|`tensor_cast.grouped_matmul_mxfp4.default`|1|784.097|79.41|79.49|
|`aten.sum.dim_IntList`|3|550.041|—|79.13|
|`tensor_cast.init_routing_v2.default`|1|527.266|—|79.70|
|`tensor_cast.linear_attn_causal_conv.default`|1|383.493|—|79.58|

## 39 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.all_to_all.default`|2|8269.528|—|18.48|
|`tensor_cast.mxfp4_linear.default`|13|3489.496|82.53|26.00|
|`tensor_cast.linear_attn_chunk_gated_delta_rule.default`|1|3263.651|40.21|78.90|
|`tensor_cast.grouped_rmsnorm.default`|2|2292.830|—|79.86|
|`aten.mul.Tensor`|6|1538.531|—|79.38|
|`tensor_cast.grouped_matmul_mxfp4_swiglu_quant.default`|1|1427.734|87.22|65.53|
|`tensor_cast.dynamic_quantize_mxfp4.default`|9|1401.931|—|78.97|
|`aten.add.Tensor`|3|1293.460|—|79.63|
|`aten.cat.default`|1|958.713|—|79.83|
|`tensor_cast.unpermute_tokens.default`|1|956.419|—|79.83|
|`tensor_cast.hc_gated_stream_mean.default`|2|862.307|—|79.63|
|`tensor_cast.grouped_matmul_mxfp4.default`|1|784.097|79.41|79.49|
|`aten.sum.dim_IntList`|3|550.041|—|79.13|
|`tensor_cast.init_routing_v2.default`|1|527.266|—|79.70|
|`tensor_cast.linear_attn_causal_conv.default`|1|383.493|—|79.58|

## 40 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.all_to_all.default`|2|8269.528|—|18.48|
|`tensor_cast.qsa_sparse_attention.default`|1|4171.217|85.87|10.42|
|`tensor_cast.mxfp4_linear.default`|12|3138.987|81.96|27.04|
|`aten.mul.Tensor`|13|2965.087|—|79.30|
|`tensor_cast.grouped_rmsnorm.default`|2|2292.830|—|79.86|
|`tensor_cast.grouped_matmul_mxfp4_swiglu_quant.default`|1|1427.734|87.22|65.53|
|`tensor_cast.dynamic_quantize_mxfp4.default`|9|1401.931|—|78.97|
|`aten.add.Tensor`|6|1301.696|—|79.26|
|`aten.cat.default`|2|965.481|—|79.67|
|`tensor_cast.unpermute_tokens.default`|1|956.419|—|79.83|
|`tensor_cast.hc_gated_stream_mean.default`|2|862.307|—|79.63|
|`prims.convert_element_type.default`|8|846.255|—|78.49|
|`tensor_cast.qsa_indexer.default`|1|798.934|39.82|79.50|
|`tensor_cast.grouped_matmul_mxfp4.default`|1|784.097|79.41|79.49|
|`aten.sum.dim_IntList`|3|550.041|—|79.13|

## 41 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.all_to_all.default`|2|8269.528|—|18.48|
|`tensor_cast.mxfp4_linear.default`|13|3489.496|82.53|26.00|
|`tensor_cast.linear_attn_chunk_gated_delta_rule.default`|1|3263.651|40.21|78.90|
|`tensor_cast.grouped_rmsnorm.default`|2|2292.830|—|79.86|
|`aten.mul.Tensor`|6|1538.531|—|79.38|
|`tensor_cast.grouped_matmul_mxfp4_swiglu_quant.default`|1|1427.734|87.22|65.53|
|`tensor_cast.dynamic_quantize_mxfp4.default`|9|1401.931|—|78.97|
|`aten.add.Tensor`|3|1293.460|—|79.63|
|`aten.cat.default`|1|958.713|—|79.83|
|`tensor_cast.unpermute_tokens.default`|1|956.419|—|79.83|
|`tensor_cast.hc_gated_stream_mean.default`|2|862.307|—|79.63|
|`tensor_cast.grouped_matmul_mxfp4.default`|1|784.097|79.41|79.49|
|`aten.sum.dim_IntList`|3|550.041|—|79.13|
|`tensor_cast.init_routing_v2.default`|1|527.266|—|79.70|
|`tensor_cast.linear_attn_causal_conv.default`|1|383.493|—|79.58|

## 42 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.all_to_all.default`|2|8269.528|—|18.48|
|`tensor_cast.mxfp4_linear.default`|13|3489.496|82.53|26.00|
|`tensor_cast.linear_attn_chunk_gated_delta_rule.default`|1|3263.651|40.21|78.90|
|`tensor_cast.grouped_rmsnorm.default`|2|2292.830|—|79.86|
|`aten.mul.Tensor`|6|1538.531|—|79.38|
|`tensor_cast.grouped_matmul_mxfp4_swiglu_quant.default`|1|1427.734|87.22|65.53|
|`tensor_cast.dynamic_quantize_mxfp4.default`|9|1401.931|—|78.97|
|`aten.add.Tensor`|3|1293.460|—|79.63|
|`aten.cat.default`|1|958.713|—|79.83|
|`tensor_cast.unpermute_tokens.default`|1|956.419|—|79.83|
|`tensor_cast.hc_gated_stream_mean.default`|2|862.307|—|79.63|
|`tensor_cast.grouped_matmul_mxfp4.default`|1|784.097|79.41|79.49|
|`aten.sum.dim_IntList`|3|550.041|—|79.13|
|`tensor_cast.init_routing_v2.default`|1|527.266|—|79.70|
|`tensor_cast.linear_attn_causal_conv.default`|1|383.493|—|79.58|

## 43 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.all_to_all.default`|2|8269.528|—|18.48|
|`tensor_cast.mxfp4_linear.default`|13|3489.496|82.53|26.00|
|`tensor_cast.linear_attn_chunk_gated_delta_rule.default`|1|3263.651|40.21|78.90|
|`tensor_cast.grouped_rmsnorm.default`|2|2292.830|—|79.86|
|`aten.mul.Tensor`|6|1538.531|—|79.38|
|`tensor_cast.grouped_matmul_mxfp4_swiglu_quant.default`|1|1427.734|87.22|65.53|
|`tensor_cast.dynamic_quantize_mxfp4.default`|9|1401.931|—|78.97|
|`aten.add.Tensor`|3|1293.460|—|79.63|
|`aten.cat.default`|1|958.713|—|79.83|
|`tensor_cast.unpermute_tokens.default`|1|956.419|—|79.83|
|`tensor_cast.hc_gated_stream_mean.default`|2|862.307|—|79.63|
|`tensor_cast.grouped_matmul_mxfp4.default`|1|784.097|79.41|79.49|
|`aten.sum.dim_IntList`|3|550.041|—|79.13|
|`tensor_cast.init_routing_v2.default`|1|527.266|—|79.70|
|`tensor_cast.linear_attn_causal_conv.default`|1|383.493|—|79.58|

## 44 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.all_to_all.default`|2|8269.528|—|18.48|
|`tensor_cast.qsa_sparse_attention.default`|1|4171.217|85.87|10.42|
|`tensor_cast.mxfp4_linear.default`|12|3138.987|81.96|27.04|
|`aten.mul.Tensor`|13|2965.087|—|79.30|
|`tensor_cast.grouped_rmsnorm.default`|2|2292.830|—|79.86|
|`tensor_cast.grouped_matmul_mxfp4_swiglu_quant.default`|1|1427.734|87.22|65.53|
|`tensor_cast.dynamic_quantize_mxfp4.default`|9|1401.931|—|78.97|
|`aten.add.Tensor`|6|1301.696|—|79.26|
|`aten.cat.default`|2|965.481|—|79.67|
|`tensor_cast.unpermute_tokens.default`|1|956.419|—|79.83|
|`tensor_cast.hc_gated_stream_mean.default`|2|862.307|—|79.63|
|`prims.convert_element_type.default`|8|846.255|—|78.49|
|`tensor_cast.qsa_indexer.default`|1|798.934|39.82|79.50|
|`tensor_cast.grouped_matmul_mxfp4.default`|1|784.097|79.41|79.49|
|`aten.sum.dim_IntList`|3|550.041|—|79.13|

## 45 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.all_to_all.default`|2|8269.528|—|18.48|
|`tensor_cast.mxfp4_linear.default`|13|3489.496|82.53|26.00|
|`tensor_cast.linear_attn_chunk_gated_delta_rule.default`|1|3263.651|40.21|78.90|
|`tensor_cast.grouped_rmsnorm.default`|2|2292.830|—|79.86|
|`aten.mul.Tensor`|6|1538.531|—|79.38|
|`tensor_cast.grouped_matmul_mxfp4_swiglu_quant.default`|1|1427.734|87.22|65.53|
|`tensor_cast.dynamic_quantize_mxfp4.default`|9|1401.931|—|78.97|
|`aten.add.Tensor`|3|1293.460|—|79.63|
|`aten.cat.default`|1|958.713|—|79.83|
|`tensor_cast.unpermute_tokens.default`|1|956.419|—|79.83|
|`tensor_cast.hc_gated_stream_mean.default`|2|862.307|—|79.63|
|`tensor_cast.grouped_matmul_mxfp4.default`|1|784.097|79.41|79.49|
|`aten.sum.dim_IntList`|3|550.041|—|79.13|
|`tensor_cast.init_routing_v2.default`|1|527.266|—|79.70|
|`tensor_cast.linear_attn_causal_conv.default`|1|383.493|—|79.58|

## 46 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.all_to_all.default`|2|8269.528|—|18.48|
|`tensor_cast.mxfp4_linear.default`|13|3489.496|82.53|26.00|
|`tensor_cast.linear_attn_chunk_gated_delta_rule.default`|1|3263.651|40.21|78.90|
|`tensor_cast.grouped_rmsnorm.default`|2|2292.830|—|79.86|
|`aten.mul.Tensor`|6|1538.531|—|79.38|
|`tensor_cast.grouped_matmul_mxfp4_swiglu_quant.default`|1|1427.734|87.22|65.53|
|`tensor_cast.dynamic_quantize_mxfp4.default`|9|1401.931|—|78.97|
|`aten.add.Tensor`|3|1293.460|—|79.63|
|`aten.cat.default`|1|958.713|—|79.83|
|`tensor_cast.unpermute_tokens.default`|1|956.419|—|79.83|
|`tensor_cast.hc_gated_stream_mean.default`|2|862.307|—|79.63|
|`tensor_cast.grouped_matmul_mxfp4.default`|1|784.097|79.41|79.49|
|`aten.sum.dim_IntList`|3|550.041|—|79.13|
|`tensor_cast.init_routing_v2.default`|1|527.266|—|79.70|
|`tensor_cast.linear_attn_causal_conv.default`|1|383.493|—|79.58|

## 47 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.all_to_all.default`|2|8269.528|—|18.48|
|`tensor_cast.mxfp4_linear.default`|13|3489.496|82.53|26.00|
|`tensor_cast.linear_attn_chunk_gated_delta_rule.default`|1|3263.651|40.21|78.90|
|`tensor_cast.grouped_rmsnorm.default`|2|2292.830|—|79.86|
|`aten.mul.Tensor`|6|1538.531|—|79.38|
|`tensor_cast.grouped_matmul_mxfp4_swiglu_quant.default`|1|1427.734|87.22|65.53|
|`tensor_cast.dynamic_quantize_mxfp4.default`|9|1401.931|—|78.97|
|`aten.add.Tensor`|3|1293.460|—|79.63|
|`aten.cat.default`|1|958.713|—|79.83|
|`tensor_cast.unpermute_tokens.default`|1|956.419|—|79.83|
|`tensor_cast.hc_gated_stream_mean.default`|2|862.307|—|79.63|
|`tensor_cast.grouped_matmul_mxfp4.default`|1|784.097|79.41|79.49|
|`aten.sum.dim_IntList`|3|550.041|—|79.13|
|`tensor_cast.init_routing_v2.default`|1|527.266|—|79.70|
|`tensor_cast.linear_attn_causal_conv.default`|1|383.493|—|79.58|

## 48 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.all_to_all.default`|2|8269.528|—|18.48|
|`tensor_cast.qsa_sparse_attention.default`|1|4171.217|85.87|10.42|
|`tensor_cast.mxfp4_linear.default`|12|3138.987|81.96|27.04|
|`aten.mul.Tensor`|13|2965.087|—|79.30|
|`tensor_cast.grouped_rmsnorm.default`|2|2292.830|—|79.86|
|`tensor_cast.grouped_matmul_mxfp4_swiglu_quant.default`|1|1427.734|87.22|65.53|
|`tensor_cast.dynamic_quantize_mxfp4.default`|9|1401.931|—|78.97|
|`aten.add.Tensor`|6|1301.696|—|79.26|
|`aten.cat.default`|2|965.481|—|79.67|
|`tensor_cast.unpermute_tokens.default`|1|956.419|—|79.83|
|`tensor_cast.hc_gated_stream_mean.default`|2|862.307|—|79.63|
|`prims.convert_element_type.default`|8|846.255|—|78.49|
|`tensor_cast.qsa_indexer.default`|1|798.934|39.82|79.50|
|`tensor_cast.grouped_matmul_mxfp4.default`|1|784.097|79.41|79.49|
|`aten.sum.dim_IntList`|3|550.041|—|79.13|

## 输出及 MTP 尾段 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`aten.mm.default`|3|1481.311|67.51|40.98|
|`tensor_cast.grouped_rmsnorm.default`|1|1146.415|—|79.86|
|`tensor_cast.hc_gated_stream_mean.default`|1|431.153|—|79.63|
|`aten.index.Tensor`|1|49.687|—|76.78|
|`aten.div.Tensor`|1|13.921|—|68.51|
|`tensor_cast.silu.default`|1|13.921|—|68.51|
|`aten.view.default`|6|0.000|—|—|
|`aten.copy_.default`|2|0.000|—|—|
