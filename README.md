# デジタル庁（政策ダッシュボード）

デジタル庁がサイトで公開する、政策ダッシュボードと調査のデータを収録した Queria のデータセット（`queria/digital_agency`）です。毎週取り直します。

| テーブル | 内容 |
| --- | --- |
| `water_supply.indicators_by_utility_annual` | 水道料金、料金回収率、老朽化した管路の割合、耐震化率などの指標。事業者別（2014 年度から） |
| `water_supply.survey_items_by_utility_annual` | 損益計算書、貸借対照表、費用の内訳、施設の規模など、指標の元になる調査の値 |
| `water_supply.utilities_annual` | 水道事業者の経営主体、給水人口の規模、主な水源、類似団体の区分 |
| `administrative_procedures.procedures` | 国の法令に基づく行政手続の一覧。オンライン化の状況、件数、手数料、添付書類 |
| `childcare.enrollment_by_city_annual` | 市区町村ごとの保育所等の申込者、定員、利用児童、待機児童（2015 年度から） |

```sql
-- 給水の費用を料金でまかなえていない水道事業者
SELECT prefecture, utility_name, cost_recovery_ratio, household_charge_20m3_20mm_yen, aged_pipeline_ratio
FROM digital_agency.water_supply.indicators_by_utility_annual
WHERE fiscal_year = 2024 AND business_type = '末端給水事業' AND cost_recovery_ratio < 1
ORDER BY cost_recovery_ratio
LIMIT 20
```

- 水道の `local_government_code` は、企業団では一部事務組合のコードです。市区町村の表とは結合できません
- 水道の割合の列は 1 を 100% とする小数です
- 保育のファイルには市区町村の名前だけがあります。コードは、同じサイトの「地方財政（市町村ごと）に関するダッシュボード」の一覧から付けています

## 出典と利用条件

[水道事業等の経営状況に関するダッシュボード](https://www.digital.go.jp/resources/govdashboard/watersupply)、[行政手続等の棚卸調査結果等](https://www.digital.go.jp/resources/procedures-survey-results)、[保育提供体制に関するダッシュボード](https://www.digital.go.jp/resources/govdashboard/childcare)、[地方財政（市町村ごと）に関するダッシュボード](https://www.digital.go.jp/resources/japandashboard/municipal-finance)（デジタル庁）を加工して作成しています。デジタル庁のウェブサイトの[コピーライトポリシー](https://www.digital.go.jp/copyright-policy)は公共データ利用規約（第 1.0 版）です。使うときは出典と加工したことを書いてください。
