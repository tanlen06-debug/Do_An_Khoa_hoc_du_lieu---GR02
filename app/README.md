# Hướng dẫn chạy Dashboard Demo GR02 (DataCo)

Ứng dụng Streamlit trình bày 4 tab bằng tiếng Việt:
1. **Phân tích EDA:** thống kê đơn hàng hợp lệ, xu hướng theo tháng, phát hiện cutoff 12:00 của `Shipping Mode`, phân tích theo thị trường và khu vực.
2. **Đánh giá 4 mô hình:** bảng chỉ số đầy đủ trên Frozen Test (so với trần lý thuyết Bayes), biểu đồ ROC/PR, Calibration, Ma trận nhầm lẫn và thí nghiệm Ablation.
3. **Xếp hạng Top-K:** demo ưu tiên đơn rủi ro cao bằng Champion model đã khóa SHA256 và ngưỡng từ Validation (hỗ trợ Frozen Test hoặc upload CSV mới).
4. **Mô phỏng 1 đơn hàng:** nhập trực tiếp thông tin đơn hàng tại thời điểm `t0` để so sánh xác suất dự đoán của cả 4 mô hình (`Dummy`, `Logistic Regression`, `Random Forest`, `MLP`).

## Khởi chạy
```powershell
.venv\Scripts\python.exe src\pipeline_dataco.py
.venv\Scripts\streamlit.exe run app\app.py
```

*Lưu ý:* Dashboard chỉ đọc dữ liệu/mô hình đã huấn luyện, tuyệt đối không huấn luyện lại hay chỉnh ngưỡng trên tập Test.
