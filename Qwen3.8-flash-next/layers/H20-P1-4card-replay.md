# H20-P1-4card-replay

归档成员 `auditP/210/H20/ops.gz`。单步模型时长 1575.9258 ms。

|段|类型|事件范围 [起,止)|累计 ms|MFU %|MBU %|
|---|---|---|---:|---:|---:|
|输入准备|—|0,11|0.2139|—|77.01|
|1|GDN|11,395|38.9361|50.63|29.04|
|2|GDN|395,761|31.2165|51.53|27.73|
|3|GDN|761,1127|31.2165|51.53|27.73|
|4|QSA|1127,1549|36.7549|52.59|24.35|
|5|GDN|1549,1915|31.2165|51.53|27.73|
|6|GDN|1915,2281|31.2165|51.53|27.73|
|7|GDN|2281,2647|31.2165|51.53|27.73|
|8|QSA|2647,3069|36.7549|52.59|24.35|
|9|GDN|3069,3435|31.2165|51.53|27.73|
|10|GDN|3435,3801|31.2165|51.53|27.73|
|11|GDN|3801,4167|31.2165|51.53|27.73|
|12|QSA|4167,4589|36.7549|52.59|24.35|
|13|GDN|4589,4955|31.2165|51.53|27.73|
|14|GDN|4955,5321|31.2165|51.53|27.73|
|15|GDN|5321,5687|31.2165|51.53|27.73|
|16|QSA|5687,6109|36.7549|52.59|24.35|
|17|GDN|6109,6475|31.2165|51.53|27.73|
|18|GDN|6475,6841|31.2165|51.53|27.73|
|19|GDN|6841,7207|31.2165|51.53|27.73|
|20|QSA|7207,7629|36.7549|52.59|24.35|
|21|GDN|7629,7995|31.2165|51.53|27.73|
|22|GDN|7995,8361|31.2165|51.53|27.73|
|23|GDN|8361,8727|31.2165|51.53|27.73|
|24|QSA|8727,9149|36.7549|52.59|24.35|
|25|GDN|9149,9515|31.2165|51.53|27.73|
|26|GDN|9515,9881|31.2165|51.53|27.73|
|27|GDN|9881,10247|31.2165|51.53|27.73|
|28|QSA|10247,10669|36.7549|52.59|24.35|
|29|GDN|10669,11035|31.2165|51.53|27.73|
|30|GDN|11035,11401|31.2165|51.53|27.73|
|31|GDN|11401,11767|31.2165|51.53|27.73|
|32|QSA|11767,12189|36.7549|52.59|24.35|
|33|GDN|12189,12555|31.2165|51.53|27.73|
|34|GDN|12555,12921|31.2165|51.53|27.73|
|35|GDN|12921,13287|31.2165|51.53|27.73|
|36|QSA|13287,13709|36.7549|52.59|24.35|
|37|GDN|13709,14075|31.2165|51.53|27.73|
|38|GDN|14075,14441|31.2165|51.53|27.73|
|39|GDN|14441,14807|31.2165|51.53|27.73|
|40|QSA|14807,15229|36.7549|52.59|24.35|
|41|GDN|15229,15595|31.2165|51.53|27.73|
|42|GDN|15595,15961|31.2165|51.53|27.73|
|43|GDN|15961,16327|31.2165|51.53|27.73|
|44|QSA|16327,16749|36.7549|52.59|24.35|
|45|GDN|16749,17115|31.2165|51.53|27.73|
|46|GDN|17115,17481|31.2165|51.53|27.73|
|47|GDN|17481,17847|31.2165|51.53|27.73|
|48|QSA|17847,18269|36.7549|52.59|24.35|
|输出及 MTP 尾段|—|18269,18285|3.1406|46.47|38.78|

## 全模型 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.fp8_linear.default`|385|497958.128|79.69|4.92|
|`tensor_cast.grouped_matmul_fp8_swiglu.default`|48|219873.506|79.55|5.74|
|`tensor_cast.all_to_all.default`|96|193752.942|—|20.83|
|`tensor_cast.grouped_matmul_fp8.default`|48|109554.048|79.82|12.68|
|`tensor_cast.linear_attn_chunk_gated_delta_rule.default`|36|95604.900|72.12|53.32|
|`tensor_cast.qsa_sparse_attention.default`|12|80015.618|78.39|2.18|
|`tensor_cast.grouped_rmsnorm.default`|100|63115.200|—|79.75|
|`aten.mul.Tensor`|372|50345.259|—|78.82|
|`tensor_cast.dynamic_quantize_symmetric.default`|481|49048.201|—|78.43|
|`aten.add.Tensor`|182|34981.754|—|79.17|
|`aten.cat.default`|60|25430.331|—|79.62|
|`aten.mm.default`|63|25379.511|77.79|8.11|
|`tensor_cast.unpermute_tokens.default`|48|25281.485|—|79.70|
|`tensor_cast.hc_gated_stream_mean.default`|97|23079.171|—|79.33|
|`aten.sum.dim_IntList`|144|14644.316|—|78.43|

## 输入准备 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`aten.repeat.default`|1|133.072|—|78.80|
|`aten.embedding.default`|1|54.470|—|77.06|
|`aten.index.Tensor`|2|26.364|—|67.86|
|`aten.unsqueeze.default`|1|0.000|—|—|
|`aten.expand.default`|1|0.000|—|—|
|`aten.slice.Tensor`|1|0.000|—|—|
|`aten.select.int`|1|0.000|—|—|
|`aten.view.default`|3|0.000|—|—|

## 1 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.fp8_linear.default`|9|15099.505|79.76|4.23|
|`tensor_cast.grouped_matmul_fp8_swiglu.default`|1|4580.698|79.55|5.74|
|`tensor_cast.all_to_all.default`|2|4036.520|—|20.83|
|`tensor_cast.grouped_rmsnorm.default`|5|3155.760|—|79.75|
|`tensor_cast.linear_attn_chunk_gated_delta_rule.default`|1|2655.692|72.12|53.32|
|`tensor_cast.grouped_matmul_fp8.default`|1|2282.376|79.82|12.68|
|`aten.add.Tensor`|5|1346.934|—|79.41|
|`tensor_cast.dynamic_quantize_symmetric.default`|11|1062.298|—|78.34|
|`aten.mul.Tensor`|6|851.219|—|78.87|
|`aten.cat.default`|1|528.643|—|79.70|
|`tensor_cast.unpermute_tokens.default`|1|526.698|—|79.70|
|`tensor_cast.hc_gated_stream_mean.default`|2|475.859|—|79.33|
|`aten.mm.default`|1|367.751|78.91|7.02|
|`tensor_cast.qwen4_ple_gate.default`|1|342.787|—|79.53|
|`aten.sum.dim_IntList`|3|305.090|—|78.43|

## 2 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.fp8_linear.default`|8|10560.122|79.70|4.87|
|`tensor_cast.grouped_matmul_fp8_swiglu.default`|1|4580.698|79.55|5.74|
|`tensor_cast.all_to_all.default`|2|4036.520|—|20.83|
|`tensor_cast.linear_attn_chunk_gated_delta_rule.default`|1|2655.692|72.12|53.32|
|`tensor_cast.grouped_matmul_fp8.default`|1|2282.376|79.82|12.68|
|`tensor_cast.grouped_rmsnorm.default`|2|1262.304|—|79.75|
|`tensor_cast.dynamic_quantize_symmetric.default`|10|1020.977|—|78.43|
|`aten.mul.Tensor`|6|851.219|—|78.87|
|`aten.add.Tensor`|3|713.789|—|79.33|
|`aten.cat.default`|1|528.643|—|79.70|
|`tensor_cast.unpermute_tokens.default`|1|526.698|—|79.70|
|`tensor_cast.hc_gated_stream_mean.default`|2|475.859|—|79.33|
|`aten.mm.default`|1|367.751|78.91|7.02|
|`aten.sum.dim_IntList`|3|305.090|—|78.43|
|`tensor_cast.init_routing_v2.default`|1|290.768|—|79.45|

