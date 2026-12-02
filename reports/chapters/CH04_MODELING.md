# CH04 MODELING

**Phụ trách:** Trúc Chi.
**Trạng thái báo cáo Chương 4:** Đang hoàn thiện `reports/chapters/CH04_MODELING.md`, bao gồm các mục 4.1–4.6.

## 4.1 Quy trình đánh giá theo thời gian
### 4.1.1. Phương pháp chia dữ liệu Train/Validation/Test

Trong bài toán dự đoán nguy cơ giao hàng trễ, dữ liệu đơn hàng được hình thành và cập nhật theo thời gian. Do đó, việc phân chia dữ liệu cần đảm bảo tính tuần tự nhằm phản ánh đúng điều kiện vận hành thực tế, trong đó mô hình được huấn luyện trên các đơn hàng trong quá khứ và sử dụng để dự đoán những đơn hàng phát sinh sau đó.

Đề tài áp dụng phương pháp chia dữ liệu theo thời gian (*Temporal Split*) thay vì chia ngẫu nhiên. Phương pháp này giúp hạn chế nguy cơ rò rỉ dữ liệu (*Data Leakage*), đồng thời đảm bảo dữ liệu huấn luyện không chứa các đơn hàng xuất hiện sau thời điểm đánh giá.

Dữ liệu đầu vào được tiếp nhận từ kết quả xử lý dữ liệu tại Chương 3, lưu trong tệp `orders_model_ready.csv`, bao gồm **96.456 dòng** và **37 cột**, trong đó mỗi dòng tương ứng với một đơn hàng được xác định thông qua mã `order_id`. Quá trình phân chia dựa trên thời điểm phê duyệt đơn hàng `order_approved_at`. Các đơn hàng được sắp xếp theo thứ tự thời gian tăng dần trước khi chia thành ba tập dữ liệu.

Theo cấu hình thực nghiệm, dữ liệu ban đầu được phân chia theo tỷ lệ **70% Train, 15% Validation và 15% Test**. Tỷ lệ trên được áp dụng trước khi kiểm soát *Label Maturity*. Vì vậy, số lượng mẫu thực tế của các tập Train và Validation có thể giảm sau quá trình lọc.

Mỗi tập đảm nhận một vai trò riêng:

- **Tập Train:** Sử dụng để huấn luyện mô hình và xác định các tham số tiền xử lý.
- **Tập Validation:** Sử dụng để đánh giá, điều chỉnh siêu tham số và lựa chọn ngưỡng phân loại.
- **Tập Test:** Được giữ độc lập để đánh giá khả năng tổng quát hóa của mô hình sau khi hoàn tất quá trình lựa chọn.

Quá trình phân chia dữ liệu được thực hiện thông qua hàm `get_shared_splits()` trong tệp `src/experiment.py`. Đây là hàm dùng chung cho cả ba mô hình nhằm đảm bảo các thành viên sử dụng cùng một cấu hình dữ liệu trong quá trình thực nghiệm.

**Đoạn mã: Thực hiện chia dữ liệu theo thời gian.**

```python
a, b = int(len(df) * 0.70), int(len(df) * 0.85)
    raw_train, raw_val, test = df.iloc[:a], df.iloc[a:b], df.iloc[b:]
```

*(Nguồn: Tệp src/experiment.py, hàm get_shared_splits().)*

Trong đoạn mã trên, hai vị trí phân chia a và b được xác định lần lượt tại 70% và 85% tổng số mẫu. Sau khi dữ liệu được sắp xếp theo thời gian, hàm iloc được sử dụng để lấy các đơn hàng tương ứng với từng khoảng vị trí. Nhờ đó, tập Train chứa các đơn hàng phát sinh sớm nhất, tiếp theo là tập Validation và cuối cùng là tập Test.

Sau khi phân chia, tập Train và Validation tiếp tục được kiểm tra điều kiện trưởng thành của nhãn (Label Maturity) nhằm đảm bảo kết quả giao hàng thực tế đã được hình thành tại thời điểm sử dụng dữ liệu. Vì vậy, số lượng đơn hàng thực tế của hai tập này giảm so với tỷ lệ phân chia ban đầu.


![Sơ đồ phân chia dữ liệu theo thời gian](../figures/temporal_split.png)

**Hình 4.1. Quy trình phân chia dữ liệu theo thời gian (Temporal Split).**

Kết quả phân chia dữ liệu trước và sau khi kiểm soát Label Maturity được trình bày trong bảng sau:

| Tập dữ liệu | Số đơn trước lọc | Số đơn bị loại | Số đơn sau lọc |
| --- | --- | --- | --- |
| Train | 67.519 | 3.103 | 64.416 |
| Validation | 14.468 | 1.917 | 12.551 |
| Test | 14.469 | 0 | 14.469 |
| Tổng cộng | 96.456 | 5.020 | 91.436 |

**Bảng 4.1.Kết quả phân chia dữ liệu Train/Validation/Test.**

*(Nguồn: Kết quả thực nghiệm Notebook 04 – Trúc Chi)*

Kết quả cho thấy từ 96.456 đơn hàng ban đầu, có 91.436 đơn hàng được sử dụng sau khi kiểm soát nhãn. Trong đó, tập Train gồm 64.416 đơn hàng, tập Validation gồm 12.551 đơn hàng và tập Test gồm 14.469 đơn hàng.

Để xác nhận tính hợp lệ của kết quả phân chia dữ liệu, nhóm tiến hành kiểm tra sự trùng lặp mã đơn hàng giữa ba tập dữ liệu, thứ tự thời gian, danh sách đặc trưng đầu vào và số lượng đơn hàng sau khi phân chia.

**Đoạn mã: kiểm tra Temporal Split**

```python
print("===== KIEM TRA TEMPORAL SPLIT =====")
# 1. Kiem tra so luong du lieu
print("Train:", len(train))
print("Validation:", len(val))
print("Test:", len(test))
# 2. Kiem tra order_id trung lap
train_ids = set(train["order_id"])
val_ids = set(val["order_id"])
test_ids = set(test["order_id"])
assert train["order_id"].notna().all()
assert val["order_id"].notna().all()
assert test["order_id"].notna().all()
assert train["order_id"].is_unique
assert val["order_id"].is_unique
assert test["order_id"].is_unique
assert train_ids.isdisjoint(val_ids)
assert train_ids.isdisjoint(test_ids)
assert val_ids.isdisjoint(test_ids)
print("\nPASS: Khong trung order_id giua 3 tap")
# 3. Kiem tra thu tu thoi gian
time_col = "order_approved_at"
train_time = pd.to_datetime(train[time_col])
val_time = pd.to_datetime(val[time_col])
test_time = pd.to_datetime(test[time_col])
assert train_time.notna().all()
assert val_time.notna().all()
assert test_time.notna().all()
assert train_time.max() <= val_time.min()
assert val_time.max() <= test_time.min()
print("PASS: Train -> Validation -> Test theo thoi gian")
# 4. Doc Feature Whitelist tu file JSON
whitelist_path = next(
    (ROOT / "data").rglob("feature_whitelist.json"),
    None
)
if whitelist_path is None:
    raise FileNotFoundError(
        "Khong tim thay feature_whitelist.json"
    )
with open(whitelist_path, "r", encoding="utf-8-sig") as f:
    whitelist = json.load(f)
# 5. Kiem tra 5 Feature dung chung
assert isinstance(whitelist, list)
assert len(FEATURES) == 5
assert FEATURES == whitelist
for data in [train, val, test]:
    assert all(col in data.columns for col in FEATURES)
print("PASS: Ca 3 tap su dung cung 5 Feature")
# 6. Doi chieu so luong du lieu
model_ready_path = (
    ROOT / "data" / "processed" / "orders_model_ready.csv"
)
model_ready_ids = pd.read_csv(
    model_ready_path,
    usecols=["order_id"]
)["order_id"]
all_split_ids = train_ids | val_ids | test_ids
assert all_split_ids.issubset(set(model_ready_ids))
total = len(train) + len(val) + len(test)
excluded = len(model_ready_ids) - total
assert excluded >= 0
print("\n===== THONG KE DU LIEU =====")
print("Model-Ready:", len(model_ready_ids))
print("Sau khi chia:", total)
print("Khong thuoc 3 tap:", excluded)
# 7. Kiem tra Split ID
assert split_id == split_info["split_id"]
print("\nShared Split ID:", split_id)
print("\nPASS: Kiem tra 4.1.1 hoan thanh")
```
**Bảng 4.2. Kết quả kiểm tra quá trình phân chia dữ liệu theo thời gian.**

```text
===== KIỂM TRA TEMPORAL SPLIT =====
Train: 64416
Validation: 12551
Test: 14469

PASS: Không trùng order_id giữa 3 tập
PASS: Train -> Validation -> Test theo thời gian
PASS: Cả 3 tập sử dụng cùng 5 Feature

===== THỐNG KÊ DỮ LIỆU =====
Model-Ready: 96456
Sau khi chia: 91436
Không thuộc 3 tập: 5020

Shared Split ID: 72c64fdd7b6de725a531
PASS: Kiểm tra 4.1.1 hoàn thành
```
*(Nguồn: Notebook 04_TRUC_CHI_chuong_4.ipynb, Cell 21)*

Kết quả kiểm tra xác nhận không có mã đơn hàng bị trùng lặp giữa ba tập dữ liệu. Đồng thời, các tập dữ liệu đảm bảo thứ tự thời gian và sử dụng chung năm đặc trưng đầu vào đã được lựa chọn tại Chương 3. Số lượng đơn hàng sau khi phân chia cũng phù hợp với cấu hình thực nghiệm của nhóm.

Việc áp dụng phương pháp Temporal Split tạo cơ sở để các mô hình Dummy Classifier, Random Forest và MLP sử dụng cùng một bộ dữ liệu phân chia, đảm bảo tính nhất quán và công bằng trong quá trình so sánh kết quả thực nghiệm. Đồng thời, phương pháp này giúp mô phỏng phù hợp hơn với bài toán dự đoán nguy cơ giao hàng trễ trong thực tế.

### 4.1.2. Xác định Cutoff và kiểm soát Label Maturity

#### 4.1.2.1. Xác định các mốc thời gian Cutoff

Trong quá trình chia dữ liệu theo thời gian, nhóm sử dụng các mốc Cutoff để xác định ranh giới giữa tập Train, Validation và Test. Các mốc này được xác định tự động dựa trên thời điểm phê duyệt đơn hàng (order_approved_at) trong bộ dữ liệu Olist.

Cụ thể, sau khi sắp xếp 96.456 đơn hàng theo thời gian tăng dần, nhóm xác định hai vị trí phân chia tương ứng với 70% và 85% tổng số mẫu. Thời điểm phê duyệt sớm nhất của tập Validation và tập Test lần lượt được chọn làm hai mốc Cutoff.

- `Cutoff 1`: Thời điểm phê duyệt sớm nhất của tập Validation, được sử dụng làm mốc kiểm soát nhãn của tập Train.

- `Cutoff 2`: Thời điểm phê duyệt sớm nhất của tập Test, được sử dụng làm mốc kiểm soát nhãn của tập Validation.

Hai mốc thời gian được xác định tự động thông qua hàm get_shared_splits() trong tệp src/experiment.py, dựa trên dữ liệu thực tế thay vì lựa chọn thủ công.

**Đoạn mã: Xác định các mốc thời gian Cutoff.**

```python
validation_start = raw_val["order_approved_at"].min()
    test_start = test["order_approved_at"].min()
```

*(Nguồn: Tệp src/experiment.py, hàm get_shared_splits().)*

Trong đoạn mã trên, hàm `min()` được sử dụng để lấy thời điểm phê duyệt đơn hàng sớm nhất trong từng tập dữ liệu. Biến `validation_start` lưu thời điểm bắt đầu của tập Validation trước khi kiểm soát Label Maturity, trong khi biến `test_start` lưu thời điểm bắt đầu của tập Test. Hai giá trị này được sử dụng làm cơ sở để kiểm tra tính hợp lệ của nhãn trong các bước thực nghiệm tiếp theo.

Kết quả thực nghiệm xác định được các mốc thời gian như sau:

| Mốc thời gian | Giá trị Cutoff | Ý nghĩa |
|---|---|---|
| *Cutoff 1* | 16/04/2018 09:31:24 | Thời điểm bắt đầu Validation |
| *Cutoff 2* | 21/06/2018 12:41:03 | Thời điểm bắt đầu Test |

**Bảng 4.3. Các mốc thời gian Cutoff trong quá trình thực nghiệm.**

Kết quả cho thấy `Cutoff 1` xảy ra trước `Cutoff 2`, phù hợp với trình tự phân chia dữ liệu Train, Validation và Test. Hai mốc thời gian này được xác định dựa trên dữ liệu lịch sử Olist trong `giai đoạn 2016–2018` và không phụ thuộc vào thời điểm thực hiện đồ án.

#### 4.1.2.2. Kiểm soát Label Maturity

Kiểm soát Label Maturity (nhãn đã hình thành) nhằm đảm bảo kết quả giao hàng thực tế đã được biết tại thời điểm sử dụng dữ liệu để huấn luyện hoặc lựa chọn mô hình.

Đối với bài toán phân loại nguy cơ giao hàng trễ, nhãn `is_late` được xác định bằng cách so sánh ngày giao thực tế với ngày giao dự kiến. Tuy nhiên, tại một thời điểm nhất định, những đơn hàng chưa được giao sẽ chưa có kết quả cuối cùng để xác định nhãn.

Nếu sử dụng những đơn hàng này để huấn luyện hoặc lựa chọn mô hình, quá trình thực nghiệm có thể sử dụng thông tin chưa xuất hiện tại thời điểm tương ứng, dẫn đến nguy cơ rò rỉ dữ liệu (Data Leakage).

Do đó, áp dụng hai điều kiện:

- **Tập Train:** Chỉ giữ lại các đơn hàng có thời điểm giao thực tế (`order_delivered_customer_date`) trước Cutoff 1.

