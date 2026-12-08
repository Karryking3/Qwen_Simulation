# A3_single-D1-history

[返回索引](README.md)

## Top 15

取上下文中间步。代表 rank 的算子累计 54.111317 ms。

| 排名 | 算子 | 输入 | 输出 | 次数 | 平均µs | 总ms | 占比 | MFU | MBU |
|---|---|---|---|---|---|---|---|---|---|
| 1 | tensor_cast.grouped_matmul_quant_int4_swiglu.default | [8,2048]int8 [1024,1024]int8 [1,1024] [8,1] | [1952,512]bfloat16 | 40 | 265.995027 | 10.639801 | 19.6628% | 4.0931% | 58.8722% |
| 2 | tensor_cast.grouped_matmul_quant_int4.default | [8,512]int8 [256,2048]int8 [1,2048] [8,1] | [1952,2048]bfloat16 | 40 | 142.672396 | 5.706896 | 10.5466% | 3.8155% | 57.8973% |
| 3 | tensor_cast.qsa_sparse_attention.default | [244,4096]bfloat16 ×2 [8056,128,2,256]bfloat16 [244,512]int32 [61,133]int64 | [244,4096]bfloat16 | 13 | 251.715437 | 3.272301 | 6.0473% | 18.6759% | 58.8082% |
| 4 | tensor_cast.grouped_matmul_swiglu.default | [8,2048]bfloat16 [2048,1024]bfloat16 | [1952,512]bfloat16 | 3 | 1031.72105 | 3.095163 | 5.7200% | 2.2423% | 59.7092% |
| 5 | tensor_cast.linear_attn_chunk_gated_delta_rule.default | ×3 [1,244,32,128]bfloat16 [1,244,32]bfloat16 [1,244,32] | [1,244,32,128]bfloat16 [0] | 30 | 102.475942 | 3.074278 | 5.6814% | 14.4796% | 33.6524% |
| 6 | aten.mm.default | [61,2048]bfloat16 [2048,248320]bfloat16 | [61,248320]bfloat16 | 3 | 997.546362 | 2.992639 | 5.5305% | 17.5747% | 59.6993% |
| 7 | tensor_cast.grouped_rmsnorm.default | [1,244,8192]bfloat16 [8192]bfloat16 | [1,244,8192]bfloat16 | 90 | 24.739793 | 2.226581 | 4.1148% | — | 55.1495% |
| 8 | tensor_cast.grouped_matmul.default | [8,512]bfloat16 [512,2048]bfloat16 | [1952,2048]bfloat16 | 3 | 523.094748 | 1.569284 | 2.9001% | 2.2113% | 59.4265% |
| 9 | aten.mm.default | [244,2048]bfloat16 [2048,8192]bfloat16 | [244,8192]bfloat16 | 34 | 41.523367 | 1.411794 | 2.6091% | 55.7143% | 52.7752% |
| 10 | aten.add.Tensor | ×2 [1,244,8192]bfloat16 | [1,244,8192]bfloat16 | 88 | 13.362135 | 1.175868 | 2.1731% | — | 51.0194% |
| 11 | aten.mm.default | [244,8192]bfloat16 [8192,256]bfloat16 | [244,256]bfloat16 | 90 | 12.879377 | 1.159144 | 2.1421% | 22.4530% | 36.7069% |
| 12 | aten.mm.default | [244,256]bfloat16 [256,8192]bfloat16 | [244,8192]bfloat16 | 90 | 12.879377 | 1.159144 | 2.1421% | 22.4530% | 36.7069% |
| 13 | aten.mm.default | [244,4096]bfloat16 [4096,2048]bfloat16 | [244,2048]bfloat16 | 46 | 23.735106 | 1.091815 | 2.0177% | 48.7347% | 47.3605% |
| 14 | aten.mm.default | [244,2048]bfloat16 [2048,248320]bfloat16 | [244,248320]bfloat16 | 1 | 1084.360178 | 1.08436 | 2.0039% | 64.6707% | 59.7233% |
| 15 | tensor_cast.hc_gated_stream_mean.default | ×2 [1,244,8192]bfloat16 | [1,244,2048]bfloat16 | 87 | 10.521602 | 0.915379 | 1.6917% | — | 48.5949% |

## 逐层调用

| 顺序 | 本步形状与报告 | 全量CSV |
|---|---|---|
| 1 | [A3_single-D1-3-61-4-16896](A3_single-D1-3-61-4-16896/README.md) | [下载](A3_single-D1-3-61-4-16896/calls.csv.gz) |