## 3 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.fp8_linear.default`|8|10560.122|79.70|4.87|
|`tensor_cast.grouped_matmul_fp8_swiglu.default`|1|4580.698|79.55|5.74|
|`tensor_cast.all_to_all.default`|2|4036.520|—|20.83|
|`tensor_cast.linear_attn_chunk_gated_delta_rule.default`|1|2655.692|72.12|53.32|
|`tensor_cast.grouped_matmul_fp8.default`|1|2282.376|79.82|12.68|
|`tensor_cast.grouped_rmsnorm.default`|2|1262.304|—|79.75|
|`tensor_cast.dynamic_quantize_symmetric.default`|10|1020.977|—|78.43|
|`aten.mul.Tensor`|6|851.219|—|78.87|
|`aten.add.Tensor`|3|713.789|—|79.33|
|`aten.cat.default`|1|528.643|—|79.70|
|`tensor_cast.unpermute_tokens.default`|1|526.698|—|79.70|
|`tensor_cast.hc_gated_stream_mean.default`|2|475.859|—|79.33|
|`aten.mm.default`|1|367.751|78.91|7.02|
|`aten.sum.dim_IntList`|3|305.090|—|78.43|
|`tensor_cast.init_routing_v2.default`|1|290.768|—|79.45|

## 4 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.fp8_linear.default`|8|9437.862|79.66|5.16|
|`tensor_cast.qsa_sparse_attention.default`|1|6667.968|78.39|2.18|
|`tensor_cast.grouped_matmul_fp8_swiglu.default`|1|4580.698|79.55|5.74|
|`tensor_cast.all_to_all.default`|2|4036.520|—|20.83|
|`tensor_cast.grouped_matmul_fp8.default`|1|2282.376|79.82|12.68|
|`aten.mul.Tensor`|13|1641.781|—|78.73|
|`tensor_cast.grouped_rmsnorm.default`|2|1262.304|—|79.75|
|`tensor_cast.dynamic_quantize_symmetric.default`|10|1020.977|—|78.43|
|`aten.mm.default`|2|826.189|79.03|6.40|
|`aten.add.Tensor`|6|721.018|—|78.67|
|`tensor_cast.qsa_indexer.default`|1|610.245|76.09|57.13|
|`aten.cat.default`|2|533.265|—|79.40|
|`tensor_cast.unpermute_tokens.default`|1|526.698|—|79.70|
|`tensor_cast.hc_gated_stream_mean.default`|2|475.859|—|79.33|
|`prims.convert_element_type.default`|8|472.438|—|77.29|

## 5 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.fp8_linear.default`|8|10560.122|79.70|4.87|
|`tensor_cast.grouped_matmul_fp8_swiglu.default`|1|4580.698|79.55|5.74|
|`tensor_cast.all_to_all.default`|2|4036.520|—|20.83|
|`tensor_cast.linear_attn_chunk_gated_delta_rule.default`|1|2655.692|72.12|53.32|
|`tensor_cast.grouped_matmul_fp8.default`|1|2282.376|79.82|12.68|
|`tensor_cast.grouped_rmsnorm.default`|2|1262.304|—|79.75|
|`tensor_cast.dynamic_quantize_symmetric.default`|10|1020.977|—|78.43|
|`aten.mul.Tensor`|6|851.219|—|78.87|
|`aten.add.Tensor`|3|713.789|—|79.33|
|`aten.cat.default`|1|528.643|—|79.70|
|`tensor_cast.unpermute_tokens.default`|1|526.698|—|79.70|
|`tensor_cast.hc_gated_stream_mean.default`|2|475.859|—|79.33|
|`aten.mm.default`|1|367.751|78.91|7.02|
|`aten.sum.dim_IntList`|3|305.090|—|78.43|
|`tensor_cast.init_routing_v2.default`|1|290.768|—|79.45|

## 6 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.fp8_linear.default`|8|10560.122|79.70|4.87|
|`tensor_cast.grouped_matmul_fp8_swiglu.default`|1|4580.698|79.55|5.74|
|`tensor_cast.all_to_all.default`|2|4036.520|—|20.83|
|`tensor_cast.linear_attn_chunk_gated_delta_rule.default`|1|2655.692|72.12|53.32|
|`tensor_cast.grouped_matmul_fp8.default`|1|2282.376|79.82|12.68|
|`tensor_cast.grouped_rmsnorm.default`|2|1262.304|—|79.75|
|`tensor_cast.dynamic_quantize_symmetric.default`|10|1020.977|—|78.43|
|`aten.mul.Tensor`|6|851.219|—|78.87|
|`aten.add.Tensor`|3|713.789|—|79.33|
|`aten.cat.default`|1|528.643|—|79.70|
|`tensor_cast.unpermute_tokens.default`|1|526.698|—|79.70|
|`tensor_cast.hc_gated_stream_mean.default`|2|475.859|—|79.33|
|`aten.mm.default`|1|367.751|78.91|7.02|
|`aten.sum.dim_IntList`|3|305.090|—|78.43|
|`tensor_cast.init_routing_v2.default`|1|290.768|—|79.45|

## 7 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.fp8_linear.default`|8|10560.122|79.70|4.87|
|`tensor_cast.grouped_matmul_fp8_swiglu.default`|1|4580.698|79.55|5.74|
|`tensor_cast.all_to_all.default`|2|4036.520|—|20.83|
|`tensor_cast.linear_attn_chunk_gated_delta_rule.default`|1|2655.692|72.12|53.32|
|`tensor_cast.grouped_matmul_fp8.default`|1|2282.376|79.82|12.68|
|`tensor_cast.grouped_rmsnorm.default`|2|1262.304|—|79.75|
|`tensor_cast.dynamic_quantize_symmetric.default`|10|1020.977|—|78.43|
|`aten.mul.Tensor`|6|851.219|—|78.87|
|`aten.add.Tensor`|3|713.789|—|79.33|
|`aten.cat.default`|1|528.643|—|79.70|
|`tensor_cast.unpermute_tokens.default`|1|526.698|—|79.70|
|`tensor_cast.hc_gated_stream_mean.default`|2|475.859|—|79.33|
|`aten.mm.default`|1|367.751|78.91|7.02|
|`aten.sum.dim_IntList`|3|305.090|—|78.43|
|`tensor_cast.init_routing_v2.default`|1|290.768|—|79.45|

## 8 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.fp8_linear.default`|8|9437.862|79.66|5.16|
|`tensor_cast.qsa_sparse_attention.default`|1|6667.968|78.39|2.18|
|`tensor_cast.grouped_matmul_fp8_swiglu.default`|1|4580.698|79.55|5.74|
|`tensor_cast.all_to_all.default`|2|4036.520|—|20.83|
|`tensor_cast.grouped_matmul_fp8.default`|1|2282.376|79.82|12.68|
|`aten.mul.Tensor`|13|1641.781|—|78.73|
|`tensor_cast.grouped_rmsnorm.default`|2|1262.304|—|79.75|
|`tensor_cast.dynamic_quantize_symmetric.default`|10|1020.977|—|78.43|
|`aten.mm.default`|2|826.189|79.03|6.40|
|`aten.add.Tensor`|6|721.018|—|78.67|
|`tensor_cast.qsa_indexer.default`|1|610.245|76.09|57.13|
|`aten.cat.default`|2|533.265|—|79.40|
|`tensor_cast.unpermute_tokens.default`|1|526.698|—|79.70|
|`tensor_cast.hc_gated_stream_mean.default`|2|475.859|—|79.33|
|`prims.convert_element_type.default`|8|472.438|—|77.29|

## 9 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.fp8_linear.default`|8|10560.122|79.70|4.87|
|`tensor_cast.grouped_matmul_fp8_swiglu.default`|1|4580.698|79.55|5.74|
|`tensor_cast.all_to_all.default`|2|4036.520|—|20.83|
|`tensor_cast.linear_attn_chunk_gated_delta_rule.default`|1|2655.692|72.12|53.32|
|`tensor_cast.grouped_matmul_fp8.default`|1|2282.376|79.82|12.68|
|`tensor_cast.grouped_rmsnorm.default`|2|1262.304|—|79.75|
|`tensor_cast.dynamic_quantize_symmetric.default`|10|1020.977|—|78.43|
|`aten.mul.Tensor`|6|851.219|—|78.87|
|`aten.add.Tensor`|3|713.789|—|79.33|
|`aten.cat.default`|1|528.643|—|79.70|
|`tensor_cast.unpermute_tokens.default`|1|526.698|—|79.70|
|`tensor_cast.hc_gated_stream_mean.default`|2|475.859|—|79.33|
|`aten.mm.default`|1|367.751|78.91|7.02|
|`aten.sum.dim_IntList`|3|305.090|—|78.43|
|`tensor_cast.init_routing_v2.default`|1|290.768|—|79.45|

