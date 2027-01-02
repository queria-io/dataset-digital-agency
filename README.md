# デジタル庁（政策ダッシュボード）

デジタル庁がサイトで公開する、政策ダッシュボードと調査のデータ、重点計画・活動報告・会議の資料の PDF を収録した Queria のデータセット（`queria/digital_agency`）です。毎週取り直します。

| テーブル | 内容 |
| --- | --- |
| `water_supply.indicators_by_utility_annual` | 水道料金、料金回収率、老朽化した管路の割合、耐震化率などの指標。事業者別（2014 年度から） |
| `water_supply.survey_items_by_utility_annual` | 損益計算書、貸借対照表、費用の内訳、施設の規模など、指標の元になる調査の値 |
| `water_supply.utilities_annual` | 水道事業者の経営主体、給水人口の規模、主な水源、類似団体の区分 |
| `administrative_procedures.procedures` | 国の法令に基づく行政手続の一覧。オンライン化の状況、件数、手数料、添付書類 |
| `childcare.enrollment_by_city_annual` | 市区町村ごとの保育所等の申込者、定員、利用児童、待機児童（2015 年度から） |
| `healthcare.indicators_monthly` | マイナ保険証、電子カルテ、電子処方箋、医療費助成のオンライン資格確認の全国の指標 |
| `healthcare.electronic_prescription_adoption_by_prefecture_monthly`<br>`healthcare.electronic_prescription_adoption_by_city_monthly` | 電子処方箋を導入している病院・診療所・薬局の数と割合 |
| `healthcare.dispensing_results_by_prefecture_monthly` | 電子処方箋管理サービスに登録された調剤結果の数 |
| `healthcare.electronic_medical_record_adoption_by_prefecture` | 電子カルテを導入している病院と医科診療所の数と割合 |
| `healthcare.refill_prescriptions_by_prefecture_annual`<br>`healthcare.refill_prescription_survey_answers` | リフィル処方箋の発行件数と、認知や利用の調査 |
| `healthcare.medical_subsidies_by_prefecture`<br>`healthcare.medical_subsidies_by_city` | 医療費助成のオンライン資格確認に対応している自治体。制度別 |
| `healthcare.medical_subsidy_facilities` | 医療費助成のオンライン資格確認を導入している病院・診療所・薬局 |
| `healthcare.medical_subsidy_verifications_by_local_government_monthly` | 医療費助成のオンライン資格確認の件数 |
| `nursing_care.indicators_annual`<br>`nursing_care.technology_adoption_by_prefecture`<br>`nursing_care.productivity_add_on_annual` | 介護の現場でのテクノロジーの導入、残業時間、離職率など |
| `education.school_affairs_digitalization_by_school_board_annual` | 校務をデジタル化した小中学校の割合。設置者別（2023 年度から） |
| `education.high_school_entrance_digitalization_by_prefecture` | 高校入試の手続のデジタル化。都道府県別 |
| `local_government.digital_transformation_by_local_government`<br>`local_government.online_application_rates_by_local_government` | 自治体の DX の進み具合と、手続ごとのオンライン申請率 |
| `local_government.front_yard_reform_by_prefecture` | 書かない窓口、予約システムなど、窓口の改革の取組 |
| `local_government.joint_procurements` | 都道府県と市区町村が共同で調達したシステムの一覧 |
| `local_government.open_data_sites` | 自治体のオープンデータのサイトの一覧 |
| `child_welfare.family_support_indicators_by_prefecture_annual`<br>`child_welfare.child_consultations_by_prefecture_annual`<br>`child_welfare.child_abuse_consultations_by_prefecture_annual` | 市区町村のこども家庭相談の体制と、相談の件数 |
| `digital_identity.my_number_card_indicators_monthly`<br>`digital_identity.my_number_card_indicators_annual`<br>`digital_identity.my_number_card_local_services_annual` | マイナンバーカードの保有枚数と利用 |
| `digital_identity.public_money_accounts_monthly`<br>`digital_identity.gbiz_ids_monthly` | 公金受取口座の登録と、GビズID の利用 |
| `public_money_accounts.financial_institutions` | 公金受取口座を登録できる金融機関と、4 桁の金融機関コード |
| `public_money_accounts.financial_institution_changes`<br>`public_money_accounts.financial_institution_listings` | 一覧への追加・名称変更・削除の履歴（2022 年 5 月から）と、名前ごとの掲載期間 |
| `analog_regulations.provisions`<br>`analog_regulations.recording_media_provisions` | 目視や書面の掲示、記録媒体での提出を求める法令の条項と見直しの状況 |
| `local_finance.comments_by_city_annual`<br>`local_finance.comments_by_prefecture_annual` | 自治体が財政指標の増減の理由を書いた文 |
| `white_papers.documents`<br>`white_papers.pages` | 重点計画と活動報告の PDF（2021 年から）と、ページごとの文字起こし |
| `councils.materials`<br>`councils.pages` | [会議等](https://www.digital.go.jp/councils)の一覧にある会議の資料の PDF と、府省が作った資料のページごとの文字起こし |

```sql
-- 給水の費用を料金でまかなえていない水道事業者
SELECT prefecture, utility_name, cost_recovery_ratio, household_charge_20m3_20mm_yen, aged_pipeline_ratio
FROM digital_agency.water_supply.indicators_by_utility_annual
WHERE fiscal_year = 2024 AND business_type = '末端給水事業' AND cost_recovery_ratio < 1
ORDER BY cost_recovery_ratio
LIMIT 20
```

```sql
-- 名前の一部で金融機関コードを探す。一覧の英字には全角と半角がある
SELECT financial_institution_code, name, branch_name, institution_type
FROM digital_agency.public_money_accounts.financial_institutions
WHERE name LIKE '%ＵＦＪ%' OR name LIKE '%UFJ%'
ORDER BY financial_institution_code
```

```sql
-- 2024 年 1 月 1 日の一覧で、コード 0117 に載っていた名前
SELECT name, branch_name, listed_from, listed_until
FROM digital_agency.public_money_accounts.financial_institution_listings
WHERE financial_institution_code = '0117'
  AND (listed_from IS NULL OR listed_from <= DATE '2024-01-01')
  AND (listed_until IS NULL OR listed_until > DATE '2024-01-01')
```

- 金融機関の一覧は、公金受取口座を登録できる金融機関に限られます。支店コードとカナはありません。漁協などは 1 つのコードを複数の組合が使うので、名前と店舗名も合わせて見てください
- 金融機関の更新履歴と掲載期間の日付は、一覧が更新された日です。合併や名称変更の日ではありません
- 水道の `local_government_code` は、企業団では一部事務組合のコードです。市区町村の表とは結合できません
- 水道の割合の列は 1 を 100% とする小数です
- 月次の表と財政の分析コメントは、配布元のファイルに載らなくなった分の行も残します
- 保育と医療のファイルには市区町村の名前だけがあります。コードは、同じサイトの「地方財政（市町村ごと）に関するダッシュボード」の一覧から付けています
- 会議の資料のうち、企業・団体・有識者が出したものと作成者が分からないものは、題名とリンクだけです
- PDF の文字起こしのうち、文字の入っていないページは国立国会図書館の [NDLOCR-Lite](https://github.com/ndl-lab/ndlocr-lite)（CC BY 4.0）で画像から読んだもので、読み誤りがあります（`transcription` が `ocr`）

## 出典と利用条件

デジタル庁のウェブサイトの[政策データダッシュボード](https://www.digital.go.jp/resources/govdashboard)と[Japan Dashboard](https://www.digital.go.jp/resources/japandashboard)などのデータを加工して作成しています。掲載ページの一覧は [datapackage.json](datapackage.json) の `sources` にあり、各行の `source_url` 列に元のファイルの URL を入れています。デジタル庁のウェブサイトの[コピーライトポリシー](https://www.digital.go.jp/copyright-policy)は公共データ利用規約（第 1.0 版）です。使うときは出典と加工したことを書いてください。

## ライセンス

このリポジトリのコードのライセンスは [MIT](LICENSE.md) です。データには適用されません。データの利用条件は、出典の説明を確認してください。
