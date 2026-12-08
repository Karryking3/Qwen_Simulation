# A3_dual-D1-history

[返回索引](README.md)

## Top 15

取上下文中间步。代表 rank 的算子累计 53.848528 ms。

| 排名 | 算子 | 输入 | 输出 | 次数 | 平均µs | 总ms | 占比 | MFU | MBU |
|---|---|---|---|---|---|---|---|---|---|
| 1 | tensor_cast.grouped_matmul_quant_int4_swiglu.default | [8,2048]int8 [1024,1024]int8 [1,1024] [8,1] | [1920,512]bfloat16 | 40 | 265.901773 | 10.636071 | 19.7518% | 4.0274% | 58.8718% |
| 2 | tensor_cast.grouped_matmul_quant_int4.default | [8,512]int8 [256,2048]int8 [1,2048] [8,1] | [1920,2048]bfloat16 | 40 | 142.532576 | 5.701303 | 10.5877% | 3.7566% | 57.8952% |
| 3 | tensor_cast.qsa_sparse_attention.default | [240,4096]bfloat16 ×2 [7924,128,2,256]bfloat16 [240,512]int32 [60,133]int64 | [240,4096]bfloat16 | 13 | 247.670922 | 3.219722 | 5.9792% | 18.6698% | 58.7887% |
| 4 | tensor_cast.grouped_matmul_swiglu.default | [8,2048]bfloat16 [2048,1024]bfloat16 | [1920,512]bfloat16 | 3 | 1031.56583 | 3.094697 | 5.7470% | 2.2059% | 59.7092% |
| 5 | tensor_cast.linear_attn_chunk_gated_delta_rule.default | ×3 [1,240,32,128]bfloat16 [1,240,32]bfloat16 [1,240,32] | [1,240,32,128]bfloat16 [0] | 30 | 102.351038 | 3.070531 | 5.7022% | 14.4973% | 33.6202% |
| 6 | aten.mm.default | [60,2048]bfloat16 [2048,248320]bfloat16 | [60,248320]bfloat16 | 3 | 997.07197 | 2.991216 | 5.5549% | 17.2948% | 59.6991% |
| 7 | tensor_cast.grouped_rmsnorm.default | [1,240,8192]bfloat16 [8192]bfloat16 | [1,240,8192]bfloat16 | 90 | 24.367264 | 2.193054 | 4.0726% | — | 55.0754% |
| 8 | tensor_cast.grouped_matmul.default | [8,512]bfloat16 [512,2048]bfloat16 | [1920,2048]bfloat16 | 3 | 522.939528 | 1.568819 | 2.9134% | 2.1757% | 59.4263% |
| 9 | aten.mm.default | [240,2048]bfloat16 [2048,8192]bfloat16 | [240,8192]bfloat16 | 34 | 41.445757 | 1.409156 | 2.6169% | 54.9036% | 52.7616% |
| 10 | aten.add.Tensor | ×2 [1,240,8192]bfloat16 | [1,240,8192]bfloat16 | 88 | 13.175871 | 1.159477 | 2.1532% | — | 50.8924% |
| 11 | aten.mm.default | [240,8192]bfloat16 [8192,256]bfloat16 | [240,256]bfloat16 | 90 | 12.815349 | 1.153381 | 2.1419% | 22.1953% | 36.5906% |
| 12 | aten.mm.default | [240,256]bfloat16 [256,8192]bfloat16 | [240,8192]bfloat16 | 90 | 12.815349 | 1.153381 | 2.1419% | 22.1953% | 36.5906% |
| 13 | aten.mm.default | [240,4096]bfloat16 [4096,2048]bfloat16 | [240,2048]bfloat16 | 46 | 23.68854 | 1.089673 | 2.0236% | 48.0300% | 47.3356% |
| 14 | aten.mm.default | [240,2048]bfloat16 [2048,248320]bfloat16 | [240,248320]bfloat16 | 1 | 1082.462609 | 1.082463 | 2.0102% | 63.7220% | 59.7229% |
| 15 | tensor_cast.hc_gated_stream_mean.default | ×2 [1,240,8192]bfloat16 | [1,240,2048]bfloat16 | 87 | 10.381903 | 0.903226 | 1.6773% | — | 48.4414% |

## 逐层调用

| 顺序 | 本步形状与报告 | 全量CSV |
|---|---|---|
| 1 | [A3_single-D1-3-60-4-16896](A3_single-D1-3-60-4-16896/README.md) | [下载](A3_single-D1-3-60-4-16896/calls.csv.gz) |