- **Tập Validation:** Chỉ giữ lại các đơn hàng có thời điểm giao thực tế (`order_delivered_customer_date`) trước Cutoff 2.

- **Tập Test:** Được giữ nguyên để phục vụ quá trình đánh giá cuối cùng, không sử dụng để huấn luyện, lựa chọn mô hình hoặc điều chỉnh ngưỡng phân loại.

Quá trình kiểm soát Label Maturity được thực hiện trong hàm `get_shared_splits()` thuộc tệp `src/experiment.py`.

**Đoạn mã: Kiểm soát Label Maturity trên tập Train và Validation.**

```python
train = raw_train.loc[
        raw_train["order_delivered_customer_date"] < validation_start
    ].copy()
    val = raw_val.loc[
        raw_val["order_delivered_customer_date"] < test_start
    ].copy()
    test = test.copy()
```

*(Nguồn: Tệp src/experiment.py, hàm get_shared_splits().)*

**Đoạn mã: Kiểm tra tính hợp lệ của nhãn sau khi lọc dữ liệu.**

```python
# Kiem tra cac moc thoi gian Cutoff
print("===== KIEM TRA CUTOFF =====")
validation_start = pd.to_datetime(
    split_info["validation_start"]
)
test_start = pd.to_datetime(
    split_info["test_start"]
)
print("Validation start:", validation_start)
print("Test start:", test_start)
assert validation_start < test_start
# Kiem tra Label Maturity
train_delivery = pd.to_datetime(
    train["order_delivered_customer_date"]
)
val_delivery = pd.to_datetime(
    val["order_delivered_customer_date"]
)
assert train_delivery.notna().all()
assert val_delivery.notna().all()
assert (train_delivery < validation_start).all()
assert (val_delivery < test_start).all()
print("\nPASS: Train khong dung nhan tuong lai")
print("PASS: Validation khong dung nhan tuong lai")
# Thong ke cac don bi loai
excluded_train = split_info["excluded_train_unmatured"]
excluded_val = split_info["excluded_validation_unmatured"]
total_excluded = excluded_train + excluded_val
print("\n===== LABEL MATURITY =====")
print("Train bi loai:", excluded_train)
print("Validation bi loai:", excluded_val)
print("Tong so don bi loai:", total_excluded)
# Doi chieu so luong
model_ready_n = len(
    pd.read_csv(
        PROCESSED / "orders_model_ready.csv",
        usecols=["order_id"]
    )
)
assert (
    len(train) + len(val) + len(test) + total_excluded
    == model_ready_n
)
assert split_info["n_train"] == len(train)
assert split_info["n_validation"] == len(val)
assert split_info["n_test"] == len(test)
print("\nPASS: So luong du lieu khop metadata")
```

*(Nguồn: Notebook 04_TRUC_CHI_chuong_4.ipynb, Cell 23.)*

Kết quả kiểm soát Label Maturity:

Từ 67.519 đơn hàng thuộc tập Train ban đầu, có 3.103 đơn bị loại do thời điểm giao thực tế không trước Cutoff 1, còn lại 64.416 đơn. Tương tự, tập Validation ban đầu có 14.468 đơn hàng, trong đó 1.917 đơn bị loại do thời điểm giao thực tế không trước Cutoff 2, còn lại 12.551 đơn. Như vậy, có tổng cộng 5.020 đơn hàng được loại khỏi hai tập Train và Validation do chưa đáp ứng điều kiện Label Maturity tại các thời điểm tương ứng.

**Bảng 4.4. Kết quả kiểm tra Cutoff và Label Maturity.**

```text
===== KIỂM TRA CUTOFF =====
Validation start: 2018-04-16 09:31:24
Test start:       2018-06-21 12:41:03

PASS: Train không dùng nhãn tương lai
PASS: Validation không dùng nhãn tương lai

===== LABEL MATURITY =====
Train bị loại:       3103
Validation bị loại:  1917
Tổng số đơn bị loại: 5020

PASS: Số lượng dữ liệu khớp metadata
```

*(Nguồn: Kết quả thực nghiệm Notebook 04_TRUC_CHI_chuong_4.ipynb, Cell 23.)*

Kết quả kiểm tra cho thấy các điều kiện Label Maturity trên tập Train và Validation đều được đáp ứng. Đồng thời, số lượng đơn hàng sau khi lọc phù hợp với thông tin được lưu trong metadata của quá trình chia dữ liệu.

Việc kiểm soát Label Maturity giúp hạn chế nguy cơ rò rỉ thông tin tương lai (Data Leakage), đảm bảo mô hình chỉ được huấn luyện hoặc lựa chọn dựa trên những kết quả giao hàng đã hình thành tại thời điểm tương ứng.

### 4.1.3. Cấu hình thực nghiệm và kiểm tra tính nhất quán

Sau khi hoàn tất quá trình chia dữ liệu thời gian và kiểm soát Label Maturity, nhóm thống nhất cấu hình thực nghiệm để đảm bảo tính nhất quán và khả năng tái lập kết quả giữa các mô hình Dummy Classifier, Random Forest và MLP.

Đối với mô hình có yếu tố ngẫu nhiên như Random Forest và MLP, nhóm sử dụng tham số `random_state = 42` (Seed) để kiểm soát các quá trình ngẫu nhiên trong quá trình huấn luyện. Riêng phương phápTemporal Split không sử dụng Seed do dữ liệu được sắp xếp và phân chia theo thứ tự thời điểm phê duyệt đơn hàng `order_approved_at` và mã đơn hàng `order_id`, thay vì thực hiện chia ngẫu nhiên.

Nhóm sử dụng Split ID để xác định bộ dữ liệu chia chung. Mã này được tạo dựa trên thông tin cấu hình, bao gồm mã SHA256 của dữ liệu, danh sách đặc trưng, các mốc Cutoff và số lượng mẫu. Đồng thời, thông tin cấu hình được lưu trong tệp `split_metadata.json`, còn danh sách đơn hàng thuộc từng tập được lưu trong tệp `split_manifest.csv`.

- *SHA256*: Là mã băm được tạo từ nội dung tệp dữ liệu, dùng để kiểm tra dữ liệu có bị thay đổi so với phiên bản đã thống nhất hay không.

- *Split ID*: Là mã định danh được tạo dựa trên cấu hình chia dữ liệu, bao gồm mã SHA256, danh sách đặc trưng, các mốc Cutoff, số lượng mẫu và phiên bản giao thức. Mã này giúp các thành viên xác nhận đang sử dụng cùng một cấu hình chia dữ liệu.

- *Split Metadata*: Lưu thông tin cấu hình thực nghiệm trong tệp split_metadata.json.

- *Split Manifest*: Lưu danh sách mã đơn hàng và tập dữ liệu tương ứng của từng đơn trong tệp `split_manifest.csv`.

Cấu hình thực nghiệm chung được trình bày trong bảng sau:

| Thành phần | Giá trị |
| --- | --- |
| Phương pháp chia dữ liệu | Temporal Split |
| Tỷ lệ chia ban đầu | 70% – 15% – 15% |
| Seed (Random Forest và MLP) | 42 |
| Split ID | 72c64fdd7b6de725a531 |
| Phiên bản giao thức | gr02-temporal-v2 |
| Số đặc trưng đầu vào | 5 |
| Phương pháp kiểm tra dữ liệu | SHA256 |
| Tệp lưu cấu hình | split_metadata.json |
| Tệp lưu danh sách chia dữ liệu | split_manifest.csv |

**Bảng 4.5. Cấu hình thực nghiệm chung của các mô hình.**

*(Nguồn: Tệp src/experiment.py và reports/tables/t12_split_handoff.json)*

Để đảm bảo tính công bằng trong quá trình so sánh, nhóm thống nhất sử dụng năm đặc trưng đầu vào đã được kiểm tra tính hợp lệ tại thời điểm phê duyệt đơn hàng. Các mô hình sử dụng chung năm đặc trưng đầu vào gồm:

| STT | Tên đặc trưng | Loại dữ liệu | Ý nghĩa |
| --- | --- | --- | --- |
| 1 | purchase_month_number | Numeric | Tháng đặt hàng |
| 2 | purchase_weekday | Numeric | Ngày trong tuần đặt hàng |
| 3 | purchase_hour | Numeric | Giờ đặt hàng |
| 4 | approval_delay_hours | Numeric | Khoảng thời gian từ lúc đặt hàng đến lúc phê duyệt, tính bằng giờ |
| 5 | customer_state | Categorical | Bang nơi khách hàng sinh sống |

**Bảng 4.6. Danh sách đặc trưng đầu vào dùng chung.**

*(Nguồn: Danh sách SAFE_FEATURES trong src/experiment.py và Feature Whitelist được bàn giao từ Chương 3.)*

Ngoài ra, nhóm tiến hành kiểm tra tính duy nhất của `order_id`, số lượng mẫu và thông tin Metadata nhằm đảm bảo các tập Train, Validation và Test không bị trùng lặp, đồng thời thống nhất với cấu hình đã thiết lập.

Việc sử dụng chung Split ID và danh sách đặc trưng giúp đảm bảo tính nhất quán, công bằng khi so sánh các mô hình và hỗ trợ tái lập kết quả thực nghiệm.

**Đoạn mã: Kiểm tra Split ID và thống kê thông tin các tập dữ liệu Train, Validation, Test.**

```python
from src.experiment import (
    get_shared_splits,
    NUMERIC_FEATURES,
    CATEGORY_FEATURES,
    SAFE_FEATURES,
    choose_threshold_on_validation
)
splits = get_shared_splits(PROCESSED)
train, val, test = (
    splits["train"],
    splits["val"],
    splits["test"]
)
split_info = splits["metadata"]
split_id = split_info["split_id"]
FEATURES = list(SAFE_FEATURES)
print("Shared split id:", split_id)
split_summary = pd.DataFrame([
    {
        "split": "train",
        "n": len(train),
        "late_rate": train["is_late"].mean()
    },
    {
        "split": "validation",
        "n": len(val),
        "late_rate": val["is_late"].mean()
    },
    {
        "split": "test",
        "n": len(test),
        "late_rate": None
    }
])
display(split_summary)
print("Đã khóa tập Test, chưa công bố phân bố nhãn.")
print("Ngọc Lan (RF), Tấn Lên (MLP), Trúc Chi (Dummy) dùng cùng split_id.")
```

*(Nguồn: Notebook 04_TRUC_CHI_chuong_4.ipynb, Cell 26.)*

Trong đoạn mã trên, hàm `get_shared_splits()` được sử dụng để lấy ba tập dữ liệu và thông tin cấu hình đã thống nhất. Biến `split_id` lưu mã định danh của bộ dữ liệu chia chung, trong khi biến FEATURES lưu danh sách năm đặc trưng đầu vào.

Hàm `len()` được sử dụng để đếm số lượng đơn hàng trong từng tập, còn hàm mean() được sử dụng để tính tỷ lệ giao trễ dựa trên nhãn nhị phân `is_late`. Riêng tập Test, tỷ lệ giao trễ được chủ động đặt thành None nhằm không công bố thông tin nhãn trong giai đoạn huấn luyện và lựa chọn mô hình.


**Bảng 4.7. Kết quả xác nhận Split ID và thông tin chia dữ liệu.**

| Tập dữ liệu | Số đơn hàng | Tỷ lệ giao trễ (`late_rate`) |
| --- | ---: | ---: |
| Train | 64416 | 0.068120 |
| Validation | 12551 | 0.042945 |
| Test | 14469 | `NaN` (nhãn chưa công bố) |

*(Nguồn: Notebook 04_TRUC_CHI_chuong_4.ipynb, Cell 26.)*

Kết quả thực nghiệm cho thấy bộ dữ liệu chia chung có mã Split ID là `72c64fdd7b6de725a531`. Tập Train gồm 64.416 đơn hàng với tỷ lệ giao trễ khoảng 6,81%, trong khi tập Validation gồm 12.551 đơn hàng với tỷ lệ giao trễ khoảng 4,29%.

Sự chênh lệch tỷ lệ giao trễ giữa tập Train và Validation cho thấy phân bố nhãn có sự thay đổi giữa các giai đoạn dữ liệu. Đây là một yếu tố cần được xem xét khi đánh giá khả năng dự đoán của các mô hình.

Đối với tập Test, số lượng đơn hàng là 14.469 và tỷ lệ giao trễ được hiển thị dưới dạng NaN. Giá trị này không có nghĩa là tập Test bị thiếu nhãn, mà do nhóm chủ động không hiển thị tỷ lệ giao trễ trong giai đoạn lựa chọn mô hình. Tập Test chỉ được sử dụng để đánh giá cuối cùng sau khi mô hình và ngưỡng phân loại đã được xác định trên Validation.

Như vậy, việc thống nhất cấu hình thực nghiệm, danh sách đặc trưng và Split ID giúp đảm bảo tính nhất quán giữa các mô hình Dummy Classifier, Random Forest và MLP. Đây là cơ sở để nhóm tiến hành tiền xử lý, huấn luyện và so sánh hiệu quả dự đoán của các mô hình trong những phần tiếp theo.

## 4.2. Tiền xử lý dữ liệu và huấn luyện Dummy Classifier

### 4.2.1. Xây dựng và kiểm tra Pipeline tiền xử lý

Dữ liệu đầu vào gồm 5 đặc trưng đã được lựa chọn và kiểm tra tính hợp lệ ở Chương 3. Nhóm sử dụng Pipeline kết hợp với `ColumnTransformer` để thực hiện tiền xử lý dữ liệu theo hai nhóm đặc trưng:

- *Đặc trưng số (Numeric)*: Sử dụng SimpleImputer(strategy='median') để thay thế giá trị thiếu bằng trung vị.

- *Đặc trưng phân loại (Categorical)*: Sử dụng SimpleImputer(strategy='most_frequent') để xử lý giá trị thiếu, sau đó áp dụng OneHotEncoder(handle_unknown='ignore') để mã hóa thành dữ liệu số.

Việc sử dụng `handle_unknown="ignore"`  giúp Pipeline tiếp tục xử lý dữ liệu trong trường hợp tập Validation hoặc Test xuất hiện giá trị phân loại chưa từng xuất hiện trong tập Train.

