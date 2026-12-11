# H20-D1-4card-MTP3-c172

归档成员 `audit188/c172/ops.gz`。单步模型时长 61.9257 ms。

|段|类型|事件范围 [起,止)|累计 ms|MFU %|MBU %|
|---|---|---|---:|---:|---:|
|输入准备|—|0,11|0.0309|—|59.30|
|1|GDN|11,395|0.7962|27.27|38.51|
|2|GDN|395,761|0.6903|25.94|39.20|
|3|GDN|761,1127|0.6903|25.94|39.20|
|4|QSA|1127,1549|2.2180|60.64|13.79|
|5|GDN|1549,1915|0.6903|25.94|39.20|
|6|GDN|1915,2281|0.6903|25.94|39.20|
|7|GDN|2281,2647|0.6903|25.94|39.20|
|8|QSA|2647,3069|2.2180|60.64|13.79|
|9|GDN|3069,3435|0.6903|25.94|39.20|
|10|GDN|3435,3801|0.6903|25.94|39.20|
|11|GDN|3801,4167|0.6903|25.94|39.20|
|12|QSA|4167,4589|2.2180|60.64|13.79|
|13|GDN|4589,4955|0.6903|25.94|39.20|
|14|GDN|4955,5321|0.6903|25.94|39.20|
|15|GDN|5321,5687|0.6903|25.94|39.20|
|16|QSA|5687,6109|2.2180|60.64|13.79|
|17|GDN|6109,6475|0.6903|25.94|39.20|
|18|GDN|6475,6841|0.6903|25.94|39.20|
|19|GDN|6841,7207|0.6903|25.94|39.20|
|20|QSA|7207,7629|2.2180|60.64|13.79|
|21|GDN|7629,7995|0.6903|25.94|39.20|
|22|GDN|7995,8361|0.6903|25.94|39.20|
|23|GDN|8361,8727|0.6903|25.94|39.20|
|24|QSA|8727,9149|2.2180|60.64|13.79|
|25|GDN|9149,9515|0.6903|25.94|39.20|
|26|GDN|9515,9881|0.6903|25.94|39.20|
|27|GDN|9881,10247|0.6903|25.94|39.20|
|28|QSA|10247,10669|2.2180|60.64|13.79|
|29|GDN|10669,11035|0.6903|25.94|39.20|
|30|GDN|11035,11401|0.6903|25.94|39.20|
|31|GDN|11401,11767|0.6903|25.94|39.20|
|32|QSA|11767,12189|2.2180|60.64|13.79|
|33|GDN|12189,12555|0.6903|25.94|39.20|
|34|GDN|12555,12921|0.6903|25.94|39.20|
|35|GDN|12921,13287|0.6903|25.94|39.20|
|36|QSA|13287,13709|2.2180|60.64|13.79|
|37|GDN|13709,14075|0.6903|25.94|39.20|
|38|GDN|14075,14441|0.6903|25.94|39.20|
|39|GDN|14441,14807|0.6903|25.94|39.20|
|40|QSA|14807,15229|2.2180|60.64|13.79|
|41|GDN|15229,15595|0.6903|25.94|39.20|
|42|GDN|15595,15961|0.6903|25.94|39.20|
|43|GDN|15961,16327|0.6903|25.94|39.20|
|44|QSA|16327,16749|2.2180|60.64|13.79|
|45|GDN|16749,17115|0.6903|25.94|39.20|
|46|GDN|17115,17481|0.6903|25.94|39.20|
|47|GDN|17481,17847|0.6903|25.94|39.20|
|48|QSA|17847,18269|2.2180|60.64|13.79|
|输出及 MTP 尾段|—|18269,19688|10.3204|64.96|22.64|

## 全模型 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.qsa_sparse_attention.default`|15|22388.016|79.65|0.93|
|`tensor_cast.fp8_linear.default`|418|7679.041|58.23|16.02|
|`tensor_cast.grouped_matmul_fp8_swiglu.default`|51|7059.885|31.41|77.11|
|`aten.mm.default`|72|3876.848|72.57|35.53|
|`tensor_cast.grouped_matmul_fp8.default`|51|3777.648|29.35|74.60|
|`tensor_cast.all_to_all.default`|102|3666.094|—|13.12|
|`tensor_cast.linear_attn_chunk_gated_delta_rule.default`|36|2720.380|29.70|22.66|
|`tensor_cast.dynamic_quantize_symmetric.default`|520|1620.072|—|28.64|
|`aten.mul.Tensor`|413|1397.671|—|32.72|
|`tensor_cast.grouped_rmsnorm.default`|109|938.621|—|61.42|
|`aten.add.Tensor`|200|785.749|—|39.27|
|`aten.div.Tensor`|310|638.850|—|2.36|
|`tensor_cast.qsa_indexer.default`|15|581.843|12.96|69.69|
|`tensor_cast.hc_gated_stream_mean.default`|106|474.541|—|44.26|
|`prims.convert_element_type.default`|195|467.979|—|13.33|

## 输入准备 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`aten.index.Tensor`|2|24.986|—|67.19|
|`aten.repeat.default`|1|3.376|—|32.61|
|`aten.embedding.default`|1|2.551|—|17.28|
|`aten.unsqueeze.default`|1|0.000|—|—|
|`aten.expand.default`|1|0.000|—|—|
|`aten.slice.Tensor`|1|0.000|—|—|
|`aten.select.int`|1|0.000|—|—|
|`aten.view.default`|3|0.000|—|—|

## 1 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.fp8_linear.default`|9|203.043|62.27|16.56|
|`tensor_cast.grouped_matmul_fp8_swiglu.default`|1|138.429|31.41|77.11|
|`tensor_cast.linear_attn_chunk_gated_delta_rule.default`|1|75.566|29.70|22.66|
|`tensor_cast.grouped_matmul_fp8.default`|1|74.072|29.35|74.60|
|`tensor_cast.all_to_all.default`|2|71.884|—|13.12|
|`tensor_cast.grouped_rmsnorm.default`|5|43.056|—|61.42|
|`tensor_cast.dynamic_quantize_symmetric.default`|11|33.630|—|27.67|
|`aten.add.Tensor`|5|24.035|—|46.72|
|`aten.mul.Tensor`|6|20.810|—|33.87|
|`aten.div.Tensor`|6|12.364|—|2.36|
|`aten.sum.dim_IntList`|3|9.140|—|27.48|
|`tensor_cast.hc_gated_stream_mean.default`|2|8.954|—|44.26|
|`aten.mm.default`|1|8.808|34.59|10.44|
|`aten.cat.default`|1|8.285|—|60.69|
|`tensor_cast.unpermute_tokens.default`|1|7.508|—|58.69|

## 2 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.fp8_linear.default`|8|150.441|58.73|16.09|
|`tensor_cast.grouped_matmul_fp8_swiglu.default`|1|138.429|31.41|77.11|
|`tensor_cast.linear_attn_chunk_gated_delta_rule.default`|1|75.566|29.70|22.66|
|`tensor_cast.grouped_matmul_fp8.default`|1|74.072|29.35|74.60|
|`tensor_cast.all_to_all.default`|2|71.884|—|13.12|
|`tensor_cast.dynamic_quantize_symmetric.default`|10|31.217|—|28.75|
|`aten.mul.Tensor`|6|20.810|—|33.87|
|`tensor_cast.grouped_rmsnorm.default`|2|17.222|—|61.42|
|`aten.add.Tensor`|3|13.430|—|44.26|
|`aten.div.Tensor`|6|12.364|—|2.36|
|`aten.sum.dim_IntList`|3|9.140|—|27.48|
|`tensor_cast.hc_gated_stream_mean.default`|2|8.954|—|44.26|
|`aten.mm.default`|1|8.808|34.59|10.44|
|`aten.cat.default`|1|8.285|—|60.69|
|`tensor_cast.unpermute_tokens.default`|1|7.508|—|58.69|