## 10 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.fp8_linear.default`|8|10560.122|79.70|4.87|
|`tensor_cast.grouped_matmul_fp8_swiglu.default`|1|4580.698|79.55|5.74|
|`tensor_cast.all_to_all.default`|2|4036.520|—|20.83|
|`tensor_cast.linear_attn_chunk_gated_delta_rule.default`|1|2655.692|72.12|53.32|
|`tensor_cast.grouped_matmul_fp8.default`|1|2282.376|79.82|12.68|
|`tensor_cast.grouped_rmsnorm.default`|2|1262.304|—|79.75|
|`tensor_cast.dynamic_quantize_symmetric.default`|10|1020.977|—|78.43|
|`aten.mul.Tensor`|6|851.219|—|78.87|
|`aten.add.Tensor`|3|713.789|—|79.33|
|`aten.cat.default`|1|528.643|—|79.70|
|`tensor_cast.unpermute_tokens.default`|1|526.698|—|79.70|
|`tensor_cast.hc_gated_stream_mean.default`|2|475.859|—|79.33|
|`aten.mm.default`|1|367.751|78.91|7.02|
|`aten.sum.dim_IntList`|3|305.090|—|78.43|
|`tensor_cast.init_routing_v2.default`|1|290.768|—|79.45|

## 11 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.fp8_linear.default`|8|10560.122|79.70|4.87|
|`tensor_cast.grouped_matmul_fp8_swiglu.default`|1|4580.698|79.55|5.74|
|`tensor_cast.all_to_all.default`|2|4036.520|—|20.83|
|`tensor_cast.linear_attn_chunk_gated_delta_rule.default`|1|2655.692|72.12|53.32|
|`tensor_cast.grouped_matmul_fp8.default`|1|2282.376|79.82|12.68|
|`tensor_cast.grouped_rmsnorm.default`|2|1262.304|—|79.75|
|`tensor_cast.dynamic_quantize_symmetric.default`|10|1020.977|—|78.43|
|`aten.mul.Tensor`|6|851.219|—|78.87|
|`aten.add.Tensor`|3|713.789|—|79.33|
|`aten.cat.default`|1|528.643|—|79.70|
|`tensor_cast.unpermute_tokens.default`|1|526.698|—|79.70|
|`tensor_cast.hc_gated_stream_mean.default`|2|475.859|—|79.33|
|`aten.mm.default`|1|367.751|78.91|7.02|
|`aten.sum.dim_IntList`|3|305.090|—|78.43|
|`tensor_cast.init_routing_v2.default`|1|290.768|—|79.45|

## 12 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.fp8_linear.default`|8|9437.862|79.66|5.16|
|`tensor_cast.qsa_sparse_attention.default`|1|6667.968|78.39|2.18|
|`tensor_cast.grouped_matmul_fp8_swiglu.default`|1|4580.698|79.55|5.74|
|`tensor_cast.all_to_all.default`|2|4036.520|—|20.83|
|`tensor_cast.grouped_matmul_fp8.default`|1|2282.376|79.82|12.68|
|`aten.mul.Tensor`|13|1641.781|—|78.73|
|`tensor_cast.grouped_rmsnorm.default`|2|1262.304|—|79.75|
|`tensor_cast.dynamic_quantize_symmetric.default`|10|1020.977|—|78.43|
|`aten.mm.default`|2|826.189|79.03|6.40|
|`aten.add.Tensor`|6|721.018|—|78.67|
|`tensor_cast.qsa_indexer.default`|1|610.245|76.09|57.13|
|`aten.cat.default`|2|533.265|—|79.40|
|`tensor_cast.unpermute_tokens.default`|1|526.698|—|79.70|
|`tensor_cast.hc_gated_stream_mean.default`|2|475.859|—|79.33|
|`prims.convert_element_type.default`|8|472.438|—|77.29|

## 13 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.fp8_linear.default`|8|10560.122|79.70|4.87|
|`tensor_cast.grouped_matmul_fp8_swiglu.default`|1|4580.698|79.55|5.74|
|`tensor_cast.all_to_all.default`|2|4036.520|—|20.83|
|`tensor_cast.linear_attn_chunk_gated_delta_rule.default`|1|2655.692|72.12|53.32|
|`tensor_cast.grouped_matmul_fp8.default`|1|2282.376|79.82|12.68|
|`tensor_cast.grouped_rmsnorm.default`|2|1262.304|—|79.75|
|`tensor_cast.dynamic_quantize_symmetric.default`|10|1020.977|—|78.43|
|`aten.mul.Tensor`|6|851.219|—|78.87|
|`aten.add.Tensor`|3|713.789|—|79.33|
|`aten.cat.default`|1|528.643|—|79.70|
|`tensor_cast.unpermute_tokens.default`|1|526.698|—|79.70|
|`tensor_cast.hc_gated_stream_mean.default`|2|475.859|—|79.33|
|`aten.mm.default`|1|367.751|78.91|7.02|
|`aten.sum.dim_IntList`|3|305.090|—|78.43|
|`tensor_cast.init_routing_v2.default`|1|290.768|—|79.45|

## 14 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.fp8_linear.default`|8|10560.122|79.70|4.87|
|`tensor_cast.grouped_matmul_fp8_swiglu.default`|1|4580.698|79.55|5.74|
|`tensor_cast.all_to_all.default`|2|4036.520|—|20.83|
|`tensor_cast.linear_attn_chunk_gated_delta_rule.default`|1|2655.692|72.12|53.32|
|`tensor_cast.grouped_matmul_fp8.default`|1|2282.376|79.82|12.68|
|`tensor_cast.grouped_rmsnorm.default`|2|1262.304|—|79.75|
|`tensor_cast.dynamic_quantize_symmetric.default`|10|1020.977|—|78.43|
|`aten.mul.Tensor`|6|851.219|—|78.87|
|`aten.add.Tensor`|3|713.789|—|79.33|
|`aten.cat.default`|1|528.643|—|79.70|
|`tensor_cast.unpermute_tokens.default`|1|526.698|—|79.70|
|`tensor_cast.hc_gated_stream_mean.default`|2|475.859|—|79.33|
|`aten.mm.default`|1|367.751|78.91|7.02|
|`aten.sum.dim_IntList`|3|305.090|—|78.43|
|`tensor_cast.init_routing_v2.default`|1|290.768|—|79.45|

## 15 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.fp8_linear.default`|8|10560.122|79.70|4.87|
|`tensor_cast.grouped_matmul_fp8_swiglu.default`|1|4580.698|79.55|5.74|
|`tensor_cast.all_to_all.default`|2|4036.520|—|20.83|
|`tensor_cast.linear_attn_chunk_gated_delta_rule.default`|1|2655.692|72.12|53.32|
|`tensor_cast.grouped_matmul_fp8.default`|1|2282.376|79.82|12.68|
|`tensor_cast.grouped_rmsnorm.default`|2|1262.304|—|79.75|
|`tensor_cast.dynamic_quantize_symmetric.default`|10|1020.977|—|78.43|
|`aten.mul.Tensor`|6|851.219|—|78.87|
|`aten.add.Tensor`|3|713.789|—|79.33|
|`aten.cat.default`|1|528.643|—|79.70|
|`tensor_cast.unpermute_tokens.default`|1|526.698|—|79.70|
|`tensor_cast.hc_gated_stream_mean.default`|2|475.859|—|79.33|
|`aten.mm.default`|1|367.751|78.91|7.02|
|`aten.sum.dim_IntList`|3|305.090|—|78.43|
|`tensor_cast.init_routing_v2.default`|1|290.768|—|79.45|