Xây dựng Pipeline tiền xử lý:

Sử dụng ColumnTransformer để áp dụng các phương pháp tiền xử lý riêng biệt cho từng nhóm đặc trưng. Sau đó, bộ tiền xử lý được kết hợp với Dummy Classifier thông qua Pipeline, giúp các bước xử lý dữ liệu và huấn luyện mô hình được thực hiện theo một quy trình thống nhất.

**Đoạn mã: Pipeline tiền xử lý dữ liệu và huấn luyện Dummy Classifier trên tập Train.**

```python
dummy_prep = ColumnTransformer([
    ("num", SimpleImputer(strategy="median"), NUMERIC_FEATURES),
    ("cat", Pipeline([
        ("impute", SimpleImputer(strategy="most_frequent")),
        ("encode", OneHotEncoder(handle_unknown="ignore", sparse_output=False))
    ]), CATEGORY_FEATURES),
])
dummy = Pipeline([
    ("preprocess", dummy_prep),
    ("dummy", DummyClassifier(strategy="prior")),
])
dummy.fit(X_train, y_train)
```

*(Nguồn: Notebook 04_TRUC_CHI_chuong_4.ipynb, Cell 29.)*

Trong đoạn mã trên, `dummy_prep` là bộ tiền xử lý được xây dựng để xử lý riêng các đặc trưng số và đặc trưng phân loại. Sau đó, biến dummy được sử dụng để kết hợp bộ tiền xử lý với mô hình Dummy Classifier.

Câu lệnh `dummy.fit(X_train, y_train)` thực hiện việc học các tham số tiền xử lý và huấn luyện Dummy Classifier trên tập Train.

Quá trình tiền xử lý tuân theo nguyên tắc Fit Train-only, trong đó các tham số tiền xử lý chỉ được học từ tập Train. Tập Validation sử dụng lại các phép biến đổi đã học mà không thực hiện fit lại, nhằm hạn chế rò rỉ dữ liệu (Data Leakage) và đảm bảo tính khách quan trong đánh giá mô hình.

Quy trình tiền xử lý dữ liệu được minh họa trong hình sau:

![Hình 4.2. Quy trình Pipeline tiền xử lý dữ liệu cho Dummy Classifier.](../figures/Pipeline_Dummy_Classifier.png)

**Hình 4.2. Quy trình Pipeline tiền xử lý dữ liệu cho Dummy Classifier.**

**Đoạn mã: Kiểm tra kết quả tiền xử lý dữ liệu và xác suất dự đoán của Dummy Classifier.**

```python
print("===== KIEM TRA DUMMY CLASSIFIER =====")
# 1. Kiem tra du lieu dau vao
print("Train:", X_train.shape)
print("Validation:", X_val.shape)
print("So Feature:", len(FEATURES))
assert list(X_train.columns) == FEATURES
assert list(X_val.columns) == FEATURES
print("PASS: Su dung dung 5 Feature")
# 2. Kiem tra du lieu sau tien xu ly
X_train_processed = dummy.named_steps[
    "preprocess"
].transform(X_train)
X_val_processed = dummy.named_steps[
    "preprocess"
].transform(X_val)
assert np.isfinite(X_train_processed).all()
assert np.isfinite(X_val_processed).all()
print("PASS: Du lieu sau tien xu ly hop le")
print("Kich thuoc sau xu ly Train:",
      X_train_processed.shape)
print("Kich thuoc sau xu ly Validation:",
      X_val_processed.shape)
# 3. Kiem tra xac suat du doan
assert len(p_dummy_val) == len(y_val)
assert np.isfinite(p_dummy_val).all()
assert ((p_dummy_val >= 0) & (p_dummy_val <= 1)).all()
print("PASS: Xac suat du doan hop le")
# 4. Hien thi ket qua
print("\n===== KET QUA DUMMY =====")
print("Ty le giao tre Train:", round(y_train.mean(), 4))
print("So xac suat khac nhau:",
      len(np.unique(p_dummy_val)))
print("5 xac suat dau:", p_dummy_val[:5])
```

*(Nguồn: Notebook 04_TRUC_CHI_chuong_4.ipynb, Cell 31)*

Trong đoạn mã trên, các câu lệnh assert được sử dụng để kiểm tra tính hợp lệ của dữ liệu trước và sau quá trình tiền xử lý. Phương thức `transform()` áp dụng các phép biến đổi đã được học từ tập Train mà không thực hiện học lại tham số.

Hàm `np.isfinite()` được sử dụng để xác nhận dữ liệu sau tiền xử lý không chứa giá trị NaN hoặc giá trị vô hạn. Đồng thời, nhóm kiểm tra số lượng xác suất dự đoán có khớp với số lượng đơn hàng trong tập Validation hay không và đảm bảo tất cả xác suất đều nằm trong khoảng từ 0 đến 1.

**Bảng 4.8. Kết quả kiểm tra tiền xử lý và Dummy Classifier.**

```text
===== KIỂM TRA DUMMY CLASSIFIER =====
Train:      (64416, 5)
Validation: (12551, 5)
Số Feature: 5

PASS: Sử dụng đúng 5 Feature
PASS: Dữ liệu sau tiền xử lý hợp lệ

Kích thước sau tiền xử lý Train:      (64416, 31)
Kích thước sau tiền xử lý Validation: (12551, 31)
PASS: Xác suất dự đoán hợp lệ

===== KẾT QUẢ DUMMY =====
Tỷ lệ giao trễ Train: 0,0681
Số xác suất khác nhau: 1
5 xác suất đầu:
[0.06811972, 0.06811972, 0.06811972, 0.06811972, 0.06811972]
```
*(Nguồn: Notebook 04_TRUC_CHI_chuong_4.ipynb, Cell 31)*

Kết quả cho thấy số lượng đơn hàng trong tập Train và Validation không thay đổi, trong khi số đặc trưng tăng từ 5 lên 31 do đặc trưng `customer_state` được mã hóa thành 27 cột bằng phương pháp One-Hot Encoding.

Dữ liệu sau tiền xử lý đáp ứng đầy đủ các điều kiện kiểm tra, không chứa giá trị NaN hoặc giá trị vô hạn. Dummy Classifier sử dụng chiến lược prior nên tạo ra cùng một xác suất giao trễ là 0,06811972 cho tất cả đơn hàng trong tập Validation.

Pipeline tiền xử lý đã đáp ứng các yêu cầu thực nghiệm, tạo cơ sở để đánh giá Dummy Classifier và làm mốc tham chiếu cho hai mô hình Random Forest và MLP.

### 4.2.2. Huấn luyện và đánh giá Dummy Classifier (Baseline)

Dummy Classifier được sử dụng làm mô hình tham chiếu (Baseline) nhằm thiết lập mức đánh giá ban đầu cho bài toán dự đoán nguy cơ giao hàng trễ. Mô hình sử dụng `DummyClassifier (strategy='prior')`, với chiến lược này mô hình dự đoán xác suất giao trễ dựa trên tỷ lệ các lớp trong tập Train, không phụ thuộc vào giá trị đặc trưng đầu vào thay vì học mối quan hệ giữa các đặc trưng của đơn hàng.

Mô hình được huấn luyện trên 64.416 đơn hàng thuộc tập Train thông qua Pipeline đã xây dựng. Sau đó, hàm `predict_proba()` được sử dụng để tính xác suất giao trễ cho 12.551 đơn hàng thuộc tập Validation.

**Đoạn mã. Huấn luyện và tính xác suất dự đoán của Dummy Classifier.**

```python
dummy.fit(X_train, y_train)
p_dummy_val = dummy.predict_proba(X_val)[:,1]
```

*(Nguồn: Notebook 04_TRUC_CHI_chuong_4.ipynb, Cell 29.)*

Trong đoạn mã trên, phương thức `fit()` được sử dụng để huấn luyện mô hình trên tập Train. Phương thức predict_proba() trả về xác suất dự đoán của từng lớp, trong đó [:,1] được sử dụng để lấy xác suất thuộc lớp giao trễ `(is_late = 1)`.

Kết quả cho thấy tỷ lệ đơn hàng giao trễ trong tập Train đạt khoảng 6,81%, Dummy Classifier tạo ra cùng một xác suất giao trễ là 0,06811972 cho tất cả đơn hàng thuộc tập Validation.

Để đánh giá khả năng dự đoán của Dummy Classifier, nhóm sử dụng ngưỡng phân loại ban đầu là 0,5. Nếu xác suất dự đoán lớn hơn hoặc bằng ngưỡng này, đơn hàng được phân loại là giao trễ. Ngược lại, đơn hàng được phân loại là không trễ.

Các chỉ số được sử dụng để đánh giá mô hình gồm Accuracy, Precision, Recall, F1-score và Average Precision (AP).

**Đoạn mã: Tính toán các chỉ số đánh giá Dummy Classifier trên Validation.**

```python
print("===== DANH GIA DUMMY CLASSIFIER =====")
# 1. Lay nhan va xac suat du doan
y_true = y_val.to_numpy(dtype=int)
y_prob = np.asarray(p_dummy_val)
# 2. Chon nguong danh gia ban dau
threshold = 0.5
y_pred = (y_prob >= threshold).astype(int)
# 3. Tinh Confusion Matrix
TP = int(np.sum((y_true == 1) & (y_pred == 1)))
TN = int(np.sum((y_true == 0) & (y_pred == 0)))
FP = int(np.sum((y_true == 0) & (y_pred == 1)))
FN = int(np.sum((y_true == 1) & (y_pred == 0)))
# 4. Tinh cac chi so danh gia
accuracy = (TP + TN) / len(y_true)
precision = TP / (TP + FP) if TP + FP else 0.0
recall = TP / (TP + FN) if TP + FN else 0.0
f1 = (
    2 * precision * recall / (precision + recall)
    if precision + recall else 0.0
)
ap = average_precision_score(y_true, y_prob)
# 5. Tao bang ket qua
dummy_results = pd.DataFrame([{
    "Model": "Dummy Classifier",
    "Dataset": "Validation",
    "Threshold": threshold,
    "Accuracy": round(accuracy, 4),
    "Precision": round(precision, 4),
    "Recall": round(recall, 4),
    "F1-score": round(f1, 4),
    "AP": round(ap, 4)
}])
print("\n===== KET QUA VALIDATION =====")
display(dummy_results)
print("\n===== CONFUSION MATRIX =====")
print("TP:", TP)
print("TN:", TN)
print("FP:", FP)
print("FN:", FN)
# 6. Kiem tra ket qua
assert TP + TN + FP + FN == len(y_true)
assert 0 <= ap <= 1
assert 0 <= f1 <= 1
```

*(Nguồn: Notebook 04_TRUC_CHI_chuong_4.ipynb, Cell 33)*

**Đoạn mã trên thực hiện chuyển đổi xác suất dự đoán thành nhãn phân loại dựa trên ngưỡng 0,5. Sau đó, kết quả dự đoán được so sánh với nhãn thực tế để xác định số lượng dự đoán đúng, dự đoán sai và tính toán các chỉ số đánh giá mô hình.**

**Bảng 4.9. Kết quả đánh giá Dummy Classifier trên tập Validation.**

| Mô hình | Tập dữ liệu | Threshold | Accuracy | Precision | Recall | F1-score | AP |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Dummy Classifier | Validation | 0,50 | 0,9571 | 0,0000 | 0,0000 | 0,0000 | 0,0429 |

*(Nguồn: Notebook 04_TRUC_CHI_chuong_4.ipynb, Cell 33)*

Kết quả trên tập Validation cho thấy DummyClassifier đạt Accuracy 95,71%, tuy nhiên Precision, Recall và F1-score của lớp giao trễ đều bằng 0. Nguyên nhân là xác suất dự đoán giao trễ luôn thấp hơn ngưỡng 0,5, khiến toàn bộ đơn hàng được phân loại vào lớp không trễ.

Chỉ số AP đạt 0,0429, tương ứng với tỷ lệ giao trễ khoảng 4,29% trên tập Validation. Kết quả này phản ánh hạn chế của mô hình khi không có khả năng phân biệt mức độ rủi ro giữa các đơn hàng.

### 4.2.3. Trực quan hóa và nhận xét kết quả Dummy Classifier

Kết quả dự đoán của Dummy Classifier trên tập Validation được trực quan hóa bằng ma trận nhầm lẫn (Confusion Matrix) tại ngưỡng phân loại 0,5. Ma trận thể hiện số đơn hàng được dự đoán đúng và sai ở từng lớp, giúp xác định mô hình có phát hiện được các đơn hàng giao trễ hay không.

**Đoạn mã: Trực quan hóa kết quả Dummy Classifier.**

```python
# 1. Tao ma tran nham lan
cm = np.array([
    [TN, FP],
    [FN, TP]
])
# 2. Ve bieu do
fig, ax = plt.subplots(figsize=(6, 5))
im = ax.imshow(cm)
ax.set_xticks([0, 1])
ax.set_yticks([0, 1])
ax.set_xticklabels(["Khong tre", "Giao tre"])
ax.set_yticklabels(["Khong tre", "Giao tre"])
ax.set_xlabel("Nhan du doan")
ax.set_ylabel("Nhan thuc te")
ax.set_title("Confusion Matrix - Dummy Classifier (Validation)")
# 3. Hien thi so luong tren tung o
for i in range(2):
    for j in range(2):
        ax.text(
            j, i, str(cm[i, j]),
            ha="center",
            va="center",
            color="black",
            bbox=dict(facecolor="white", alpha=0.8, edgecolor="none")
        )
fig.colorbar(im, ax=ax)
plt.tight_layout()
# 4. Luu bieu do
output_dir = ROOT / "reports" / "figures"
output_dir.mkdir(parents=True, exist_ok=True)
output_file = output_dir / "dummy_confusion_matrix.png"
plt.savefig(output_file, dpi=300, bbox_inches="tight")
plt.show()
print("Da luu bieu do:", output_file)
```

*(Nguồn: Notebook 04_TRUC_CHI_chuong_4.ipynb, Cell 35)*