## 3 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.fp8_linear.default`|8|150.441|58.73|16.09|
|`tensor_cast.grouped_matmul_fp8_swiglu.default`|1|138.429|31.41|77.11|
|`tensor_cast.linear_attn_chunk_gated_delta_rule.default`|1|75.566|29.70|22.66|
|`tensor_cast.grouped_matmul_fp8.default`|1|74.072|29.35|74.60|
|`tensor_cast.all_to_all.default`|2|71.884|—|13.12|
|`tensor_cast.dynamic_quantize_symmetric.default`|10|31.217|—|28.75|
|`aten.mul.Tensor`|6|20.810|—|33.87|
|`tensor_cast.grouped_rmsnorm.default`|2|17.222|—|61.42|
|`aten.add.Tensor`|3|13.430|—|44.26|
|`aten.div.Tensor`|6|12.364|—|2.36|
|`aten.sum.dim_IntList`|3|9.140|—|27.48|
|`tensor_cast.hc_gated_stream_mean.default`|2|8.954|—|44.26|
|`aten.mm.default`|1|8.808|34.59|10.44|
|`aten.cat.default`|1|8.285|—|60.69|
|`tensor_cast.unpermute_tokens.default`|1|7.508|—|58.69|

## 4 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.qsa_sparse_attention.default`|1|1492.534|79.65|0.93|
|`tensor_cast.fp8_linear.default`|8|138.659|56.92|15.80|
|`tensor_cast.grouped_matmul_fp8_swiglu.default`|1|138.429|31.41|77.11|
|`tensor_cast.grouped_matmul_fp8.default`|1|74.072|29.35|74.60|
|`tensor_cast.all_to_all.default`|2|71.884|—|13.12|
|`aten.mul.Tensor`|13|42.963|—|31.59|
|`tensor_cast.qsa_indexer.default`|1|38.790|12.96|69.69|
|`tensor_cast.dynamic_quantize_symmetric.default`|10|31.217|—|28.75|
|`prims.convert_element_type.default`|8|20.792|—|18.44|
|`aten.add.Tensor`|6|19.443|—|30.63|
|`aten.mm.default`|2|18.568|36.92|10.85|
|`tensor_cast.grouped_rmsnorm.default`|2|17.222|—|61.42|
|`aten.div.Tensor`|6|12.364|—|2.36|
|`aten.cat.default`|2|10.312|—|48.97|
|`aten.sigmoid.default`|4|9.323|—|11.35|

## 5 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.fp8_linear.default`|8|150.441|58.73|16.09|
|`tensor_cast.grouped_matmul_fp8_swiglu.default`|1|138.429|31.41|77.11|
|`tensor_cast.linear_attn_chunk_gated_delta_rule.default`|1|75.566|29.70|22.66|
|`tensor_cast.grouped_matmul_fp8.default`|1|74.072|29.35|74.60|
|`tensor_cast.all_to_all.default`|2|71.884|—|13.12|
|`tensor_cast.dynamic_quantize_symmetric.default`|10|31.217|—|28.75|
|`aten.mul.Tensor`|6|20.810|—|33.87|
|`tensor_cast.grouped_rmsnorm.default`|2|17.222|—|61.42|
|`aten.add.Tensor`|3|13.430|—|44.26|
|`aten.div.Tensor`|6|12.364|—|2.36|
|`aten.sum.dim_IntList`|3|9.140|—|27.48|
|`tensor_cast.hc_gated_stream_mean.default`|2|8.954|—|44.26|
|`aten.mm.default`|1|8.808|34.59|10.44|
|`aten.cat.default`|1|8.285|—|60.69|
|`tensor_cast.unpermute_tokens.default`|1|7.508|—|58.69|

## 6 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.fp8_linear.default`|8|150.441|58.73|16.09|
|`tensor_cast.grouped_matmul_fp8_swiglu.default`|1|138.429|31.41|77.11|
|`tensor_cast.linear_attn_chunk_gated_delta_rule.default`|1|75.566|29.70|22.66|
|`tensor_cast.grouped_matmul_fp8.default`|1|74.072|29.35|74.60|
|`tensor_cast.all_to_all.default`|2|71.884|—|13.12|
|`tensor_cast.dynamic_quantize_symmetric.default`|10|31.217|—|28.75|
|`aten.mul.Tensor`|6|20.810|—|33.87|
|`tensor_cast.grouped_rmsnorm.default`|2|17.222|—|61.42|
|`aten.add.Tensor`|3|13.430|—|44.26|
|`aten.div.Tensor`|6|12.364|—|2.36|
|`aten.sum.dim_IntList`|3|9.140|—|27.48|
|`tensor_cast.hc_gated_stream_mean.default`|2|8.954|—|44.26|
|`aten.mm.default`|1|8.808|34.59|10.44|
|`aten.cat.default`|1|8.285|—|60.69|
|`tensor_cast.unpermute_tokens.default`|1|7.508|—|58.69|

## 7 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.fp8_linear.default`|8|150.441|58.73|16.09|
|`tensor_cast.grouped_matmul_fp8_swiglu.default`|1|138.429|31.41|77.11|
|`tensor_cast.linear_attn_chunk_gated_delta_rule.default`|1|75.566|29.70|22.66|
|`tensor_cast.grouped_matmul_fp8.default`|1|74.072|29.35|74.60|
|`tensor_cast.all_to_all.default`|2|71.884|—|13.12|
|`tensor_cast.dynamic_quantize_symmetric.default`|10|31.217|—|28.75|
|`aten.mul.Tensor`|6|20.810|—|33.87|
|`tensor_cast.grouped_rmsnorm.default`|2|17.222|—|61.42|
|`aten.add.Tensor`|3|13.430|—|44.26|
|`aten.div.Tensor`|6|12.364|—|2.36|
|`aten.sum.dim_IntList`|3|9.140|—|27.48|
|`tensor_cast.hc_gated_stream_mean.default`|2|8.954|—|44.26|
|`aten.mm.default`|1|8.808|34.59|10.44|
|`aten.cat.default`|1|8.285|—|60.69|
|`tensor_cast.unpermute_tokens.default`|1|7.508|—|58.69|

## 8 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.qsa_sparse_attention.default`|1|1492.534|79.65|0.93|
|`tensor_cast.fp8_linear.default`|8|138.659|56.92|15.80|
|`tensor_cast.grouped_matmul_fp8_swiglu.default`|1|138.429|31.41|77.11|
|`tensor_cast.grouped_matmul_fp8.default`|1|74.072|29.35|74.60|
|`tensor_cast.all_to_all.default`|2|71.884|—|13.12|
|`aten.mul.Tensor`|13|42.963|—|31.59|
|`tensor_cast.qsa_indexer.default`|1|38.790|12.96|69.69|
|`tensor_cast.dynamic_quantize_symmetric.default`|10|31.217|—|28.75|
|`prims.convert_element_type.default`|8|20.792|—|18.44|
|`aten.add.Tensor`|6|19.443|—|30.63|
|`aten.mm.default`|2|18.568|36.92|10.85|
|`tensor_cast.grouped_rmsnorm.default`|2|17.222|—|61.42|
|`aten.div.Tensor`|6|12.364|—|2.36|
|`aten.cat.default`|2|10.312|—|48.97|
|`aten.sigmoid.default`|4|9.323|—|11.35|

## 9 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.fp8_linear.default`|8|150.441|58.73|16.09|
|`tensor_cast.grouped_matmul_fp8_swiglu.default`|1|138.429|31.41|77.11|
|`tensor_cast.linear_attn_chunk_gated_delta_rule.default`|1|75.566|29.70|22.66|
|`tensor_cast.grouped_matmul_fp8.default`|1|74.072|29.35|74.60|
|`tensor_cast.all_to_all.default`|2|71.884|—|13.12|
|`tensor_cast.dynamic_quantize_symmetric.default`|10|31.217|—|28.75|
|`aten.mul.Tensor`|6|20.810|—|33.87|
|`tensor_cast.grouped_rmsnorm.default`|2|17.222|—|61.42|
|`aten.add.Tensor`|3|13.430|—|44.26|
|`aten.div.Tensor`|6|12.364|—|2.36|
|`aten.sum.dim_IntList`|3|9.140|—|27.48|
|`tensor_cast.hc_gated_stream_mean.default`|2|8.954|—|44.26|
|`aten.mm.default`|1|8.808|34.59|10.44|
|`aten.cat.default`|1|8.285|—|60.69|
|`tensor_cast.unpermute_tokens.default`|1|7.508|—|58.69|

