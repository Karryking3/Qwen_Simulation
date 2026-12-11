# 仿真 98 组结果

## KV Cache 精度与 MTP 参数

| 平台与结果组 | 主 K/V 缓存 | Indexer KV | 仿真配置 |
|---|---|---|---|
| A3 752T、A5 950DT（`scan`） | INT8（C8） | 模型默认 dtype，未单独量化 | `--quantize-attention-action INT8` |
| H20、H200 主结果（`nv`） | NVFP4（C4）容量与读取量模型 | FP8（C8）容量与读取量模型 | 底图为 BF16，主 KV 按 0.5625 B/元素，Indexer 按 1 B/元素折算 |
| H20、H200 对照（`scan`） | FP8（C8） | 模型默认 dtype，未单独量化 | `--quantize-attention-action FP8` |

上述配置用于各平台对应的纯 P 和纯 D。NVIDIA 主结果中的 NVFP4 与 Indexer FP8 是仿真折算，底图算子命令使用 `--quantize-attention-action DISABLED`。

所有 MTP3 纯 D 统一配置 `--num-speculative-tokens 3 --acceptance-length 2.1`。每步平均接受 2.1 个草稿 token，按三个草稿位置整体折算为 **70%**。计入目标模型每步额外生成的 1 个 token，平均有效输出为 **3.1 token/步**。70% 是仿真假设，逐位置接受率和实测接受率未采集。


**A3 752T 的纯 D 使用 C8（INT8 KV Cache）**，仿真参数为 `--quantize-attention-action INT8`。128K、MTP3、4 张物理卡的最优点为 TP1/DP8/EP8、全局并发 160、TPOT 17.2406 ms、单卡 2,320.11 output TPS。11 月 27 日的 BF16 KV 基线为 1,655.22 output TPS/卡（并发 88）。两轮显存预留也有变化，40.2% 为各自最优点的差值。


> [!important] Decode 仿真环境修正
> 下方纯 D 已按 PyTorch 2.10 重新寻优，见 [[纯D MoE融合复核]]。