![Hình 4.3. Ma trận nhầm lẫn của Dummy Classifier trên tập Validation.](../figures/dummy_confusion_matrix.png)

**Hình 4.3. Ma trận nhầm lẫn của Dummy Classifier trên tập Validation.**

*(Nguồn: Notebook 04_TRUC_CHI_chuong_4.ipynb, Cell 35)*

Kết quả từ ma trận nhầm lẫn ghi nhận:

- `True Negative (TN) = 12.012`: Số đơn hàng không trễ được dự đoán đúng.

- `False Positive (FP) = 0`: Không có đơn hàng không trễ bị dự đoán nhầm thành giao trễ.

- `False Negative (FN) = 539`: Số đơn hàng giao trễ bị dự đoán nhầm thành không trễ.

- `True Positive (TP) = 0`: Không có đơn hàng giao trễ nào được phát hiện đúng.

Kết quả cho thấy DummyClassifier dự đoán tất cả đơn hàng thuộc lớp không trễ, nguyên nhân là xác suất giao trễ do mô hình đưa ra luôn thấp hơn ngưỡng 0,5.

`Kết luận`: Mặc dù đạt Accuracy cao, Dummy Classifier không có khả năng phát hiện đơn hàng giao trễ tại ngưỡng phân loại đang xét. Kết quả này cho thấy hạn chế của việc sử dụng Accuracy để đánh giá mô hình trên dữ liệu mất cân bằng. Vì vậy, Dummy Classifier được sử dụng làm mô hình tham chiếu (Baseline) để đánh giá mức độ cải thiện của Random Forest và MLP trong các thực nghiệm tiếp theo.

## 4.3. Thực nghiệm và tích hợp mô hình Random Forest

Random Forest là một trong ba mô hình được nhóm lựa chọn để thực nghiệm bài toán dự đoán nguy cơ giao hàng trễ. Ngọc Lan phụ trách xây dựng, huấn luyện và lựa chọn cấu hình mô hình. Trúc Chi phụ trách tiếp nhận, kiểm chứng, tích hợp và tổng hợp kết quả thực nghiệm để so sánh với Dummy Classifier và MLP.

### 4.3.1. Xây dựng Pipeline và cấu hình mô hình Random Forest

Trong đề tài, mô hình Random Forest được Ngọc Lan trực tiếp huấn luyện trên tập Train gồm 64.416 đơn hàng, sử dụng 5 đặc trưng đầu vào và cấu hình chia dữ liệu đã thống nhất ở mục 4.1.

Random Forest là mô hình kết hợp nhiều cây quyết định để đưa ra kết quả dự đoán. Việc sử dụng nhiều cây giúp mô hình học được các mối quan hệ giữa những đặc trưng vào và hạn chế sự phụ thuộc vào một cây quyết định riêng lẻ.

Tương tự Dummy Classifier, Random Forest sử dụng phương pháp Median để xử lý giá trị thiếu của đặc trưng số, Most Frequent và One-Hot Encoding để xử  lý đặc trưng phân loại.

**Đoạn mã: Xây dựng Pipeline cho mô hình Random Forest.**

```python
def rf_pipeline(min_leaf=5):
    prep = ColumnTransformer([
        ("numeric", SimpleImputer(strategy="median"), NUMERIC_FEATURES),
        ("categorical", Pipeline([
            ("impute", SimpleImputer(strategy="most_frequent")),
            ("ohe", OneHotEncoder(handle_unknown="ignore", sparse_output=False))
        ]), CATEGORY_FEATURES)
    ])
    return Pipeline([
        ("preprocess", prep),
        ("rf", RandomForestClassifier(
            n_estimators=200, min_samples_leaf=min_leaf,
            class_weight="balanced_subsample", n_jobs=-1, random_state=42))
    ])
```

*(Nguồn: Notebook 02_NGOC_LAN_chuong_2.ipynb, mục 2.3.1, Cell 21.)*

Hàm `rf_pipeline()` được xây dựng để tạo Pipeline Random Forest với các cấu hình khác nhau của tham số `min_samples_leaf`. Việc kết hợp bộ tiền xử lý và mô hình trong cùng Pipeline giúp đảm bảo các bước tiền xử lý chỉ được học từ tập Train và được áp dụng nhất quán trên tập Validation.

Để lựa chọn cấu hình phù hợp, nhóm xây dựng mô hình gồm 200 cây quyết định `(n_estimators = 200)` và thực hiện thử nghiệm ba giá trị của tham số min_samples_leaf là 2; 5 và 10. Tham số này quy định số lượng mẫu tối thiểu tại một nút lá, giúp kiểm soát mức độ phức tạp của cây.

| Tham số | Giá trị | Ý nghĩa |
| --- | --- | --- |
| `n_estimators` | 200 | Số lượng cây quyết định trong mô hình. |
| `min_samples_leaf` | 10 | Số mẫu tối thiểu tại mỗi nút lá, giúp hạn chế hiện tượng học quá khớp. |
| `max_depth` | None | Không đặt giới hạn cố định cho độ sâu của cây. |
| `class_weight` | balanced_subsample | Điều chỉnh trọng số giữa các lớp theo từng mẫu bootstrap. |
| `random_state` | 42 | Kiểm soát yếu tố ngẫu nhiên, hỗ trợ tái lập kết quả. |
| `n_jobs` | -1 | Sử dụng tất cả tài nguyên CPU khả dụng để xử lý song song. |

**Bảng 4.11. Cấu hình mô hình Random Forest được lựa chọn.**

*(Nguồn: Notebook 02_NGOC_LAN_chuong_2.ipynb, mục 2.3.1.)*

Các cấu hình trên được sử dụng để huấn luyện và đánh giá Random Forest. Cấu hình đạt chỉ số Average Precision (AP) cao nhất trên tập Validation sẽ được lựa chọn để sử dụng trong các bước thực nghiệm tiếp theo.

### 4.3.2. Huấn luyện mô hình Random Forest

Dựa trên Pipeline và các tham số đã thiết lập, nhóm tiến hành huấn luyện mô hình Random Forest trên tập Train gồm 64.416 đơn hàng. Quá trình huấn luyện được thực hiện với 3 giá trị của tham số `min_samples_leaf` lần lượt là 2; 5 và 10, trong khi các tham số còn lại được giữ cố định.

Mỗi cấu hình sau khi huấn luyện được sử dụng để dự đoán xác suất giao trễ trên 12.551 đơn hàng thuộc tập Validation. Kết quả Average Precision (AP) là cơ sở để xác định cấu hình có hiệu quả tốt nhất trong phạm vi thử nghiệm.

**Đoạn mã: Huấn luyện và lựa chọn cấu hình Random Forest.**

```python
records, fitted = [], {}
for min_leaf in [2, 5, 10]:
    candidate = rf_pipeline(min_leaf)
    candidate.fit(X_train, y_train)  # TRAIN ONLY
    prob = candidate.predict_proba(X_val)[:, 1]  # VALIDATION ONLY
    score = float(average_precision_score(y_val, prob))
    records.append({"min_samples_leaf": min_leaf, "AP_validation": score})
    fitted[min_leaf] = candidate
cv_table = pd.DataFrame(records).sort_values(
    ["AP_validation", "min_samples_leaf"], ascending=[False, True])
display(cv_table)
best_leaf = int(cv_table.iloc[0]["min_samples_leaf"])
rf = fitted[best_leaf]
rf_val_prob = rf.predict_proba(X_val)[:, 1]
```

*(Nguồn: Notebook 02_NGOC_LAN_chuong_2.ipynb, mục 2.3.1.)*

**Đoạn mã trên, vòng lặp for được sử dụng để lần lượt xây dựng và huấn luyện cấu hình Random Forest. Các câu lệnh chính có chức năng:**

- `candidate.fit()`: Huấn luyện mô hình trên tập Train.

- `predict_proba()`: Tính xác suất giao trễ của các đơn hàng trên tập Validation.

- `average_precision_score()`: Tính chỉ số AP để đánh giá từng cấu hình.

- `records` và `fitted`: Lưu trữ kết quả đánh giá và các mô hình đã được huấn luyện.

- `sort_values()`: Sắp xếp các cấu hình theo AP giảm dần để xác định cấu hình đạt kết quả cao nhất.

- Kết quả huấn luyện và đánh giá ba cấu hình:

| min_samples_leaf | AP Validation |
| --- | --- |
| 2 | 0,055490 |
| 5 | 0,059485 |
| 10 | 0,064839 |

**Bảng 4.12. Kết quả thử nghiệm các cấu hình Random Forest.**

*(Nguồn: Kết quả thực nghiệm Notebook 02_NGOC_LAN_chuong_2.ipynb, mục 2.3.1)*

Kết quả cho thấy chỉ số AP trên tập Validation tăng khi giá trị `min_samples_leaf` tăng từ 2 lên 10.Trong ba cấu hình được thử nghiệm, `min_samples_leaf = 10` đạt AP cao nhất với giá trị 0,064839. Vì vậy nên lựa chọn cấu hình này để sử dụng trong các bước thực nghiệm.

Sau khi lựa chọn cấu hình phù hợp, nhóm tiến hành truy xuất các tham số từ mô hình đã được lưu và nạp lại nhằm xác nhận cấu hình thực nghiệm.

**Đoạn mã: Truy xuất và xác nhận cấu hình mô hình Random Forest.**

```python
rf_params = rf_loaded.named_steps["rf"].get_params()
model_parameters = {
    "n_estimators": rf_params["n_estimators"],
    "min_samples_leaf": rf_params["min_samples_leaf"],
    "max_depth": rf_params["max_depth"],
    "class_weight": rf_params["class_weight"],
    "random_state": rf_params["random_state"]
}
```

*(Nguồn: Notebook 02_NGOC_LAN_chuong_2.ipynb, mục T15.5, Cell 32.)*

Phương thức `get_params()` được sử dụng để truy xuất các tham số của mô hình, qua đó xác nhận cấu hình Random Forest được lựa chọn sau quá trình huấn luyện.

**Bảng 4.13. Kết quả xác nhận cấu hình mô hình Random Forest.**

```text
CẤU HÌNH RANDOM FOREST
n_estimators:       200
min_samples_leaf:   10
max_depth:          None
class_weight:       balanced_subsample
random_state:       42
```

*(Nguồn: Notebook 02_NGOC_LAN_chuong_2.ipynb, mục T15.5, Cell 32.)*

Mô hình Random Forest được lựa chọn gồm 200 cây quyết định với số mẫu tối thiểu tại mỗi nút lá là 10. Quá trình huấn luyện chỉ sử dụng tập Train và lựa chọn cấu hình dựa trên tập Validation, không sử dụng tập Test để điều chỉnh tham số.

### 4.3.3. Đánh giá và nhận xét kết quả thực nghiệm Random Forest

#### 4.3.3.1. Xác định ngưỡng phân loại (Threshold)

Tiến hành xác định ngưỡng phân loại phù hợp để chuyển xác suất dự đoán thành nhãn giao trễ hoặc không trễ. Do dữ liệu có sự mất cân bằng giữa hai lớp, nhóm không mặc định sử dụng ngưỡng 0,5 mà thực hiện khảo sát 17 ngưỡng từ 0,10 đến 0,90, với bước tăng 0,05. Ngưỡng đạt F1-score cao nhất trên tập Validation được lựa chọn. Trong trường hợp F1-score bằng nhau, nhóm ưu tiên ngưỡng có số lượng cảnh báo sai (FP) thấp hơn.

**Đoạn mã: Lựa chọn ngưỡng phân loại cho mô hình Random Forest.**

```python
rf_val_metrics = choose_threshold_on_validation(y_val, rf_val_prob)
rf_threshold = float(rf_val_metrics["threshold"])
```

*(Nguồn: Notebook 02_NGOC_LAN_chuong_2.ipynb, mục 2.4.1, Cell 24.)*

Hàm `choose_threshold_on_validation()` thực hiện lựa chọn ngưỡng phân loại dựa trên nhãn thực tế và xác suất dự đoán của tập Validation. Giá trị ngưỡng được lựa chọn được lưu trong biến rf_threshold.

Để kiểm tra kết quả lựa chọn, nhóm tiến hành tính toán các chỉ số đánh giá tương ứng với từng ngưỡng phân loại.

**Đoạn mã: Khảo sát và xác nhận 17 ngưỡng phân loại.**

```python
from src.experiment import THRESHOLDS, classification_metrics
threshold_table = pd.DataFrame([
    classification_metrics(y_val, rf_val_prob, float(t))
    for t in THRESHOLDS
])
threshold_table["selected"] = np.isclose(
    threshold_table["threshold"], rf_threshold
)
display(threshold_table.round(6))
print("So nguong da kiem tra:", len(threshold_table))
print("Nguong duoc chon:", rf_threshold)
assert len(threshold_table) == 17
assert threshold_table["selected"].sum() == 1
print("PASS: Da kiem tra 17 nguong tren Validation.")
```

*(Nguồn: Notebook 02_NGOC_LAN_chuong_2.ipynb, mục T15.3, Cell 25.)*

**Đoạn mã tính toán các chỉ số đánh giá tại từng ngưỡng. Cột selected xác nhận ngưỡng đã được lựa chọn, trong khi các câu lệnh assert kiểm tra đủ 17 ngưỡng và đảm bảo chỉ có một ngưỡng được đánh dấu.**

**Bảng 4.14. Kết quả khảo sát các ngưỡng phân loại Random Forest trên tập Validation.**