## 10 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.fp8_linear.default`|8|150.441|58.73|16.09|
|`tensor_cast.grouped_matmul_fp8_swiglu.default`|1|138.429|31.41|77.11|
|`tensor_cast.linear_attn_chunk_gated_delta_rule.default`|1|75.566|29.70|22.66|
|`tensor_cast.grouped_matmul_fp8.default`|1|74.072|29.35|74.60|
|`tensor_cast.all_to_all.default`|2|71.884|—|13.12|
|`tensor_cast.dynamic_quantize_symmetric.default`|10|31.217|—|28.75|
|`aten.mul.Tensor`|6|20.810|—|33.87|
|`tensor_cast.grouped_rmsnorm.default`|2|17.222|—|61.42|
|`aten.add.Tensor`|3|13.430|—|44.26|
|`aten.div.Tensor`|6|12.364|—|2.36|
|`aten.sum.dim_IntList`|3|9.140|—|27.48|
|`tensor_cast.hc_gated_stream_mean.default`|2|8.954|—|44.26|
|`aten.mm.default`|1|8.808|34.59|10.44|
|`aten.cat.default`|1|8.285|—|60.69|
|`tensor_cast.unpermute_tokens.default`|1|7.508|—|58.69|

## 11 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.fp8_linear.default`|8|150.441|58.73|16.09|
|`tensor_cast.grouped_matmul_fp8_swiglu.default`|1|138.429|31.41|77.11|
|`tensor_cast.linear_attn_chunk_gated_delta_rule.default`|1|75.566|29.70|22.66|
|`tensor_cast.grouped_matmul_fp8.default`|1|74.072|29.35|74.60|
|`tensor_cast.all_to_all.default`|2|71.884|—|13.12|
|`tensor_cast.dynamic_quantize_symmetric.default`|10|31.217|—|28.75|
|`aten.mul.Tensor`|6|20.810|—|33.87|
|`tensor_cast.grouped_rmsnorm.default`|2|17.222|—|61.42|
|`aten.add.Tensor`|3|13.430|—|44.26|
|`aten.div.Tensor`|6|12.364|—|2.36|
|`aten.sum.dim_IntList`|3|9.140|—|27.48|
|`tensor_cast.hc_gated_stream_mean.default`|2|8.954|—|44.26|
|`aten.mm.default`|1|8.808|34.59|10.44|
|`aten.cat.default`|1|8.285|—|60.69|
|`tensor_cast.unpermute_tokens.default`|1|7.508|—|58.69|

## 12 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.qsa_sparse_attention.default`|1|1492.534|79.65|0.93|
|`tensor_cast.fp8_linear.default`|8|138.659|56.92|15.80|
|`tensor_cast.grouped_matmul_fp8_swiglu.default`|1|138.429|31.41|77.11|
|`tensor_cast.grouped_matmul_fp8.default`|1|74.072|29.35|74.60|
|`tensor_cast.all_to_all.default`|2|71.884|—|13.12|
|`aten.mul.Tensor`|13|42.963|—|31.59|
|`tensor_cast.qsa_indexer.default`|1|38.790|12.96|69.69|
|`tensor_cast.dynamic_quantize_symmetric.default`|10|31.217|—|28.75|
|`prims.convert_element_type.default`|8|20.792|—|18.44|
|`aten.add.Tensor`|6|19.443|—|30.63|
|`aten.mm.default`|2|18.568|36.92|10.85|
|`tensor_cast.grouped_rmsnorm.default`|2|17.222|—|61.42|
|`aten.div.Tensor`|6|12.364|—|2.36|
|`aten.cat.default`|2|10.312|—|48.97|
|`aten.sigmoid.default`|4|9.323|—|11.35|

## 13 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.fp8_linear.default`|8|150.441|58.73|16.09|
|`tensor_cast.grouped_matmul_fp8_swiglu.default`|1|138.429|31.41|77.11|
|`tensor_cast.linear_attn_chunk_gated_delta_rule.default`|1|75.566|29.70|22.66|
|`tensor_cast.grouped_matmul_fp8.default`|1|74.072|29.35|74.60|
|`tensor_cast.all_to_all.default`|2|71.884|—|13.12|
|`tensor_cast.dynamic_quantize_symmetric.default`|10|31.217|—|28.75|
|`aten.mul.Tensor`|6|20.810|—|33.87|
|`tensor_cast.grouped_rmsnorm.default`|2|17.222|—|61.42|
|`aten.add.Tensor`|3|13.430|—|44.26|
|`aten.div.Tensor`|6|12.364|—|2.36|
|`aten.sum.dim_IntList`|3|9.140|—|27.48|
|`tensor_cast.hc_gated_stream_mean.default`|2|8.954|—|44.26|
|`aten.mm.default`|1|8.808|34.59|10.44|
|`aten.cat.default`|1|8.285|—|60.69|
|`tensor_cast.unpermute_tokens.default`|1|7.508|—|58.69|

## 14 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.fp8_linear.default`|8|150.441|58.73|16.09|
|`tensor_cast.grouped_matmul_fp8_swiglu.default`|1|138.429|31.41|77.11|
|`tensor_cast.linear_attn_chunk_gated_delta_rule.default`|1|75.566|29.70|22.66|
|`tensor_cast.grouped_matmul_fp8.default`|1|74.072|29.35|74.60|
|`tensor_cast.all_to_all.default`|2|71.884|—|13.12|
|`tensor_cast.dynamic_quantize_symmetric.default`|10|31.217|—|28.75|
|`aten.mul.Tensor`|6|20.810|—|33.87|
|`tensor_cast.grouped_rmsnorm.default`|2|17.222|—|61.42|
|`aten.add.Tensor`|3|13.430|—|44.26|
|`aten.div.Tensor`|6|12.364|—|2.36|
|`aten.sum.dim_IntList`|3|9.140|—|27.48|
|`tensor_cast.hc_gated_stream_mean.default`|2|8.954|—|44.26|
|`aten.mm.default`|1|8.808|34.59|10.44|
|`aten.cat.default`|1|8.285|—|60.69|
|`tensor_cast.unpermute_tokens.default`|1|7.508|—|58.69|

## 15 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.fp8_linear.default`|8|150.441|58.73|16.09|
|`tensor_cast.grouped_matmul_fp8_swiglu.default`|1|138.429|31.41|77.11|
|`tensor_cast.linear_attn_chunk_gated_delta_rule.default`|1|75.566|29.70|22.66|
|`tensor_cast.grouped_matmul_fp8.default`|1|74.072|29.35|74.60|
|`tensor_cast.all_to_all.default`|2|71.884|—|13.12|
|`tensor_cast.dynamic_quantize_symmetric.default`|10|31.217|—|28.75|
|`aten.mul.Tensor`|6|20.810|—|33.87|
|`tensor_cast.grouped_rmsnorm.default`|2|17.222|—|61.42|
|`aten.add.Tensor`|3|13.430|—|44.26|
|`aten.div.Tensor`|6|12.364|—|2.36|
|`aten.sum.dim_IntList`|3|9.140|—|27.48|
|`tensor_cast.hc_gated_stream_mean.default`|2|8.954|—|44.26|
|`aten.mm.default`|1|8.808|34.59|10.44|
|`aten.cat.default`|1|8.285|—|60.69|
|`tensor_cast.unpermute_tokens.default`|1|7.508|—|58.69|

## 16 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.qsa_sparse_attention.default`|1|1492.534|79.65|0.93|
|`tensor_cast.fp8_linear.default`|8|138.659|56.92|15.80|
|`tensor_cast.grouped_matmul_fp8_swiglu.default`|1|138.429|31.41|77.11|
|`tensor_cast.grouped_matmul_fp8.default`|1|74.072|29.35|74.60|
|`tensor_cast.all_to_all.default`|2|71.884|—|13.12|
|`aten.mul.Tensor`|13|42.963|—|31.59|
|`tensor_cast.qsa_indexer.default`|1|38.790|12.96|69.69|
|`tensor_cast.dynamic_quantize_symmetric.default`|10|31.217|—|28.75|
|`prims.convert_element_type.default`|8|20.792|—|18.44|
|`aten.add.Tensor`|6|19.443|—|30.63|
|`aten.mm.default`|2|18.568|36.92|10.85|
|`tensor_cast.grouped_rmsnorm.default`|2|17.222|—|61.42|
|`aten.div.Tensor`|6|12.364|—|2.36|
|`aten.cat.default`|2|10.312|—|48.97|
|`aten.sigmoid.default`|4|9.323|—|11.35|

