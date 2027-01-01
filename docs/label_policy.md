# Chính sách nhãn (`is_late`) — DataCo Smart Supply Chain

Trong tệp `DataCoSupplyChainDataset.csv`:
- Toàn bộ dòng có `Order Status` là **`CANCELED`** (3.692 dòng sản phẩm) hoặc **`SUSPECTED_FRAUD`** (4.062 dòng sản phẩm) đều mang `Delivery Status = Shipping canceled` và bị mã hóa `Late_delivery_risk = 0`.
- Việc giữ các đơn này làm lớp `0` ("giao đúng hạn") là **sai lệch về mặt nghiệp vụ**, do đó hàm `make_dataco_late_label` trong [`src/labels.py`](../src/labels.py) gán `pd.NA` và loại trừ **2.855 đơn hàng** tương ứng.
- **62.897 đơn hàng hợp lệ còn lại** được gán nhãn hồi cứu:
  - `is_late = 1`: **36.048 đơn (57,31%)**
  - `is_late = 0`: **26.849 đơn (42,69%)**
- Kiểm chứng tính nhất quán cấp `Order Id`: **0 đơn hàng** có nhãn mâu thuẫn giữa các dòng sản phẩm trong cùng một đơn.