## 16 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.fp8_linear.default`|8|9437.862|79.66|5.16|
|`tensor_cast.qsa_sparse_attention.default`|1|6667.968|78.39|2.18|
|`tensor_cast.grouped_matmul_fp8_swiglu.default`|1|4580.698|79.55|5.74|
|`tensor_cast.all_to_all.default`|2|4036.520|—|20.83|
|`tensor_cast.grouped_matmul_fp8.default`|1|2282.376|79.82|12.68|
|`aten.mul.Tensor`|13|1641.781|—|78.73|
|`tensor_cast.grouped_rmsnorm.default`|2|1262.304|—|79.75|
|`tensor_cast.dynamic_quantize_symmetric.default`|10|1020.977|—|78.43|
|`aten.mm.default`|2|826.189|79.03|6.40|
|`aten.add.Tensor`|6|721.018|—|78.67|
|`tensor_cast.qsa_indexer.default`|1|610.245|76.09|57.13|
|`aten.cat.default`|2|533.265|—|79.40|
|`tensor_cast.unpermute_tokens.default`|1|526.698|—|79.70|
|`tensor_cast.hc_gated_stream_mean.default`|2|475.859|—|79.33|
|`prims.convert_element_type.default`|8|472.438|—|77.29|

## 17 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.fp8_linear.default`|8|10560.122|79.70|4.87|
|`tensor_cast.grouped_matmul_fp8_swiglu.default`|1|4580.698|79.55|5.74|
|`tensor_cast.all_to_all.default`|2|4036.520|—|20.83|
|`tensor_cast.linear_attn_chunk_gated_delta_rule.default`|1|2655.692|72.12|53.32|
|`tensor_cast.grouped_matmul_fp8.default`|1|2282.376|79.82|12.68|
|`tensor_cast.grouped_rmsnorm.default`|2|1262.304|—|79.75|
|`tensor_cast.dynamic_quantize_symmetric.default`|10|1020.977|—|78.43|
|`aten.mul.Tensor`|6|851.219|—|78.87|
|`aten.add.Tensor`|3|713.789|—|79.33|
|`aten.cat.default`|1|528.643|—|79.70|
|`tensor_cast.unpermute_tokens.default`|1|526.698|—|79.70|
|`tensor_cast.hc_gated_stream_mean.default`|2|475.859|—|79.33|
|`aten.mm.default`|1|367.751|78.91|7.02|
|`aten.sum.dim_IntList`|3|305.090|—|78.43|
|`tensor_cast.init_routing_v2.default`|1|290.768|—|79.45|

## 18 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.fp8_linear.default`|8|10560.122|79.70|4.87|
|`tensor_cast.grouped_matmul_fp8_swiglu.default`|1|4580.698|79.55|5.74|
|`tensor_cast.all_to_all.default`|2|4036.520|—|20.83|
|`tensor_cast.linear_attn_chunk_gated_delta_rule.default`|1|2655.692|72.12|53.32|
|`tensor_cast.grouped_matmul_fp8.default`|1|2282.376|79.82|12.68|
|`tensor_cast.grouped_rmsnorm.default`|2|1262.304|—|79.75|
|`tensor_cast.dynamic_quantize_symmetric.default`|10|1020.977|—|78.43|
|`aten.mul.Tensor`|6|851.219|—|78.87|
|`aten.add.Tensor`|3|713.789|—|79.33|
|`aten.cat.default`|1|528.643|—|79.70|
|`tensor_cast.unpermute_tokens.default`|1|526.698|—|79.70|
|`tensor_cast.hc_gated_stream_mean.default`|2|475.859|—|79.33|
|`aten.mm.default`|1|367.751|78.91|7.02|
|`aten.sum.dim_IntList`|3|305.090|—|78.43|
|`tensor_cast.init_routing_v2.default`|1|290.768|—|79.45|

## 19 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.fp8_linear.default`|8|10560.122|79.70|4.87|
|`tensor_cast.grouped_matmul_fp8_swiglu.default`|1|4580.698|79.55|5.74|
|`tensor_cast.all_to_all.default`|2|4036.520|—|20.83|
|`tensor_cast.linear_attn_chunk_gated_delta_rule.default`|1|2655.692|72.12|53.32|
|`tensor_cast.grouped_matmul_fp8.default`|1|2282.376|79.82|12.68|
|`tensor_cast.grouped_rmsnorm.default`|2|1262.304|—|79.75|
|`tensor_cast.dynamic_quantize_symmetric.default`|10|1020.977|—|78.43|
|`aten.mul.Tensor`|6|851.219|—|78.87|
|`aten.add.Tensor`|3|713.789|—|79.33|
|`aten.cat.default`|1|528.643|—|79.70|
|`tensor_cast.unpermute_tokens.default`|1|526.698|—|79.70|
|`tensor_cast.hc_gated_stream_mean.default`|2|475.859|—|79.33|
|`aten.mm.default`|1|367.751|78.91|7.02|
|`aten.sum.dim_IntList`|3|305.090|—|78.43|
|`tensor_cast.init_routing_v2.default`|1|290.768|—|79.45|

## 20 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.fp8_linear.default`|8|9437.862|79.66|5.16|
|`tensor_cast.qsa_sparse_attention.default`|1|6667.968|78.39|2.18|
|`tensor_cast.grouped_matmul_fp8_swiglu.default`|1|4580.698|79.55|5.74|
|`tensor_cast.all_to_all.default`|2|4036.520|—|20.83|
|`tensor_cast.grouped_matmul_fp8.default`|1|2282.376|79.82|12.68|
|`aten.mul.Tensor`|13|1641.781|—|78.73|
|`tensor_cast.grouped_rmsnorm.default`|2|1262.304|—|79.75|
|`tensor_cast.dynamic_quantize_symmetric.default`|10|1020.977|—|78.43|
|`aten.mm.default`|2|826.189|79.03|6.40|
|`aten.add.Tensor`|6|721.018|—|78.67|
|`tensor_cast.qsa_indexer.default`|1|610.245|76.09|57.13|
|`aten.cat.default`|2|533.265|—|79.40|
|`tensor_cast.unpermute_tokens.default`|1|526.698|—|79.70|
|`tensor_cast.hc_gated_stream_mean.default`|2|475.859|—|79.33|
|`prims.convert_element_type.default`|8|472.438|—|77.29|

## 21 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.fp8_linear.default`|8|10560.122|79.70|4.87|
|`tensor_cast.grouped_matmul_fp8_swiglu.default`|1|4580.698|79.55|5.74|
|`tensor_cast.all_to_all.default`|2|4036.520|—|20.83|
|`tensor_cast.linear_attn_chunk_gated_delta_rule.default`|1|2655.692|72.12|53.32|
|`tensor_cast.grouped_matmul_fp8.default`|1|2282.376|79.82|12.68|
|`tensor_cast.grouped_rmsnorm.default`|2|1262.304|—|79.75|
|`tensor_cast.dynamic_quantize_symmetric.default`|10|1020.977|—|78.43|
|`aten.mul.Tensor`|6|851.219|—|78.87|
|`aten.add.Tensor`|3|713.789|—|79.33|
|`aten.cat.default`|1|528.643|—|79.70|
|`tensor_cast.unpermute_tokens.default`|1|526.698|—|79.70|
|`tensor_cast.hc_gated_stream_mean.default`|2|475.859|—|79.33|
|`aten.mm.default`|1|367.751|78.91|7.02|
|`aten.sum.dim_IntList`|3|305.090|—|78.43|
|`tensor_cast.init_routing_v2.default`|1|290.768|—|79.45|

## 22 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.fp8_linear.default`|8|10560.122|79.70|4.87|
|`tensor_cast.grouped_matmul_fp8_swiglu.default`|1|4580.698|79.55|5.74|
|`tensor_cast.all_to_all.default`|2|4036.520|—|20.83|
|`tensor_cast.linear_attn_chunk_gated_delta_rule.default`|1|2655.692|72.12|53.32|
|`tensor_cast.grouped_matmul_fp8.default`|1|2282.376|79.82|12.68|
|`tensor_cast.grouped_rmsnorm.default`|2|1262.304|—|79.75|
|`tensor_cast.dynamic_quantize_symmetric.default`|10|1020.977|—|78.43|
|`aten.mul.Tensor`|6|851.219|—|78.87|
|`aten.add.Tensor`|3|713.789|—|79.33|
|`aten.cat.default`|1|528.643|—|79.70|
|`tensor_cast.unpermute_tokens.default`|1|526.698|—|79.70|
|`tensor_cast.hc_gated_stream_mean.default`|2|475.859|—|79.33|
|`aten.mm.default`|1|367.751|78.91|7.02|
|`aten.sum.dim_IntList`|3|305.090|—|78.43|
|`tensor_cast.init_routing_v2.default`|1|290.768|—|79.45|