## 17 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.fp8_linear.default`|8|150.441|58.73|16.09|
|`tensor_cast.grouped_matmul_fp8_swiglu.default`|1|138.429|31.41|77.11|
|`tensor_cast.linear_attn_chunk_gated_delta_rule.default`|1|75.566|29.70|22.66|
|`tensor_cast.grouped_matmul_fp8.default`|1|74.072|29.35|74.60|
|`tensor_cast.all_to_all.default`|2|71.884|—|13.12|
|`tensor_cast.dynamic_quantize_symmetric.default`|10|31.217|—|28.75|
|`aten.mul.Tensor`|6|20.810|—|33.87|
|`tensor_cast.grouped_rmsnorm.default`|2|17.222|—|61.42|
|`aten.add.Tensor`|3|13.430|—|44.26|
|`aten.div.Tensor`|6|12.364|—|2.36|
|`aten.sum.dim_IntList`|3|9.140|—|27.48|
|`tensor_cast.hc_gated_stream_mean.default`|2|8.954|—|44.26|
|`aten.mm.default`|1|8.808|34.59|10.44|
|`aten.cat.default`|1|8.285|—|60.69|
|`tensor_cast.unpermute_tokens.default`|1|7.508|—|58.69|

## 18 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.fp8_linear.default`|8|150.441|58.73|16.09|
|`tensor_cast.grouped_matmul_fp8_swiglu.default`|1|138.429|31.41|77.11|
|`tensor_cast.linear_attn_chunk_gated_delta_rule.default`|1|75.566|29.70|22.66|
|`tensor_cast.grouped_matmul_fp8.default`|1|74.072|29.35|74.60|
|`tensor_cast.all_to_all.default`|2|71.884|—|13.12|
|`tensor_cast.dynamic_quantize_symmetric.default`|10|31.217|—|28.75|
|`aten.mul.Tensor`|6|20.810|—|33.87|
|`tensor_cast.grouped_rmsnorm.default`|2|17.222|—|61.42|
|`aten.add.Tensor`|3|13.430|—|44.26|
|`aten.div.Tensor`|6|12.364|—|2.36|
|`aten.sum.dim_IntList`|3|9.140|—|27.48|
|`tensor_cast.hc_gated_stream_mean.default`|2|8.954|—|44.26|
|`aten.mm.default`|1|8.808|34.59|10.44|
|`aten.cat.default`|1|8.285|—|60.69|
|`tensor_cast.unpermute_tokens.default`|1|7.508|—|58.69|

## 19 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.fp8_linear.default`|8|150.441|58.73|16.09|
|`tensor_cast.grouped_matmul_fp8_swiglu.default`|1|138.429|31.41|77.11|
|`tensor_cast.linear_attn_chunk_gated_delta_rule.default`|1|75.566|29.70|22.66|
|`tensor_cast.grouped_matmul_fp8.default`|1|74.072|29.35|74.60|
|`tensor_cast.all_to_all.default`|2|71.884|—|13.12|
|`tensor_cast.dynamic_quantize_symmetric.default`|10|31.217|—|28.75|
|`aten.mul.Tensor`|6|20.810|—|33.87|
|`tensor_cast.grouped_rmsnorm.default`|2|17.222|—|61.42|
|`aten.add.Tensor`|3|13.430|—|44.26|
|`aten.div.Tensor`|6|12.364|—|2.36|
|`aten.sum.dim_IntList`|3|9.140|—|27.48|
|`tensor_cast.hc_gated_stream_mean.default`|2|8.954|—|44.26|
|`aten.mm.default`|1|8.808|34.59|10.44|
|`aten.cat.default`|1|8.285|—|60.69|
|`tensor_cast.unpermute_tokens.default`|1|7.508|—|58.69|

## 20 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.qsa_sparse_attention.default`|1|1492.534|79.65|0.93|
|`tensor_cast.fp8_linear.default`|8|138.659|56.92|15.80|
|`tensor_cast.grouped_matmul_fp8_swiglu.default`|1|138.429|31.41|77.11|
|`tensor_cast.grouped_matmul_fp8.default`|1|74.072|29.35|74.60|
|`tensor_cast.all_to_all.default`|2|71.884|—|13.12|
|`aten.mul.Tensor`|13|42.963|—|31.59|
|`tensor_cast.qsa_indexer.default`|1|38.790|12.96|69.69|
|`tensor_cast.dynamic_quantize_symmetric.default`|10|31.217|—|28.75|
|`prims.convert_element_type.default`|8|20.792|—|18.44|
|`aten.add.Tensor`|6|19.443|—|30.63|
|`aten.mm.default`|2|18.568|36.92|10.85|
|`tensor_cast.grouped_rmsnorm.default`|2|17.222|—|61.42|
|`aten.div.Tensor`|6|12.364|—|2.36|
|`aten.cat.default`|2|10.312|—|48.97|
|`aten.sigmoid.default`|4|9.323|—|11.35|

## 21 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.fp8_linear.default`|8|150.441|58.73|16.09|
|`tensor_cast.grouped_matmul_fp8_swiglu.default`|1|138.429|31.41|77.11|
|`tensor_cast.linear_attn_chunk_gated_delta_rule.default`|1|75.566|29.70|22.66|
|`tensor_cast.grouped_matmul_fp8.default`|1|74.072|29.35|74.60|
|`tensor_cast.all_to_all.default`|2|71.884|—|13.12|
|`tensor_cast.dynamic_quantize_symmetric.default`|10|31.217|—|28.75|
|`aten.mul.Tensor`|6|20.810|—|33.87|
|`tensor_cast.grouped_rmsnorm.default`|2|17.222|—|61.42|
|`aten.add.Tensor`|3|13.430|—|44.26|
|`aten.div.Tensor`|6|12.364|—|2.36|
|`aten.sum.dim_IntList`|3|9.140|—|27.48|
|`tensor_cast.hc_gated_stream_mean.default`|2|8.954|—|44.26|
|`aten.mm.default`|1|8.808|34.59|10.44|
|`aten.cat.default`|1|8.285|—|60.69|
|`tensor_cast.unpermute_tokens.default`|1|7.508|—|58.69|

## 22 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.fp8_linear.default`|8|150.441|58.73|16.09|
|`tensor_cast.grouped_matmul_fp8_swiglu.default`|1|138.429|31.41|77.11|
|`tensor_cast.linear_attn_chunk_gated_delta_rule.default`|1|75.566|29.70|22.66|
|`tensor_cast.grouped_matmul_fp8.default`|1|74.072|29.35|74.60|
|`tensor_cast.all_to_all.default`|2|71.884|—|13.12|
|`tensor_cast.dynamic_quantize_symmetric.default`|10|31.217|—|28.75|
|`aten.mul.Tensor`|6|20.810|—|33.87|
|`tensor_cast.grouped_rmsnorm.default`|2|17.222|—|61.42|
|`aten.add.Tensor`|3|13.430|—|44.26|
|`aten.div.Tensor`|6|12.364|—|2.36|
|`aten.sum.dim_IntList`|3|9.140|—|27.48|
|`tensor_cast.hc_gated_stream_mean.default`|2|8.954|—|44.26|
|`aten.mm.default`|1|8.808|34.59|10.44|
|`aten.cat.default`|1|8.285|—|60.69|
|`tensor_cast.unpermute_tokens.default`|1|7.508|—|58.69|