| Threshold | AP | Precision | Recall | F1 | TP | FP | FN | TN | Selected |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | :---: |
| 0.10 | 0.064839 | 0.045145 | 0.886827 | 0.085917 | 478 | 10110 | 61 | 1902 | No |
| 0.15 | 0.064839 | 0.049859 | 0.721707 | 0.093274 | 389 | 7413 | 150 | 4599 | No |
| 0.20 | 0.064839 | 0.056841 | 0.569573 | 0.103367 | 307 | 5094 | 232 | 6918 | No |
| 0.25 | 0.064839 | 0.063356 | 0.411874 | **0.109819** | 222 | 3282 | 317 | 8730 | **Yes** |
| 0.30 | 0.064839 | 0.063213 | 0.246753 | 0.100643 | 133 | 1971 | 406 | 10041 | No |
| 0.35 | 0.064839 | 0.072386 | 0.150278 | 0.097708 | 81 | 1038 | 458 | 10974 | No |
| 0.40 | 0.064839 | 0.093110 | 0.092764 | 0.092937 | 50 | 487 | 489 | 11525 | No |
| 0.45 | 0.064839 | 0.109705 | 0.048237 | 0.067010 | 26 | 211 | 513 | 11801 | No |
| 0.50 | 0.064839 | 0.116071 | 0.024119 | 0.039939 | 13 | 99 | 526 | 11913 | No |
| 0.55 | 0.064839 | 0.200000 | 0.016698 | 0.030822 | 9 | 36 | 530 | 11976 | No |
| 0.60 | 0.064839 | 0.200000 | 0.005566 | 0.010830 | 3 | 12 | 536 | 12000 | No |
| 0.65 | 0.064839 | 0.090909 | 0.001855 | 0.003636 | 1 | 10 | 538 | 12002 | No |
| 0.70 | 0.064839 | 0.166667 | 0.001855 | 0.003670 | 1 | 5 | 538 | 12007 | No |
| 0.75 | 0.064839 | 0.333333 | 0.001855 | 0.003690 | 1 | 2 | 538 | 12010 | No |
| 0.80 | 0.064839 | 1.000000 | 0.001855 | 0.003704 | 1 | 0 | 538 | 12012 | No |
| 0.85 | 0.064839 | 0.000000 | 0.000000 | 0.000000 | 0 | 0 | 539 | 12012 | No |
| 0.90 | 0.064839 | 0.000000 | 0.000000 | 0.000000 | 0 | 0 | 539 | 12012 | No |

**Số ngưỡng đã kiểm tra:** 17  
**Ngưỡng được chọn:** 0,25  
**Kết quả kiểm tra:** PASS.

*(Nguồn: Kết quả thực nghiệm Notebook 02_NGOC_LAN_chuong_2.ipynb, mục T15.3, Cell 25.)*

Kết quả cho thấy ngưỡng 0,25 đạt F1-score cao nhất với giá trị 0,109819 trong 17 ngưỡng được khảo sát. Vì vậy, nhóm sử dụng ngưỡng này để phân loại đơn hàng có nguy cơ giao trễ. Toàn bộ quá trình xác định ngưỡng chỉ thực hiện trên tập Validation.

#### 4.3.3.2. Đánh giá mô hình trên tập Validation

Mô hình Random Forest được đánh giá trên 12.551 đơn hàng thuộc tập Validation, trong đó có 539 đơn hàng giao trễ. Các chỉ số được sử dụng gồm AP, Precision, Recall, F1-score và các thành phần của ma trận nhầm lẫn.

**Đoạn mã: Hiển thị kết quả đánh giá mô hình Random Forest.**

```python
from src.experiment import classification_metrics
rf_val_metrics = choose_threshold_on_validation(y_val, rf_val_prob)
rf_threshold = float(rf_val_metrics["threshold"])
display(pd.DataFrame([{"model": "Random Forest", **rf_val_metrics,
                       "split_id": split_id, "dataset": "Validation"}]))
k_values = sorted(set(min(k, len(val)) for k in [50, 100, 200] if k > 0))
rf_topk_val = pd.DataFrame([
    precision_recall_at_k(y_val.to_numpy(), rf_val_prob, k)
    for k in k_values
])
display(rf_topk_val)
print("FP = số đơn cảnh báo sai trên Validation:",
      rf_val_metrics["FP"])
```

*(Nguồn: Notebook 02_NGOC_LAN_chuong_2.ipynb, mục 2.4.1, Cell 24.)*

**Bảng 4.15. Kết quả đánh giá mô hình Random Forest trên tập Validation.**

| Mô hình | AP | Precision | Recall | F1-score | TP | FP | FN | TN | Threshold | Tập dữ liệu |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| Random Forest | 0.064839 | 0.063356 | 0.411874 | 0.109819 | 222 | 3282 | 317 | 8730 | 0,25 | Validation |

**Split ID:** `72c64fdd7b6de725a531`

*(Nguồn: Kết quả thực nghiệm Notebook 02_NGOC_LAN_chuong_2.ipynb, mục 2.4.1, Cell 24.)*

Kết quả cho thấy mô hình đạt AP bằng 0,064839 và Recall đạt khoảng 41,19%. Tuy nhiên, Precision chỉ đạt 6,34% và F1-score đạt 0,109819, cho thấy khả năng nhận diện chính xác các đơn hàng giao trễ còn hạn chế.

#### 4.3.3.3. Phân tích ma trận nhầm lẫn (Confusion Matrix)

Dựa trên các chỉ số TP, TN, FP và FN đã tính toán, nhóm trực quan hóa kết quả dự đoán của Random Forest thông qua ma trận nhầm lẫn.

| Thành phần | Số lượng | Ý nghĩa |
| --- | --- | --- |
| TN | 8.730 | Đơn hàng không trễ được dự đoán đúng. |
| FP | 3.282 | Đơn hàng không trễ bị cảnh báo nhầm. |
| FN | 317 | Đơn hàng giao trễ bị bỏ sót. |
| TP | 222 | Đơn hàng giao trễ được phát hiện đúng. |

**Bảng 4.16. Phân tích kết quả ma trận nhầm lẫn Random Forest.**

Mô hình phát hiện đúng 222 trong tổng số 539 đơn hàng giao trễ. Tuy nhiên, vẫn còn 317 đơn hàng bị bỏ sót và 3.282 cảnh báo sai. Số lượng cảnh báo sai lớn có thể làm tăng khối lượng công việc cho nhân viên vận hành khi áp dụng vào thực tế.

#### 4.3.3.4. Đánh giá khả năng ưu tiên đơn hàng theo Top-K

Bên cạnh các chỉ số phân loại, nhóm sử dụng phương pháp Top-K để đánh giá khả năng phát hiện đơn hàng giao trễ trong nhóm có xác suất dự đoán cao nhất. Các giá trị K được khảo sát lần lượt là 50, 100 và 200.

**Đoạn mã: Đánh giá mô hình Random Forest theo Top-K.**

```python
k_values = sorted(set(min(k, len(val)) for k in [50, 100, 200] if k > 0))
rf_topk_val = pd.DataFrame([
    precision_recall_at_k(y_val.to_numpy(), rf_val_prob, k)
    for k in k_values
])
display(rf_topk_val)
```

*(Nguồn: Notebook 02_NGOC_LAN_chuong_2.ipynb, mục 2.4.1, Cell 24.)*

Hàm `precision_recall_at_k()` thực hiện xếp hạng các đơn hàng theo xác suất giao trễ giảm dần và đánh giá K đơn hàng đứng đầu. Từ đó có thể xác định được số lượng đơn giao trễ được phát hiện và tỷ lệ dự đoán đúng trong danh sách ưu tiên.

**Bảng 4.17. Kết quả đánh giá Random Forest theo Top-K.**

| K | TP@K | FP@K | Precision@K | Recall@K |
| ---: | ---: | ---: | ---: | ---: |
| 50 | 9 | 41 | 0,180 (18%) | 0,016698 |
| 100 | 12 | 88 | 0,120 (12%) | 0,022263 |
| 200 | 22 | 178 | 0,110 (11%) | 0,040816 |

*(Nguồn: Kết quả thực nghiệm Notebook 02_NGOC_LAN_chuong_2.ipynb, mục 2.4.1.)*

Trong 50 đơn hàng có nguy cơ giao trễ cao nhất, mô hình phát hiện đúng 9 đơn hàng, đạt Precision@50 là 18%. Khi tăng K lên 200, số đơn giao trễ được phát hiện tăng lên 22 nhưng tỷ lệ cảnh báo đúng giảm còn 11%.

Nhận xét: Random Forest có khả năng nhận diện và xếp hạng các đơn hàng theo nguy cơ giao trễ. Tuy nhiên, Precision còn thấp, số lượng cảnh báo sai lớn và mô hình vẫn bỏ sót nhiều đơn hàng giao trễ. Kết quả thực nghiệm phù hợp với mục đích nghiên cứu và hỗ trợ xây dựng danh sách đơn hàng cần ưu tiên theo dõi, nhưng chưa đủ cơ sở để triển khai cảnh báo tự động trong thực tế.

### 4.3.4. Tiếp nhận, kiểm chứng và tích hợp mô hình Random Forest

#### 4.3.4.1. Xuất và tiếp nhận mô hình

Sau khi hoàn thành huấn luyện và đánh giá, Ngọc Lan tiến hành lưu Pipeline Random Forest, kết quả dự đoán trên tập Validation và các thông tin thực nghiệm để bàn giao cho Trúc Chi.

**Đoạn mã: Lưu mô hình và kết quả dự đoán Random Forest.**

```python
pred_val = pd.DataFrame({
    "order_id": val["order_id"].to_numpy(),
    "y_true": y_val.to_numpy(),
    "p_rf": rf_val_prob,
})
assert pred_val["order_id"].is_unique
pred_val.to_csv(PROCESSED / "rf_val_predictions.csv", index=False)
joblib.dump(rf, MODEL_DIR / "ngoc_lan_random_forest.joblib")
```

*(Nguồn: Notebook 02_NGOC_LAN_chuong_2.ipynb, mục 2.4.2, Cell 29.)*

Mô hình được lưu dưới định dạng Joblib, kết quả dự đoán được lưu dưới dạng CSV và thông tin cấu hình thực nghiệm được lưu trong tệp JSON.

| Tên tệp | Nội dung |
| --- | --- |
| `ngoc_lan_random_forest.joblib` | Pipeline Random Forest đã được huấn luyện, bao gồm bộ tiền xử lý và mô hình phân loại. |
| `rf_val_predictions.csv` | Mã đơn hàng, nhãn thực tế và xác suất giao trễ trên tập Validation. |
| `rf_metadata.json` | Cấu hình mô hình, Split ID, SHA256, danh sách đặc trưng và các chỉ số đánh giá. |

**Bảng 4.18. Danh sách các tệp Random Forest được bàn giao.**

*(Nguồn: Notebook 04_TRUC_CHI_chuong_4.ipynb, mục 4.3.)*

Trong Chương 4, Trúc Chi không thực hiện huấn luyện tại Random Forest mà sử dụng mô hình đã được bàn giao để kiểm tra và tích hợp với các mô hình còn lại.

Trước khi sử dụng, tiến hành kiểm tra tính nhất quán của các tệp nhằm đảm bảo mô hình được huấn luyện trên đúng bộ dữ liệu và cấu hình thực nghiệm.

Các nội dung kiểm tra gồm:

- `Split ID`: Đảm bảo mô hình sử dụng đúng bộ dữ liệu đã chia.

- `SHA256`: Đối chiếu tính toàn vẹn của dữ liệu.

- `Feature Whitelist`: Xác nhận mô hình sử dụng đúng năm đặc trưng đầu vào.

- `Validation`: Kiểm tra số lượng mẫu, thứ tự `order_id` và nhãn thực tế `y_true`.

- Xác suất dự đoán: So sánh xác suất từ mô hình đã nạp với kết quả được lưu trong tệp bàn giao.

**Đoạn mã: Xác định đường dẫn và đọc các tệp Random Forest.**

Các tệp được đọc từ thư mục `models` và `data/processed` để phục vụ quá trình kiểm chứng.

```python
rf_path = ROOT / "models" / "ngoc_lan_random_forest.joblib"
rf_meta_path = PROCESSED / "rf_metadata.json"
rf_val_path = PROCESSED / "rf_val_predictions.csv"
rf_meta = json.loads(rf_meta_path.read_text(encoding="utf-8"))

rf_val_file = pd.read_csv(rf_val_path)
```

*(Nguồn: Notebook 04_TRUC_CHI_chuong _4.ipynb, Cell 37)*

Trong đoạn mã trên, các đường dẫn được xác định để truy cập mô hình và dữ liệu bàn giao. Hàm `json.loads()` được sử dụng để đọc thông tin metadata, trong khi `pd.read_csv()` được sử dụng để đọc kết quả dự đoán trên tập Validation.

Sau khi đọc các tệp bàn giao, tiến hành kiểm tra thông tin mô hình và đối chiếu dữ liệu với cấu hình thực nghiệm chung.

**Đoạn mã: Kiểm tra metadata và dữ liệu Validation.**

```python
assert meta["model"] == name and meta["owner"] == owner
assert meta["split_id"] == split_id
assert meta["dataset_sha256"] == split_info["csv_sha256"]
assert meta["features"] == FEATURES
assert meta["validation_n"] == len(val)

assert np.array_equal(validation_file["order_id"].to_numpy(),
        val["order_id"].to_numpy())
assert np.array_equal(validation_file["y_true"].to_numpy(), y_val.to_numpy())
```

*(Nguồn: Notebook 04_TRUC_CHI_chuong_4.ipynb, phần tiếp nhận RF và MLP.)*

Các câu lệnh assert được sử dụng để kiểm tra sự trùng khớp của `Split ID`, mã `SHA256`, danh sách đặc trưng và số lượng đơn hàng. Hàm `np.array_equal()` giúp xác nhận mã đơn hàng và nhãn thực tế có cùng giá trị và thứ tự với tập Validation chung. Nếu phát hiện sự khác biệt, chương trình sẽ dừng để tránh sử dụng mô hình hoặc kết quả dự đoán không phù hợp.

Khi hoàn thành việc đối chiếu dữ liệu, nhóm tiến hành nạp lại mô hình Random Forest và thực hiện dự đoán trên tập Validation.

**Đoạn mã: Nạp lại và kiểm chứng mô hình Random Forest.**

```python
rf = joblib.load(rf_path)

p_rf = rf.predict_proba(X_val)[:,1]
assert np.allclose(p_rf, rf_val_file["p_rf"].to_numpy(), atol=1e-7)
```