|组别|状态|TPS/整卡|时延 ms|全局并发|剩余 GiB|并行策略|
|---|---|---:|---:|---:|---:|---|
|nv/D128K_H200_16_mtp0|exit 0|152.93|19.6167|48|115.870|TP=1 / PP=1 / DP=16 / EP=16 / MOE-TP=1 / MOE-DP=1|
|nv/D128K_H200_16_mtp3|exit 0|2409.87|19.9181|768|55.960|TP=1 / PP=1 / DP=16 / EP=16 / MOE-TP=1 / MOE-DP=1 / MTP=3/acc=2.1|
|nv/D128K_H200_4_mtp0|exit 0|515.67|19.3923|40|87.530|TP=1 / PP=1 / DP=4 / EP=4 / MOE-TP=1 / MOE-DP=1|
|nv/D128K_H200_4_mtp3|exit 0|4723.48|15.6664|296|1.070|TP=1 / PP=1 / DP=4 / EP=4 / MOE-TP=1 / MOE-DP=1 / MTP=3/acc=2.1|
|nv/D128K_H200_8_mtp0|exit 0|1259.31|19.8521|200|86.060|TP=1 / PP=1 / DP=8 / EP=8 / MOE-TP=1 / MOE-DP=1|
|nv/D128K_H200_8_mtp3|exit 0|5395.05|15.9405|688|1.020|TP=1 / PP=1 / DP=8 / EP=8 / MOE-TP=1 / MOE-DP=1 / MTP=3/acc=2.1|
|nv/D128K_H20_16_mtp0|exit 0|126.68|19.7342|40|75.300|TP=2 / PP=1 / DP=8 / EP=8 / MOE-TP=2 / MOE-DP=1|
|nv/D128K_H20_16_mtp3|exit 0|1359.30|17.6561|384|43.450|TP=1 / PP=1 / DP=16 / EP=16 / MOE-TP=1 / MOE-DP=1 / MTP=3/acc=2.1|
|nv/D128K_H20_4_mtp0|exit 0|405.60|19.7237|32|47.120|TP=1 / PP=1 / DP=4 / EP=4 / MOE-TP=1 / MOE-DP=1|
|nv/D128K_H20_4_mtp3|exit 0|1960.90|19.8888|156|2.300|TP=1 / PP=1 / DP=4 / EP=4 / MOE-TP=1 / MOE-DP=1 / MTP=3/acc=2.1|
|nv/D128K_H20_8_mtp0|exit 0|556.68|19.7601|88|58.070|TP=1 / PP=1 / DP=8 / EP=8 / MOE-TP=1 / MOE-DP=1|
|nv/D128K_H20_8_mtp3|exit 0|2206.07|19.9450|352|11.000|TP=1 / PP=1 / DP=8 / EP=8 / MOE-TP=1 / MOE-DP=1 / MTP=3/acc=2.1|
|nv/D16K_H200_16_mtp0|exit 0|154.13|19.4641|48|118.580|TP=1 / PP=1 / DP=16 / EP=16 / MOE-TP=1 / MOE-DP=1|
|nv/D16K_H200_16_mtp3|exit 0|2595.11|19.6523|816|107.640|TP=1 / PP=1 / DP=16 / EP=16 / MOE-TP=1 / MOE-DP=1 / MTP=3/acc=2.1|
|nv/D16K_H200_4_mtp0|exit 0|563.94|19.5057|44|96.420|TP=1 / PP=1 / DP=4 / EP=4 / MOE-TP=1 / MOE-DP=1|
|nv/D16K_H200_4_mtp3|exit 0|7017.86|19.9491|560|70.810|TP=1 / PP=1 / DP=4 / EP=4 / MOE-TP=1 / MOE-DP=1 / MTP=3/acc=2.1|
|nv/D16K_H200_8_mtp0|exit 0|2253.25|19.9711|360|105.950|TP=1 / PP=1 / DP=8 / EP=8 / MOE-TP=1 / MOE-DP=1|
|nv/D16K_H200_8_mtp3|exit 0|7507.46|19.9801|1200|84.130|TP=1 / PP=1 / DP=8 / EP=8 / MOE-TP=1 / MOE-DP=1 / MTP=3/acc=2.1|
|nv/D16K_H20_16_mtp0|exit 0|139.07|19.7743|44|78.420|TP=4 / PP=1 / DP=4 / EP=4 / MOE-TP=4 / MOE-DP=1|
|nv/D16K_H20_16_mtp3|exit 0|1453.39|19.9534|464|68.730|TP=1 / PP=1 / DP=16 / EP=16 / MOE-TP=1 / MOE-DP=1 / MTP=3/acc=2.1|
|nv/D16K_H20_4_mtp0|exit 0|450.82|19.9636|36|54.200|TP=1 / PP=1 / DP=4 / EP=4 / MOE-TP=1 / MOE-DP=1|
|nv/D16K_H20_4_mtp3|exit 0|2152.58|19.9760|172|44.040|TP=1 / PP=1 / DP=4 / EP=4 / MOE-TP=1 / MOE-DP=1 / MTP=3/acc=2.1|
|nv/D16K_H20_8_mtp0|exit 0|756.12|19.8380|120|67.470|TP=1 / PP=1 / DP=8 / EP=8 / MOE-TP=1 / MOE-DP=1|
|nv/D16K_H20_8_mtp3|exit 0|2409.09|19.9246|384|58.180|TP=1 / PP=1 / DP=8 / EP=8 / MOE-TP=1 / MOE-DP=1 / MTP=3/acc=2.1|
|nv/P128K_H200_16_mtp0|exit 0|20775.07|14193.1620|48|7.970|TP=1 / PP=2 / DP=8 / EP=8 / MOE-TP=1 / MOE-DP=1|
|nv/P128K_H200_4_mtp0|exit 0|21850.06|11997.4021|8|65.080|TP=1 / PP=1 / DP=4 / EP=4 / MOE-TP=1 / MOE-DP=1|
|nv/P128K_H200_8_mtp0|exit 0|21670.27|13606.7460|24|0.960|TP=1 / PP=2 / DP=4 / EP=4 / MOE-TP=1 / MOE-DP=1|
|nv/P128K_H20_16_mtp0|exit 0|3657.62|8958.8182|4|65.520|TP=4 / PP=1 / DP=4 / EP=16 / MOE-TP=1 / MOE-DP=1|
|nv/P128K_H20_4_mtp0|exit 0|10115.72|12957.2637|4|38.990|TP=1 / PP=1 / DP=4 / EP=4 / MOE-TP=1 / MOE-DP=1|
|nv/P128K_H20_8_mtp0|exit 0|9913.38|13221.7237|8|53.040|TP=1 / PP=1 / DP=8 / EP=8 / MOE-TP=1 / MOE-DP=1|
|nv/P128K_hit90_H200_16_mtp0|exit 0|203544.54|6921.8720|320|22.390|TP=1 / PP=2 / DP=8 / EP=8 / MOE-TP=1 / MOE-DP=1|
|nv/P128K_hit90_H200_4_mtp0|exit 0|231711.80|6928.8720|92|1.300|TP=1 / PP=2 / DP=2 / EP=2 / MOE-TP=1 / MOE-DP=1|
|nv/P128K_hit90_H200_8_mtp0|exit 0|212522.74|6937.8000|168|15.360|TP=1 / PP=2 / DP=4 / EP=4 / MOE-TP=1 / MOE-DP=1|
|nv/P128K_hit90_H20_16_mtp0|exit 0|45197.46|5799.9720|32|71.330|TP=1 / PP=1 / DP=16 / EP=16 / MOE-TP=1 / MOE-DP=1|
|nv/P128K_hit90_H20_4_mtp0|exit 0|100990.33|6489.3340|20|42.550|TP=1 / PP=1 / DP=4 / EP=4 / MOE-TP=1 / MOE-DP=1|
|nv/P128K_hit90_H20_8_mtp0|exit 0|98946.01|6623.4100|40|56.600|TP=1 / PP=1 / DP=8 / EP=8 / MOE-TP=1 / MOE-DP=1|
|nv/P16K_H200_16_mtp0|exit 0|21302.25|1922.1890|56|24.940|TP=1 / PP=2 / DP=8 / EP=8 / MOE-TP=1 / MOE-DP=1|
|nv/P16K_H200_4_mtp0|exit 0|24440.54|1842.8820|16|3.860|TP=1 / PP=2 / DP=2 / EP=2 / MOE-TP=1 / MOE-DP=1|
|nv/P16K_H200_8_mtp0|exit 0|22280.66|1837.7530|28|17.920|TP=1 / PP=2 / DP=4 / EP=4 / MOE-TP=1 / MOE-DP=1|
|nv/P16K_H20_16_mtp0|exit 0|4205.45|1947.9463|8|76.640|TP=2 / PP=1 / DP=8 / EP=16 / MOE-TP=1 / MOE-DP=1|
|nv/P16K_H20_4_mtp0|exit 0|10396.43|1575.9258|4|53.350|TP=1 / PP=1 / DP=4 / EP=4 / MOE-TP=1 / MOE-DP=1|
|nv/P16K_H20_8_mtp0|exit 0|10169.76|1611.0513|8|67.400|TP=1 / PP=1 / DP=8 / EP=8 / MOE-TP=1 / MOE-DP=1|
|scan/D128K_A3_8_mtp0|exit 0|251.49|19.8815|20|41.980|TP=2 / PP=1 / DP=4 / EP=4 / MOE-TP=2 / MOE-DP=1|
|scan/D128K_A3_8_mtp3|exit 0|2320.11|17.2406|160|1.050|TP=1 / PP=1 / DP=8 / EP=8 / MOE-TP=1 / MOE-DP=1 / MTP=3/acc=2.1|
|scan/D128K_A5_4_mtp0|exit 0|750.75|19.9800|60|40.820|TP=1 / PP=1 / DP=4 / EP=4 / MOE-TP=1 / MOE-DP=1|
|scan/D128K_A5_4_mtp3|exit 0|2680.40|11.1924|120|0.610|TP=1 / PP=1 / DP=4 / EP=4 / MOE-TP=1 / MOE-DP=1 / MTP=3/acc=2.1|
|scan/D128K_H200_16_mtp0|exit 0|151.63|19.7851|48|113.900|TP=1 / PP=1 / DP=16 / EP=16 / MOE-TP=1 / MOE-DP=1|
|scan/D128K_H200_16_mtp3|exit 0|2225.26|19.7730|704|24.720|TP=1 / PP=1 / DP=16 / EP=16 / MOE-TP=1 / MOE-DP=1 / MTP=3/acc=2.1|
|scan/D128K_H200_4_mtp0|exit 0|501.16|19.9537|40|80.940|TP=1 / PP=1 / DP=4 / EP=4 / MOE-TP=1 / MOE-DP=1|
|scan/D128K_H200_4_mtp3|exit 0|3329.16|13.5169|180|0.230|TP=1 / PP=1 / DP=4 / EP=4 / MOE-TP=1 / MOE-DP=1 / MTP=3/acc=2.1|
|scan/D128K_H200_8_mtp0|exit 0|901.79|19.9603|144|81.450|TP=1 / PP=1 / DP=8 / EP=8 / MOE-TP=1 / MOE-DP=1|
|scan/D128K_H200_8_mtp3|exit 0|3905.44|13.3148|416|0.660|TP=1 / PP=1 / DP=8 / EP=8 / MOE-TP=1 / MOE-DP=1 / MTP=3/acc=2.1|
|scan/D128K_H20_16_mtp0|exit 0|114.45|19.6589|36|70.810|TP=4 / PP=1 / DP=4 / EP=4 / MOE-TP=4 / MOE-DP=1|
|scan/D128K_H20_16_mtp3|exit 0|1330.00|18.7970|400|21.610|TP=1 / PP=1 / DP=16 / EP=16 / MOE-TP=1 / MOE-DP=1 / MTP=3/acc=2.1|
|scan/D128K_H20_4_mtp0|exit 0|362.13|19.3301|28|43.540|TP=1 / PP=1 / DP=4 / EP=4 / MOE-TP=1 / MOE-DP=1|
|scan/D128K_H20_4_mtp3|exit 0|1531.48|15.6711|96|1.270|TP=1 / PP=1 / DP=4 / EP=4 / MOE-TP=1 / MOE-DP=1 / MTP=3/acc=2.1|
|scan/D128K_H20_8_mtp0|exit 0|453.16|19.8604|72|54.220|TP=1 / PP=1 / DP=8 / EP=8 / MOE-TP=1 / MOE-DP=1|
|scan/D128K_H20_8_mtp3|exit 0|1869.32|16.5836|248|1.710|TP=1 / PP=1 / DP=8 / EP=8 / MOE-TP=1 / MOE-DP=1 / MTP=3/acc=2.1|
|scan/D16K_A3_8_mtp0|exit 0|400.15|19.9925|32|45.710|TP=2 / PP=1 / DP=4 / EP=8 / MOE-TP=1 / MOE-DP=1|
|scan/D16K_A3_8_mtp3|exit 0|4033.96|19.8316|320|31.790|TP=1 / PP=1 / DP=8 / EP=8 / MOE-TP=1 / MOE-DP=1 / MTP=3/acc=2.1|
|scan/D16K_A5_4_mtp0|exit 0|1501.47|19.9804|120|59.700|TP=1 / PP=1 / DP=4 / EP=4 / MOE-TP=1 / MOE-DP=1|
|scan/D16K_A5_4_mtp3|exit 0|5726.71|19.9067|456|32.250|TP=1 / PP=1 / DP=4 / EP=4 / MOE-TP=1 / MOE-DP=1 / MTP=3/acc=2.1|
|scan/D16K_H200_16_mtp0|exit 0|153.96|19.4857|48|118.330|TP=1 / PP=1 / DP=16 / EP=16 / MOE-TP=1 / MOE-DP=1|
|scan/D16K_H200_16_mtp3|exit 0|2575.72|19.8003|816|102.250|TP=1 / PP=1 / DP=16 / EP=16 / MOE-TP=1 / MOE-DP=1 / MTP=3/acc=2.1|
|scan/D16K_H200_4_mtp0|exit 0|561.65|19.5850|44|95.490|TP=1 / PP=1 / DP=4 / EP=4 / MOE-TP=1 / MOE-DP=1|
|scan/D16K_H200_4_mtp3|exit 0|6769.93|19.9411|540|57.330|TP=1 / PP=1 / DP=4 / EP=4 / MOE-TP=1 / MOE-DP=1 / MTP=3/acc=2.1|
|scan/D16K_H200_8_mtp0|exit 0|1909.24|19.9032|304|103.670|TP=1 / PP=1 / DP=8 / EP=8 / MOE-TP=1 / MOE-DP=1|
|scan/D16K_H200_8_mtp3|exit 0|7260.37|19.8337|1152|69.860|TP=1 / PP=1 / DP=8 / EP=8 / MOE-TP=1 / MOE-DP=1 / MTP=3/acc=2.1|
|scan/D16K_H20_16_mtp0|exit 0|138.44|19.8635|44|77.950|TP=4 / PP=1 / DP=4 / EP=4 / MOE-TP=4 / MOE-DP=1|
|scan/D16K_H20_16_mtp3|exit 0|1420.94|19.7053|448|65.930|TP=1 / PP=1 / DP=16 / EP=16 / MOE-TP=1 / MOE-DP=1 / MTP=3/acc=2.1|
|scan/D16K_H20_4_mtp0|exit 0|413.85|19.3308|32|53.660|TP=1 / PP=1 / DP=4 / EP=4 / MOE-TP=1 / MOE-DP=1|
|scan/D16K_H20_4_mtp3|exit 0|2116.77|19.8415|168|39.760|TP=1 / PP=1 / DP=4 / EP=4 / MOE-TP=1 / MOE-DP=1 / MTP=3/acc=2.1|
|scan/D16K_H20_8_mtp0|exit 0|751.52|19.9597|120|66.200|TP=1 / PP=1 / DP=8 / EP=8 / MOE-TP=1 / MOE-DP=1|
|scan/D16K_H20_8_mtp3|exit 0|2375.15|19.7882|376|53.370|TP=1 / PP=1 / DP=8 / EP=8 / MOE-TP=1 / MOE-DP=1 / MTP=3/acc=2.1|
|scan/P128K_A3_8_mtp0|exit 0|11237.03|11664.2945|4|32.590|TP=2 / PP=1 / DP=4 / EP=8 / MOE-TP=1 / MOE-DP=1|
|scan/P128K_A5_4_mtp0|exit 0|21577.31|12149.0571|8|32.410|TP=1 / PP=1 / DP=4 / EP=4 / MOE-TP=1 / MOE-DP=1|
|scan/P128K_H200_16_mtp0|exit 0|20776.54|14192.1560|48|9.660|TP=1 / PP=2 / DP=8 / EP=8 / MOE-TP=1 / MOE-DP=1|
|scan/P128K_H200_4_mtp0|exit 0|21851.69|11996.5073|8|63.770|TP=1 / PP=1 / DP=4 / EP=4 / MOE-TP=1 / MOE-DP=1|
|scan/P128K_H200_8_mtp0|exit 0|21671.87|13605.7390|24|2.650|TP=1 / PP=2 / DP=4 / EP=4 / MOE-TP=1 / MOE-DP=1|
|scan/P128K_H20_16_mtp0|exit 0|3657.73|8958.5665|4|65.190|TP=4 / PP=1 / DP=4 / EP=16 / MOE-TP=1 / MOE-DP=1|
|scan/P128K_H20_4_mtp0|exit 0|10116.16|12956.6975|4|38.340|TP=1 / PP=1 / DP=4 / EP=4 / MOE-TP=1 / MOE-DP=1|
|scan/P128K_H20_8_mtp0|exit 0|9913.81|13221.1575|8|52.380|TP=1 / PP=1 / DP=8 / EP=8 / MOE-TP=1 / MOE-DP=1|
|scan/P128K_hit90_A3_8_mtp0|exit 0|141673.26|5551.0265|24|35.760|TP=1 / PP=1 / DP=8 / EP=8 / MOE-TP=1 / MOE-DP=1|
|scan/P128K_hit90_A5_4_mtp0|exit 0|215429.68|6692.6339|44|30.920|TP=1 / PP=1 / DP=4 / EP=4 / MOE-TP=1 / MOE-DP=1|
|scan/P128K_hit90_H200_16_mtp0|exit 0|203542.78|6921.9320|320|24.080|TP=1 / PP=2 / DP=8 / EP=8 / MOE-TP=1 / MOE-DP=1|
|scan/P128K_hit90_H200_4_mtp0|exit 0|231709.51|6928.9400|92|2.990|TP=1 / PP=2 / DP=2 / EP=2 / MOE-TP=1 / MOE-DP=1|
|scan/P128K_hit90_H200_8_mtp0|exit 0|212520.81|6937.8630|168|17.050|TP=1 / PP=2 / DP=4 / EP=4 / MOE-TP=1 / MOE-DP=1|
|scan/P128K_hit90_H20_16_mtp0|exit 0|45198.34|5799.8588|32|70.020|TP=1 / PP=1 / DP=16 / EP=16 / MOE-TP=1 / MOE-DP=1|
|scan/P128K_hit90_H20_4_mtp0|exit 0|100994.74|6489.0508|20|39.270|TP=1 / PP=1 / DP=4 / EP=4 / MOE-TP=1 / MOE-DP=1|
|scan/P128K_hit90_H20_8_mtp0|exit 0|98950.24|6623.1269|40|53.320|TP=1 / PP=1 / DP=8 / EP=8 / MOE-TP=1 / MOE-DP=1|
|scan/P16K_A3_8_mtp0|exit 0|11625.61|1409.3017|4|44.920|TP=2 / PP=1 / DP=4 / EP=8 / MOE-TP=1 / MOE-DP=1|
|scan/P16K_A5_4_mtp0|exit 0|22367.00|1465.0156|8|62.000|TP=1 / PP=1 / DP=4 / EP=4 / MOE-TP=1 / MOE-DP=1|
|scan/P16K_H200_16_mtp0|exit 0|21303.80|1922.0490|56|25.150|TP=1 / PP=2 / DP=8 / EP=8 / MOE-TP=1 / MOE-DP=1|
|scan/P16K_H200_4_mtp0|exit 0|24442.58|1842.7280|16|4.070|TP=1 / PP=2 / DP=2 / EP=2 / MOE-TP=1 / MOE-DP=1|
|scan/P16K_H200_8_mtp0|exit 0|22282.36|1837.6130|28|18.130|TP=1 / PP=2 / DP=4 / EP=4 / MOE-TP=1 / MOE-DP=1|
|scan/P16K_H20_16_mtp0|exit 0|4205.54|1947.9069|8|76.600|TP=2 / PP=1 / DP=8 / EP=16 / MOE-TP=1 / MOE-DP=1|
|scan/P16K_H20_4_mtp0|exit 0|10396.90|1575.8550|4|53.270|TP=1 / PP=1 / DP=4 / EP=4 / MOE-TP=1 / MOE-DP=1|
|scan/P16K_H20_8_mtp0|exit 0|10170.20|1610.9805|8|67.320|TP=1 / PP=1 / DP=8 / EP=8 / MOE-TP=1 / MOE-DP=1|