## 23 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.fp8_linear.default`|8|150.441|58.73|16.09|
|`tensor_cast.grouped_matmul_fp8_swiglu.default`|1|138.429|31.41|77.11|
|`tensor_cast.linear_attn_chunk_gated_delta_rule.default`|1|75.566|29.70|22.66|
|`tensor_cast.grouped_matmul_fp8.default`|1|74.072|29.35|74.60|
|`tensor_cast.all_to_all.default`|2|71.884|—|13.12|
|`tensor_cast.dynamic_quantize_symmetric.default`|10|31.217|—|28.75|
|`aten.mul.Tensor`|6|20.810|—|33.87|
|`tensor_cast.grouped_rmsnorm.default`|2|17.222|—|61.42|
|`aten.add.Tensor`|3|13.430|—|44.26|
|`aten.div.Tensor`|6|12.364|—|2.36|
|`aten.sum.dim_IntList`|3|9.140|—|27.48|
|`tensor_cast.hc_gated_stream_mean.default`|2|8.954|—|44.26|
|`aten.mm.default`|1|8.808|34.59|10.44|
|`aten.cat.default`|1|8.285|—|60.69|
|`tensor_cast.unpermute_tokens.default`|1|7.508|—|58.69|

## 24 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.qsa_sparse_attention.default`|1|1492.534|79.65|0.93|
|`tensor_cast.fp8_linear.default`|8|138.659|56.92|15.80|
|`tensor_cast.grouped_matmul_fp8_swiglu.default`|1|138.429|31.41|77.11|
|`tensor_cast.grouped_matmul_fp8.default`|1|74.072|29.35|74.60|
|`tensor_cast.all_to_all.default`|2|71.884|—|13.12|
|`aten.mul.Tensor`|13|42.963|—|31.59|
|`tensor_cast.qsa_indexer.default`|1|38.790|12.96|69.69|
|`tensor_cast.dynamic_quantize_symmetric.default`|10|31.217|—|28.75|
|`prims.convert_element_type.default`|8|20.792|—|18.44|
|`aten.add.Tensor`|6|19.443|—|30.63|
|`aten.mm.default`|2|18.568|36.92|10.85|
|`tensor_cast.grouped_rmsnorm.default`|2|17.222|—|61.42|
|`aten.div.Tensor`|6|12.364|—|2.36|
|`aten.cat.default`|2|10.312|—|48.97|
|`aten.sigmoid.default`|4|9.323|—|11.35|

## 25 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.fp8_linear.default`|8|150.441|58.73|16.09|
|`tensor_cast.grouped_matmul_fp8_swiglu.default`|1|138.429|31.41|77.11|
|`tensor_cast.linear_attn_chunk_gated_delta_rule.default`|1|75.566|29.70|22.66|
|`tensor_cast.grouped_matmul_fp8.default`|1|74.072|29.35|74.60|
|`tensor_cast.all_to_all.default`|2|71.884|—|13.12|
|`tensor_cast.dynamic_quantize_symmetric.default`|10|31.217|—|28.75|
|`aten.mul.Tensor`|6|20.810|—|33.87|
|`tensor_cast.grouped_rmsnorm.default`|2|17.222|—|61.42|
|`aten.add.Tensor`|3|13.430|—|44.26|
|`aten.div.Tensor`|6|12.364|—|2.36|
|`aten.sum.dim_IntList`|3|9.140|—|27.48|
|`tensor_cast.hc_gated_stream_mean.default`|2|8.954|—|44.26|
|`aten.mm.default`|1|8.808|34.59|10.44|
|`aten.cat.default`|1|8.285|—|60.69|
|`tensor_cast.unpermute_tokens.default`|1|7.508|—|58.69|

## 26 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.fp8_linear.default`|8|150.441|58.73|16.09|
|`tensor_cast.grouped_matmul_fp8_swiglu.default`|1|138.429|31.41|77.11|
|`tensor_cast.linear_attn_chunk_gated_delta_rule.default`|1|75.566|29.70|22.66|
|`tensor_cast.grouped_matmul_fp8.default`|1|74.072|29.35|74.60|
|`tensor_cast.all_to_all.default`|2|71.884|—|13.12|
|`tensor_cast.dynamic_quantize_symmetric.default`|10|31.217|—|28.75|
|`aten.mul.Tensor`|6|20.810|—|33.87|
|`tensor_cast.grouped_rmsnorm.default`|2|17.222|—|61.42|
|`aten.add.Tensor`|3|13.430|—|44.26|
|`aten.div.Tensor`|6|12.364|—|2.36|
|`aten.sum.dim_IntList`|3|9.140|—|27.48|
|`tensor_cast.hc_gated_stream_mean.default`|2|8.954|—|44.26|
|`aten.mm.default`|1|8.808|34.59|10.44|
|`aten.cat.default`|1|8.285|—|60.69|
|`tensor_cast.unpermute_tokens.default`|1|7.508|—|58.69|

## 27 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.fp8_linear.default`|8|150.441|58.73|16.09|
|`tensor_cast.grouped_matmul_fp8_swiglu.default`|1|138.429|31.41|77.11|
|`tensor_cast.linear_attn_chunk_gated_delta_rule.default`|1|75.566|29.70|22.66|
|`tensor_cast.grouped_matmul_fp8.default`|1|74.072|29.35|74.60|
|`tensor_cast.all_to_all.default`|2|71.884|—|13.12|
|`tensor_cast.dynamic_quantize_symmetric.default`|10|31.217|—|28.75|
|`aten.mul.Tensor`|6|20.810|—|33.87|
|`tensor_cast.grouped_rmsnorm.default`|2|17.222|—|61.42|
|`aten.add.Tensor`|3|13.430|—|44.26|
|`aten.div.Tensor`|6|12.364|—|2.36|
|`aten.sum.dim_IntList`|3|9.140|—|27.48|
|`tensor_cast.hc_gated_stream_mean.default`|2|8.954|—|44.26|
|`aten.mm.default`|1|8.808|34.59|10.44|
|`aten.cat.default`|1|8.285|—|60.69|
|`tensor_cast.unpermute_tokens.default`|1|7.508|—|58.69|

## 28 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.qsa_sparse_attention.default`|1|1492.534|79.65|0.93|
|`tensor_cast.fp8_linear.default`|8|138.659|56.92|15.80|
|`tensor_cast.grouped_matmul_fp8_swiglu.default`|1|138.429|31.41|77.11|
|`tensor_cast.grouped_matmul_fp8.default`|1|74.072|29.35|74.60|
|`tensor_cast.all_to_all.default`|2|71.884|—|13.12|
|`aten.mul.Tensor`|13|42.963|—|31.59|
|`tensor_cast.qsa_indexer.default`|1|38.790|12.96|69.69|
|`tensor_cast.dynamic_quantize_symmetric.default`|10|31.217|—|28.75|
|`prims.convert_element_type.default`|8|20.792|—|18.44|
|`aten.add.Tensor`|6|19.443|—|30.63|
|`aten.mm.default`|2|18.568|36.92|10.85|
|`tensor_cast.grouped_rmsnorm.default`|2|17.222|—|61.42|
|`aten.div.Tensor`|6|12.364|—|2.36|
|`aten.cat.default`|2|10.312|—|48.97|
|`aten.sigmoid.default`|4|9.323|—|11.35|

## 29 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.fp8_linear.default`|8|150.441|58.73|16.09|
|`tensor_cast.grouped_matmul_fp8_swiglu.default`|1|138.429|31.41|77.11|
|`tensor_cast.linear_attn_chunk_gated_delta_rule.default`|1|75.566|29.70|22.66|
|`tensor_cast.grouped_matmul_fp8.default`|1|74.072|29.35|74.60|
|`tensor_cast.all_to_all.default`|2|71.884|—|13.12|
|`tensor_cast.dynamic_quantize_symmetric.default`|10|31.217|—|28.75|
|`aten.mul.Tensor`|6|20.810|—|33.87|
|`tensor_cast.grouped_rmsnorm.default`|2|17.222|—|61.42|
|`aten.add.Tensor`|3|13.430|—|44.26|
|`aten.div.Tensor`|6|12.364|—|2.36|
|`aten.sum.dim_IntList`|3|9.140|—|27.48|
|`tensor_cast.hc_gated_stream_mean.default`|2|8.954|—|44.26|
|`aten.mm.default`|1|8.808|34.59|10.44|
|`aten.cat.default`|1|8.285|—|60.69|
|`tensor_cast.unpermute_tokens.default`|1|7.508|—|58.69|

