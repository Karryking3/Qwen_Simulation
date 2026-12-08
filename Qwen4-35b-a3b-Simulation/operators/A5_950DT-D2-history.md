# A5_950DT-D2-history

[返回索引](README.md)

## Top 15

取上下文中间步。代表 rank 的算子累计 21.127976 ms。

| 排名 | 算子 | 输入 | 输出 | 次数 | 平均µs | 总ms | 占比 | MFU | MBU |
|---|---|---|---|---|---|---|---|---|---|
| 1 | tensor_cast.grouped_matmul_mxfp4_swiglu_quant.default | [3,2048]int4 [2048,1024]int4 [64,1024]float8_e8m0fnu [3,64]float8_e8m0fnu | [768,512]int4 [768,16]float8_e8m0fnu | 40 | 86.359176 | 3.454367 | 16.3497% | 2.1561% | 75.3682% |
| 2 | tensor_cast.grouped_matmul_mxfp4.default | [3,512]int4 [512,2048]int4 [16,2048]float8_e8m0fnu [3,16]float8_e8m0fnu | [768,2048]bfloat16 | 40 | 46.4846 | 1.859384 | 8.8006% | 2.0028% | 71.3950% |
| 3 | tensor_cast.linear_attn_chunk_gated_delta_rule.default | ×3 [1,96,32,128]bfloat16 [1,96,32]bfloat16 [1,96,32] | [1,96,32,128]bfloat16 [0] | 30 | 53.675852 | 1.610276 | 7.6215% | 6.3671% | 12.9307% |
| 4 | tensor_cast.qsa_sparse_attention.default | [96,4096]bfloat16 ×2 [24674,128,2,256]bfloat16 [96,512]int32 [24,1029]int64 | [96,4096]bfloat16 | 13 | 80.219532 | 1.042854 | 4.9359% | 83.9544% | 29.0896% |
| 5 | tensor_cast.grouped_matmul_swiglu.default | [3,2048]bfloat16 [2048,1024]bfloat16 | [768,512]bfloat16 | 3 | 311.293368 | 0.93388 | 4.4201% | 2.3953% | 78.7150% |
| 6 | aten.mm.default | [24,2048]bfloat16 [2048,248320]bfloat16 | [24,248320]bfloat16 | 3 | 297.498153 | 0.892494 | 4.2242% | 18.9939% | 78.6555% |
| 7 | tensor_cast.qsa_indexer.default | [96,4,128]bfloat16 [24674,128,128]bfloat16 [24,1029]int64 | [96,512]int32 | 10 | 80.537591 | 0.805376 | 3.8119% | 4.6421% | 75.0334% |
| 8 | aten.mm.default | [96,8192]bfloat16 [8192,256]bfloat16 | [96,256]bfloat16 | 90 | 6.653098 | 0.598779 | 2.8341% | 14.0095% | 19.8776% |
| 9 | aten.mm.default | [96,256]bfloat16 [256,8192]bfloat16 | [96,8192]bfloat16 | 90 | 6.653098 | 0.598779 | 2.8341% | 14.0095% | 19.8776% |
| 10 | aten.mm.default | [96,2048]bfloat16 [2048,512]bfloat16 | [96,512]bfloat16 | 92 | 5.735745 | 0.527689 | 2.4976% | 8.1251% | 10.2619% |
| 11 | aten.mm.default | [96,2048]bfloat16 [2048,8192]bfloat16 | [96,8192]bfloat16 | 34 | 15.095537 | 0.513248 | 2.4292% | 49.3957% | 53.5021% |
| 12 | tensor_cast.grouped_matmul.default | [3,512]bfloat16 [512,2048]bfloat16 | [768,2048]bfloat16 | 3 | 158.705478 | 0.476116 | 2.2535% | 2.3492% | 77.4796% |
| 13 | aten.mm.default | [96,8192]bfloat16 [8192,4]bfloat16 | [96,4]bfloat16 | 86 | 5.46588 | 0.470066 | 2.2248% | 0.2664% | 6.8187% |
| 14 | aten.mm.default | [96,4096]bfloat16 [4096,2048]bfloat16 | [96,2048]bfloat16 | 46 | 10.103648 | 0.464768 | 2.1998% | 36.9002% | 40.4103% |
| 15 | tensor_cast.grouped_rmsnorm.default | [1,96,8192]bfloat16 [8192]bfloat16 | [1,96,8192]bfloat16 | 90 | 4.686866 | 0.421818 | 1.9965% | — | 45.8620% |

## 逐层调用

| 顺序 | 本步形状与报告 | 全量CSV |
|---|---|---|
| 1 | [A5_950DT-D2-3-24-4-131584](A5_950DT-D2-3-24-4-131584/README.md) | [下载](A5_950DT-D2-3-24-4-131584/calls.csv.gz) |