## 23 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.fp8_linear.default`|8|10560.122|79.70|4.87|
|`tensor_cast.grouped_matmul_fp8_swiglu.default`|1|4580.698|79.55|5.74|
|`tensor_cast.all_to_all.default`|2|4036.520|—|20.83|
|`tensor_cast.linear_attn_chunk_gated_delta_rule.default`|1|2655.692|72.12|53.32|
|`tensor_cast.grouped_matmul_fp8.default`|1|2282.376|79.82|12.68|
|`tensor_cast.grouped_rmsnorm.default`|2|1262.304|—|79.75|
|`tensor_cast.dynamic_quantize_symmetric.default`|10|1020.977|—|78.43|
|`aten.mul.Tensor`|6|851.219|—|78.87|
|`aten.add.Tensor`|3|713.789|—|79.33|
|`aten.cat.default`|1|528.643|—|79.70|
|`tensor_cast.unpermute_tokens.default`|1|526.698|—|79.70|
|`tensor_cast.hc_gated_stream_mean.default`|2|475.859|—|79.33|
|`aten.mm.default`|1|367.751|78.91|7.02|
|`aten.sum.dim_IntList`|3|305.090|—|78.43|
|`tensor_cast.init_routing_v2.default`|1|290.768|—|79.45|

## 24 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.fp8_linear.default`|8|9437.862|79.66|5.16|
|`tensor_cast.qsa_sparse_attention.default`|1|6667.968|78.39|2.18|
|`tensor_cast.grouped_matmul_fp8_swiglu.default`|1|4580.698|79.55|5.74|
|`tensor_cast.all_to_all.default`|2|4036.520|—|20.83|
|`tensor_cast.grouped_matmul_fp8.default`|1|2282.376|79.82|12.68|
|`aten.mul.Tensor`|13|1641.781|—|78.73|
|`tensor_cast.grouped_rmsnorm.default`|2|1262.304|—|79.75|
|`tensor_cast.dynamic_quantize_symmetric.default`|10|1020.977|—|78.43|
|`aten.mm.default`|2|826.189|79.03|6.40|
|`aten.add.Tensor`|6|721.018|—|78.67|
|`tensor_cast.qsa_indexer.default`|1|610.245|76.09|57.13|
|`aten.cat.default`|2|533.265|—|79.40|
|`tensor_cast.unpermute_tokens.default`|1|526.698|—|79.70|
|`tensor_cast.hc_gated_stream_mean.default`|2|475.859|—|79.33|
|`prims.convert_element_type.default`|8|472.438|—|77.29|

## 25 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.fp8_linear.default`|8|10560.122|79.70|4.87|
|`tensor_cast.grouped_matmul_fp8_swiglu.default`|1|4580.698|79.55|5.74|
|`tensor_cast.all_to_all.default`|2|4036.520|—|20.83|
|`tensor_cast.linear_attn_chunk_gated_delta_rule.default`|1|2655.692|72.12|53.32|
|`tensor_cast.grouped_matmul_fp8.default`|1|2282.376|79.82|12.68|
|`tensor_cast.grouped_rmsnorm.default`|2|1262.304|—|79.75|
|`tensor_cast.dynamic_quantize_symmetric.default`|10|1020.977|—|78.43|
|`aten.mul.Tensor`|6|851.219|—|78.87|
|`aten.add.Tensor`|3|713.789|—|79.33|
|`aten.cat.default`|1|528.643|—|79.70|
|`tensor_cast.unpermute_tokens.default`|1|526.698|—|79.70|
|`tensor_cast.hc_gated_stream_mean.default`|2|475.859|—|79.33|
|`aten.mm.default`|1|367.751|78.91|7.02|
|`aten.sum.dim_IntList`|3|305.090|—|78.43|
|`tensor_cast.init_routing_v2.default`|1|290.768|—|79.45|

## 26 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.fp8_linear.default`|8|10560.122|79.70|4.87|
|`tensor_cast.grouped_matmul_fp8_swiglu.default`|1|4580.698|79.55|5.74|
|`tensor_cast.all_to_all.default`|2|4036.520|—|20.83|
|`tensor_cast.linear_attn_chunk_gated_delta_rule.default`|1|2655.692|72.12|53.32|
|`tensor_cast.grouped_matmul_fp8.default`|1|2282.376|79.82|12.68|
|`tensor_cast.grouped_rmsnorm.default`|2|1262.304|—|79.75|
|`tensor_cast.dynamic_quantize_symmetric.default`|10|1020.977|—|78.43|
|`aten.mul.Tensor`|6|851.219|—|78.87|
|`aten.add.Tensor`|3|713.789|—|79.33|
|`aten.cat.default`|1|528.643|—|79.70|
|`tensor_cast.unpermute_tokens.default`|1|526.698|—|79.70|
|`tensor_cast.hc_gated_stream_mean.default`|2|475.859|—|79.33|
|`aten.mm.default`|1|367.751|78.91|7.02|
|`aten.sum.dim_IntList`|3|305.090|—|78.43|
|`tensor_cast.init_routing_v2.default`|1|290.768|—|79.45|

## 27 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.fp8_linear.default`|8|10560.122|79.70|4.87|
|`tensor_cast.grouped_matmul_fp8_swiglu.default`|1|4580.698|79.55|5.74|
|`tensor_cast.all_to_all.default`|2|4036.520|—|20.83|
|`tensor_cast.linear_attn_chunk_gated_delta_rule.default`|1|2655.692|72.12|53.32|
|`tensor_cast.grouped_matmul_fp8.default`|1|2282.376|79.82|12.68|
|`tensor_cast.grouped_rmsnorm.default`|2|1262.304|—|79.75|
|`tensor_cast.dynamic_quantize_symmetric.default`|10|1020.977|—|78.43|
|`aten.mul.Tensor`|6|851.219|—|78.87|
|`aten.add.Tensor`|3|713.789|—|79.33|
|`aten.cat.default`|1|528.643|—|79.70|
|`tensor_cast.unpermute_tokens.default`|1|526.698|—|79.70|
|`tensor_cast.hc_gated_stream_mean.default`|2|475.859|—|79.33|
|`aten.mm.default`|1|367.751|78.91|7.02|
|`aten.sum.dim_IntList`|3|305.090|—|78.43|
|`tensor_cast.init_routing_v2.default`|1|290.768|—|79.45|

## 28 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.fp8_linear.default`|8|9437.862|79.66|5.16|
|`tensor_cast.qsa_sparse_attention.default`|1|6667.968|78.39|2.18|
|`tensor_cast.grouped_matmul_fp8_swiglu.default`|1|4580.698|79.55|5.74|
|`tensor_cast.all_to_all.default`|2|4036.520|—|20.83|
|`tensor_cast.grouped_matmul_fp8.default`|1|2282.376|79.82|12.68|
|`aten.mul.Tensor`|13|1641.781|—|78.73|
|`tensor_cast.grouped_rmsnorm.default`|2|1262.304|—|79.75|
|`tensor_cast.dynamic_quantize_symmetric.default`|10|1020.977|—|78.43|
|`aten.mm.default`|2|826.189|79.03|6.40|
|`aten.add.Tensor`|6|721.018|—|78.67|
|`tensor_cast.qsa_indexer.default`|1|610.245|76.09|57.13|
|`aten.cat.default`|2|533.265|—|79.40|
|`tensor_cast.unpermute_tokens.default`|1|526.698|—|79.70|
|`tensor_cast.hc_gated_stream_mean.default`|2|475.859|—|79.33|
|`prims.convert_element_type.default`|8|472.438|—|77.29|

## 29 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.fp8_linear.default`|8|10560.122|79.70|4.87|
|`tensor_cast.grouped_matmul_fp8_swiglu.default`|1|4580.698|79.55|5.74|
|`tensor_cast.all_to_all.default`|2|4036.520|—|20.83|
|`tensor_cast.linear_attn_chunk_gated_delta_rule.default`|1|2655.692|72.12|53.32|
|`tensor_cast.grouped_matmul_fp8.default`|1|2282.376|79.82|12.68|
|`tensor_cast.grouped_rmsnorm.default`|2|1262.304|—|79.75|
|`tensor_cast.dynamic_quantize_symmetric.default`|10|1020.977|—|78.43|
|`aten.mul.Tensor`|6|851.219|—|78.87|
|`aten.add.Tensor`|3|713.789|—|79.33|
|`aten.cat.default`|1|528.643|—|79.70|
|`tensor_cast.unpermute_tokens.default`|1|526.698|—|79.70|
|`tensor_cast.hc_gated_stream_mean.default`|2|475.859|—|79.33|
|`aten.mm.default`|1|367.751|78.91|7.02|
|`aten.sum.dim_IntList`|3|305.090|—|78.43|
|`tensor_cast.init_routing_v2.default`|1|290.768|—|79.45|