## 30 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.fp8_linear.default`|8|150.441|58.73|16.09|
|`tensor_cast.grouped_matmul_fp8_swiglu.default`|1|138.429|31.41|77.11|
|`tensor_cast.linear_attn_chunk_gated_delta_rule.default`|1|75.566|29.70|22.66|
|`tensor_cast.grouped_matmul_fp8.default`|1|74.072|29.35|74.60|
|`tensor_cast.all_to_all.default`|2|71.884|—|13.12|
|`tensor_cast.dynamic_quantize_symmetric.default`|10|31.217|—|28.75|
|`aten.mul.Tensor`|6|20.810|—|33.87|
|`tensor_cast.grouped_rmsnorm.default`|2|17.222|—|61.42|
|`aten.add.Tensor`|3|13.430|—|44.26|
|`aten.div.Tensor`|6|12.364|—|2.36|
|`aten.sum.dim_IntList`|3|9.140|—|27.48|
|`tensor_cast.hc_gated_stream_mean.default`|2|8.954|—|44.26|
|`aten.mm.default`|1|8.808|34.59|10.44|
|`aten.cat.default`|1|8.285|—|60.69|
|`tensor_cast.unpermute_tokens.default`|1|7.508|—|58.69|

## 31 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.fp8_linear.default`|8|150.441|58.73|16.09|
|`tensor_cast.grouped_matmul_fp8_swiglu.default`|1|138.429|31.41|77.11|
|`tensor_cast.linear_attn_chunk_gated_delta_rule.default`|1|75.566|29.70|22.66|
|`tensor_cast.grouped_matmul_fp8.default`|1|74.072|29.35|74.60|
|`tensor_cast.all_to_all.default`|2|71.884|—|13.12|
|`tensor_cast.dynamic_quantize_symmetric.default`|10|31.217|—|28.75|
|`aten.mul.Tensor`|6|20.810|—|33.87|
|`tensor_cast.grouped_rmsnorm.default`|2|17.222|—|61.42|
|`aten.add.Tensor`|3|13.430|—|44.26|
|`aten.div.Tensor`|6|12.364|—|2.36|
|`aten.sum.dim_IntList`|3|9.140|—|27.48|
|`tensor_cast.hc_gated_stream_mean.default`|2|8.954|—|44.26|
|`aten.mm.default`|1|8.808|34.59|10.44|
|`aten.cat.default`|1|8.285|—|60.69|
|`tensor_cast.unpermute_tokens.default`|1|7.508|—|58.69|

## 32 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.qsa_sparse_attention.default`|1|1492.534|79.65|0.93|
|`tensor_cast.fp8_linear.default`|8|138.659|56.92|15.80|
|`tensor_cast.grouped_matmul_fp8_swiglu.default`|1|138.429|31.41|77.11|
|`tensor_cast.grouped_matmul_fp8.default`|1|74.072|29.35|74.60|
|`tensor_cast.all_to_all.default`|2|71.884|—|13.12|
|`aten.mul.Tensor`|13|42.963|—|31.59|
|`tensor_cast.qsa_indexer.default`|1|38.790|12.96|69.69|
|`tensor_cast.dynamic_quantize_symmetric.default`|10|31.217|—|28.75|
|`prims.convert_element_type.default`|8|20.792|—|18.44|
|`aten.add.Tensor`|6|19.443|—|30.63|
|`aten.mm.default`|2|18.568|36.92|10.85|
|`tensor_cast.grouped_rmsnorm.default`|2|17.222|—|61.42|
|`aten.div.Tensor`|6|12.364|—|2.36|
|`aten.cat.default`|2|10.312|—|48.97|
|`aten.sigmoid.default`|4|9.323|—|11.35|

## 33 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.fp8_linear.default`|8|150.441|58.73|16.09|
|`tensor_cast.grouped_matmul_fp8_swiglu.default`|1|138.429|31.41|77.11|
|`tensor_cast.linear_attn_chunk_gated_delta_rule.default`|1|75.566|29.70|22.66|
|`tensor_cast.grouped_matmul_fp8.default`|1|74.072|29.35|74.60|
|`tensor_cast.all_to_all.default`|2|71.884|—|13.12|
|`tensor_cast.dynamic_quantize_symmetric.default`|10|31.217|—|28.75|
|`aten.mul.Tensor`|6|20.810|—|33.87|
|`tensor_cast.grouped_rmsnorm.default`|2|17.222|—|61.42|
|`aten.add.Tensor`|3|13.430|—|44.26|
|`aten.div.Tensor`|6|12.364|—|2.36|
|`aten.sum.dim_IntList`|3|9.140|—|27.48|
|`tensor_cast.hc_gated_stream_mean.default`|2|8.954|—|44.26|
|`aten.mm.default`|1|8.808|34.59|10.44|
|`aten.cat.default`|1|8.285|—|60.69|
|`tensor_cast.unpermute_tokens.default`|1|7.508|—|58.69|

## 34 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.fp8_linear.default`|8|150.441|58.73|16.09|
|`tensor_cast.grouped_matmul_fp8_swiglu.default`|1|138.429|31.41|77.11|
|`tensor_cast.linear_attn_chunk_gated_delta_rule.default`|1|75.566|29.70|22.66|
|`tensor_cast.grouped_matmul_fp8.default`|1|74.072|29.35|74.60|
|`tensor_cast.all_to_all.default`|2|71.884|—|13.12|
|`tensor_cast.dynamic_quantize_symmetric.default`|10|31.217|—|28.75|
|`aten.mul.Tensor`|6|20.810|—|33.87|
|`tensor_cast.grouped_rmsnorm.default`|2|17.222|—|61.42|
|`aten.add.Tensor`|3|13.430|—|44.26|
|`aten.div.Tensor`|6|12.364|—|2.36|
|`aten.sum.dim_IntList`|3|9.140|—|27.48|
|`tensor_cast.hc_gated_stream_mean.default`|2|8.954|—|44.26|
|`aten.mm.default`|1|8.808|34.59|10.44|
|`aten.cat.default`|1|8.285|—|60.69|
|`tensor_cast.unpermute_tokens.default`|1|7.508|—|58.69|

## 35 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.fp8_linear.default`|8|150.441|58.73|16.09|
|`tensor_cast.grouped_matmul_fp8_swiglu.default`|1|138.429|31.41|77.11|
|`tensor_cast.linear_attn_chunk_gated_delta_rule.default`|1|75.566|29.70|22.66|
|`tensor_cast.grouped_matmul_fp8.default`|1|74.072|29.35|74.60|
|`tensor_cast.all_to_all.default`|2|71.884|—|13.12|
|`tensor_cast.dynamic_quantize_symmetric.default`|10|31.217|—|28.75|
|`aten.mul.Tensor`|6|20.810|—|33.87|
|`tensor_cast.grouped_rmsnorm.default`|2|17.222|—|61.42|
|`aten.add.Tensor`|3|13.430|—|44.26|
|`aten.div.Tensor`|6|12.364|—|2.36|
|`aten.sum.dim_IntList`|3|9.140|—|27.48|
|`tensor_cast.hc_gated_stream_mean.default`|2|8.954|—|44.26|
|`aten.mm.default`|1|8.808|34.59|10.44|
|`aten.cat.default`|1|8.285|—|60.69|
|`tensor_cast.unpermute_tokens.default`|1|7.508|—|58.69|

## 36 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.qsa_sparse_attention.default`|1|1492.534|79.65|0.93|
|`tensor_cast.fp8_linear.default`|8|138.659|56.92|15.80|
|`tensor_cast.grouped_matmul_fp8_swiglu.default`|1|138.429|31.41|77.11|
|`tensor_cast.grouped_matmul_fp8.default`|1|74.072|29.35|74.60|
|`tensor_cast.all_to_all.default`|2|71.884|—|13.12|
|`aten.mul.Tensor`|13|42.963|—|31.59|
|`tensor_cast.qsa_indexer.default`|1|38.790|12.96|69.69|
|`tensor_cast.dynamic_quantize_symmetric.default`|10|31.217|—|28.75|
|`prims.convert_element_type.default`|8|20.792|—|18.44|
|`aten.add.Tensor`|6|19.443|—|30.63|
|`aten.mm.default`|2|18.568|36.92|10.85|
|`tensor_cast.grouped_rmsnorm.default`|2|17.222|—|61.42|
|`aten.div.Tensor`|6|12.364|—|2.36|
|`aten.cat.default`|2|10.312|—|48.97|
|`aten.sigmoid.default`|4|9.323|—|11.35|