*(Nguồn: Notebook 04_TRUC_CHI_chuong_4.ipynb, phần tiếp nhận RF và MLP.)*

Trong đoạn mã, hàm `joblib.load()` được sử dụng để tải lại mô hình đã huấn luyện trước đó. Còn phương thức `predict_proba()` tính xác suất giao trễ trên tập Validation. Hàm `np.allclose()` được sử dụng để đối chiếu xác suất dự đoán từ mô hình với dữ liệu bàn giao, cho phép sai lệch số học rất nhỏ. Ngoài ra chương trình còn kiểm tra thứ tự `order_id` và nhãn `y_true` để đảm bảo kết quả dự đoán khớp với từng đơn hàng.

#### 4.3.3.2. Tích hợp mô hình Random Forest

Giai đoạn kiểm chứng mô hình thành công, mô hình Random Forest được tích hợp vào quy trình thực nghiệm cùng Dummy Classifier và MLP.

![Hình 4.4. Quy trình tiếp nhận, kiểm chứng và tích hợp mô hình Random Forest.](../figures/rf_integration.png)

Quy trình tích hợp được thực hiện như sau:

**Hình 4.13. Quy trình tiếp nhận, kiểm chứng và tích hợp mô hình Random Forest.**

Trong đó, models được sử dụng để quản lý các mô hình đã huấn luyện, còn validation_prob lưu trữ xác suất giao trễ tương ứng trên cùng tập Validation. Cách tổ chức này giúp thống nhất quá trình tính toán các chỉ số đánh giá và so sánh hiệu quả giữa các mô hình. Kết quả sau khi tích hợp cho thấy Random Forest đạt AP bằng 0,064839, trùng khớp với kết quả thực nghiệm của Ngọc Lan.

## 4.4. Thực nghiệm và tích hợp mô hình MLP

Multilayer Perceptron (MLP) là mô hình mạng nơ-ron được nhóm sử dụng để thực nghiệm bài toán dự đoán nguy cơ giao hàng trễ. Tấn Lên phụ trách xây dựng, huấn luyện và lựa chọn cấu hình phù hợp. Trúc Chi thực hiện tiếp nhận, kiểm chứng và tích hợp kết quả vào quy trình thực nghiệm chung.

### 4.4.1. Xây dựng Pipeline và cấu hình mô hình MLP

Mô hình MLP sử dụng cùng năm đặc trưng đầu vào và bộ dữ liệu được phân chia theo phương pháp Temporal Split như Dummy Classifier và Random Forest.

Khác với hai mô hình trước, MLP bổ sung phương pháp `StandardScaler` để chuẩn hóa các đặc trưng số. Việc chuẩn hóa giúp hạn chế sự chênh lệch về thang đo giữa các biến đầu vào, hỗ trợ quá trình tối ưu trọng số của mạng nơ-ron.

`StandardScaler` thực hiện chuẩn hóa đặc trưng số theo công thức:

\(z=\frac{x-μ}{σ}\)

Trong đó:

- X: Giá trị đặc trưng ban đầu.

- \(μ\): Giá trị trung bình của đặc trưng trên tập Train

- \(σ\): Độ lệch chuẩn được xác định từ tập Train.

- \(z:\) Giá trị sau khi chuẩn hóa.

**Đoạn mã: Xây dựng Pipeline cho mô hình MLP.**

```python
def make_mlp(hidden=(64, 32), alpha=0.001):
    numeric_pipeline = Pipeline([
        ("imputer", SimpleImputer(strategy="median")),
        ("scaler", StandardScaler()),
    ])
    categorical_pipeline = Pipeline([
        ("imputer", SimpleImputer(strategy="most_frequent")),
        ("onehot", OneHotEncoder(
            handle_unknown="ignore",
            sparse_output=False,
        )),
    ])
    preprocess = ColumnTransformer([
        ("num", numeric_pipeline, NUMERIC_FEATURES),
        ("cat", categorical_pipeline, CATEGORY_FEATURES),
    ])

    classifier = MLPClassifier(
        hidden_layer_sizes=hidden,
        activation="relu",
        solver="adam",
        alpha=alpha,
        max_iter=180,
        early_stopping=True,
        n_iter_no_change=12,
        random_state=42,
    )
    return Pipeline([
        ("preprocess", preprocess),
        ("mlp", classifier),
    ])
```

*(Nguồn: Notebook 01_TAN_LEN_chuong_1_6.ipynb, mục T16.2, Cell 13.)*

Hàm `make_mlp()` được xây dựng để tạo Pipeline với các kiến trúc mạng và hệ số Regularization khác nhau. Bộ tiền xử lý được kết hợp với MLPClassifier nhằm đảm bảo các tham số tiền xử lý chỉ được học từ tập Train.

Các tham số được sử dụng trong quá trình thực nghiệm được trình bày trong bảng sau:

| Tham số | Giá trị | Ý nghĩa |
| --- | --- | --- |
| `hidden_layer_sizes` | (32,), (64, 32) | Số lớp ẩn và số neuron trong mỗi lớp. |
| `activation` | relu | Hàm kích hoạt giúp mô hình học các mối quan hệ phi tuyến. |
| `solver` | adam | Thuật toán tối ưu dùng để cập nhật trọng số mạng nơ-ron. |
| `alpha` | 0,001; 0,01 | Hệ số Regularization L2, giúp hạn chế hiện tượng học quá khớp. |
| `max_iter` | 180 | Số vòng lặp huấn luyện tối đa. |
| `early_stopping` | True | Cho phép dừng huấn luyện sớm khi kết quả trên tập kiểm tra nội bộ không cải thiện. |
| `n_iter_no_change` | 12 | Số vòng không cải thiện đủ mức để áp dụng điều kiện dừng sớm. |
| `random_state` | 42 | Kiểm soát yếu tố ngẫu nhiên khi khởi tạo trọng số và huấn luyện, hỗ trợ tái lập kết quả. |

**Bảng 4.19. Cấu hình tham số thực nghiệm của mô hình MLP.**

*(Nguồn: Notebook 01_TAN_LEN_chuong_1_6.ipynb, Cell 13.)*

Trong quá trình thực nghiệm, nhóm thay đổi kiến trúc lớp ẩn và hệ số alpha để đánh giá ảnh hưởng của chúng đến khả năng dự đoán nguy cơ giao hàng trễ.

Cơ chế Early Stopping sử dụng một phần dữ liệu Train làm tập kiểm tra nội bộ để theo dõi quá trình huấn luyện. Tập này khác với tập Validation chung gồm 12.551 đơn hàng được sử dụng để lựa chọn cấu hình mô hình.

### 4.4.2. Huấn luyện mô hình MLP

Dựa trên Pipeline đã xây dựng, nhóm tiến hành huấn luyện MLP trên tập Train gồm 64.416 đơn hàng với ba cấu hình khác nhau về số lớp ẩn, số neuron và hệ số Regularization.

Sau mỗi lần huấn luyện, mô hình thực hiện dự đoán xác suất giao trễ trên 12.551 đơn hàng thuộc tập Validation. Chỉ số Average Precision (AP) được sử dụng làm tiêu chí đánh giá và xác định cấu hình phù hợp.

**Đoạn mã: Khai báo các cấu hình thử nghiệm của MLP.**

```python
search_space = [
    {"hidden": (32,), "alpha": 0.001},
    {"hidden": (64, 32), "alpha": 0.001},
    {"hidden": (64, 32), "alpha": 0.01},
]
```

*(Nguồn: Notebook 01_TAN_LEN_chuong_1_6.ipynb, mục T16-03, Cell 13.)*

Ba cấu hình được xây dựng nhằm khảo sát ảnh hưởng của kiến trúc mạng và hệ số Regularization đến hiệu quả dự đoán.

**Đoạn mã: Huấn luyện và lựa chọn cấu hình mô hình MLP.**

```python
records = []
fitted_models = {}
for trial, config in enumerate(search_space):
    print(f"Đang huấn luyện trial {trial}: {config}")
    candidate = make_mlp(**config)
    candidate.fit(X_train, y_train)
    prob_val = candidate.predict_proba(X_val)[:, 1]
    ap = average_precision_score(y_val, prob_val)
    trained_mlp = candidate.named_steps["mlp"]
    records.append({
        "trial": trial,
        "hidden_layers": str(config["hidden"]),
        "alpha": config["alpha"],
        "epochs": trained_mlp.n_iter_,
        "AP_validation": float(ap),
    })
    fitted_models[trial] = candidate
results_df = pd.DataFrame(records)
results_df = results_df.sort_values(
    ["AP_validation", "trial"],
    ascending=[False, True]
)
display(results_df)
best_trial = int(results_df.iloc[0]["trial"])
best_config = search_space[best_trial]
mlp = fitted_models[best_trial]
mlp_val_prob = mlp.predict_proba(X_val)[:, 1]
```

*(Nguồn: Notebook 01_TAN_LEN_chuong_1_6.ipynb, mục T16-03, Cell 13.)*

Trong đoạn mã trên, vòng lặp for lần lượt xây dựng và huấn luyện ba cấu hình MLP. Các câu lệnh chính có chức năng:

- `enumerate(search_space)`: Duyệt qua từng cấu hình thử nghiệm.

- `candidate.fit()`: Huấn luyện mô hình trên tập Train.

- `predict_proba()`: Tính xác suất giao trễ trên Validation.

- `average_precision_score()`: Tính chỉ số AP của từng cấu hình.

- `trained_mlp.n_iter_`: Ghi nhận số vòng huấn luyện thực tế.

- `sort_values()`: Sắp xếp kết quả theo AP giảm dần.

- `best_trial`: Xác định cấu hình được lựa chọn.

- Kết quả huấn luyện ba cấu hình MLP được trình bày trong bảng sau:

**Bảng 4.20. Kết quả thử nghiệm các cấu hình MLP.**

| Trial | Hidden layers | Alpha | Epochs | AP Validation |
| ---: | --- | ---: | ---: | ---: |
| 0 | `(32,)` | 0.001 | 14 | **0.065428** |
| 1 | `(64, 32)` | 0.001 | 14 | 0.064822 |
| 2 | `(64, 32)` | 0.010 | 14 | 0.064737 |

*(Nguồn: Kết quả thực nghiệm Notebook 01_TAN_LEN_chuong_1_6.ipynb, mục T16-03, Cell 13.)*

Vì vậy, nhóm lựa chọn Trial 0 để sử dụng trong các bước thực nghiệm tiếp theo.

**Bảng 4.21. Kết quả xác định cấu hình mô hình MLP.**

```text
Cấu hình tốt nhất theo AP Validation
Trial: 0
Hidden layers: (32,)
Alpha: 0.001
AP: 0.06542783578752764
```

*(Nguồn: Notebook 01_TAN_LEN_chuong_1_6.ipynb, mục T16-03, Cell 13.)*

### 4.4.3. Trực quan hóa quá trình huấn luyện

Để quan sát quá trình tối ưu của mạng nơ-ron, nhóm sử dụng Training Loss Curve nhằm thể hiện sự thay đổi của giá trị hàm mất mát qua từng epoch.

**Đoạn mã: Trực quan hóa Training Loss của mô hình MLP.**

```python
loss_history = mlp.named_steps["mlp"].loss_curve_
fig, ax = plt.subplots(figsize=(8, 4))
ax.plot(
    range(1, len(loss_history) + 1),
    loss_history
)
ax.set_title("MLP Training Loss")
ax.set_xlabel("Epoch")
ax.set_ylabel("Loss")
ax.grid(alpha=0.3)
fig.tight_layout()
fig.savefig(
    FIGURES / "mlp_training_loss.png",
    dpi=160,
    bbox_inches="tight"
)
plt.show()
```

*(Nguồn: Notebook 01_TAN_LEN_chuong_1_6.ipynb, mục T16-05, Cell 19.)*

Thuộc tính `loss_curve_` lưu lại giá trị hàm mất mát trong quá trình huấn luyện. Dựa trên các giá trị này, nhóm sử dụng Matplotlib để xây dựng biểu đồ Training Loss.

![Hình 4.5. Biểu đồ Training Loss của mô hình MLP.](../figures/mlp_training_loss.png)

**Hình 4.5. Biểu đồ Training Loss của mô hình MLP.**

*(Nguồn: Notebook 01_TAN_LEN_chuong_1_6.ipynb, mục T16-05, Cell 19.)*

Theo kết quả được ghi nhận trong notebook, giá trị Loss giảm từ khoảng 0,337 ở epoch đầu xuống khoảng 0,245 ở epoch thứ hai, sau đó giảm chậm và ổn định ở khoảng 0,234 tại epoch thứ 14.

Mặc dù số vòng huấn luyện tối đa được thiết lập là 180, cả ba cấu hình đều kết thúc sau 14 epoch do sử dụng cơ chế Early Stopping. Điều này giúp hạn chế việc tiếp tục huấn luyện khi kết quả trên tập Validation nội bộ không còn cải thiện đủ mức.

Việc Training Loss giảm chưa đủ để khẳng định mô hình có khả năng tổng quát hóa tốt. Hiệu quả dự đoán cần được xem xét thông qua các chỉ số trên tập Validation chung.

Kết luận: Mô hình MLP được lựa chọn có một lớp ẩn gồm `32 neuron`, hệ số `alpha = 0,001` và đạt AP Validation bằng 0,065428. Quá trình huấn luyện và xác định cấu hình không sử dụng tập Test.

### 4.4.3. Đánh giá và nhận xét kết quả thực nghiệm MLP
#### 4.4.3.1. Xác định ngưỡng phân loại (Threshold)

Tương tự Random Forest, nhóm sử dụng hàm `choose_threshold_on_validation()` để xác định ngưỡng phân loại cho MLP dựa trên F1-score cao nhất trong phạm vi các ngưỡng từ 0,10 đến 0,90.

**Đoạn mã: Lựa chọn ngưỡng phân loại của mô hình MLP.**

```python
mlp_val_metrics = choose_threshold_on_validation(
    y_val,
    mlp_val_prob
)
mlp_threshold = float(mlp_val_metrics["threshold"])
```