## 30 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.fp8_linear.default`|8|10560.122|79.70|4.87|
|`tensor_cast.grouped_matmul_fp8_swiglu.default`|1|4580.698|79.55|5.74|
|`tensor_cast.all_to_all.default`|2|4036.520|—|20.83|
|`tensor_cast.linear_attn_chunk_gated_delta_rule.default`|1|2655.692|72.12|53.32|
|`tensor_cast.grouped_matmul_fp8.default`|1|2282.376|79.82|12.68|
|`tensor_cast.grouped_rmsnorm.default`|2|1262.304|—|79.75|
|`tensor_cast.dynamic_quantize_symmetric.default`|10|1020.977|—|78.43|
|`aten.mul.Tensor`|6|851.219|—|78.87|
|`aten.add.Tensor`|3|713.789|—|79.33|
|`aten.cat.default`|1|528.643|—|79.70|
|`tensor_cast.unpermute_tokens.default`|1|526.698|—|79.70|
|`tensor_cast.hc_gated_stream_mean.default`|2|475.859|—|79.33|
|`aten.mm.default`|1|367.751|78.91|7.02|
|`aten.sum.dim_IntList`|3|305.090|—|78.43|
|`tensor_cast.init_routing_v2.default`|1|290.768|—|79.45|

## 31 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.fp8_linear.default`|8|10560.122|79.70|4.87|
|`tensor_cast.grouped_matmul_fp8_swiglu.default`|1|4580.698|79.55|5.74|
|`tensor_cast.all_to_all.default`|2|4036.520|—|20.83|
|`tensor_cast.linear_attn_chunk_gated_delta_rule.default`|1|2655.692|72.12|53.32|
|`tensor_cast.grouped_matmul_fp8.default`|1|2282.376|79.82|12.68|
|`tensor_cast.grouped_rmsnorm.default`|2|1262.304|—|79.75|
|`tensor_cast.dynamic_quantize_symmetric.default`|10|1020.977|—|78.43|
|`aten.mul.Tensor`|6|851.219|—|78.87|
|`aten.add.Tensor`|3|713.789|—|79.33|
|`aten.cat.default`|1|528.643|—|79.70|
|`tensor_cast.unpermute_tokens.default`|1|526.698|—|79.70|
|`tensor_cast.hc_gated_stream_mean.default`|2|475.859|—|79.33|
|`aten.mm.default`|1|367.751|78.91|7.02|
|`aten.sum.dim_IntList`|3|305.090|—|78.43|
|`tensor_cast.init_routing_v2.default`|1|290.768|—|79.45|

## 32 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.fp8_linear.default`|8|9437.862|79.66|5.16|
|`tensor_cast.qsa_sparse_attention.default`|1|6667.968|78.39|2.18|
|`tensor_cast.grouped_matmul_fp8_swiglu.default`|1|4580.698|79.55|5.74|
|`tensor_cast.all_to_all.default`|2|4036.520|—|20.83|
|`tensor_cast.grouped_matmul_fp8.default`|1|2282.376|79.82|12.68|
|`aten.mul.Tensor`|13|1641.781|—|78.73|
|`tensor_cast.grouped_rmsnorm.default`|2|1262.304|—|79.75|
|`tensor_cast.dynamic_quantize_symmetric.default`|10|1020.977|—|78.43|
|`aten.mm.default`|2|826.189|79.03|6.40|
|`aten.add.Tensor`|6|721.018|—|78.67|
|`tensor_cast.qsa_indexer.default`|1|610.245|76.09|57.13|
|`aten.cat.default`|2|533.265|—|79.40|
|`tensor_cast.unpermute_tokens.default`|1|526.698|—|79.70|
|`tensor_cast.hc_gated_stream_mean.default`|2|475.859|—|79.33|
|`prims.convert_element_type.default`|8|472.438|—|77.29|

## 33 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.fp8_linear.default`|8|10560.122|79.70|4.87|
|`tensor_cast.grouped_matmul_fp8_swiglu.default`|1|4580.698|79.55|5.74|
|`tensor_cast.all_to_all.default`|2|4036.520|—|20.83|
|`tensor_cast.linear_attn_chunk_gated_delta_rule.default`|1|2655.692|72.12|53.32|
|`tensor_cast.grouped_matmul_fp8.default`|1|2282.376|79.82|12.68|
|`tensor_cast.grouped_rmsnorm.default`|2|1262.304|—|79.75|
|`tensor_cast.dynamic_quantize_symmetric.default`|10|1020.977|—|78.43|
|`aten.mul.Tensor`|6|851.219|—|78.87|
|`aten.add.Tensor`|3|713.789|—|79.33|
|`aten.cat.default`|1|528.643|—|79.70|
|`tensor_cast.unpermute_tokens.default`|1|526.698|—|79.70|
|`tensor_cast.hc_gated_stream_mean.default`|2|475.859|—|79.33|
|`aten.mm.default`|1|367.751|78.91|7.02|
|`aten.sum.dim_IntList`|3|305.090|—|78.43|
|`tensor_cast.init_routing_v2.default`|1|290.768|—|79.45|

## 34 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.fp8_linear.default`|8|10560.122|79.70|4.87|
|`tensor_cast.grouped_matmul_fp8_swiglu.default`|1|4580.698|79.55|5.74|
|`tensor_cast.all_to_all.default`|2|4036.520|—|20.83|
|`tensor_cast.linear_attn_chunk_gated_delta_rule.default`|1|2655.692|72.12|53.32|
|`tensor_cast.grouped_matmul_fp8.default`|1|2282.376|79.82|12.68|
|`tensor_cast.grouped_rmsnorm.default`|2|1262.304|—|79.75|
|`tensor_cast.dynamic_quantize_symmetric.default`|10|1020.977|—|78.43|
|`aten.mul.Tensor`|6|851.219|—|78.87|
|`aten.add.Tensor`|3|713.789|—|79.33|
|`aten.cat.default`|1|528.643|—|79.70|
|`tensor_cast.unpermute_tokens.default`|1|526.698|—|79.70|
|`tensor_cast.hc_gated_stream_mean.default`|2|475.859|—|79.33|
|`aten.mm.default`|1|367.751|78.91|7.02|
|`aten.sum.dim_IntList`|3|305.090|—|78.43|
|`tensor_cast.init_routing_v2.default`|1|290.768|—|79.45|

## 35 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.fp8_linear.default`|8|10560.122|79.70|4.87|
|`tensor_cast.grouped_matmul_fp8_swiglu.default`|1|4580.698|79.55|5.74|
|`tensor_cast.all_to_all.default`|2|4036.520|—|20.83|
|`tensor_cast.linear_attn_chunk_gated_delta_rule.default`|1|2655.692|72.12|53.32|
|`tensor_cast.grouped_matmul_fp8.default`|1|2282.376|79.82|12.68|
|`tensor_cast.grouped_rmsnorm.default`|2|1262.304|—|79.75|
|`tensor_cast.dynamic_quantize_symmetric.default`|10|1020.977|—|78.43|
|`aten.mul.Tensor`|6|851.219|—|78.87|
|`aten.add.Tensor`|3|713.789|—|79.33|
|`aten.cat.default`|1|528.643|—|79.70|
|`tensor_cast.unpermute_tokens.default`|1|526.698|—|79.70|
|`tensor_cast.hc_gated_stream_mean.default`|2|475.859|—|79.33|
|`aten.mm.default`|1|367.751|78.91|7.02|
|`aten.sum.dim_IntList`|3|305.090|—|78.43|
|`tensor_cast.init_routing_v2.default`|1|290.768|—|79.45|