## 37 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.fp8_linear.default`|8|150.441|58.73|16.09|
|`tensor_cast.grouped_matmul_fp8_swiglu.default`|1|138.429|31.41|77.11|
|`tensor_cast.linear_attn_chunk_gated_delta_rule.default`|1|75.566|29.70|22.66|
|`tensor_cast.grouped_matmul_fp8.default`|1|74.072|29.35|74.60|
|`tensor_cast.all_to_all.default`|2|71.884|—|13.12|
|`tensor_cast.dynamic_quantize_symmetric.default`|10|31.217|—|28.75|
|`aten.mul.Tensor`|6|20.810|—|33.87|
|`tensor_cast.grouped_rmsnorm.default`|2|17.222|—|61.42|
|`aten.add.Tensor`|3|13.430|—|44.26|
|`aten.div.Tensor`|6|12.364|—|2.36|
|`aten.sum.dim_IntList`|3|9.140|—|27.48|
|`tensor_cast.hc_gated_stream_mean.default`|2|8.954|—|44.26|
|`aten.mm.default`|1|8.808|34.59|10.44|
|`aten.cat.default`|1|8.285|—|60.69|
|`tensor_cast.unpermute_tokens.default`|1|7.508|—|58.69|

## 38 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.fp8_linear.default`|8|150.441|58.73|16.09|
|`tensor_cast.grouped_matmul_fp8_swiglu.default`|1|138.429|31.41|77.11|
|`tensor_cast.linear_attn_chunk_gated_delta_rule.default`|1|75.566|29.70|22.66|
|`tensor_cast.grouped_matmul_fp8.default`|1|74.072|29.35|74.60|
|`tensor_cast.all_to_all.default`|2|71.884|—|13.12|
|`tensor_cast.dynamic_quantize_symmetric.default`|10|31.217|—|28.75|
|`aten.mul.Tensor`|6|20.810|—|33.87|
|`tensor_cast.grouped_rmsnorm.default`|2|17.222|—|61.42|
|`aten.add.Tensor`|3|13.430|—|44.26|
|`aten.div.Tensor`|6|12.364|—|2.36|
|`aten.sum.dim_IntList`|3|9.140|—|27.48|
|`tensor_cast.hc_gated_stream_mean.default`|2|8.954|—|44.26|
|`aten.mm.default`|1|8.808|34.59|10.44|
|`aten.cat.default`|1|8.285|—|60.69|
|`tensor_cast.unpermute_tokens.default`|1|7.508|—|58.69|

## 39 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.fp8_linear.default`|8|150.441|58.73|16.09|
|`tensor_cast.grouped_matmul_fp8_swiglu.default`|1|138.429|31.41|77.11|
|`tensor_cast.linear_attn_chunk_gated_delta_rule.default`|1|75.566|29.70|22.66|
|`tensor_cast.grouped_matmul_fp8.default`|1|74.072|29.35|74.60|
|`tensor_cast.all_to_all.default`|2|71.884|—|13.12|
|`tensor_cast.dynamic_quantize_symmetric.default`|10|31.217|—|28.75|
|`aten.mul.Tensor`|6|20.810|—|33.87|
|`tensor_cast.grouped_rmsnorm.default`|2|17.222|—|61.42|
|`aten.add.Tensor`|3|13.430|—|44.26|
|`aten.div.Tensor`|6|12.364|—|2.36|
|`aten.sum.dim_IntList`|3|9.140|—|27.48|
|`tensor_cast.hc_gated_stream_mean.default`|2|8.954|—|44.26|
|`aten.mm.default`|1|8.808|34.59|10.44|
|`aten.cat.default`|1|8.285|—|60.69|
|`tensor_cast.unpermute_tokens.default`|1|7.508|—|58.69|

## 40 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.qsa_sparse_attention.default`|1|1492.534|79.65|0.93|
|`tensor_cast.fp8_linear.default`|8|138.659|56.92|15.80|
|`tensor_cast.grouped_matmul_fp8_swiglu.default`|1|138.429|31.41|77.11|
|`tensor_cast.grouped_matmul_fp8.default`|1|74.072|29.35|74.60|
|`tensor_cast.all_to_all.default`|2|71.884|—|13.12|
|`aten.mul.Tensor`|13|42.963|—|31.59|
|`tensor_cast.qsa_indexer.default`|1|38.790|12.96|69.69|
|`tensor_cast.dynamic_quantize_symmetric.default`|10|31.217|—|28.75|
|`prims.convert_element_type.default`|8|20.792|—|18.44|
|`aten.add.Tensor`|6|19.443|—|30.63|
|`aten.mm.default`|2|18.568|36.92|10.85|
|`tensor_cast.grouped_rmsnorm.default`|2|17.222|—|61.42|
|`aten.div.Tensor`|6|12.364|—|2.36|
|`aten.cat.default`|2|10.312|—|48.97|
|`aten.sigmoid.default`|4|9.323|—|11.35|

## 41 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.fp8_linear.default`|8|150.441|58.73|16.09|
|`tensor_cast.grouped_matmul_fp8_swiglu.default`|1|138.429|31.41|77.11|
|`tensor_cast.linear_attn_chunk_gated_delta_rule.default`|1|75.566|29.70|22.66|
|`tensor_cast.grouped_matmul_fp8.default`|1|74.072|29.35|74.60|
|`tensor_cast.all_to_all.default`|2|71.884|—|13.12|
|`tensor_cast.dynamic_quantize_symmetric.default`|10|31.217|—|28.75|
|`aten.mul.Tensor`|6|20.810|—|33.87|
|`tensor_cast.grouped_rmsnorm.default`|2|17.222|—|61.42|
|`aten.add.Tensor`|3|13.430|—|44.26|
|`aten.div.Tensor`|6|12.364|—|2.36|
|`aten.sum.dim_IntList`|3|9.140|—|27.48|
|`tensor_cast.hc_gated_stream_mean.default`|2|8.954|—|44.26|
|`aten.mm.default`|1|8.808|34.59|10.44|
|`aten.cat.default`|1|8.285|—|60.69|
|`tensor_cast.unpermute_tokens.default`|1|7.508|—|58.69|

## 42 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.fp8_linear.default`|8|150.441|58.73|16.09|
|`tensor_cast.grouped_matmul_fp8_swiglu.default`|1|138.429|31.41|77.11|
|`tensor_cast.linear_attn_chunk_gated_delta_rule.default`|1|75.566|29.70|22.66|
|`tensor_cast.grouped_matmul_fp8.default`|1|74.072|29.35|74.60|
|`tensor_cast.all_to_all.default`|2|71.884|—|13.12|
|`tensor_cast.dynamic_quantize_symmetric.default`|10|31.217|—|28.75|
|`aten.mul.Tensor`|6|20.810|—|33.87|
|`tensor_cast.grouped_rmsnorm.default`|2|17.222|—|61.42|
|`aten.add.Tensor`|3|13.430|—|44.26|
|`aten.div.Tensor`|6|12.364|—|2.36|
|`aten.sum.dim_IntList`|3|9.140|—|27.48|
|`tensor_cast.hc_gated_stream_mean.default`|2|8.954|—|44.26|
|`aten.mm.default`|1|8.808|34.59|10.44|
|`aten.cat.default`|1|8.285|—|60.69|
|`tensor_cast.unpermute_tokens.default`|1|7.508|—|58.69|

