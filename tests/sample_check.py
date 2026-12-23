# 這份程式碼在做：每次執行都從 rent_data_final.csv 隨機抽取「全新」1,000 筆覆蓋儲存，並印出摘要與異常關鍵字掃描
import pandas as pd

df = pd.read_csv("data/rent_data_final.csv", encoding="utf-8-sig", low_memory=False)

cols = [
    "縣市", "鄉鎮市區", "建物型態", "租賃年",
    "純房屋月租金", "純房屋坪數", "每坪月租金",
    "屋齡", "屋齡缺失", "所在樓層", "總樓層數", "樓層比例",
    "是否社宅", "是否續租", "有無電梯", "有無管理員", "備註"
]

# 移除 random_state，讓每次執行都抽到全新的隨機樣本
sample_1000 = df[cols].sample(1000)

out_path = "tests/sample_final_1000.csv"
sample_1000.to_csv(out_path, index=False, encoding="utf-8-sig")
print(f"已隨機抽出全新 1,000 筆並覆蓋儲存至：{out_path}\n")

print("=== 1,000 筆隨機樣本統計摘要 ===")
print(sample_1000[["純房屋月租金", "純房屋坪數", "每坪月租金", "屋齡", "所在樓層", "樓層比例"]].describe().round(2).to_string())

print("\n=== 關鍵標籤分佈（筆數） ===")
print(f"是否社宅=1：{sample_1000['是否社宅'].sum()} 筆 | 是否續租=1：{sample_1000['是否續租'].sum()} 筆")
print(f"屋齡缺失=1：{sample_1000['屋齡缺失'].sum()} 筆 | 全棟(-1)：{(sample_1000['所在樓層'] == -1).sum()} 筆 | 地下層(0)：{(sample_1000['所在樓層'] == 0).sum()} 筆")

suspect_kw = ["親友", "員工", "共有人", "無法分算", "無法拆算", "短租", "飯店式", "免租"]
notes = sample_1000["備註"].fillna("")
print("\n=== 備註殘留可疑關鍵字掃描 ===")
for kw in suspect_kw:
    hit = notes.str.contains(kw, regex=False).sum()
    print(f"關鍵字「{kw}」：{hit} 筆")