## 36 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.fp8_linear.default`|8|9437.862|79.66|5.16|
|`tensor_cast.qsa_sparse_attention.default`|1|6667.968|78.39|2.18|
|`tensor_cast.grouped_matmul_fp8_swiglu.default`|1|4580.698|79.55|5.74|
|`tensor_cast.all_to_all.default`|2|4036.520|—|20.83|
|`tensor_cast.grouped_matmul_fp8.default`|1|2282.376|79.82|12.68|
|`aten.mul.Tensor`|13|1641.781|—|78.73|
|`tensor_cast.grouped_rmsnorm.default`|2|1262.304|—|79.75|
|`tensor_cast.dynamic_quantize_symmetric.default`|10|1020.977|—|78.43|
|`aten.mm.default`|2|826.189|79.03|6.40|
|`aten.add.Tensor`|6|721.018|—|78.67|
|`tensor_cast.qsa_indexer.default`|1|610.245|76.09|57.13|
|`aten.cat.default`|2|533.265|—|79.40|
|`tensor_cast.unpermute_tokens.default`|1|526.698|—|79.70|
|`tensor_cast.hc_gated_stream_mean.default`|2|475.859|—|79.33|
|`prims.convert_element_type.default`|8|472.438|—|77.29|

## 37 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.fp8_linear.default`|8|10560.122|79.70|4.87|
|`tensor_cast.grouped_matmul_fp8_swiglu.default`|1|4580.698|79.55|5.74|
|`tensor_cast.all_to_all.default`|2|4036.520|—|20.83|
|`tensor_cast.linear_attn_chunk_gated_delta_rule.default`|1|2655.692|72.12|53.32|
|`tensor_cast.grouped_matmul_fp8.default`|1|2282.376|79.82|12.68|
|`tensor_cast.grouped_rmsnorm.default`|2|1262.304|—|79.75|
|`tensor_cast.dynamic_quantize_symmetric.default`|10|1020.977|—|78.43|
|`aten.mul.Tensor`|6|851.219|—|78.87|
|`aten.add.Tensor`|3|713.789|—|79.33|
|`aten.cat.default`|1|528.643|—|79.70|
|`tensor_cast.unpermute_tokens.default`|1|526.698|—|79.70|
|`tensor_cast.hc_gated_stream_mean.default`|2|475.859|—|79.33|
|`aten.mm.default`|1|367.751|78.91|7.02|
|`aten.sum.dim_IntList`|3|305.090|—|78.43|
|`tensor_cast.init_routing_v2.default`|1|290.768|—|79.45|

## 38 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.fp8_linear.default`|8|10560.122|79.70|4.87|
|`tensor_cast.grouped_matmul_fp8_swiglu.default`|1|4580.698|79.55|5.74|
|`tensor_cast.all_to_all.default`|2|4036.520|—|20.83|
|`tensor_cast.linear_attn_chunk_gated_delta_rule.default`|1|2655.692|72.12|53.32|
|`tensor_cast.grouped_matmul_fp8.default`|1|2282.376|79.82|12.68|
|`tensor_cast.grouped_rmsnorm.default`|2|1262.304|—|79.75|
|`tensor_cast.dynamic_quantize_symmetric.default`|10|1020.977|—|78.43|
|`aten.mul.Tensor`|6|851.219|—|78.87|
|`aten.add.Tensor`|3|713.789|—|79.33|
|`aten.cat.default`|1|528.643|—|79.70|
|`tensor_cast.unpermute_tokens.default`|1|526.698|—|79.70|
|`tensor_cast.hc_gated_stream_mean.default`|2|475.859|—|79.33|
|`aten.mm.default`|1|367.751|78.91|7.02|
|`aten.sum.dim_IntList`|3|305.090|—|78.43|
|`tensor_cast.init_routing_v2.default`|1|290.768|—|79.45|

## 39 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.fp8_linear.default`|8|10560.122|79.70|4.87|
|`tensor_cast.grouped_matmul_fp8_swiglu.default`|1|4580.698|79.55|5.74|
|`tensor_cast.all_to_all.default`|2|4036.520|—|20.83|
|`tensor_cast.linear_attn_chunk_gated_delta_rule.default`|1|2655.692|72.12|53.32|
|`tensor_cast.grouped_matmul_fp8.default`|1|2282.376|79.82|12.68|
|`tensor_cast.grouped_rmsnorm.default`|2|1262.304|—|79.75|
|`tensor_cast.dynamic_quantize_symmetric.default`|10|1020.977|—|78.43|
|`aten.mul.Tensor`|6|851.219|—|78.87|
|`aten.add.Tensor`|3|713.789|—|79.33|
|`aten.cat.default`|1|528.643|—|79.70|
|`tensor_cast.unpermute_tokens.default`|1|526.698|—|79.70|
|`tensor_cast.hc_gated_stream_mean.default`|2|475.859|—|79.33|
|`aten.mm.default`|1|367.751|78.91|7.02|
|`aten.sum.dim_IntList`|3|305.090|—|78.43|
|`tensor_cast.init_routing_v2.default`|1|290.768|—|79.45|

## 40 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.fp8_linear.default`|8|9437.862|79.66|5.16|
|`tensor_cast.qsa_sparse_attention.default`|1|6667.968|78.39|2.18|
|`tensor_cast.grouped_matmul_fp8_swiglu.default`|1|4580.698|79.55|5.74|
|`tensor_cast.all_to_all.default`|2|4036.520|—|20.83|
|`tensor_cast.grouped_matmul_fp8.default`|1|2282.376|79.82|12.68|
|`aten.mul.Tensor`|13|1641.781|—|78.73|
|`tensor_cast.grouped_rmsnorm.default`|2|1262.304|—|79.75|
|`tensor_cast.dynamic_quantize_symmetric.default`|10|1020.977|—|78.43|
|`aten.mm.default`|2|826.189|79.03|6.40|
|`aten.add.Tensor`|6|721.018|—|78.67|
|`tensor_cast.qsa_indexer.default`|1|610.245|76.09|57.13|
|`aten.cat.default`|2|533.265|—|79.40|
|`tensor_cast.unpermute_tokens.default`|1|526.698|—|79.70|
|`tensor_cast.hc_gated_stream_mean.default`|2|475.859|—|79.33|
|`prims.convert_element_type.default`|8|472.438|—|77.29|

## 41 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.fp8_linear.default`|8|10560.122|79.70|4.87|
|`tensor_cast.grouped_matmul_fp8_swiglu.default`|1|4580.698|79.55|5.74|
|`tensor_cast.all_to_all.default`|2|4036.520|—|20.83|
|`tensor_cast.linear_attn_chunk_gated_delta_rule.default`|1|2655.692|72.12|53.32|
|`tensor_cast.grouped_matmul_fp8.default`|1|2282.376|79.82|12.68|
|`tensor_cast.grouped_rmsnorm.default`|2|1262.304|—|79.75|
|`tensor_cast.dynamic_quantize_symmetric.default`|10|1020.977|—|78.43|
|`aten.mul.Tensor`|6|851.219|—|78.87|
|`aten.add.Tensor`|3|713.789|—|79.33|
|`aten.cat.default`|1|528.643|—|79.70|
|`tensor_cast.unpermute_tokens.default`|1|526.698|—|79.70|
|`tensor_cast.hc_gated_stream_mean.default`|2|475.859|—|79.33|
|`aten.mm.default`|1|367.751|78.91|7.02|
|`aten.sum.dim_IntList`|3|305.090|—|78.43|
|`tensor_cast.init_routing_v2.default`|1|290.768|—|79.45|

## 42 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.fp8_linear.default`|8|10560.122|79.70|4.87|
|`tensor_cast.grouped_matmul_fp8_swiglu.default`|1|4580.698|79.55|5.74|
|`tensor_cast.all_to_all.default`|2|4036.520|—|20.83|
|`tensor_cast.linear_attn_chunk_gated_delta_rule.default`|1|2655.692|72.12|53.32|
|`tensor_cast.grouped_matmul_fp8.default`|1|2282.376|79.82|12.68|
|`tensor_cast.grouped_rmsnorm.default`|2|1262.304|—|79.75|
|`tensor_cast.dynamic_quantize_symmetric.default`|10|1020.977|—|78.43|
|`aten.mul.Tensor`|6|851.219|—|78.87|
|`aten.add.Tensor`|3|713.789|—|79.33|
|`aten.cat.default`|1|528.643|—|79.70|
|`tensor_cast.unpermute_tokens.default`|1|526.698|—|79.70|
|`tensor_cast.hc_gated_stream_mean.default`|2|475.859|—|79.33|
|`aten.mm.default`|1|367.751|78.91|7.02|
|`aten.sum.dim_IntList`|3|305.090|—|78.43|
|`tensor_cast.init_routing_v2.default`|1|290.768|—|79.45|

