### Nhận xét về chất lượng dữ liệu gốc

- **Địa lý** có 1.000.163 dòng, trong đó 261.831 dòng trùng hoàn toàn (26,18%). Sau khi bỏ các bản ghi trùng, bảng còn 738.332 dòng để tiếp tục kiểm tra tọa độ và tổng hợp theo mã ZIP.
- **Đánh giá** có 145.903 ô thiếu, gồm 87.656 ô tiêu đề và 58.247 ô nội dung bình luận. Cột điểm đánh giá đầy đủ, nên có thể giữ các bản ghi thiếu bình luận khi phân tích điểm số.
- **Đơn hàng** có 4.908 ô thiếu, trong đó 2.965 ô thuộc cột thời điểm giao cho khách. Cần kiểm tra trạng thái đơn và các mốc thời gian trước khi xác định đơn nào đủ dữ liệu để gán nhãn giao trễ.
- **Sản phẩm** có 2.448 ô thiếu, tập trung ở danh mục và thông tin mô tả. Năm bảng còn lại không ghi nhận dòng trùng hoàn toàn hay ô thiếu.

### Nhận xét về trạng thái và mốc thời gian của đơn hàng

- **Trạng thái đơn hàng.** Có 96.478 trong số 99.441 đơn đã giao (`delivered`), chiếm **97,02%**. Trong 2.963 đơn ở các trạng thái còn lại, nhiều nhất là đang vận chuyển (1.107), đã hủy (625) và không thể thực hiện (609). Quy trình chỉ gán nhãn giao trễ cho đơn đã giao, có thời điểm phê duyệt, ngày giao thực tế và ngày giao dự kiến.
- **Thứ tự thời gian.** Cờ phổ biến nhất là bàn giao cho đơn vị vận chuyển trước khi phê duyệt, với **1.359 đơn** (1,37%). Ngoài ra, có 23 đơn ghi nhận giao cho khách trước khi bàn giao cho đơn vị vận chuyển và 61 đơn ghi nhận giao cho khách trước khi phê duyệt. Các cờ có thể trùng trên cùng một đơn.
- **Xử lý các cờ QA.** Các đơn có cờ thời gian vẫn được giữ trong tập chính nếu đủ điều kiện gán nhãn. Phần kiểm tra độ nhạy so sánh tỷ lệ giao trễ trước và sau khi loại các đơn có ít nhất một cờ thời gian.

### Nhận xét về giá sản phẩm và phí vận chuyển

- Bảng thống kê gồm **112.650 dòng chi tiết đơn hàng**. Giá sản phẩm có trung vị **74,99 BRL** và trung bình **120,65 BRL**. Phí vận chuyển có trung vị **16,26 BRL** và trung bình **19,99 BRL**.
- Khoảng **95%** số dòng có giá sản phẩm không quá **349,90 BRL** và phí vận chuyển không quá **45,12 BRL**, xét riêng từng cột. Giá trị lớn nhất lần lượt là **6.735,00 BRL** và **409,68 BRL**, đều cao hơn nhiều so với phân vị 99% tương ứng (**890,00 BRL** và **84,52 BRL**).
- Trung bình cao hơn trung vị và các giá trị ở phần đuôi cách xa nhóm điển hình cho thấy cả hai phân phối có xu hướng lệch phải, rõ hơn ở giá sản phẩm. Notebook giữ lại các dòng có phí vận chuyển bằng **0 BRL**.

### Nhận xét về bảng khách hàng

- Bảng có **99.441 bản ghi**, tương ứng với **96.096 khách hàng phân biệt** theo `customer_unique_id`. Chênh lệch **3.345 bản ghi** cho thấy một số khách xuất hiện ở nhiều bản ghi.
- Dùng `customer_id` để nối bảng khách hàng với bảng đơn hàng và dùng `customer_unique_id` để đếm số khách hàng phân biệt.
- Kiểm tra sau chuẩn hóa ghi nhận **0 bản ghi có mã ZIP không hợp lệ** và **0 bản ghi có mã bang không hợp lệ** theo các quy tắc của notebook.

### Nhận xét về bảng người bán

- Bảng có **3.095 người bán**, mỗi người bán được định danh bằng `seller_id`. Mã này dùng để nối thông tin người bán với bảng chi tiết đơn hàng.
- Sau chuẩn hóa, cả hai phép kiểm tra mã ZIP và mã bang đều ghi nhận **0 bản ghi bị gắn cờ**.

### Nhận xét về bảng sản phẩm sau làm sạch

- **Thông tin mô tả.** Có **610 trong số 32.951 sản phẩm (1,85%)** đồng thời thiếu tên danh mục, độ dài tên, độ dài mô tả và số lượng ảnh.
- **Trọng lượng.** Cột `product_weight_g` còn **6 giá trị thiếu**, gồm 2 giá trị thiếu từ dữ liệu gốc và 4 giá trị bằng 0 hoặc âm được chuyển thành thiếu. Notebook lưu lại giá trị gốc trong `product_weight_g_raw` để đối chiếu.
- **Kích thước.** Mỗi cột chiều dài, chiều cao và chiều rộng còn **2 giá trị thiếu**, bằng số ô thiếu trong dữ liệu gốc.

### Nhận xét về bảng thanh toán

- **Phương thức thanh toán.** Trong **103.886 bản ghi**, thẻ tín dụng (`credit_card`) chiếm tỷ trọng lớn nhất với **76.795 bản ghi (73,92%)**, tiếp theo là `boleto` với **19.784 bản ghi (19,04%)**. Phiếu thanh toán (`voucher`) và thẻ ghi nợ (`debit_card`) lần lượt có 5.775 và 1.529 bản ghi.
- **Kết quả kiểm tra.** Có **3 bản ghi** chưa xác định phương thức (`not_defined`), **9 bản ghi** có giá trị thanh toán bằng 0 và **2 bản ghi** có số kỳ trả góp bằng 0. Notebook giữ các bản ghi này và gắn cờ để đối chiếu.
- Các cờ về phương thức ngoài danh sách, giá trị thanh toán không hợp lệ, số kỳ trả góp không hợp lệ và thứ tự thanh toán không hợp lệ đều ghi nhận **0 bản ghi**.