*(Nguồn: Notebook 01_TAN_LEN_chuong_1_6.ipynb, mục T16-04, Cell 16.)*

Hàm `choose_threshold_on_validation()` sử dụng nhãn thực tế và xác suất dự đoán trên Validation để xác định ngưỡng phân loại phù hợp. Kết quả được lưu trong biến `mlp_threshold`.

Ngưỡng được xác định trong quá trình thực nghiệm của MLP là 0,10. Theo đó, những đơn hàng có xác suất dự đoán lớn hơn hoặc bằng 0,10 được phân loại vào nhóm có nguy cơ giao trễ. Toàn bộ quá trình lựa chọn ngưỡng chỉ sử dụng tập Validation, không sử dụng dữ liệu Test.

#### 4.4.3.2. Đánh giá mô hình trên tập Validation

Sau khi xác định ngưỡng phân loại, nhóm tổng hợp các chỉ số đánh giá khả năng dự đoán của MLP trên tập Validation.

**Đoạn mã: Hiển thị các chỉ số đánh giá mô hình MLP.**

```python
metrics_table = pd.DataFrame([{
    "model": "MLP",
    "owner": "Tấn Lên",
    "dataset": "Validation",
    "split_id": split_id,
    **mlp_val_metrics,
}])
```

*(Nguồn: Notebook 01_TAN_LEN_chuong_1_6.ipynb, mục T16-04, Cell 16.)*


**Bảng 4.22. Kết quả đánh giá mô hình MLP trên tập Validation.**

| Mô hình | Người phụ trách | Tập dữ liệu | AP | Precision | Recall | F1-score | TP | FP | FN | TN | Threshold |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| MLP | Tấn Lên | Validation | 0.065428 | 0.069801 | 0.358071 | 0.116828 | 193 | 2572 | 346 | 9440 | 0,10 |

**Split ID:** `72c64fdd7b6de725a531`

*(Nguồn: Kết quả thực nghiệm Notebook 01_TAN_LEN_chuong_1_6.ipynb, mục T16-04.)*

Kết quả cho thấy mô hình đạt AP bằng 0,065428 và F1-score bằng 0,116828. Recall đạt khoảng 35,81%, trong khi Precision chỉ đạt 6,98%. Điều này cho thấy mô hình có khả năng phát hiện một phần các đơn hàng giao trễ nhưng số lượng cảnh báo sai vẫn còn cao.

#### 4.4.3.4. Trực quan hóa đường cong Precision–Recall

Để đánh giá sự thay đổi giữa Precision và Recall tại các ngưỡng phân loại khác nhau, nhóm sử dụng biểu đồ Precision–Recall Curve.

**Đoạn mã: Trực quan hóa Precision–Recall Curve của MLP.**

```python
precision, recall, _ = precision_recall_curve(
    y_val,
    mlp_val_prob
)
fig, ax = plt.subplots(figsize=(7, 5))
ax.plot(recall, precision, label="MLP")
ax.set_title(
    "MLP Precision-Recall Curve (Validation)"
)
ax.set_xlabel("Recall")
ax.set_ylabel("Precision")
ax.set_xlim(0, 1)
ax.set_ylim(0, 1)
ax.legend()
ax.grid(alpha=0.3)
fig.tight_layout()
fig.savefig(
    FIGURES / "mlp_pr_validation.png",
    dpi=160,
    bbox_inches="tight"
)
plt.show()
```

*(Nguồn: Notebook 01_TAN_LEN_chuong_1_6.ipynb, mục T16-05, Cell 19.)*

Hàm `precision_recall_curve()` tính toán các giá trị Precision và Recall tại nhiều ngưỡng khác nhau. Kết quả được sử dụng để trực quan hóa khả năng nhận diện lớp giao trễ của mô hình.

![Hình 4.6. Đường cong Precision–Recall của mô hình MLP trên tập Validation.](../figures/mlp_pr_validation.png)

**Hình 4.6. Đường cong Precision–Recall của mô hình MLP trên tập Validation.**

*(Nguồn: Notebook 01_TAN_LEN_chuong_1_6.ipynb, mục T16-05, Cell 19.)*

Đường cong Precision–Recall cho thấy Precision nhìn chung còn thấp khi Recall tăng. Để phát hiện nhiều đơn hàng giao trễ hơn, mô hình phải chấp nhận thêm nhiều cảnh báo sai. Chỉ số AP bằng 0,065428 phản ánh khả năng xếp hạng nguy cơ giao trễ còn hạn chế trên tập Validation.

#### 4.4.3.5. Phân tích ma trận nhầm lẫn (Confusion Matrix)

Ma trận nhầm lẫn được sử dụng để trực quan hóa số lượng đơn hàng được dự đoán đúng và sai tại ngưỡng phân loại 0,10.

**Đoạn mã: Trực quan hóa ma trận nhầm lẫn của mô hình MLP.**

```python
y_pred_val = (
    mlp_val_prob >= mlp_threshold
).astype(int)
fig, ax = plt.subplots(figsize=(6, 5))
ConfusionMatrixDisplay.from_predictions(
    y_val,
    y_pred_val,
    labels=[0, 1],
    display_labels=["Không trễ", "Trễ"],
    values_format="d",
    ax=ax
)
ax.set_title("MLP Confusion Matrix (Validation)")
fig.tight_layout()
fig.savefig(
    FIGURES / "mlp_confusion_matrix_validation.png",
    dpi=160,
    bbox_inches="tight"
)
plt.show()
```

*(Nguồn: Notebook 01_TAN_LEN_chuong_1_6.ipynb, mục T16-05, Cell 19.)*

Đoạn mã chuyển đổi xác suất dự đoán thành nhãn phân loại dựa trên ngưỡng đã xác định. Hàm `ConfusionMatrixDisplay.from_predictions()` được sử dụng để xây dựng ma trận nhầm lẫn từ nhãn thực tế và nhãn dự đoán.

![Hình 4.7. Ma trận nhầm lẫn của MLP trên tập Validation.](../figures/mlp_confusion_matrix_validation.png)

**Hình 4.7. Ma trận nhầm lẫn của MLP trên tập Validation.**


| Thành phần | Số lượng | Ý nghĩa |
| --- | --- | --- |
| TN | 9440 | Đơn hàng không trễ được dự đoán đúng. |
| FP | 2572 | Đơn hàng không trễ bị cảnh báo nhầm. |
| FN | 346 | Đơn hàng giao trễ bị bỏ sót. |
| TP | 193 | Đơn hàng giao trễ được phát hiện đúng. |

**Bảng 4.23. Phân tích kết quả ma trận nhầm lẫn của MLP.**

*(Nguồn: Tổng hợp từ kết quả thực nghiệm Notebook 01_TAN_LEN_chuong_1_6.ipynb, mục T16-04.)*

Kết quả cho thấy MLP phát hiện đúng 193 trong tổng số 539 đơn hàng giao trễ. Tuy nhiên, vẫn còn 346 đơn hàng bị bỏ sót và 2.572 trường hợp cảnh báo sai. Đây là hạn chế cần xem xét khi sử dụng mô hình để hỗ trợ hoạt động giao nhận thực tế.

#### 4.4.3.6. Đánh giá khả năng ưu tiên đơn hàng theo Top-K

Nhóm tiếp tục đánh giá khả năng xếp hạng nguy cơ giao trễ của MLP thông qua phương pháp Top-K, với các giá trị K lần lượt là 50, 100 và 200.

**Đoạn mã: Đánh giá mô hình MLP theo Top-K.**

```python
k_values = sorted({
    min(k, len(val)) for k in (50, 100, 200)
})
topk_records = []
for k in k_values:
    record = precision_recall_at_k(
        y_val.to_numpy(),
        mlp_val_prob,
        int(k)
    )
    topk_records.append(record)

mlp_topk = pd.DataFrame(topk_records)

print("===== TOP-K VALIDATION =====")
display(mlp_topk)
```

*(Nguồn: Notebook 01_TAN_LEN_chuong_1_6.ipynb, mục T16-04, Cell 16.)*

Hàm `precision_recall_at_k()` đánh giá K đơn hàng có xác suất giao trễ cao nhất, từ đó xác định số lượng đơn giao trễ được phát hiện và độ chính xác của danh sách ưu tiên.

**Bảng 4.24. Kết quả đánh giá mô hình MLP theo Top-K.**

| K | TP@K | FP@K | Precision@K | Recall@K |
| ---: | ---: | ---: | ---: | ---: |
| 50 | 6 | 44 | 0,120 (12%) | 0,011132 |
| 100 | 7 | 93 | 0,070 (7%) | 0,012987 |
| 200 | 17 | 183 | 0,085 (8,5%) | 0,031540 |

*(Nguồn: Kết quả thực nghiệm Notebook 01_TAN_LEN_chuong_1_6.ipynb, mục T16-04.)*

Kết quả cho thấy trong 50 đơn hàng có xác suất giao trễ cao nhất, mô hình phát hiện đúng 6 đơn hàng, đạt Precision@50 là 12%. Khi mở rộng danh sách ưu tiên lên 200 đơn hàng, số đơn giao trễ được phát hiện tăng lên 17, tương ứng Precision@200 là 8,5%.

*Nhận xét:* MLP có khả năng nhận diện và xếp hạng nguy cơ giao hàng trễ ở mức nhất định. Tuy nhiên, Precision còn thấp, số lượng cảnh báo sai lớn và khả năng phát hiện các đơn giao trễ vẫn còn hạn chế.

Bên cạnh đó, bộ dữ liệu chỉ sử dụng năm đặc trưng đầu vào và mô hình có thể chịu ảnh hưởng của kiến trúc mạng, phương pháp chuẩn hóa và các tham số huấn luyện. Kết quả hiện tại phù hợp với mục đích nghiên cứu và hỗ trợ xây dựng danh sách đơn hàng cần ưu tiên theo dõi, chưa đủ cơ sở để triển khai cảnh báo tự động trong thực tế.

### 4.4.5. Tiếp nhận, kiểm chứng và tích hợp mô hình MLP

#### 4.4.5.1. Xuất và tiếp nhận mô hình

Sau khi hoàn thành quá trình huấn luyện và đánh giá, Tấn Lên thực hiện lưu Pipeline MLP, kết quả dự đoán trên Validation và thông tin cấu hình để bàn giao cho Trúc Chi.

```python
model_path = MODEL_DIR / "tan_len_mlp.joblib"
joblib.dump(mlp, model_path)
val_predictions = pd.DataFrame({
    "order_id": val["order_id"].to_numpy(),
    "y_true": y_val.to_numpy(),
    "p_mlp": mlp_val_prob,
})
assert val_predictions["order_id"].is_unique
assert len(val_predictions) == len(val)
prediction_path = (
    PROCESSED / "mlp_val_predictions.csv"
)
val_predictions.to_csv(
    prediction_path,
    index=False
)
```

*(Nguồn: Notebook 01_TAN_LEN_chuong_1_6.ipynb, mục T16-06, Cell 22.)*

Pipeline đã huấn luyện được lưu dưới định dạng Joblib, trong khi xác suất dự đoán được lưu trong tệp CSV. Các thông tin cấu hình và kết quả đánh giá được lưu riêng trong tệp JSON để phục vụ quá trình kiểm chứng.

| Tên tệp | Nội dung |
| --- | --- |
| `tan_len_mlp.joblib` | Pipeline MLP đã được huấn luyện, bao gồm bộ tiền xử lý và mạng nơ-ron. |
| `mlp_val_predictions.csv` | Mã đơn hàng, nhãn thực tế và xác suất giao trễ trên Validation. |
| `mlp_metadata.json` | Cấu hình, Split ID, SHA256, danh sách đặc trưng, Threshold và các chỉ số đánh giá. |

**Bảng 4.25. Danh sách các tệp MLP được bàn giao.**

*(Nguồn: Notebook 01_TAN_LEN_chuong_1_6.ipynb, mục T16-06.)*

Trước khi bàn giao, Tấn Lên tiến hành nạp lại mô hình và kiểm tra sự trùng khớp giữa các tệp đã lưu với cấu hình thực nghiệm chung.

**Bảng 4.26. Kết quả kiểm tra mô hình MLP trước khi bàn giao.**

```text
PASS: MLP artifact hợp lệ
PASS: Xác suất Validation khớp model
PASS: Metadata khớp split và features
PASS: Có thể bàn giao Trúc Chi
```

*(Nguồn: Notebook 01_TAN_LEN_chuong_1_6.ipynb, mục T16-07, Cell 25.)*

Kết quả xác nhận các tệp bàn giao đáp ứng đầy đủ điều kiện kiểm tra, có thể được sử dụng trong quy trình thực nghiệm chung.

#### 4.4.5.2. Kiểm chứng tính nhất quán

Các thông tin về Split ID, mã SHA256, danh sách đặc trưng, số lượng mẫu, mã đơn hàng và nhãn thực tế được đối chiếu với dữ liệu Validation chung.

**Đoạn mã: Tiếp nhận và đọc các tệp MLP.**

```python
mlp_path = ROOT / "models" / "tan_len_mlp.joblib"
mlp_meta_path = PROCESSED / "mlp_metadata.json"
mlp_val_path = PROCESSED / "mlp_val_predictions.csv"
mlp_meta = json.loads(mlp_meta_path.read_text(encoding="utf-8"))
mlp_val_file = pd.read_csv(mlp_val_path)
```

*(Nguồn: Notebook 04_TRUC_CHI_chuong_4.ipynb, Cell 38.)*

Sau khi hoàn thành việc đối chiếu thông tin bàn giao, nhóm tiến hành nạp lại Pipeline và kiểm chứng xác suất dự đoán.

**Đoạn mã: Nạp lại và kiểm chứng xác suất dự đoán của MLP.**

```python
mlp = joblib.load(mlp_path)
p_mlp = mlp.predict_proba(X_val)[:,1]
assert np.allclose(p_mlp, mlp_val_file["p_mlp"].to_numpy(), atol=1e-7)
```

