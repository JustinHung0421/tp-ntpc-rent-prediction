import pandas as pd

# 讀取原始資料並改第一欄名稱
df = pd.read_csv(
    "data/rent_data_raw.csv",
    header=1,
    encoding="utf-8-sig",
    low_memory=False,
)
df = df.rename(columns={df.columns[0]: "來源檔案"})

# 先把合併殘留的中英文重複標題列印出來確認數量
title_rows = df["鄉鎮市區"].isin(
    ["The villages and towns urban district", "鄉鎮市區"]
)
print(f"總列數（含重複標題）：{len(df):,}")
print(f"殘留的中/英文標題列數：{title_rows.sum():,}")

# 暫時排除標題列再檢查唯一性
df_valid = df[~title_rows].copy()
print(f"排除標題列後實際資料筆數：{len(df_valid):,}")

# 1. 檢查「完全一模一樣」的重複列
print(f"\n[1] 完全重複的列數：{df_valid.duplicated().sum():,}")

# 2. 檢查「忽略來源檔案後」完全一樣的重複列（抓跨檔案重複）
cols_no_src = [c for c in df_valid.columns if c != "來源檔案"]
print(
    f"[2] 忽略來源檔案後，內容完全相同的重複列數：{df_valid.duplicated(subset=cols_no_src).sum():,}"
)

# 3. 檢查「編號」的唯一性
print(f"\n[3] 「編號」缺值數：{df_valid['編號'].isna().sum():,}")
print(f"    「編號」不重複數量（nunique）：{df_valid['編號'].nunique():,}")
dup_ids = df_valid["編號"].duplicated(keep=False) & df_valid["編號"].notna()
print(f"    「編號」有重複的總列數：{dup_ids.sum():,}")

# 4. 如果真的有重複編號，印出前 5 筆看看長怎樣
if dup_ids.sum() > 0:
    print("\n重複編號範例（前 6 筆）：")
    print(
        df_valid[dup_ids]
        .sort_values("編號")[["來源檔案", "編號", "鄉鎮市區", "租賃年月日", "總額元"]]
        .head(6)
    )

# 5. 順便看一眼 14 個來源檔案各幾筆，確認沒漏掉或多載入某個檔案
print("\n各來源檔案筆數：")
print(df_valid["來源檔案"].value_counts().sort_index())

# 檢查 step 1 清洗結果
df1 = pd.read_csv("data/rent_data_step1.csv", encoding="utf-8-sig", low_memory=False)
print(f"\n=== Step 1 驗證 ===")
print(f"筆數：{len(df1):,}（預期 104,838）")
print(f"欄位數：{df1.shape[1]}（預期 29）")
print(f"是否還有重複標題列：{df1['鄉鎮市區'].isin(['The villages and towns urban district', '鄉鎮市區']).sum()}")
print(f"縣市分佈：\n{df1['縣市'].value_counts(dropna=False)}")

# 驗證 Step 2 中繼檔（rent_data_step2.csv）的筆數、欄位、住宅白名單、特殊備註排除與純房屋數值是否正確
df2 = pd.read_csv("data/rent_data_step2.csv", encoding="utf-8-sig", low_memory=False)
print("\n=== Step 2 驗證 ===")
print(f"筆數：{len(df2):,}（預期 83,523）")
print(f"欄位數：{df2.shape[1]}（預期 35）")

# 1. 檢查交易標的與建物型態
print(f"交易標的種類：{df2['交易標的'].unique().tolist()}")
print(f"建物型態種類：{df2['建物型態'].unique().tolist()}")

# 2. 檢查特殊關鍵字是否已清乾淨（預期為 0）
exclude_keywords = (
    "親友|員工|共有人|特殊關係|"
    "含有多個門牌且未個別計算租金|"
    "車位面積無法分算|車位坪數無法拆算|"
    "短租|最低租期非一年|飯店式管理|"
    "免租裝潢期|免租金裝修期|裝潢期免租|租賃期間有約定不同租金"
)
leftover = df2["備註"].fillna("").astype(str).str.contains(exclude_keywords, regex=True).sum()
print(f"殘留特殊備註筆數：{leftover}（預期 0）")

# 3. 檢查純房屋租金、坪數與車位面積無異常
print(f"純房屋月租金 <= 0 筆數：{(df2['純房屋月租金'] <= 0).sum()}（預期 0）")
print(f"純房屋坪數 <= 0 筆數：{(df2['純房屋坪數'] <= 0).sum()}（預期 0）")
print(f"車位面積 > 100 m2 筆數：{(df2['車位面積平方公尺'] > 100).sum()}（預期 0）")

# 4. 檢查新增特徵
print(f"是否社宅分佈：{df2['是否社宅'].value_counts().to_dict()}")
print(f"是否續租分佈：{df2['是否續租'].value_counts().to_dict()}")

# 這份程式碼在做：驗證最終建模資料集（rent_data_final.csv）的筆數、欄位、極端值邊界、樓層比例修正標記與關鍵欄位無缺失值
df3 = pd.read_csv("data/rent_data_final.csv", encoding="utf-8-sig", low_memory=False)
print("\n=== Step 3 最終驗證 ===")
print(f"筆數：{len(df3):,}（預期 81,919）")
print(f"欄位數：{df3.shape[1]}（預期 43）")

check_cols = ["屋齡", "所在樓層", "總樓層數", "樓層比例", "純房屋月租金", "純房屋坪數", "每坪月租金"]
print(f"關鍵欄位缺失值總數：{df3[check_cols].isna().sum().sum()}（預期 0）")
print(f"樓層比例 > 1.0 筆數：{(df3['樓層比例'] > 1.0).sum()}（預期 0）")
print(f"樓層比例最小值：{df3['樓層比例'].min()}（預期 -1.0）")
print(f"坪數越界（< 3 或 > 120）筆數：{((df3['純房屋坪數'] < 3) | (df3['純房屋坪數'] > 120)).sum()}（預期 0）")
print(f"每坪租金越界（< 300 或 > 5000）筆數：{((df3['每坪月租金'] < 300) | (df3['每坪月租金'] > 5000)).sum()}（預期 0）")

# 這份程式碼在做：檢查最終建模資料集（rent_data_final.csv）中各「租賃年」的筆數分佈與 113 年資料佔比
print("\n=== 租賃年分佈檢查（確認 113 年與跨期資料量） ===")
year_counts = df3["租賃年"].value_counts(dropna=False).sort_index()
year_pct = (df3["租賃年"].value_counts(dropna=False, normalize=True).sort_index() * 100).round(2)
year_summary = pd.DataFrame({"筆數": year_counts, "比例(%)": year_pct})
print(year_summary)

count_113 = (df3["租賃年"] == 113).sum()
print(f"\n113 年資料共：{count_113:,} 筆（佔 {count_113 / len(df3) * 100:.2f}%）")