<small>[Nguồn: 03_LAM_LINH_chuong_3.ipynb · cell 27](https://github.com/tanlen06-debug/Do_An_Khoa_hoc_du_lieu---GR02/blob/len-brand/notebooks/03_LAM_LINH_chuong_3.ipynb)</small>

### Nhận xét về bảng đánh giá

- **Mã lặp.** Có **814 dòng** lặp `review_id` và **551 dòng** lặp `order_id`, tính từ lần xuất hiện thứ hai của mỗi mã. Khi đếm số đơn có đánh giá, dùng số `order_id` phân biệt.
- **Bình luận.** Trong **99.224 bản ghi**, có **87.658 tiêu đề thiếu (88,34%)** và **58.274 nội dung thiếu (58,73%)**. Sau khi chuẩn hóa khoảng trắng, thêm 2 tiêu đề và 27 nội dung rỗng được ghi nhận là thiếu.
- **Điểm và thời gian.** Cả hai cờ đều ghi nhận **0 bản ghi**. Điểm đánh giá đều là số nguyên từ 1 đến 5 và phép kiểm tra thời gian không phát hiện phản hồi nào trước thời điểm tạo đánh giá.

<small>[Nguồn: 03_LAM_LINH_chuong_3.ipynb · cell 30](https://github.com/tanlen06-debug/Do_An_Khoa_hoc_du_lieu---GR02/blob/len-brand/notebooks/03_LAM_LINH_chuong_3.ipynb)</small>

### Nhận xét về bảng địa lý sau làm sạch

- **Kiểm tra dữ liệu.** Sau khi bỏ 261.831 dòng trùng hoàn toàn, bảng còn **738.332 dòng**. Các phép kiểm tra mã ZIP, mã bang và phạm vi tọa độ toàn cầu đều ghi nhận **0 dòng bị gắn cờ**.
- **Sàng lọc tọa độ.** Có **33 dòng** nằm ngoài khung tọa độ dùng để sàng lọc Brazil. Notebook giữ các dòng này trong bảng đã làm sạch và loại chúng khỏi bước tính tọa độ đại diện.
- **Tọa độ đại diện.** Notebook lấy trung vị vĩ độ và trung vị kinh độ của các bản ghi qua bộ lọc, tạo **một cặp tọa độ cho mỗi mã** trong số **19.010 mã ZIP**.

<small>[Nguồn: 03_LAM_LINH_chuong_3.ipynb · cell 33](https://github.com/tanlen06-debug/Do_An_Khoa_hoc_du_lieu---GR02/blob/len-brand/notebooks/03_LAM_LINH_chuong_3.ipynb)</small>

### Nhận xét về bảng dịch danh mục sản phẩm

- **Độ đầy đủ của bảng dịch.** Cả **71 danh mục** có trong bảng dịch đều có tên tiếng Anh. Chỉ số “Bản dịch thiếu tiếng Anh: 0” đếm số ô tiếng Anh bị thiếu trong chính bảng này.
- **Độ bao phủ khi đối chiếu với bảng sản phẩm.** Có **2 danh mục** chưa có mục tương ứng trong bảng dịch, ảnh hưởng đến **13 sản phẩm**. Danh mục `portateis_cozinha_e_preparadores_de_alimentos` có **10 sản phẩm** và `pc_gamer` có **3 sản phẩm**. Kết quả đối chiếu chỉ tính các sản phẩm đã có tên danh mục.

<small>[Nguồn: 03_LAM_LINH_chuong_3.ipynb · cell 36](https://github.com/tanlen06-debug/Do_An_Khoa_hoc_du_lieu---GR02/blob/len-brand/notebooks/03_LAM_LINH_chuong_3.ipynb)</small>

### Nhận xét về kiểm tra khóa ngoại và xuất dữ liệu sạch

- Trước khi xuất dữ liệu, notebook kiểm tra **6 quan hệ khóa ngoại**. Cả 6 quan hệ đều có **0 khóa ngoại bị thiếu** và **0 dòng có khóa ngoại không tìm thấy trong bảng được tham chiếu**.
- Notebook đã lưu đủ **9 bảng sạch** dưới dạng CSV trong `data/processed/cleaned/`. Các tệp `foreign_key_audit.csv`, `cleaning_summary.csv` và `cleaning_log.csv` ghi lại kết quả đối chiếu khóa ngoại và các bước làm sạch.

<small>[Nguồn: 03_LAM_LINH_chuong_3.ipynb · cell 39](https://github.com/tanlen06-debug/Do_An_Khoa_hoc_du_lieu---GR02/blob/len-brand/notebooks/03_LAM_LINH_chuong_3.ipynb)</small>

### Nhận xét về gán nhãn giao trễ và kiểm tra độ nhạy

- **Điều kiện gán nhãn.** Trong **99.441 đơn**, có **2.985 đơn** chưa đủ điều kiện gán nhãn. Theo thứ tự sàng lọc, có 2.963 đơn có trạng thái khác `delivered`, 14 đơn thiếu thời điểm phê duyệt, 8 đơn thiếu ngày giao thực tế và 0 đơn bị loại ở bước kiểm tra ngày giao dự kiến. Mỗi đơn được tính theo lý do đầu tiên khiến đơn bị loại.
- **Luồng chọn mẫu.** Sơ đồ cho thấy **96.456 đơn đủ điều kiện gán nhãn**, gồm **89.922 đơn đúng hạn** và **6.534 đơn trễ (6,774%)**. Tỷ lệ này chỉ đại diện cho các đơn đã giao và có đủ mốc thời gian để gán nhãn.
- **Kiểm tra độ nhạy.** Khi loại **1.373 đơn** có ít nhất một cờ về thứ tự thời gian, còn **95.083 đơn** và tỷ lệ giao trễ tăng lên **6,847%**, chênh khoảng **0,073 điểm phần trăm** so với tập chính.
- **Xử lý các mốc thời gian bất thường.** Nhóm giữ các đơn có cờ nếu đủ điều kiện gán nhãn. Dữ liệu thiếu nhật ký nghiệp vụ để xác minh và hiệu chỉnh các mốc này. Trường hợp giao trước khi duyệt có thể ảnh hưởng đến việc xác định thời điểm nhãn sẵn sàng. Ngày giao thực tế và các cờ dựa trên thông tin sau thời điểm duyệt được loại khỏi tập đặc trưng `X`.
- **Phạm vi kiểm tra.** Phép so sánh trên đo mức thay đổi của tỷ lệ giao trễ. Để đánh giá ảnh hưởng lên mô hình, cần chạy lại quy trình chia tập theo thời gian, huấn luyện và đối chiếu chỉ số trên dữ liệu đã loại các đơn có cờ.

<small>[Nguồn: 03_LAM_LINH_chuong_3.ipynb · cell 47 và 50](https://github.com/tanlen06-debug/Do_An_Khoa_hoc_du_lieu---GR02/blob/len-brand/notebooks/03_LAM_LINH_chuong_3.ipynb)</small>

### Nhận xét EDA ở cấp đơn hàng

Các bảng được tính trên **96.456 đơn đã gán nhãn**. Tỷ lệ giao trễ của mỗi nhóm được đọc cùng số đơn trong nhóm.

- **Theo bang khách hàng.** SP có nhiều đơn nhất (**40.489 đơn**) và ghi nhận **1.820 đơn trễ (4,50%)**. Tỷ lệ trễ ở RJ là **12,11%** trên **12.348 đơn** và ở BA là **12,16%** trên **3.256 đơn**.
- **Theo danh mục sản phẩm.** Hai nhóm nhiều đơn nhất có tỷ lệ trễ gần bằng nhau. `cama_mesa_banho` có **9.074 đơn**, trễ **7,54%**, và `beleza_saude` có **8.578 đơn**, trễ **7,55%**. `utilidades_domesticas` có tỷ lệ thấp nhất trong 10 nhóm hiển thị (**5,44%** trên **5.641 đơn**). Mỗi đơn được xếp vào một nhóm. Đơn có nhiều danh mục đã xác định được xếp vào `MULTI`.
- **Theo giá trị sản phẩm.** Các nhóm được chia theo tổng giá sản phẩm trong đơn, chưa gồm phí vận chuyển. Tỷ lệ trễ tăng qua cả năm nhóm, từ **6,03%** ở nhóm đến **50 BRL** (**29.040 đơn**) lên **8,08%** ở nhóm trên **500 BRL** (**3.477 đơn**). Đây là xu hướng quan sát được trong mẫu.
- **Phân bố giá và phí.** Trung vị tổng giá sản phẩm là **86,50 BRL**, còn trung vị tổng phí vận chuyển là **17,17 BRL**. Cả hai mức trung bình đều cao hơn trung vị, phù hợp với phân bố lệch phải. Hai biểu đồ hiển thị đến phân vị 95%, lần lượt là **399,00 BRL** và **54,78 BRL**. Bảng thống kê vẫn bao gồm các giá trị cao hơn ngưỡng này.
- **Số dòng hàng và khối lượng.** Số dòng hàng theo đơn có trung vị **1** và phân vị 95% là **2**. Trung vị của khối lượng trung bình theo đơn là **700 g**, tính từ các dòng hàng có số đo. Có **22 đơn** thiếu chỉ số khối lượng trung bình.
- **Theo người bán.** Mỗi đơn được tính một lần trong từng nhóm `seller_id`. Một đơn có nhiều người bán có thể xuất hiện ở nhiều nhóm, nên tổng số đơn toàn bộ được tính bằng số `order_id` phân biệt trên toàn tập.

<small>[Nguồn: 03_LAM_LINH_chuong_3.ipynb · cell 52](https://github.com/tanlen06-debug/Do_An_Khoa_hoc_du_lieu---GR02/blob/len-brand/notebooks/03_LAM_LINH_chuong_3.ipynb)</small>

### Nhận xét về số đơn và tỷ lệ giao trễ theo tháng

- **Số đơn.** Tháng **11/2017** có nhiều đơn đã gán nhãn nhất, với **7.288 đơn**, trong đó **904 đơn giao trễ (12,40%)**.
- **Biến động tỷ lệ trễ.** Trong các tháng có ít nhất **1.000 đơn**, tỷ lệ trễ cao nhất vào **03/2018** với **18,96%** (**1.328/7.003 đơn**) và thấp nhất vào **06/2018** với **1,16%** (**71/6.096 đơn**). Chênh lệch **17,80 điểm phần trăm** cho thấy tỷ lệ trễ thay đổi đáng kể giữa các giai đoạn.
- **Cỡ mẫu.** Tháng **09/2016** và **12/2016** chỉ có **1 đơn mỗi tháng**, nên tỷ lệ **100%** và **0%** tương ứng hoàn toàn phụ thuộc vào kết quả của một đơn. Ngưỡng 1.000 đơn chỉ dùng để so sánh tỷ lệ theo tháng trong EDA.

<small>[Nguồn: 03_LAM_LINH_chuong_3.ipynb · cell 54](https://github.com/tanlen06-debug/Do_An_Khoa_hoc_du_lieu---GR02/blob/len-brand/notebooks/03_LAM_LINH_chuong_3.ipynb)</small>

### Nhận xét về tỷ lệ giao trễ theo bang khách hàng

- Bảng và biểu đồ chọn **12 bang có nhiều đơn đã gán nhãn nhất** và sắp xếp theo tỷ lệ giao trễ. Số đơn dùng để tính tỷ lệ của từng bang nằm ở cột `orders` trong bảng và nhãn `n` trên biểu đồ.
- Trong 12 bang hiển thị, **CE** có tỷ lệ trễ cao nhất (**13,77%** trên **1.278 đơn**) và **PR** có tỷ lệ thấp nhất (**4,04%** trên **4.923 đơn**). Ngoài CE, ba bang có tỷ lệ trễ trên 10% là **BA (12,16%)**, **RJ (12,11%)** và **ES (10,73%)**.
- **SP** có nhiều đơn trễ nhất trong nhóm hiển thị (**1.820 đơn**), tương ứng **4,50%** trên **40.489 đơn**. **RJ** ghi nhận **1.495 đơn trễ trên 12.348 đơn** và **BA** ghi nhận **396 đơn trễ trên 3.256 đơn**. Cần đọc tỷ lệ cùng số đơn để thấy cả mức độ phổ biến và số đơn bị ảnh hưởng ở từng bang.
- `customer_state` được dùng trong mô hình baseline vì bang của khách hàng đã có tại thời điểm đặt đơn.

<small>[Nguồn: 03_LAM_LINH_chuong_3.ipynb · cell 56](https://github.com/tanlen06-debug/Do_An_Khoa_hoc_du_lieu---GR02/blob/len-brand/notebooks/03_LAM_LINH_chuong_3.ipynb)</small>

### Nhận xét về năm đặc trưng và tệp đầu vào baseline

- **Dữ liệu đã gán nhãn.** Tệp `orders_model_ready.csv` có **96.456 đơn** và **37 cột**. Mỗi dòng tương ứng với một đơn hàng.
- **Năm đặc trưng của baseline.** Mô hình dùng tháng đặt hàng (`purchase_month_number`), thứ trong tuần (`purchase_weekday`), giờ đặt (`purchase_hour`), số giờ từ lúc đặt đến lúc phê duyệt (`approval_delay_hours`) và mã bang của khách hàng (`customer_state`). Cả năm đặc trưng đều xác định được tại thời điểm phê duyệt.
- **Cấu trúc tệp baseline.** Tệp `orders_baseline_input.csv` chứa cùng **96.456 đơn** với **7 cột**. Năm đặc trưng tạo thành `X`, `order_id` dùng để định danh và đối chiếu đơn, còn `is_late` là nhãn cần dự đoán (`1` là giao trễ, `0` là đúng hạn).

<small>[Nguồn: 03_LAM_LINH_chuong_3.ipynb · cell 71](https://github.com/tanlen06-debug/Do_An_Khoa_hoc_du_lieu---GR02/blob/len-brand/notebooks/03_LAM_LINH_chuong_3.ipynb)</small>

### Nhận xét về từ điển dữ liệu và schema

- **Phạm vi tài liệu.** `data_dictionary.csv` có **52 dòng** mô tả cột theo từng bảng. `model_data_schema.csv` phân vai trò cho **37 cột** trong tập dữ liệu cấp đơn hàng.
- **Đầu vào và nhãn.** Chỉ **5 cột** thuộc nhóm `baseline_feature` được đưa vào `X`. Cột `is_late` có vai trò nhãn (`target`).
- **Thông tin tại thời điểm dự báo.** Có **11 cột** thuộc nhóm `excluded_unverified`, do chưa xác minh chúng có sẵn khi đơn được phê duyệt. Nhóm `forbidden_feature` gồm **3 cột** phản ánh các mốc giao hàng hoặc trạng thái cuối của đơn, nên được loại khỏi `X` để tránh rò rỉ dữ liệu.
- **Phân tích và kiểm tra.** **3 cột** `eda_only` dùng để phân nhóm khi phân tích khám phá. **4 cột** `metadata` phục vụ định danh và đối chiếu mốc thời gian, còn **10 cột** `qa_metadata` ghi cờ và số đếm phục vụ kiểm tra chất lượng.

<small>[Nguồn: 03_LAM_LINH_chuong_3.ipynb · cell 73](https://github.com/tanlen06-debug/Do_An_Khoa_hoc_du_lieu---GR02/blob/len-brand/notebooks/03_LAM_LINH_chuong_3.ipynb)</small>

### Nhận xét về kiểm tra bàn giao dữ liệu Chương 3

- Cả **8 mục kiểm tra** đều đạt. Notebook đã xuất đủ **9 tệp CSV sạch**. Mã SHA256 của **9 tệp dữ liệu gốc** vẫn khớp với mã ghi nhận ở đầu quy trình.
- Sau khi nối bảng, dữ liệu vẫn có **99.441 dòng**, bằng số đơn ban đầu. Tập dùng cho mô hình có **96.456 đơn với `order_id` duy nhất và nhãn hợp lệ**.
- **Bốn phép đối soát** xác nhận tổng giá sản phẩm, tổng phí vận chuyển, tổng giá trị thanh toán và số dòng chi tiết đơn hàng được bảo toàn khi tổng hợp về cấp đơn.
- Schema mô tả đủ **37 cột** và tệp baseline chứa đúng **5 đặc trưng** theo danh sách đã chốt. Kết quả được lưu trong `reports/tables/final_validation.csv` để đối chiếu khi bàn giao sang bước chia tập theo thời gian.

<small>[Nguồn: 03_LAM_LINH_chuong_3.ipynb · cell 78](https://github.com/tanlen06-debug/Do_An_Khoa_hoc_du_lieu---GR02/blob/len-brand/notebooks/03_LAM_LINH_chuong_3.ipynb)</small>

### Nhận xét về bộ chia tập theo thời gian dùng chung

- **Quy mô các tập.** Với `split_id` **`72c64fdd7b6de725a531`**, tập Train có **64.416 đơn**, Validation có **12.551 đơn** và Test có **14.469 đơn**. Tỷ lệ giao trễ lần lượt là **6,81%** ở Train và **4,29%** ở Validation, chênh khoảng **2,52 điểm phần trăm**.
- **Điều kiện nhãn.** Ba tập có tổng cộng **91.436 đơn**. So với 96.456 đơn đã gán nhãn ở Chương 3, **5.020 đơn** được loại khỏi Train hoặc Validation vì nhãn chưa sẵn sàng tại mốc cắt tương ứng.
- **So sánh mô hình.** Random Forest của Ngọc Lan, MLP của Tấn Lên và Dummy của Trúc Chi dùng cùng các đơn trong từng tập. Train dùng để huấn luyện, Validation dùng để lựa chọn mô hình và ngưỡng, còn Test dành cho đánh giá cuối cùng. Giá trị `NaN` ở tỷ lệ trễ của Test do notebook chủ động ẩn chỉ số này ở bước bàn giao.

<small>[Nguồn: 04_TRUC_CHI_chuong_4.ipynb · cell 18](https://github.com/tanlen06-debug/Do_An_Khoa_hoc_du_lieu---GR02/blob/len-brand/notebooks/04_TRUC_CHI_chuong_4.ipynb)</small>

### Nhận xét về kết quả kiểm tra temporal split

- **Tính duy nhất của đơn hàng.** Mỗi `order_id` xuất hiện đúng một lần trong tập được phân vào. Các tập Train, Validation và Test không có đơn trùng nhau.
- **Thứ tự thời gian.** Theo `order_approved_at`, thời điểm phê duyệt muộn nhất của Train không muộn hơn thời điểm sớm nhất của Validation. Quan hệ tương tự được xác nhận giữa Validation và Test.
- **Đặc trưng dùng chung.** Cả ba tập đều có đủ **5 đặc trưng** theo danh sách đã chốt, giúp các mô hình được so sánh trên cùng đầu vào.
- **Đối soát số lượng.** Ba tập có tổng cộng **91.436 đơn**. Cộng với **5.020 đơn không thuộc ba tập**, kết quả khớp **96.456 đơn** của tập model-ready. Mã chia tập khớp bản bàn giao `72c64fdd7b6de725a531`.

<small>[Nguồn: 04_TRUC_CHI_chuong_4.ipynb · cell 20](https://github.com/tanlen06-debug/Do_An_Khoa_hoc_du_lieu---GR02/blob/len-brand/notebooks/04_TRUC_CHI_chuong_4.ipynb)</small>

### Nhận xét về mốc cắt và thời điểm nhãn sẵn sàng

- **Train.** Chỉ giữ các đơn có thời điểm giao thực tế **trước 09:31:24 ngày 16/04/2018**, khi Validation bắt đầu. Có **3.103 đơn** thuộc khoảng Train ban đầu bị loại theo điều kiện này.
- **Validation.** Chỉ giữ các đơn có thời điểm giao thực tế **trước 12:41:03 ngày 21/06/2018**, khi Test bắt đầu. Có **1.917 đơn** thuộc khoảng Validation ban đầu bị loại.
- **Đối soát.** Tổng cộng **5.020 đơn** bị loại vì nhãn chưa sẵn sàng tại mốc cắt tương ứng. Số đơn của từng tập khớp với metadata. Kiểm tra này bảo đảm Train và Validation chỉ dùng kết quả giao hàng đã có trước khi giai đoạn kế tiếp bắt đầu.

<small>[Nguồn: 04_TRUC_CHI_chuong_4.ipynb · cell 22](https://github.com/tanlen06-debug/Do_An_Khoa_hoc_du_lieu---GR02/blob/len-brand/notebooks/04_TRUC_CHI_chuong_4.ipynb)</small>

### Nhận xét về bàn giao bộ chia và khóa tập Test

- **Bộ chia đã chốt.** Random Forest của Ngọc Lan, MLP của Tấn Lên và Dummy của Trúc Chi dùng chung `split_id` **`72c64fdd7b6de725a531`**. Mã này dùng để đối chiếu bộ chia được sử dụng trong từng thực nghiệm.
- **Tập Test dành cho đánh giá cuối.** Ở bước bàn giao, bảng công bố quy mô Test là **14.469 đơn** và chủ động để trống tỷ lệ trễ (`NaN`). Nhóm chọn cấu hình mô hình và ngưỡng dự báo trên Validation trước khi đánh giá trên Test.

<small>[Nguồn: 04_TRUC_CHI_chuong_4.ipynb · cell 25](https://github.com/tanlen06-debug/Do_An_Khoa_hoc_du_lieu---GR02/blob/len-brand/notebooks/04_TRUC_CHI_chuong_4.ipynb)</small>

### Nhận xét về bộ chia dùng cho Random Forest

- Notebook Ngọc Lan nhận đúng bộ chia `72c64fdd7b6de725a531`. Random Forest được huấn luyện trên **64.416 đơn Train**. Nhóm dùng **12.551 đơn Validation** để chọn siêu tham số, ngưỡng dự báo và báo cáo chỉ số trong notebook này.
- **14.469 đơn Test** dành cho bước đánh giá cuối của nhóm sau khi chốt mô hình và ngưỡng. Tại bước tiếp nhận bộ chia cho RF, notebook chỉ hiển thị số đơn Test và để trống tỷ lệ trễ (`NaN`).

<small>[Nguồn: 02_NGOC_LAN_chuong_2.ipynb · cell 18](https://github.com/tanlen06-debug/Do_An_Khoa_hoc_du_lieu---GR02/blob/len-brand/notebooks/02_NGOC_LAN_chuong_2.ipynb)</small>

### Nhận xét về lựa chọn cấu hình Random Forest

- Nhóm thử ba giá trị `min_samples_leaf` là **2, 5 và 10** trên bộ chia `72c64fdd7b6de725a531`. Các cấu hình đều dùng **200 cây** và `class_weight="balanced_subsample"`. Mỗi cấu hình được huấn luyện trên Train và xếp hạng theo **Average Precision (AP)** trên Validation.
- `min_samples_leaf=10` được chọn vì đạt AP cao nhất trong ba cấu hình đã thử (**0,064839**), cao hơn cấu hình `5` (**0,059485**) khoảng **0,005354**. Cấu hình `2` đạt **0,055490**.

<small>[Nguồn: 02_NGOC_LAN_chuong_2.ipynb · cell 20](https://github.com/tanlen06-debug/Do_An_Khoa_hoc_du_lieu---GR02/blob/len-brand/notebooks/02_NGOC_LAN_chuong_2.ipynb)</small>

### Nhận xét về Random Forest và Top-K trên Validation

- **Kết quả tại ngưỡng 0,25.** Đây là ngưỡng có F1 cao nhất trong các ngưỡng đã thử. Random Forest đạt **AP 0,064839**, **Precision 6,34%**, **Recall 41,19%** và **F1 0,109819** trên Validation.
- **Số cảnh báo.** Mô hình phát **3.504 cảnh báo**, gồm **222 cảnh báo đúng** và **3.282 cảnh báo sai**. Trong **539 đơn thực sự giao trễ**, mô hình phát hiện 222 đơn và bỏ sót **317 đơn**.
- **Ưu tiên theo Top-K.** Khi xếp đơn theo điểm dự báo trễ, Top 50 có **9 đơn trễ** (Precision **18%**, Recall **1,67%**), Top 100 có **12 đơn trễ** (Precision **12%**, Recall **2,23%**) và Top 200 có **22 đơn trễ** (Precision **11%**, Recall **4,08%**). Mở rộng danh sách giúp phát hiện thêm đơn trễ, đồng thời tỷ lệ đơn trễ trong danh sách giảm.

<small>[Nguồn: 02_NGOC_LAN_chuong_2.ipynb · cell 23](https://github.com/tanlen06-debug/Do_An_Khoa_hoc_du_lieu---GR02/blob/len-brand/notebooks/02_NGOC_LAN_chuong_2.ipynb)</small>

### Nhận xét về khảo sát ngưỡng Random Forest trên Validation

- Nhóm thử **17 ngưỡng** từ **0,10 đến 0,90**, cách nhau **0,05**. Ngưỡng **0,25** được chọn vì có **F1 cao nhất (0,109819)** trong các ngưỡng đã thử.
- Ở ngưỡng **0,10**, mô hình phát hiện **478/539 đơn trễ (Recall 88,68%)** và có **10.110 cảnh báo sai**. Khi nâng ngưỡng lên **0,25**, cảnh báo sai giảm còn **3.282** và Recall giảm còn **41,19%**.
- Ở ngưỡng **0,80**, Precision đạt **100%** với đúng **1 cảnh báo**, tương ứng Recall **0,19%**. Đây là kết quả cần đọc cùng số đơn được cảnh báo.
- **AP giữ nguyên ở 0,064839** vì được tính từ cùng bộ điểm dự báo trên Validation. Ngưỡng chỉ thay đổi cách chuyển điểm thành quyết định cảnh báo.

<small>[Nguồn: 02_NGOC_LAN_chuong_2.ipynb · cell 24](https://github.com/tanlen06-debug/Do_An_Khoa_hoc_du_lieu---GR02/blob/len-brand/notebooks/02_NGOC_LAN_chuong_2.ipynb)</small>

### Nhận xét về kiểm tra tệp bàn giao Random Forest

- **Tệp bàn giao.** Notebook tìm thấy đủ ba tệp gồm mô hình `ngoc_lan_random_forest.joblib`, dự đoán Validation `rf_val_predictions.csv` và metadata `rf_metadata.json`.
- **Đối chiếu dữ liệu.** Metadata khớp bộ chia `72c64fdd7b6de725a531` và danh sách **5 đặc trưng**. Tệp dự đoán có đủ **12.551 dòng**, với thứ tự `order_id` và nhãn thực tế khớp tập Validation.
- **Kiểm tra khi nạp lại.** Sai lệch tuyệt đối lớn nhất giữa xác suất tính từ mô hình đã nạp và xác suất đã lưu chỉ khoảng **2,22 × 10⁻¹⁶**, dưới dung sai tuyệt đối **10⁻¹²**. Kết quả xác nhận mô hình bàn giao tái lập được các dự đoán Validation đã lưu trong dung sai kiểm tra.

<small>[Nguồn: 02_NGOC_LAN_chuong_2.ipynb · cell 29](https://github.com/tanlen06-debug/Do_An_Khoa_hoc_du_lieu---GR02/blob/len-brand/notebooks/02_NGOC_LAN_chuong_2.ipynb)</small>

### Nhận xét về môi trường và dữ liệu đầu vào MLP

- **Môi trường và tệp đầu vào.** Lượt chạy dùng **scikit-learn 1.7.2** và tìm thấy đủ **5 tệp cần thiết** gồm dữ liệu model-ready, danh sách đặc trưng, manifest chia tập, metadata chia tập và mã thí nghiệm dùng chung.
- **Dữ liệu huấn luyện và đánh giá.** Notebook nạp bộ chia `72c64fdd7b6de725a531` và xác nhận **5 đặc trưng** khớp danh sách đã chốt. Train có **64.416 đơn**, trong đó **4.388 đơn trễ (6,812%)**. Validation có **12.551 đơn**, trong đó **539 đơn trễ (4,294%)**.
- **Phạm vi thực nghiệm.** Kết quả `PASS` xác nhận dữ liệu đã sẵn sàng để huấn luyện MLP. Train dùng để huấn luyện, Validation dùng để chọn cấu hình và ngưỡng dự báo, còn Test dành cho đánh giá cuối cùng.

<small>[Nguồn: 01_TAN_LEN_chuong_1_6.ipynb · cell 6](https://github.com/tanlen06-debug/Do_An_Khoa_hoc_du_lieu---GR02/blob/len-brand/notebooks/01_TAN_LEN_chuong_1_6.ipynb)</small>

### Nhận xét về kiểm tra ma trận đầu vào MLP

- `X_train` có **64.416 dòng × 5 cột** và `X_val` có **12.551 dòng × 5 cột**. Hai ma trận dùng cùng danh sách đặc trưng và cùng thứ tự cột.
- Cả năm đặc trưng đều có **0 giá trị thiếu** ở Train và Validation. Bốn cột số có đúng kiểu dữ liệu và mọi giá trị đều hữu hạn.
- Mỗi tập có `order_id` duy nhất và hai tập không trùng đơn. Nhãn `is_late` được tách khỏi `X` và cả Train lẫn Validation đều có đủ hai lớp **0** và **1**.

<small>[Nguồn: 01_TAN_LEN_chuong_1_6.ipynb · cell 9](https://github.com/tanlen06-debug/Do_An_Khoa_hoc_du_lieu---GR02/blob/len-brand/notebooks/01_TAN_LEN_chuong_1_6.ipynb)</small>

### Nhận xét về lựa chọn cấu hình MLP

- Nhóm huấn luyện **3 cấu hình MLP** trên Train và dùng **Average Precision (AP)** trên Validation để xếp hạng. Cả ba cấu hình đều chạy **14 epoch** với chế độ dừng sớm được bật.
- **Trial 0** được chọn với **một lớp ẩn gồm 32 neuron** và `alpha=0.001`. Cấu hình này đạt **AP 0,065428**, cao nhất trong ba lần thử.
- Hai cấu hình có **hai lớp ẩn (64 và 32 neuron)** đạt AP **0,064822** với `alpha=0.001` và **0,064737** với `alpha=0.01`. Trial 0 cao hơn hai cấu hình này khoảng **0,0006–0,0007 AP** trên Validation.

<small>[Nguồn: 01_TAN_LEN_chuong_1_6.ipynb · cell 12](https://github.com/tanlen06-debug/Do_An_Khoa_hoc_du_lieu---GR02/blob/len-brand/notebooks/01_TAN_LEN_chuong_1_6.ipynb)</small>

### Nhận xét về MLP và Top-K trên Validation

- **Kết quả tại ngưỡng 0,10.** Đây là ngưỡng có F1 cao nhất trong các ngưỡng đã thử. MLP đạt **AP 0,065428**, **Precision 6,98%**, **Recall 35,81%** và **F1 0,116828** trên Validation.
- **Số cảnh báo.** Trong **2.765 đơn được cảnh báo**, có **193 đơn trễ thực tế** và **2.572 cảnh báo sai**. Mô hình bỏ sót **346** trong tổng số **539 đơn trễ**.
- **Ưu tiên theo Top-K.** Khi tăng K từ **50** lên **100** rồi **200**, số đơn trễ trong danh sách tăng từ **6** lên **7** rồi **17**. Recall tăng từ **1,11%** lên **1,30%** rồi **3,15%**. Precision lần lượt là **12%**, **7%** và **8,5%**, giảm ở Top 100 rồi tăng trở lại ở Top 200.

<small>[Nguồn: 01_TAN_LEN_chuong_1_6.ipynb · cell 15](https://github.com/tanlen06-debug/Do_An_Khoa_hoc_du_lieu---GR02/blob/len-brand/notebooks/01_TAN_LEN_chuong_1_6.ipynb)</small>

### Nhận xét về ba biểu đồ MLP

1. **Training Loss.** Loss giảm mạnh từ khoảng **0,338** ở epoch 1 xuống **0,244** ở epoch 2. Sau đó, loss giảm chậm dần và còn khoảng **0,234** tại epoch 14. Mức cải thiện trên Train tập trung ở những epoch đầu.
2. **Đường Precision–Recall trên Validation.** Precision cao nhất xuất hiện khi Recall gần 0. Khi mở rộng phạm vi phát hiện, Precision phần lớn dao động quanh **5–9%**. MLP đạt **AP 0,065428**. Tại ngưỡng **0,10**, Precision là **6,98%** và Recall là **35,81%**.
3. **Ma trận nhầm lẫn trên Validation.** Ở ngưỡng **0,10**, MLP nhận đúng **9.440 đơn không trễ** và **193 đơn trễ**. Mô hình phát **2.572 cảnh báo sai** và bỏ sót **346 trong số 539 đơn trễ (64,19%)**.

<small>[Nguồn: 01_TAN_LEN_chuong_1_6.ipynb · cell 18](https://github.com/tanlen06-debug/Do_An_Khoa_hoc_du_lieu---GR02/blob/len-brand/notebooks/01_TAN_LEN_chuong_1_6.ipynb)</small>

### Nhận xét về tiền xử lý và xác suất của Dummy Classifier

- **Tiền xử lý.** Train và Validation cùng dùng **5 đặc trưng gốc**. Sau mã hóa one-hot cho `customer_state`, mỗi tập có **31 cột** gồm 4 cột số và 27 cột mã bang. Số dòng giữ nguyên ở **64.416** cho Train và **12.551** cho Validation.
- **Xác suất dự đoán.** Với `strategy="prior"`, Dummy gán cùng xác suất **0,06811972** cho mọi đơn Validation, bằng tỷ lệ giao trễ khoảng **6,81%** trên Train.
- **Vai trò đối chứng.** Mọi đơn nhận cùng điểm rủi ro. Dummy cung cấp mốc so sánh để đánh giá khả năng xếp hạng đơn theo nguy cơ giao trễ của RF và MLP.

<small>[Nguồn: 04_TRUC_CHI_chuong_4.ipynb · cell 30](https://github.com/tanlen06-debug/Do_An_Khoa_hoc_du_lieu---GR02/blob/len-brand/notebooks/04_TRUC_CHI_chuong_4.ipynb)</small>

### Nhận xét về kết quả Dummy Classifier trên Validation

- **Quyết định ở ngưỡng 0,50.** Dummy gán mọi đơn cùng xác suất khoảng **0,0681**. Vì điểm này thấp hơn ngưỡng, mô hình dự đoán cả **12.551 đơn** là không trễ. Kết quả là **12.012 đơn không trễ được dự đoán đúng (TN)**, **539 đơn trễ bị bỏ sót (FN)** và **0 TP, 0 FP**.
- **Ý nghĩa của Accuracy.** Accuracy **95,71%** bằng tỷ lệ đơn không trễ trong Validation. Mô hình bỏ sót toàn bộ đơn trễ, nên **Recall và F1 bằng 0**. Precision cũng được quy ước bằng **0** vì không có cảnh báo.
- **Mốc so sánh AP.** Vì mọi đơn nhận cùng điểm, **AP 0,0429** bằng tỷ lệ giao trễ của Validation (khoảng **4,29%**). Đây là mốc đối chứng để so sánh khả năng xếp hạng đơn trễ của RF và MLP.

<small>[Nguồn: 04_TRUC_CHI_chuong_4.ipynb · cell 32](https://github.com/tanlen06-debug/Do_An_Khoa_hoc_du_lieu---GR02/blob/len-brand/notebooks/04_TRUC_CHI_chuong_4.ipynb)</small>

### Nhận xét về ma trận nhầm lẫn của Dummy Classifier

- **Cách đọc.** Hàng biểu thị nhãn thực tế và cột biểu thị nhãn dự đoán. Ở ngưỡng **0,50**, cả **12.551 đơn Validation** nằm trong cột dự đoán “Không trễ”.
- **Kết quả theo lớp.** Ô trên trái có **12.012 đơn không trễ được dự đoán đúng (TN)**. Ô dưới trái có **539 đơn giao trễ bị bỏ sót (FN)**. Hai ô của cột “Giao trễ” đều bằng **0** vì mô hình không phát cảnh báo.
- **Ý nghĩa.** Lớp không trễ chiếm **95,71%** số đơn, tạo ra Accuracy cao cho mô hình dự đoán một lớp. Recall của lớp giao trễ vẫn bằng **0%**.

<small>[Nguồn: 04_TRUC_CHI_chuong_4.ipynb · cell 34](https://github.com/tanlen06-debug/Do_An_Khoa_hoc_du_lieu---GR02/blob/len-brand/notebooks/04_TRUC_CHI_chuong_4.ipynb)</small>

### Nhận xét về so sánh AP trên Validation

- **Cùng dữ liệu đánh giá.** Trúc Chi nạp Random Forest và MLP đã huấn luyện, đối chiếu mã chia tập, mã SHA256 của dữ liệu, thứ tự đơn và nhãn Validation trước khi tính lại AP.
- **Thứ hạng.** MLP của Tấn Lên đạt **AP 0,065428**, nhỉnh hơn Random Forest của Ngọc Lan (**0,064839**) khoảng **0,000589**. Đây là chênh lệch AP quan sát được trên cùng tập Validation.
- **Mốc đối chứng.** Dummy của Trúc Chi đạt **AP 0,042945**. Cả MLP và Random Forest đều xếp trên mốc đối chứng khoảng **0,022 AP**.

<small>[Nguồn: 04_TRUC_CHI_chuong_4.ipynb · cell 37](https://github.com/tanlen06-debug/Do_An_Khoa_hoc_du_lieu---GR02/blob/len-brand/notebooks/04_TRUC_CHI_chuong_4.ipynb)</small>

### Nhận xét về kết quả Validation và lựa chọn Champion

- **Tiêu chí chọn.** Nhóm chọn **MLP** làm Champion vì có AP Validation cao nhất (**0,065428** so với **0,064839** của Random Forest). Ngưỡng của MLP được chốt ở **0,10** trước khi đánh giá trên Test.
- **Đánh đổi giữa RF và MLP.** Ở các ngưỡng đã chọn, RF phát hiện **222 đơn trễ** với Recall **41,19%**, nhiều hơn MLP **29 đơn**. MLP có **2.572 cảnh báo sai**, ít hơn RF **710 cảnh báo**, đồng thời đạt Precision **6,98%** và F1 **0,116828**, cao hơn RF (**6,34%** và **0,109819**).
- **Mốc Dummy.** Ngưỡng **0,10** trong bảng tổng hợp là ngưỡng nhỏ nhất trong lưới khi các ứng viên hòa về F1 và FP. Điểm dự báo cố định **0,0681** vẫn thấp hơn ngưỡng này, nên Dummy bỏ sót cả **539 đơn trễ**.

<small>[Nguồn: 04_TRUC_CHI_chuong_4.ipynb · cell 39](https://github.com/tanlen06-debug/Do_An_Khoa_hoc_du_lieu---GR02/blob/len-brand/notebooks/04_TRUC_CHI_chuong_4.ipynb)</small>

### Nhận xét về Top-K của MLP trên Validation

- **Mốc so sánh.** Validation có **539 đơn trễ trên 12.551 đơn (4,29%)**, thể hiện bằng đường nét đứt. Precision@K ở cả ba mức đều cao hơn mốc này.
- **Top 100 và Top 500.** Top 100 có **7 đơn trễ**, tương ứng Precision **7,0%**. Top 500 có **43 đơn trễ** và đạt Precision cao nhất trong ba mức đã thử (**8,6%**), khoảng **2 lần** tỷ lệ trễ nền.
- **Top 1.000.** Danh sách có **78 đơn trễ**, đạt Recall **14,47%** và Precision **7,8%**. So với Top 500, rà soát thêm **500 đơn** giúp đưa thêm **35 đơn trễ** vào danh sách, cùng **465 đơn không trễ**. Đây là mức đánh đổi giữa khối lượng rà soát và số đơn trễ được phát hiện trong mô phỏng.

<small>[Nguồn: 04_TRUC_CHI_chuong_4.ipynb · cell 42](https://github.com/tanlen06-debug/Do_An_Khoa_hoc_du_lieu---GR02/blob/len-brand/notebooks/04_TRUC_CHI_chuong_4.ipynb)</small>

### Nhận xét về đối soát tập Test đã đóng băng

- **Đối chiếu dữ liệu.** Kết quả `PASS` xác nhận mã chia tập `72c64fdd7b6de725a531`, metadata chia tập, danh sách **5 đặc trưng**, thứ tự `order_id` và nhãn thực tế của Test đều khớp với dữ liệu bàn giao.
- **Mô hình và ngưỡng.** MLP được chọn theo **AP Validation 0,065428** và giữ ngưỡng **0,10** đã chốt trên Validation. Notebook kiểm tra nhãn dự đoán lưu trong tệp Test khớp với kết quả áp ngưỡng này lên xác suất của MLP.
- **Quy mô Test.** Tập Test có **14.469 đơn** và **619 đơn giao trễ**, tương ứng tỷ lệ trễ thực tế **4,28%**. Đây là tỷ lệ nền để đọc các kết quả đánh giá Test tiếp theo.

<small>[Nguồn: 05_VINH_CHI_chuong_5.ipynb · cell 3](https://github.com/tanlen06-debug/Do_An_Khoa_hoc_du_lieu---GR02/blob/len-brand/notebooks/05_VINH_CHI_chuong_5.ipynb)</small>

### Nhận xét về kết quả ba mô hình trên Test

- **Thứ hạng theo AP.** Trên cùng **14.469 đơn Test**, Random Forest có AP cao nhất (**0,046804**), tiếp theo là Dummy (**0,042781**) và MLP (**0,039463**). AP của RF cao hơn mốc Dummy khoảng **0,0040**, còn AP của MLP thấp hơn mốc này khoảng **0,0033**.
- **Kết quả ở ngưỡng đã chốt.** Ở ngưỡng **0,25**, RF phát hiện **142 đơn trễ** với **2.698 cảnh báo sai**. Ở ngưỡng **0,10**, MLP phát hiện **132 đơn trễ** với **3.510 cảnh báo sai**. RF phát hiện thêm **10 đơn trễ** và có ít hơn **812 cảnh báo sai** so với MLP. F1 của RF là **0,082105**, cao hơn mức **0,061957** của MLP.
- **Quyết định Champion.** MLP vẫn là Champion đã chốt theo AP trên Validation, với ngưỡng **0,10**. Kết quả Test ghi nhận hiệu năng của các mô hình sau khi lựa chọn và chốt ngưỡng.

<small>[Nguồn: 05_VINH_CHI_chuong_5.ipynb · cell 7](https://github.com/tanlen06-debug/Do_An_Khoa_hoc_du_lieu---GR02/blob/len-brand/notebooks/05_VINH_CHI_chuong_5.ipynb)</small>

### Nhận xét về đường Precision–Recall trên Test

- **Vùng Recall từ 20% đến 80%.** Precision của Random Forest nằm trong khoảng **4,28–5,05%**, còn MLP nằm trong khoảng **3,37–4,01%**. Đường Dummy thể hiện mốc tỷ lệ trễ nền khoảng **4,28%**.
- **Cách đọc chú giải.** Chú giải làm tròn AP của Dummy và MLP thành **0,04**. Bảng chỉ số cho thấy AP của Dummy là **0,042781**, AP của MLP là **0,039463** và AP của RF là **0,046804**.
- **Điểm ở Recall bằng 0.** Điểm Precision bằng **1** tại Recall bằng **0** là điểm quy ước của đường Precision–Recall khi danh sách cảnh báo rỗng.

<small>[Nguồn: 05_VINH_CHI_chuong_5.ipynb · cell 8](https://github.com/tanlen06-debug/Do_An_Khoa_hoc_du_lieu---GR02/blob/len-brand/notebooks/05_VINH_CHI_chuong_5.ipynb)</small>

### Nhận xét về ma trận nhầm lẫn của ba mô hình trên Test

- **Cách đọc.** Hàng là nhãn thực tế, cột là nhãn dự đoán. Ba ma trận dùng chung thang màu trên cùng **14.469 đơn Test**, nên có thể so sánh số lượng giữa các ô tương ứng.
- **Dummy.** Toàn bộ đơn nằm trong cột dự đoán “Không trễ”. Mô hình nhận đúng **13.850 đơn không trễ** và bỏ sót cả **619 đơn trễ**.
- **Random Forest và MLP.** Ở ngưỡng đã chốt, RF bỏ sót **477 đơn trễ** và có **2.698 cảnh báo sai**. MLP bỏ sót **487 đơn trễ** và có **3.510 cảnh báo sai**. Cả hai mô hình vẫn bỏ sót hơn **75%** số đơn giao trễ trên Test.

<small>[Nguồn: 05_VINH_CHI_chuong_5.ipynb · cell 9](https://github.com/tanlen06-debug/Do_An_Khoa_hoc_du_lieu---GR02/blob/len-brand/notebooks/05_VINH_CHI_chuong_5.ipynb)</small>

### Nhận xét về lỗi của MLP theo nhóm trên Test

Phân tích dùng **14.469 đơn Test** và ngưỡng **0,10** đã chốt trên Validation. Bảng hiển thị các nhóm có ít nhất **30 đơn**. Tệp `reports/tables/error_analysis_segments.csv` lưu đầy đủ các nhóm.

- **Bang khách hàng.** SP có **371 đơn trễ bị bỏ sót** trong **389 đơn trễ thực tế (FNR 95,37%)**, chiếm **76,18%** tổng số đơn bị bỏ sót trên Test. RJ có **917 cảnh báo sai**, tương ứng **FPR 58,63%**. Khi đọc tỷ lệ theo bang, cần xét cả số đơn trễ thực tế. Chẳng hạn, Recall **100%** ở CE dựa trên **1 đơn trễ**.
- **Giá trị sản phẩm trong đơn.** Trong bốn nhóm phân vị, nhóm **trên 45 đến 82,49 BRL** có tỷ lệ bỏ sót cao nhất (**FNR 85,06%**). Nhóm **trên 149 BRL** có nhiều cảnh báo sai nhất (**1.004 đơn**) và FPR cao nhất (**29,23%**).
- **Khối lượng trung bình theo đơn.** Bốn nhóm có số đo ghi nhận FNR từ **74,83%** đến **82,43%**. Nhóm **trên 590 đến 1.550 g** có FNR thấp nhất trong bốn nhóm. Tệp CSV cũng ghi nhận **6 đơn** thuộc nhóm khối lượng thiếu hoặc không hợp lệ.
- **Số người bán.** Toàn bộ **619 đơn trễ** thuộc nhóm một người bán. Nhóm nhiều người bán có **242 đơn**, trong đó **50 đơn bị cảnh báo sai (FPR 20,66%)**. Recall và FNR của nhóm này hiển thị `NaN` vì mẫu số là **0 đơn trễ thực tế**.

<small>[Nguồn: 05_VINH_CHI_chuong_5.ipynb · cell 12](https://github.com/tanlen06-debug/Do_An_Khoa_hoc_du_lieu---GR02/blob/len-brand/notebooks/05_VINH_CHI_chuong_5.ipynb)</small>

### Nhận xét về Top-K của ba mô hình trên Test

- **K = 50, 100 và 200.** Ở Top 50, RF và MLP cùng đưa **4 đơn trễ** vào danh sách, đạt **Precision 8%**, **Recall 0,65%** và **Lift 1,87 lần** so với tỷ lệ trễ nền **4,28%**. RF tìm được nhiều đơn trễ hơn MLP ở Top 100 (**7 so với 6**) và Top 200 (**14 so với 9**).
- **K = 500.** Rà soát **500 đơn**, tương ứng **3,46%** tập Test, đưa **26 đơn trễ** vào danh sách MLP và **24 đơn trễ** vào danh sách RF. MLP đạt **Precision 5,2%**, **Recall 4,20%** và **Lift 1,22 lần**. Phần lớn đơn giao trễ vẫn nằm ngoài danh sách ở mức rà soát này.
- **Mốc Dummy.** Dummy gán mọi đơn cùng điểm, nên Top-K phụ thuộc vào thứ tự các dòng trong tệp Test. Top 500 của Dummy có **4 đơn trễ**, tương ứng **Precision 0,8%**.
- **Bàn giao.** Kết quả được lưu trong `reports/tables/topk_analysis.csv`. Notebook xác nhận đủ ba bảng CSV và biểu đồ Precision–Recall cho Chương 5.

<small>[Nguồn: 05_VINH_CHI_chuong_5.ipynb · cell 15](https://github.com/tanlen06-debug/Do_An_Khoa_hoc_du_lieu---GR02/blob/len-brand/notebooks/05_VINH_CHI_chuong_5.ipynb)</small>

### Nhận xét về kiểm kê tệp bàn giao

- Cả **13 mục** đều có trạng thái `True`. Danh sách bao gồm dữ liệu cấp đơn, bộ chia chung, mô hình và metadata, dự đoán Test đã đóng băng, kết quả đánh giá Chương 5 và mã nguồn Dashboard.
- Bộ tệp `champion.joblib`, `experiment_metadata.json` và `test_predictions.csv` cho phép đối chiếu mô hình đã chọn, ngưỡng từ Validation và dự đoán dùng để đánh giá Test.
- Cột `sẵn có` xác nhận tệp hiện diện đúng đường dẫn. Bước đối soát tiếp theo kiểm tra các tệp có khớp nhau về bộ chia, ngưỡng và kết quả hay không.

<small>[Nguồn: 06_FINAL_tong_hop_do_an.ipynb · cell 4](https://github.com/tanlen06-debug/Do_An_Khoa_hoc_du_lieu---GR02/blob/len-brand/notebooks/06_FINAL_tong_hop_do_an.ipynb)</small>

### Nhận xét về thống kê giao trễ trên dữ liệu lịch sử

- Trong **96.456 đơn đã giao và có nhãn**, **6.534 đơn giao trễ (6,77%)** và **89.922 đơn không trễ (93,23%)**. Tỷ lệ trễ được tính trên toàn bộ tập `orders_model_ready.csv`.
- Trước khi tính các chỉ số, notebook kiểm tra tính duy nhất của `order_id` và xác nhận nhãn `is_late` chỉ nhận giá trị **0** hoặc **1**. Đây là thống kê mô tả kết quả giao hàng thực tế của tập lịch sử.

<small>[Nguồn: 06_FINAL_tong_hop_do_an.ipynb · cell 6](https://github.com/tanlen06-debug/Do_An_Khoa_hoc_du_lieu---GR02/blob/len-brand/notebooks/06_FINAL_tong_hop_do_an.ipynb)</small>

### Nhận xét về đối soát AP và ngưỡng trên Test

- Notebook xác nhận mã chia tập và thứ tự `order_id` trong `test_predictions.csv` khớp tập Test đã chốt. Khi áp lại ngưỡng **0,10** từ metadata cho điểm dự báo của MLP, toàn bộ nhãn thu được khớp cột `y_pred_champion`.
- **AP Test của MLP** được tính lại từ nhãn thật và điểm dự báo đã lưu. Kết quả **0,039463** khớp với dòng MLP trong `model_metrics.csv` của Chương 5.
- Bảng được sắp xếp theo AP trên Test, với **RF đứng đầu (0,046804)**. **MLP vẫn là Champion** theo quyết định đã chốt trên Validation.

<small>[Nguồn: 06_FINAL_tong_hop_do_an.ipynb · cell 8](https://github.com/tanlen06-debug/Do_An_Khoa_hoc_du_lieu---GR02/blob/len-brand/notebooks/06_FINAL_tong_hop_do_an.ipynb)</small>

### Năm nhận xét từ bảng Top-K và tỷ lệ giao trễ theo bang

Top-K được tính trên **14.469 đơn Test**, trong đó có **619 đơn trễ**. Bảng theo bang dùng dữ liệu lịch sử gồm **96.456 đơn đã gán nhãn**.

1. **Top 50 có tỷ lệ trễ cao hơn mức nền.** Cả RF và MLP có **4/50 đơn trễ (Precision 8,00%)**, bằng **1,87 lần** tỷ lệ trễ nền **619/14.469 (4,28%)**. Mỗi danh sách bao phủ **4/619 đơn trễ trên Test (Recall 0,65%)**.
2. **RF dẫn ở Top 100 và Top 200.** Ở Top 100, RF có **7/100 đơn trễ (7,00%)**, MLP có **6/100 (6,00%)**. Ở Top 200, chênh lệch tăng lên **5 đơn trễ**, với **14/200 (7,00%)** ở RF và **9/200 (4,50%)** ở MLP.
3. **MLP nhỉnh hơn ở Top 500.** Danh sách của MLP có **26/500 đơn trễ (5,20%)**, so với **24/500 (4,80%)** của RF và **4/500 (0,80%)** của Dummy. MLP bao phủ **26/619 đơn trễ trên Test (Recall 4,20%)** khi rà soát **500/14.469 đơn (3,46%)**.
4. **SP có nhiều đơn trễ hơn RJ.** SP có **1.820/40.489 đơn trễ (4,50%)**. RJ có **1.495/12.348 đơn trễ (12,11%)**. RJ có tỷ lệ trễ cao hơn khi tính trên tổng số đơn của từng bang.
5. **MA có tỷ lệ trễ cao nhất trong 15 bang hiển thị.** MA có **125/716 đơn trễ (17,46%)**. CE đứng kế tiếp với **176/1.278 đơn trễ (13,77%)**.

<small>[Nguồn: 06_FINAL_tong_hop_do_an.ipynb · cell 10](https://github.com/tanlen06-debug/Do_An_Khoa_hoc_du_lieu---GR02/blob/len-brand/notebooks/06_FINAL_tong_hop_do_an.ipynb)</small>

### Nhận xét về kiểm kê báo cáo và hình kết quả

- Thư mục `reports/chapters/` có **8 tệp Markdown**, gồm **6 chương và 2 phụ lục**. Trong bảng, `CH02_THEORY.md` có dung lượng lớn nhất (**59.354 byte**).
- Cột `size_bytes` ghi kích thước tại thời điểm chạy cell. Chẳng hạn, output ghi `CH05_RESULTS.md` có **1.659 byte**, trong khi tệp hiện tại có **5.526 byte**. Mức độ hoàn chỉnh của từng chương được xác nhận bằng cách rà soát nội dung, số liệu và hình minh họa.
- Hình đi kèm là **đường Precision–Recall trên Test** từ `reports/figures/pr_curve_test.png`. Hình trình bày kết quả của Dummy, Random Forest và MLP để đọc cùng bảng chỉ số Chương 5.

<small>[Nguồn: 06_FINAL_tong_hop_do_an.ipynb · cell 12](https://github.com/tanlen06-debug/Do_An_Khoa_hoc_du_lieu---GR02/blob/len-brand/notebooks/06_FINAL_tong_hop_do_an.ipynb)</small>

### Nhận xét tổng hợp về notebook FINAL

- **Dữ liệu và quy trình.** Nhóm tích hợp 9 bảng Olist thành **96.456 đơn có nhãn**, trong đó **6.534 đơn giao trễ (6,77%)**. Cả **8 mục kiểm tra bàn giao dữ liệu** đều đạt. Ba mô hình sử dụng cùng bộ chia theo thời gian và cùng **5 đặc trưng** xác định được tại thời điểm phê duyệt đơn.
- **Lựa chọn mô hình.** **MLP** được chốt làm Champion theo AP Validation (**0,065428**) với ngưỡng **0,10**. Trên Test, **RF** có AP cao nhất (**0,046804**), tiếp theo là Dummy (**0,042781**) và MLP (**0,039463**). Việc giữ quyết định từ Validation giúp tập Test phản ánh hiệu năng sau khi đã chốt mô hình và ngưỡng.
- **Khả năng phát hiện đơn trễ.** Trên **14.469 đơn Test**, MLP phát hiện **132/619 đơn trễ (Recall 21,32%)** và bỏ sót **487 đơn**. Trong **3.642 đơn được cảnh báo**, có **132 đơn trễ thực tế (Precision 3,62%)** và **3.510 cảnh báo sai**. Khả năng phát hiện đơn trễ của Champion còn hạn chế ở ngưỡng đã chốt.
- **Mô phỏng ưu tiên.** Top 500 của MLP có **26/500 đơn trễ (Precision 5,20%)**, tương ứng **26/619 đơn trễ trên Test (Recall 4,20%)**. Dashboard minh họa cách dùng điểm dự báo để ưu tiên rà soát trên dữ liệu lịch sử.

<small>[Nguồn: Notebook FINAL](https://github.com/tanlen06-debug/Do_An_Khoa_hoc_du_lieu---GR02/blob/len-brand/notebooks/06_FINAL_tong_hop_do_an.ipynb)</small>

**Ghi chú rà soát.** Notebook hiện lưu kết quả chạy của cả **85 cell code** và không có output lỗi. Dòng “Trạng thái phát hành” ở cuối vẫn ghi output để trống. Cell tổng hợp Top-K vẫn in lời nhắc bổ sung nhận xét, trong khi mục “Năm nhận xét từ bảng Top-K và tỷ lệ giao trễ theo bang” ở trên đã có nội dung tương ứng.