*(Nguồn: Notebook 04_TRUC_CHI_chuong_4.ipynb, Cell 38.)*

Mô hình được nạp lại bằng thư viện Joblib và thực hiện dự đoán trên tập Validation. Hàm `np.allclose()` kiểm tra mức độ trùng khớp giữa xác suất mới tính và kết quả được Tấn Lên bàn giao.

#### 4.4.5.3. Tích hợp mô hình vào quy trình thực nghiệm chung

**Đoạn mã: Tích hợp các mô hình và xác suất dự đoán.**

```python
models = {"dummy": dummy, "rf": rf, "mlp": mlp}
validation_prob = {"dummy": p_dummy_val, "rf": p_rf, "mlp": p_mlp}
```

*(Nguồn: Notebook 04_TRUC_CHI_chuong_4.ipynb, Cell 38.)*

Trong đó, mô hình MLP được lưu trong models với khóa mlp, đồng thời xác suất dự đoán tương ứng được lưu trong `validation_prob`. Việc sử dụng chung cấu trúc dữ liệu giúp đảm bảo tính nhất quán khi tổng hợp và so sánh kết quả giữa các mô hình.

**Bảng 4.27. Kết quả kiểm chứng và tích hợp các mô hình trên tập Validation.**

| Mô hình | Người phụ trách | AP Validation |
| --- | --- | ---: |
| MLP | Tấn Lên | 0.065428 |
| Random Forest | Ngọc Lan | 0.064839 |
| Dummy Classifier | Trúc Chi | 0.042945 |

*(Nguồn: Notebook 04_TRUC_CHI_chuong_4.ipynb, Cell 38.)*

Kết quả sau khi tích hợp cho thấy MLP đạt AP bằng 0,065428, trùng khớp với kết quả thực nghiệm của Tấn Lên.

## 4.5. Tổng hợp kết quả và lựa chọn Champion/Threshold trên tập Validation

Sau khi hoàn thành quá trình thực nghiệm và tích hợp ba mô hình Dummy Classifier, Random Forest và MLP, tiến hành tổng hợp các chỉ số đánh giá trên cùng tập Validation. Kết quả được sử dụng để so sánh hiệu quả dự đoán, lựa chọn mô hình Champion và xác định ngưỡng phân loại tương ứng.

Toàn bộ quá trình lựa chọn chỉ được thực hiện trên tập Validation, không sử dụng tập Test nhằm đảm bảo tính độc lập cho giai đoạn đánh giá cuối cùng tại Chương 5.

### 4.5.1. Nhận xét kết quả so sánh mô hình trên Validation

#### 4.5.1.1. Tổng hợp ngưỡng phân loại của các mô hình

Đối với Random Forest và MLP, nhóm sử dụng ngưỡng phân loại đã được xác định trong quá trình thực nghiệm của từng mô hình. Riêng Dummy Classifier, ngưỡng được lựa chọn theo quy tắc chung nhằm đảm bảo tính nhất quán khi đánh giá.

**Đoạn mã: Tổng hợp ngưỡng phân loại của ba mô hình.**

```python
from src.experiment import classification_metrics
thresholds = {
    "rf": float(rf_meta["validation_metrics"]["threshold"]),
    "mlp": float(mlp_meta["validation_metrics"]["threshold"]),
}
dummy_val_metrics = choose_threshold_on_validation(y_val, validation_prob["dummy"])
thresholds["dummy"] = float(dummy_val_metrics["threshold"])
```

*(Nguồn: Notebook 04_TRUC_CHI_chuong_4.ipynb, mục 4.5, Cell 40.)*

Trong đoạn mã trên, ngưỡng của Random Forest và MLP được lấy trực tiếp từ metadata do Ngọc Lan và Tấn Lên bàn giao. Hàm `choose_threshold_on_validation()` được sử dụng để xác định ngưỡng của Dummy Classifier trên tập Validation.

| Mô hình | Threshold | Phương pháp xác định |
| --- | --- | --- |
| Dummy Classifier | 0,10 | Lựa chọn theo quy tắc chung trên Validation. |
| Random Forest | 0,25 | Sử dụng kết quả đã được Ngọc Lan xác định. |
| MLP | 0,10 | Sử dụng kết quả đã được Tấn Lên xác định. |

**Bảng 4.28. Tổng hợp ngưỡng phân loại của các mô hình.**

*(Nguồn: Kết quả thực nghiệm Notebook 04_TRUC_CHI_chuong_4.ipynb, Cell 40.)*

Ở mục 4.2, Dummy Classifier được đánh giá tại ngưỡng 0,5. Tuy nhiên, khi áp dụng quy tắc lựa chọn chung, mô hình nhận ngưỡng 0,10. Nguyên nhân là xác suất giao trễ của Dummy luôn bằng 0,06811972, thấp hơn tất cả 17 ngưỡng được khảo sát. Vì vậy, các ngưỡng đều cho F1-score và FP bằng 0, chương trình lựa chọn ngưỡng nhỏ nhất là 0,10.

#### 4.5.1.2. Tổng hợp các chỉ số đánh giá

Sau khi xác định ngưỡng phân loại, nhóm sử dụng hàm `classification_metrics()` để tính toán các chỉ số đánh giá trên cùng tập Validation gồm 12.551 đơn hàng.

**Đoạn mã: Tổng hợp và kiểm chứng các chỉ số đánh giá của ba mô hình.**

```python
val_metric_rows = []
owners = {"rf":"Ngọc Lan","mlp":"Tấn Lên","dummy":"Trúc Chi"}
for name in ("dummy","rf","mlp"):
    result = classification_metrics(y_val, validation_prob[name], thresholds[name])
    val_metric_rows.append({"model":name, "owner":owners[name],
                            **result, "dataset":"Validation"})
for name, meta in (("rf",rf_meta),("mlp",mlp_meta)):
    actual_ap = next(row["AP"] for row in val_metric_rows if row["model"]==name)
    assert np.isclose(actual_ap, float(meta["validation_metrics"]["AP"]), atol=1e-8)
display(pd.DataFrame(val_metric_rows))
```

*(Nguồn: Notebook 04_TRUC_CHI_chuong_4.ipynb, mục 4.5, Cell 40.)*

Vòng lặp `for` thực hiện tính toán các chỉ số đánh giá dựa trên nhãn thực tế, xác suất dự đoán và ngưỡng phân loại tương ứng của từng mô hình. Đồng thời, hàm `np.isclose()` được sử dụng để kiểm chứng chỉ số AP sau khi tích hợp với kết quả đã được bàn giao.

**Bảng 4.29. Kết quả so sánh các mô hình trên tập Validation.**

| Mô hình | Người phụ trách | AP | Precision | Recall | F1-score | TP | FP | FN | TN | Threshold |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Dummy Classifier | Trúc Chi | 0.042945 | 0.000000 | 0.000000 | 0.000000 | 0 | 0 | 539 | 12012 | 0,10 |
| Random Forest | Ngọc Lan | 0.064839 | 0.063356 | 0.411874 | 0.109819 | 222 | 3282 | 317 | 8730 | 0,25 |
| MLP | Tấn Lên | **0.065428** | **0.069801** | 0.358071 | **0.116828** | 193 | 2572 | 346 | 9440 | 0,10 |

*Tất cả kết quả trên cùng tập Validation gồm 12.551 đơn hàng.*

*(Nguồn: Kết quả thực nghiệm Notebook 04_TRUC_CHI_chuong_4.ipynb, Cell 40.)*

Dựa trên kết quả thực nghiệm, nhóm đưa ra các nhận xét sau:

- `Dummy Classifier`: Đạt AP thấp nhất với giá trị 0,042945. Mô hình không phát hiện được đơn hàng giao trễ nào tại ngưỡng phân loại đã chọn.

- `Random Forest`: Đạt Recall cao nhất với 41,19%, phát hiện đúng 222 đơn hàng giao trễ. Tuy nhiên, số lượng cảnh báo sai lên đến 3.282 trường hợp

- `MLP`: Đạt AP, Precision và F1-score cao nhất trong ba mô hình. Mặc dù phát hiện ít đơn hàng giao trễ hơn Random Forest, MLP giảm được 710 cảnh báo sai tại các ngưỡng phân loại tương ứng.

Random Forest và MLP đều có khả năng xếp hạng nguy cơ giao trễ tốt hơn Dummy Classifier. Tuy nhiên, Precision của cả hai còn thấp, cho thấy khả năng cảnh báo chính xác vẫn cần được cải thiện.

### 4.5.2. Lựa chọn mô hình Champion và Threshold

Champion là mô hình được lựa chọn dựa trên kết quả thực nghiệm trên tập Validation để sử dụng trong giai đoạn đánh giá cuối cùng.

Dummy Classifier đóng vai trò mô hình tham chiếu, vì vậy quá trình lựa chọn Champion được thực hiện giữa  Random Forest và MLP.

**Đoạn mã: Lựa chọn mô hình Champion và ngưỡng phân loại tương ứng.**

```python
champion = max((r for r in validation_results if r["model"] in ("rf","mlp")),
               key=lambda r:r["val_AP"])["model"]
chosen_threshold = thresholds[champion]
print("Champion dựa trên AP Validation:", champion, "threshold:", chosen_threshold)
```

*(Nguồn: Notebook 04_TRUC_CHI_chuong_4.ipynb, mục 4.5, Cell 40.)*

Hàm `max()` được sử dụng để tìm mô hình có AP cao nhất trong hai mô hình Random Forest và MLP. Sau khi xác định Champion, chương trình lấy ngưỡng phân loại tương ứng từ biến thresholds và lưu vào `chosen_threshold`.

Kết quả cho thấy MLP được lựa chọn làm mô hình Champion với AP bằng 0,065428 và Threshold bằng 0,10. Ngưỡng này được giữ cố định để phục vụ đánh giá trên tập Test tại Chương 5.

```text
Champion dựa trên AP Validation: mlp
Threshold: 0.10
AP Validation: 0.065428
```

**Hình 4.30. Kết quả lựa chọn mô hình Champion và Threshold.**

### 4.5.3. Đánh giá Top-K trên Validation

Nhóm tiếp tục đánh giá khả năng ưu tiên đơn hàng của mô hình Champion bằng phương pháp Top-K, với ba mức K là 100, 500 và 1.000.

**Bảng 4.31. Kết quả đánh giá Top-K trên Validation.**

| K | TP | FP | Precision@K | Recall@K | Lift@K |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 100 | 7 | 93 | 0,070 (7,0%) | 0,0130 | 1,6300 |
| 500 | 43 | 457 | **0,086 (8,6%)** | 0,0798 | **2,0026** |
| 1.000 | 78 | 922 | 0,078 (7,8%) | 0,1447 | 1,8163 |

*(Nguồn: Notebook 04_TRUC_CHI_chuong_4.ipynb, mục 4.5.3.)*

Kết quả cho thấy Top-500 đạt Precision@K cao nhất (8,6%), trong khi Top-1000 phát hiện được nhiều đơn hàng giao trễ nhất với 78 đơn. Điều này cho thấy việc lựa chọn số lượng đơn hàng ưu tiên cần cân nhắc giữa khả năng phát hiện giao trễ và nguồn lực giám sát.

## 4.6. Đóng băng dự đoán trên tập Test và bàn giao cho Vĩnh Chi

Sau khi lựa chọn MLP làm mô hình Champion với `Threshold = 0,10`, Trúc Chi sử dụng các mô hình đã tích hợp để dự đoán trên tập Test. Ở bước này, nhóm không huấn luyện lại mô hình và không dùng tập Test để chọn lại Champion hoặc Threshold. Kết quả dự đoán được đóng băng và lưu thành các tệp để phục vụ đánh giá ở Chương 5.

Mô tả các tệp đầu ra bàn giao:

| Tên tệp | Nội dung |
| --- | --- |
| `test_predictions.csv` | Chứa `order_id`, `y_true`, xác suất dự đoán của ba mô hình và nhãn dự đoán của Champion. |
| `experiment_metadata.json` | Chứa thông tin thực nghiệm như split_id, đặc trưng đầu vào, Champion và Threshold. |
| `dummy_truc_chi.joblib` | Mô hình Dummy Classifier đã huấn luyện. |
| `champion.joblib` | Mô hình Champion được lựa chọn, trong đề tài này là MLP. |

**Bảng 4.32. Danh sách các tệp đầu ra để bàn giao và đánh giá mô hình tại Chương 5.**

Sau khi hoàn thành bước đóng băng dự đoán trên tập Test, Trúc Chi đã bàn giao các tệp `test_predictions.csv`, `experiment_metadata.json`, `dummy_truc_chi.joblib` và `champion.joblib` cho Vĩnh Chi để tiếp tục thực hiện đánh giá mô hình ở Chương 5. Việc bàn giao giúp đảm bảo quá trình đánh giá được thực hiện trên đúng kết quả đã được chốt ở Chương 4.

> Đồng bộ số liệu, tên biến và trích dẫn với phần triển khai / notebook liên quan trước khi tạo PR.

**Phân công thực nghiệm mới:** Trúc Chi sở hữu split Train/Validation/Test chung; huấn luyện Dummy/MLP. Riêng Random Forest đã được Ngọc Lan fit ở Chương 2, Trúc Chi chỉ kiểm tra và tích hợp `ngoc_lan_random_forest.joblib` theo `split_id` chung. Mục 4.5 lựa chọn champion và ngưỡng trên Validation, không fit RF lần hai. Bàn giao frozen Test cho Vĩnh Chi.

### Phân công huấn luyện mới cho 4.4
**Tấn Lên (TV1)** trực tiếp huấn luyện MLP trong notebook 01 và bàn giao `tan_len_mlp.joblib`, `mlp_val_predictions.csv`, `mlp_metadata.json`. **Trúc Chi (TV4)** chỉ fit Dummy, kiểm chứng RF Ngọc Lan/MLP Tấn Lên và trình bày RF ở 4.3, MLP ở 4.4 dựa trên artifact có `split_id` chung. Chương 4 không có lệnh fit MLP/RF; chỉ tích hợp và xuất frozen Test. Chưa điền số liệu giả.