## 43 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.fp8_linear.default`|8|150.441|58.73|16.09|
|`tensor_cast.grouped_matmul_fp8_swiglu.default`|1|138.429|31.41|77.11|
|`tensor_cast.linear_attn_chunk_gated_delta_rule.default`|1|75.566|29.70|22.66|
|`tensor_cast.grouped_matmul_fp8.default`|1|74.072|29.35|74.60|
|`tensor_cast.all_to_all.default`|2|71.884|—|13.12|
|`tensor_cast.dynamic_quantize_symmetric.default`|10|31.217|—|28.75|
|`aten.mul.Tensor`|6|20.810|—|33.87|
|`tensor_cast.grouped_rmsnorm.default`|2|17.222|—|61.42|
|`aten.add.Tensor`|3|13.430|—|44.26|
|`aten.div.Tensor`|6|12.364|—|2.36|
|`aten.sum.dim_IntList`|3|9.140|—|27.48|
|`tensor_cast.hc_gated_stream_mean.default`|2|8.954|—|44.26|
|`aten.mm.default`|1|8.808|34.59|10.44|
|`aten.cat.default`|1|8.285|—|60.69|
|`tensor_cast.unpermute_tokens.default`|1|7.508|—|58.69|

## 44 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.qsa_sparse_attention.default`|1|1492.534|79.65|0.93|
|`tensor_cast.fp8_linear.default`|8|138.659|56.92|15.80|
|`tensor_cast.grouped_matmul_fp8_swiglu.default`|1|138.429|31.41|77.11|
|`tensor_cast.grouped_matmul_fp8.default`|1|74.072|29.35|74.60|
|`tensor_cast.all_to_all.default`|2|71.884|—|13.12|
|`aten.mul.Tensor`|13|42.963|—|31.59|
|`tensor_cast.qsa_indexer.default`|1|38.790|12.96|69.69|
|`tensor_cast.dynamic_quantize_symmetric.default`|10|31.217|—|28.75|
|`prims.convert_element_type.default`|8|20.792|—|18.44|
|`aten.add.Tensor`|6|19.443|—|30.63|
|`aten.mm.default`|2|18.568|36.92|10.85|
|`tensor_cast.grouped_rmsnorm.default`|2|17.222|—|61.42|
|`aten.div.Tensor`|6|12.364|—|2.36|
|`aten.cat.default`|2|10.312|—|48.97|
|`aten.sigmoid.default`|4|9.323|—|11.35|

## 45 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.fp8_linear.default`|8|150.441|58.73|16.09|
|`tensor_cast.grouped_matmul_fp8_swiglu.default`|1|138.429|31.41|77.11|
|`tensor_cast.linear_attn_chunk_gated_delta_rule.default`|1|75.566|29.70|22.66|
|`tensor_cast.grouped_matmul_fp8.default`|1|74.072|29.35|74.60|
|`tensor_cast.all_to_all.default`|2|71.884|—|13.12|
|`tensor_cast.dynamic_quantize_symmetric.default`|10|31.217|—|28.75|
|`aten.mul.Tensor`|6|20.810|—|33.87|
|`tensor_cast.grouped_rmsnorm.default`|2|17.222|—|61.42|
|`aten.add.Tensor`|3|13.430|—|44.26|
|`aten.div.Tensor`|6|12.364|—|2.36|
|`aten.sum.dim_IntList`|3|9.140|—|27.48|
|`tensor_cast.hc_gated_stream_mean.default`|2|8.954|—|44.26|
|`aten.mm.default`|1|8.808|34.59|10.44|
|`aten.cat.default`|1|8.285|—|60.69|
|`tensor_cast.unpermute_tokens.default`|1|7.508|—|58.69|

## 46 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.fp8_linear.default`|8|150.441|58.73|16.09|
|`tensor_cast.grouped_matmul_fp8_swiglu.default`|1|138.429|31.41|77.11|
|`tensor_cast.linear_attn_chunk_gated_delta_rule.default`|1|75.566|29.70|22.66|
|`tensor_cast.grouped_matmul_fp8.default`|1|74.072|29.35|74.60|
|`tensor_cast.all_to_all.default`|2|71.884|—|13.12|
|`tensor_cast.dynamic_quantize_symmetric.default`|10|31.217|—|28.75|
|`aten.mul.Tensor`|6|20.810|—|33.87|
|`tensor_cast.grouped_rmsnorm.default`|2|17.222|—|61.42|
|`aten.add.Tensor`|3|13.430|—|44.26|
|`aten.div.Tensor`|6|12.364|—|2.36|
|`aten.sum.dim_IntList`|3|9.140|—|27.48|
|`tensor_cast.hc_gated_stream_mean.default`|2|8.954|—|44.26|
|`aten.mm.default`|1|8.808|34.59|10.44|
|`aten.cat.default`|1|8.285|—|60.69|
|`tensor_cast.unpermute_tokens.default`|1|7.508|—|58.69|

## 47 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.fp8_linear.default`|8|150.441|58.73|16.09|
|`tensor_cast.grouped_matmul_fp8_swiglu.default`|1|138.429|31.41|77.11|
|`tensor_cast.linear_attn_chunk_gated_delta_rule.default`|1|75.566|29.70|22.66|
|`tensor_cast.grouped_matmul_fp8.default`|1|74.072|29.35|74.60|
|`tensor_cast.all_to_all.default`|2|71.884|—|13.12|
|`tensor_cast.dynamic_quantize_symmetric.default`|10|31.217|—|28.75|
|`aten.mul.Tensor`|6|20.810|—|33.87|
|`tensor_cast.grouped_rmsnorm.default`|2|17.222|—|61.42|
|`aten.add.Tensor`|3|13.430|—|44.26|
|`aten.div.Tensor`|6|12.364|—|2.36|
|`aten.sum.dim_IntList`|3|9.140|—|27.48|
|`tensor_cast.hc_gated_stream_mean.default`|2|8.954|—|44.26|
|`aten.mm.default`|1|8.808|34.59|10.44|
|`aten.cat.default`|1|8.285|—|60.69|
|`tensor_cast.unpermute_tokens.default`|1|7.508|—|58.69|

## 48 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.qsa_sparse_attention.default`|1|1492.534|79.65|0.93|
|`tensor_cast.fp8_linear.default`|8|138.659|56.92|15.80|
|`tensor_cast.grouped_matmul_fp8_swiglu.default`|1|138.429|31.41|77.11|
|`tensor_cast.grouped_matmul_fp8.default`|1|74.072|29.35|74.60|
|`tensor_cast.all_to_all.default`|2|71.884|—|13.12|
|`aten.mul.Tensor`|13|42.963|—|31.59|
|`tensor_cast.qsa_indexer.default`|1|38.790|12.96|69.69|
|`tensor_cast.dynamic_quantize_symmetric.default`|10|31.217|—|28.75|
|`prims.convert_element_type.default`|8|20.792|—|18.44|
|`aten.add.Tensor`|6|19.443|—|30.63|
|`aten.mm.default`|2|18.568|36.92|10.85|
|`tensor_cast.grouped_rmsnorm.default`|2|17.222|—|61.42|
|`aten.div.Tensor`|6|12.364|—|2.36|
|`aten.cat.default`|2|10.312|—|48.97|
|`aten.sigmoid.default`|4|9.323|—|11.35|

## 输出及 MTP 尾段 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.qsa_sparse_attention.default`|3|4477.603|79.65|0.93|
|`aten.mm.default`|12|3336.933|78.56|39.57|
|`tensor_cast.fp8_linear.default`|33|546.661|55.85|15.71|
|`tensor_cast.grouped_matmul_fp8_swiglu.default`|3|415.287|31.41|77.11|
|`tensor_cast.grouped_matmul_fp8.default`|3|222.215|29.35|74.60|
|`tensor_cast.all_to_all.default`|6|215.653|—|13.12|
|`aten.mul.Tensor`|41|132.945|—|30.66|
|`tensor_cast.dynamic_quantize_symmetric.default`|39|119.237|—|27.67|
|`tensor_cast.qsa_indexer.default`|3|116.369|12.96|69.69|
|`tensor_cast.grouped_rmsnorm.default`|10|86.112|—|61.42|
|`prims.convert_element_type.default`|27|68.418|—|16.86|
|`aten.add.Tensor`|18|58.330|—|30.63|
|`aten.argmax.default`|5|56.716|—|65.89|
|`aten.div.Tensor`|22|45.368|—|2.41|
|`tensor_cast.hc_gated_stream_mean.default`|10|44.768|—|44.26|
