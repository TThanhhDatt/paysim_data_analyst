# PaySim Fraud Detection — Data Storytelling Dashboard

Dashboard tương tác bằng Streamlit, kể lại hành trình phát hiện gian lận tài chính:
từ rule cứng gần như vô dụng, đến model Machine Learning hiệu quả.

Pipeline đầy đủ của dự án: **SQL (DuckDB) → Python (EDA + Modeling) → Streamlit Dashboard(main show) || PowerBI (basic_learning)**.

## Cài đặt & chạy

```bash
pip install -r requirements.txt
streamlit run app.py
```

Trình duyệt sẽ tự mở tại `http://localhost:8501`.

## Cấu trúc

```
streamlit_app/
├── app.py                  # All of logic dashboard (5 tab)
├── requirements.txt
├── README.md
└── PyEDA/
    ├── EDA.ipynb           # EDA & Feature Engineering
    ├── ML.ipynb # Machine Learning
└── sql/
    ├── initializeDB.py          # Create DuckDB & Import data
    ├── processdata.sql          # Process & cleaning data with SQL
└── data/
    ├── kpi_summary.csv           # Các chỉ số tổng quan (KPI cards)
    ├── rule_confusion_matrix.csv # Đối chiếu rule cũ vs thực tế
    ├── recall_vs_old_rule.csv    # So sánh Recall: rule cũ vs model
    ├── model_comparison.csv      # Precision/Recall/F1/ROC-AUC 2 model
    ├── feature_importance.csv    # Mức độ quan trọng của từng feature
    └── predictions_test.csv      # Bảng dự đoán chi tiết trên tập test
```
## Note: Link Data for demo: https://drive.google.com/drive/folders/1NKaf6RxDxPJYvGWP02rdyDWJMuSqH-UC?usp=sharing

## 5 tab của dashboard

| Tab | Nội dung |
|---|---|
| 🎯 Vấn đề | Hook mở đầu — rule cũ bỏ lọt bao nhiêu % gian lận thật |
| 🔍 Vì sao rule cũ thất bại | Confusion matrix + giải thích nguyên nhân |
| 🧪 Hành trình thử nghiệm | So sánh Logistic Regression vs Random Forest, trade-off Precision/Recall |
| 🧠 Model học được gì | Feature Importance + giải thích ý nghĩa kinh doanh |
| 💰 Tác động kinh doanh | Quy đổi ra giá trị tiền tệ + bảng khám phá giao dịch nghi ngờ (lọc TP/FN/FP) |

## Nguồn dữ liệu

[PaySim — Synthetic Financial Dataset For Fraud Detection](https://www.kaggle.com/datasets/ealaxi/paysim1) (Kaggle).