## 43 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.fp8_linear.default`|8|10560.122|79.70|4.87|
|`tensor_cast.grouped_matmul_fp8_swiglu.default`|1|4580.698|79.55|5.74|
|`tensor_cast.all_to_all.default`|2|4036.520|—|20.83|
|`tensor_cast.linear_attn_chunk_gated_delta_rule.default`|1|2655.692|72.12|53.32|
|`tensor_cast.grouped_matmul_fp8.default`|1|2282.376|79.82|12.68|
|`tensor_cast.grouped_rmsnorm.default`|2|1262.304|—|79.75|
|`tensor_cast.dynamic_quantize_symmetric.default`|10|1020.977|—|78.43|
|`aten.mul.Tensor`|6|851.219|—|78.87|
|`aten.add.Tensor`|3|713.789|—|79.33|
|`aten.cat.default`|1|528.643|—|79.70|
|`tensor_cast.unpermute_tokens.default`|1|526.698|—|79.70|
|`tensor_cast.hc_gated_stream_mean.default`|2|475.859|—|79.33|
|`aten.mm.default`|1|367.751|78.91|7.02|
|`aten.sum.dim_IntList`|3|305.090|—|78.43|
|`tensor_cast.init_routing_v2.default`|1|290.768|—|79.45|

## 44 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.fp8_linear.default`|8|9437.862|79.66|5.16|
|`tensor_cast.qsa_sparse_attention.default`|1|6667.968|78.39|2.18|
|`tensor_cast.grouped_matmul_fp8_swiglu.default`|1|4580.698|79.55|5.74|
|`tensor_cast.all_to_all.default`|2|4036.520|—|20.83|
|`tensor_cast.grouped_matmul_fp8.default`|1|2282.376|79.82|12.68|
|`aten.mul.Tensor`|13|1641.781|—|78.73|
|`tensor_cast.grouped_rmsnorm.default`|2|1262.304|—|79.75|
|`tensor_cast.dynamic_quantize_symmetric.default`|10|1020.977|—|78.43|
|`aten.mm.default`|2|826.189|79.03|6.40|
|`aten.add.Tensor`|6|721.018|—|78.67|
|`tensor_cast.qsa_indexer.default`|1|610.245|76.09|57.13|
|`aten.cat.default`|2|533.265|—|79.40|
|`tensor_cast.unpermute_tokens.default`|1|526.698|—|79.70|
|`tensor_cast.hc_gated_stream_mean.default`|2|475.859|—|79.33|
|`prims.convert_element_type.default`|8|472.438|—|77.29|

## 45 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.fp8_linear.default`|8|10560.122|79.70|4.87|
|`tensor_cast.grouped_matmul_fp8_swiglu.default`|1|4580.698|79.55|5.74|
|`tensor_cast.all_to_all.default`|2|4036.520|—|20.83|
|`tensor_cast.linear_attn_chunk_gated_delta_rule.default`|1|2655.692|72.12|53.32|
|`tensor_cast.grouped_matmul_fp8.default`|1|2282.376|79.82|12.68|
|`tensor_cast.grouped_rmsnorm.default`|2|1262.304|—|79.75|
|`tensor_cast.dynamic_quantize_symmetric.default`|10|1020.977|—|78.43|
|`aten.mul.Tensor`|6|851.219|—|78.87|
|`aten.add.Tensor`|3|713.789|—|79.33|
|`aten.cat.default`|1|528.643|—|79.70|
|`tensor_cast.unpermute_tokens.default`|1|526.698|—|79.70|
|`tensor_cast.hc_gated_stream_mean.default`|2|475.859|—|79.33|
|`aten.mm.default`|1|367.751|78.91|7.02|
|`aten.sum.dim_IntList`|3|305.090|—|78.43|
|`tensor_cast.init_routing_v2.default`|1|290.768|—|79.45|

## 46 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.fp8_linear.default`|8|10560.122|79.70|4.87|
|`tensor_cast.grouped_matmul_fp8_swiglu.default`|1|4580.698|79.55|5.74|
|`tensor_cast.all_to_all.default`|2|4036.520|—|20.83|
|`tensor_cast.linear_attn_chunk_gated_delta_rule.default`|1|2655.692|72.12|53.32|
|`tensor_cast.grouped_matmul_fp8.default`|1|2282.376|79.82|12.68|
|`tensor_cast.grouped_rmsnorm.default`|2|1262.304|—|79.75|
|`tensor_cast.dynamic_quantize_symmetric.default`|10|1020.977|—|78.43|
|`aten.mul.Tensor`|6|851.219|—|78.87|
|`aten.add.Tensor`|3|713.789|—|79.33|
|`aten.cat.default`|1|528.643|—|79.70|
|`tensor_cast.unpermute_tokens.default`|1|526.698|—|79.70|
|`tensor_cast.hc_gated_stream_mean.default`|2|475.859|—|79.33|
|`aten.mm.default`|1|367.751|78.91|7.02|
|`aten.sum.dim_IntList`|3|305.090|—|78.43|
|`tensor_cast.init_routing_v2.default`|1|290.768|—|79.45|

## 47 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.fp8_linear.default`|8|10560.122|79.70|4.87|
|`tensor_cast.grouped_matmul_fp8_swiglu.default`|1|4580.698|79.55|5.74|
|`tensor_cast.all_to_all.default`|2|4036.520|—|20.83|
|`tensor_cast.linear_attn_chunk_gated_delta_rule.default`|1|2655.692|72.12|53.32|
|`tensor_cast.grouped_matmul_fp8.default`|1|2282.376|79.82|12.68|
|`tensor_cast.grouped_rmsnorm.default`|2|1262.304|—|79.75|
|`tensor_cast.dynamic_quantize_symmetric.default`|10|1020.977|—|78.43|
|`aten.mul.Tensor`|6|851.219|—|78.87|
|`aten.add.Tensor`|3|713.789|—|79.33|
|`aten.cat.default`|1|528.643|—|79.70|
|`tensor_cast.unpermute_tokens.default`|1|526.698|—|79.70|
|`tensor_cast.hc_gated_stream_mean.default`|2|475.859|—|79.33|
|`aten.mm.default`|1|367.751|78.91|7.02|
|`aten.sum.dim_IntList`|3|305.090|—|78.43|
|`tensor_cast.init_routing_v2.default`|1|290.768|—|79.45|

## 48 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`tensor_cast.fp8_linear.default`|8|9437.862|79.66|5.16|
|`tensor_cast.qsa_sparse_attention.default`|1|6667.968|78.39|2.18|
|`tensor_cast.grouped_matmul_fp8_swiglu.default`|1|4580.698|79.55|5.74|
|`tensor_cast.all_to_all.default`|2|4036.520|—|20.83|
|`tensor_cast.grouped_matmul_fp8.default`|1|2282.376|79.82|12.68|
|`aten.mul.Tensor`|13|1641.781|—|78.73|
|`tensor_cast.grouped_rmsnorm.default`|2|1262.304|—|79.75|
|`tensor_cast.dynamic_quantize_symmetric.default`|10|1020.977|—|78.43|
|`aten.mm.default`|2|826.189|79.03|6.40|
|`aten.add.Tensor`|6|721.018|—|78.67|
|`tensor_cast.qsa_indexer.default`|1|610.245|76.09|57.13|
|`aten.cat.default`|2|533.265|—|79.40|
|`tensor_cast.unpermute_tokens.default`|1|526.698|—|79.70|
|`tensor_cast.hc_gated_stream_mean.default`|2|475.859|—|79.33|
|`prims.convert_element_type.default`|8|472.438|—|77.29|

## 输出及 MTP 尾段 Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|`aten.mm.default`|3|2226.222|65.56|22.20|
|`tensor_cast.grouped_rmsnorm.default`|1|631.152|—|79.75|
|`tensor_cast.hc_gated_stream_mean.default`|1|237.930|—|79.33|
|`aten.index.Tensor`|1|28.216|—|74.33|
|`aten.div.Tensor`|1|8.554|—|61.29|
|`tensor_cast.silu.default`|1|8.554|—|61.29|
|`aten.view.default`|6|0.000|—|—|
|`aten.copy_.default`|2|0.000|—|—|
