"""
PaySim Fraud Detection — Data Storytelling Dashboard
"""

from pathlib import Path

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

# Config & constants
DATA_DIR = Path(__file__).parent / "data"

COLOR_PROBLEM = "#C44E52"   # đỏ — vấn đề / rule cũ
COLOR_SOLUTION = "#55A868"  # xanh lá — giải pháp / model tốt
COLOR_NEUTRAL = "#4C72B0"   # xanh dương — trung tính / model baseline

st.set_page_config(
    page_title="PaySim Fraud Detection — Data Storytelling",
    page_icon="🔎",
    layout="wide",
)

# Ngôn ngữ / Language
if "lang" not in st.session_state:
    st.session_state.lang = "vi"

_, lang_col = st.columns([8, 2])

with lang_col:
    col_vi, col_en = st.columns(2)

    with col_vi:
        if st.button(
            "VI",
            type="primary" if st.session_state.lang == "vi" else "secondary",
            use_container_width=True,
            key="btn_vi"
        ):
            st.session_state.lang = "vi"
            st.rerun()

    with col_en:
        if st.button(
            "EN",
            type="primary" if st.session_state.lang == "en" else "secondary",
            use_container_width=True,
            key="btn_en"
        ):
            st.session_state.lang = "en"
            st.rerun()

LANG = st.session_state.lang

# Từ điển dịch / Translation dictionary
TEXT = {
    "title": {"vi": "🔎 PaySim Fraud Detection", "en": "🔎 PaySim Fraud Detection"},
    "subtitle": {
        "vi": "Từ rule cứng đến Machine Learning — hành trình xây dựng hệ thống phát hiện gian lận tài chính",
        "en": "From hard-coded rules to Machine Learning — building a financial fraud detection system",
    },
    "sample_warning": {
        "vi": "⚠️ Đang hiển thị trên **dữ liệu mẫu ({n} dòng)**. Các biểu đồ Business Impact ở tab cuối "
              "sẽ chưa phản ánh đúng quy mô thật. Thay file trong thư mục `data/` bằng output từ full "
              "dataset (~6.3 triệu dòng) để có số liệu chính xác — không cần sửa code.",
        "en": "⚠️ Currently showing **sample data ({n} rows)**. The Business Impact charts in the last tab "
              "won't reflect the true scale yet. Replace the files in the `data/` folder with output from "
              "the full dataset (~6.3M rows) for accurate numbers — no code changes needed.",
    },
    # Tabs
    "tab1": {"vi": "🎯 Vấn đề", "en": "🎯 The Problem"},
    "tab2": {"vi": "🔍 Vì sao rule cũ thất bại", "en": "🔍 Why the Old Rule Fails"},
    "tab3": {"vi": "🧪 Hành trình thử nghiệm", "en": "🧪 Experimentation Journey"},
    "tab4": {"vi": "🧠 Model học được gì", "en": "🧠 What the Model Learned"},
    "tab5": {"vi": "💰 Tác động kinh doanh", "en": "💰 Business Impact"},
    # Tab 1
    "t1_header": {
        "vi": "Hệ thống hiện tại đang bỏ lọt gần như toàn bộ gian lận",
        "en": "The current system is missing almost all fraud",
    },
    "t1_metric_total": {"vi": "Tổng giao dịch gian lận thực tế", "en": "Total actual fraud transactions"},
    "t1_metric_caught": {"vi": "Rule cũ phát hiện được", "en": "Caught by old rule"},
    "t1_metric_missed_pct": {"vi": "Tỷ lệ bỏ lọt", "en": "Miss rate"},
    "t1_metric_delta": {"vi": "Cực kỳ nghiêm trọng", "en": "Severely inadequate"},
    "t1_pie_caught": {"vi": "Bắt được", "en": "Caught"},
    "t1_pie_missed": {"vi": "Bỏ lọt", "en": "Missed"},
    "t1_pie_title": {
        "vi": "Rule cũ (isFlaggedFraud): bắt được vs bỏ lọt",
        "en": "Old rule (isFlaggedFraud): caught vs missed",
    },
    "t1_info": {
        "vi": "💡 **Rule hiện tại:** chặn giao dịch TRANSFER > 200,000 — một điều kiện tĩnh, đơn giản. "
              "Kết quả: gần như không có giá trị bảo vệ thực tế nào.",
        "en": "💡 **Current rule:** blocks TRANSFER transactions > 200,000 — a static, simple condition. "
              "Result: almost no real protective value.",
    },
    # Tab 2
    "t2_header": {
        "vi": "Đối chiếu Rule cũ với thực tế — Confusion Matrix",
        "en": "Old Rule vs Reality — Confusion Matrix",
    },
    "t2_cm_actual_0": {"vi": "Thực tế: Không gian lận", "en": "Actual: Not fraud"},
    "t2_cm_actual_1": {"vi": "Thực tế: Gian lận", "en": "Actual: Fraud"},
    "t2_cm_rule_0": {"vi": "Rule: Không gắn cờ", "en": "Rule: Not flagged"},
    "t2_cm_rule_1": {"vi": "Rule: Gắn cờ", "en": "Rule: Flagged"},
    "t2_left_md": {
        "vi": """**Đọc bảng này thế nào?**

- Ô **"Thực tế: Gian lận" × "Rule: Không gắn cờ"** = **{fn:,}** — đây là tiền đã mất
  mà hệ thống không hề hay biết.
- Ô **"Thực tế: Gian lận" × "Rule: Gắn cờ"** = **{tp:,}** — số vụ hiếm hoi rule bắt đúng.
- Báo động giả (**{fp:,}**) gần như bằng 0 — rule "an toàn" theo kiểu sai lầm:
  không bao giờ báo nhầm, nhưng cũng gần như không bao giờ báo đúng.""",
        "en": """**How to read this table?**

- Cell **"Actual: Fraud" × "Rule: Not flagged"** = **{fn:,}** — this is money already lost
  that the system never noticed.
- Cell **"Actual: Fraud" × "Rule: Flagged"** = **{tp:,}** — the rare cases the rule caught correctly.
- False alarms (**{fp:,}**) are almost zero — the rule is "safe" in the wrong way:
  it almost never raises a false alarm, but it also almost never catches anything real.""",
    },
    "t2_right_md": {
        "vi": """**Vì sao một rule "không sai" lại vô dụng?**

Rule chỉ dựa vào **một điều kiện duy nhất**: số tiền TRANSFER vượt ngưỡng cố định.
Gian lận thực tế lại biến hoá đa dạng hơn nhiều — xảy ra ở cả `CASH_OUT`, ở nhiều
mức số tiền khác nhau, và thường đi kèm dấu hiệu **lệch số dư bất thường** mà một
ngưỡng số tiền đơn thuần không thể nắm bắt được.""",
        "en": """**Why is a rule that's "never wrong" still useless?**

The rule relies on **a single condition**: TRANSFER amount above a fixed threshold.
Real fraud is far more varied — it also happens via `CASH_OUT`, at many different
amount levels, and is usually accompanied by an **abnormal balance mismatch** that a
plain amount threshold can never capture.""",
    },
    # Tab 3
    "t3_header": {"vi": "Từ model đơn giản đến model tối ưu", "en": "From a simple model to an optimized one"},
    "t3_recall_title": {
        "vi": "Recall (tỷ lệ bắt được gian lận thật): Rule cũ vs Model",
        "en": "Recall (share of real fraud caught): Old Rule vs Model",
    },
    "t3_method_col": {"vi": "Phương pháp", "en": "Method"},
    "t3_tradeoff_heading": {
        "vi": "#### Precision vs Recall — vì sao không chỉ nhìn 1 chỉ số",
        "en": "#### Precision vs Recall — why one metric isn't enough",
    },
    "t3_tradeoff_title": {
        "vi": "So sánh Precision / Recall / F1 giữa 2 model",
        "en": "Precision / Recall / F1 comparison between the 2 models",
    },
    "t3_lr_warning": {
        "vi": "⚠️ **Logistic Regression** đạt Recall **{recall:.1f}%** — bắt được rất nhiều gian lận, "
              "nhưng Precision chỉ **{precision:.1f}%**. Nói cách khác: cứ **100 cảnh báo** model đưa ra, "
              "chỉ khoảng **{precision_int} cảnh báo đúng**, còn lại **~{false_alarms:.0f} là báo động giả** "
              "— đội vận hành sẽ phải điều tra rất nhiều trường hợp oan.",
        "en": "⚠️ **Logistic Regression** reaches **{recall:.1f}%** Recall — it catches a lot of fraud, "
              "but Precision is only **{precision:.1f}%**. In other words: out of every **100 alerts** "
              "the model raises, only about **{precision_int} are correct**, the remaining "
              "**~{false_alarms:.0f} are false alarms** — the operations team would have to investigate "
              "a huge number of innocent cases.",
    },
    "t3_rf_success": {
        "vi": "✅ **Random Forest** cải thiện cả 2 phía: Recall **{recall:.1f}%**, Precision **{precision:.1f}%** "
              "— vừa bắt được gần hết gian lận, vừa gần như không báo động nhầm.",
        "en": "✅ **Random Forest** improves both sides: Recall **{recall:.1f}%**, Precision **{precision:.1f}%** "
              "— it catches nearly all fraud while almost never raising a false alarm.",
    },
    # Tab 4
    "t4_header": {
        "vi": "Model 'nhìn' vào đâu để phát hiện gian lận?",
        "en": "Where does the model 'look' to detect fraud?",
    },
    "t4_chart_title": {"vi": "Feature Importance — Random Forest", "en": "Feature Importance — Random Forest"},
    "t4_heading": {
        "vi": "#### Ý nghĩa kinh doanh của top feature",
        "en": "#### Business meaning of the top features",
    },
    "t4_col_feature": {"vi": "Feature", "en": "Feature"},
    "t4_col_importance": {"vi": "Mức độ quan trọng", "en": "Importance"},
    "t4_col_meaning": {"vi": "Ý nghĩa", "en": "Meaning"},
    # Tab 5
    "t5_header": {
        "vi": "Tác động kinh doanh & khám phá giao dịch nghi ngờ",
        "en": "Business impact & exploring suspicious transactions",
    },
    "t5_metric_total": {"vi": "Tổng giá trị gian lận (tập test)", "en": "Total fraud value (test set)"},
    "t5_metric_caught": {"vi": "Model ngăn chặn được", "en": "Prevented by model"},
    "t5_metric_caught_delta": {"vi": "{pct:.1f}% tổng giá trị", "en": "{pct:.1f}% of total value"},
    "t5_metric_missed": {"vi": "Model vẫn bỏ lọt", "en": "Still missed by model"},
    "t5_caption": {
        "vi": "Số liệu tính trực tiếp từ cột `amount` trong `predictions_test.csv` trên tập test hiện tại "
              "— sẽ tự cập nhật đúng quy mô thật khi bạn thay bằng file từ full dataset.",
        "en": "Figures computed directly from the `amount` column in `predictions_test.csv` on the current "
              "test set — will auto-update to the real scale once you swap in the full-dataset files.",
    },
    "t5_no_data_info": {
        "vi": "Chưa đủ cột `amount` / `isFraud_actual` / `isFraud_predicted_rf` để tính business impact.",
        "en": "Missing `amount` / `isFraud_actual` / `isFraud_predicted_rf` columns to compute business impact.",
    },
    "t5_explore_heading": {
        "vi": "#### Khám phá bảng dự đoán chi tiết",
        "en": "#### Explore the detailed predictions table",
    },
    "t5_filter_label": {"vi": "Lọc theo loại kết quả dự đoán:", "en": "Filter by prediction outcome:"},
    "t5_filter_all": {"vi": "Tất cả", "en": "All"},
    "t5_filter_tp": {"vi": "Bắt đúng gian lận (True Positive)", "en": "Correctly caught (True Positive)"},
    "t5_filter_fn": {"vi": "Bỏ lọt (False Negative)", "en": "Missed (False Negative)"},
    "t5_filter_fp": {"vi": "Báo động giả (False Positive)", "en": "False alarm (False Positive)"},
    "t5_showing_caption": {
        "vi": "Đang hiển thị {shown:,} / {total:,} giao dịch.",
        "en": "Showing {shown:,} / {total:,} transactions.",
    },
    # Footer
    "footer": {
        "vi": "Personal project — PaySim Fraud Detection · SQL (DuckDB) → Python (EDA + Modeling) → "
              "Streamlit Dashboard. Dữ liệu: PaySim Synthetic Financial Dataset (Kaggle).",
        "en": "Personal project — PaySim Fraud Detection · SQL (DuckDB) → Python (EDA + Modeling) → "
              "Streamlit Dashboard. Data: PaySim Synthetic Financial Dataset (Kaggle).",
    },
}

FEATURE_EXPLANATIONS = {
    "amount": {
        "vi": "Số tiền giao dịch — gian lận thường có xu hướng ở một số mức giá trị nhất định.",
        "en": "Transaction amount — fraud tends to cluster around certain value ranges.",
    },
    "amount_log": {
        "vi": "Số tiền giao dịch (thang log) — giúp model không bị chi phối bởi vài giá trị cực lớn.",
        "en": "Transaction amount (log scale) — keeps the model from being dominated by a few extreme values.",
    },
    "errorBalanceOrig": {
        "vi": "Chênh lệch số dư bên gửi — gần 0 bất thường nghĩa là tài khoản bị rút sạch theo cách không tự nhiên.",
        "en": "Sender balance mismatch — an unnaturally-exact-zero often means the account was drained in an unnatural way.",
    },
    "errorBalanceDest": {
        "vi": "Chênh lệch số dư bên nhận — lệch lớn cho thấy tiền không được cộng đúng, dấu hiệu tài khoản trung gian.",
        "en": "Recipient balance mismatch — a large gap shows the money wasn't credited correctly, a sign of a middleman account.",
    },
    "dest_balance_growth_ratio": {
        "vi": "Tốc độ tăng số dư bên nhận so với số tiền giao dịch — bất thường nếu quá thấp hoặc quá cao.",
        "en": "Recipient balance growth relative to the transaction amount — abnormal if too low or too high.",
    },
    "amount_to_oldbalance_ratio": {
        "vi": "Tỷ lệ rút so với số dư ban đầu — gần 1 nghĩa là rút gần hết tài khoản, hành vi đáng ngờ điển hình.",
        "en": "Withdrawal ratio vs. starting balance — near 1 means the account was nearly emptied, a classic suspicious pattern.",
    },
    "oldbalanceOrg": {
        "vi": "Số dư ban đầu của tài khoản gửi.",
        "en": "Sender account's balance before the transaction.",
    },
    "oldbalanceDest": {
        "vi": "Số dư ban đầu của tài khoản nhận.",
        "en": "Recipient account's balance before the transaction.",
    },
    "newbalanceOrig": {
        "vi": "Số dư sau giao dịch của tài khoản gửi.",
        "en": "Sender account's balance after the transaction.",
    },
    "newbalanceDest": {
        "vi": "Số dư sau giao dịch của tài khoản nhận.",
        "en": "Recipient account's balance after the transaction.",
    },
    "type_TRANSFER": {
        "vi": "Giao dịch có phải loại TRANSFER hay không (so với CASH_OUT).",
        "en": "Whether the transaction is a TRANSFER (as opposed to CASH_OUT).",
    },
    "is_zero_balance_orig": {
        "vi": "Tài khoản gửi có số dư = 0 cả trước & sau giao dịch — dấu hiệu tài khoản vỏ bọc.",
        "en": "Sender account has zero balance both before & after — a sign of a shell/mule account.",
    },
    "hour_of_day": {
        "vi": "Khung giờ trong ngày giao dịch xảy ra.",
        "en": "Hour of day the transaction occurred.",
    },
}

METHOD_LABELS = {
    "Rule cũ (isFlaggedFraud)": {"vi": "Rule cũ (isFlaggedFraud)", "en": "Old Rule (isFlaggedFraud)"},
    "Logistic Regression": {"vi": "Logistic Regression", "en": "Logistic Regression"},
    "Random Forest": {"vi": "Random Forest", "en": "Random Forest"},
}


def t(key: str) -> str:
    """Lấy chuỗi đã dịch theo ngôn ngữ hiện tại."""
    return TEXT[key][LANG]


# Data loading
@st.cache_data
def load_csv(filename: str) -> pd.DataFrame:
    return pd.read_csv(DATA_DIR / filename)


kpi = load_csv("kpi_summary.csv")
recall_cmp = load_csv("recall_vs_old_rule.csv")
feat_imp = load_csv("feature_importance.csv")
model_cmp = load_csv("model_comparison.csv")
predictions = load_csv("predictions_test.csv")
rule_cm = load_csv("rule_confusion_matrix.csv")


def kpi_value(metric_substring: str):
    """Lấy giá trị KPI theo 1 đoạn tên metric (không cần khớp tuyệt đối)."""
    row = kpi[kpi["Metric"].str.contains(metric_substring, case=False, na=False)]
    return row["Value"].iloc[0] if len(row) else None


IS_SAMPLE_DATA = len(predictions) < 100  


recall_cmp_display = recall_cmp.copy()
recall_cmp_display["Phương pháp"] = recall_cmp_display["Phương pháp"].map(
    lambda m: METHOD_LABELS.get(m, {}).get(LANG, m)
)

# Header
st.title(t("title"))
st.markdown(f"##### {t('subtitle')}")

if IS_SAMPLE_DATA:
    st.warning(t("sample_warning").format(n=len(predictions)), icon="⚠️")

st.divider()

# Tabs 
tab1, tab2, tab3, tab4, tab5 = st.tabs(
    [t("tab1"), t("tab2"), t("tab3"), t("tab4"), t("tab5")]
)

# TAB 1 — Vấn đề (Hook)
with tab1:
    st.subheader(t("t1_header"))

    total_fraud = kpi_value("Tổng giao dịch gian lận")
    caught = kpi_value("Rule cũ - Số vụ bắt được")
    old_recall = kpi_value("Rule cũ - Recall")

    c1, c2, c3 = st.columns(3)
    c1.metric(t("t1_metric_total"), f"{int(total_fraud):,}")
    c2.metric(t("t1_metric_caught"), f"{int(caught):,}")
    c3.metric(
        t("t1_metric_missed_pct"),
        f"{(1 - old_recall) * 100:.1f}%",
        delta=t("t1_metric_delta"),
        delta_color="inverse",
    )

    fig = go.Figure(
        data=[
            go.Pie(
                labels=[t("t1_pie_caught"), t("t1_pie_missed")],
                values=[caught, total_fraud - caught],
                marker_colors=[COLOR_SOLUTION, COLOR_PROBLEM],
                hole=0.55,
                textinfo="label+percent",
            )
        ]
    )
    fig.update_layout(title=t("t1_pie_title"), height=420)
    st.plotly_chart(fig, width='stretch')

    st.info(t("t1_info"))

# TAB 2 — Chẩn đoán: vì sao rule cũ thất bại
with tab2:
    st.subheader(t("t2_header"))

    cm_pivot = rule_cm.pivot(
        index="isFraud_actual", columns="isFlaggedFraud_rule", values="n_txn"
    )
    cm_pivot.index = [t("t2_cm_actual_0"), t("t2_cm_actual_1")]
    cm_pivot.columns = [t("t2_cm_rule_0"), t("t2_cm_rule_1")]

    fig_cm = px.imshow(
        cm_pivot,
        text_auto=",",
        color_continuous_scale="Blues",
        aspect="auto",
    )
    fig_cm.update_layout(height=400)
    st.plotly_chart(fig_cm, width='stretch')

    fn = int(rule_cm.query("isFraud_actual == 1 and isFlaggedFraud_rule == 0")["n_txn"].iloc[0])
    tp = int(rule_cm.query("isFraud_actual == 1 and isFlaggedFraud_rule == 1")["n_txn"].iloc[0])
    fp = int(rule_cm.query("isFraud_actual == 0 and isFlaggedFraud_rule == 1")["n_txn"].iloc[0])

    col1, col2 = st.columns(2)
    with col1:
        st.markdown(t("t2_left_md").format(fn=fn, tp=tp, fp=fp))
    with col2:
        st.markdown(t("t2_right_md"))

# TAB 3 — Hành trình thử nghiệm
with tab3:
    st.subheader(t("t3_header"))

    fig_recall = px.bar(
        recall_cmp_display,
        x="Phương pháp",
        y="Recall",
        color="Phương pháp",
        color_discrete_sequence=[COLOR_PROBLEM, COLOR_NEUTRAL, COLOR_SOLUTION],
        text_auto=".1%",
        labels={"Phương pháp": t("t3_method_col"), "Recall": "Recall"},
    )
    fig_recall.update_layout(
        title=t("t3_recall_title"),
        yaxis_tickformat=".0%",
        showlegend=False,
        height=420,
    )
    st.plotly_chart(fig_recall, width='stretch')

    st.divider()

    # --- Precision vs Recall trade-off ---
    st.markdown(t("t3_tradeoff_heading"))
    fig_tradeoff = go.Figure()
    for _, row in model_cmp.iterrows():
        fig_tradeoff.add_trace(
            go.Bar(
                name=row["model"],
                x=["Precision", "Recall", "F1-score"],
                y=[row["precision"], row["recall"], row["f1"]],
            )
        )
    fig_tradeoff.update_layout(
        barmode="group",
        yaxis_tickformat=".0%",
        height=420,
        title=t("t3_tradeoff_title"),
    )
    st.plotly_chart(fig_tradeoff, width='stretch')

    lr_row = model_cmp[model_cmp["model"].str.contains("Logistic", case=False)].iloc[0]
    rf_row = model_cmp[model_cmp["model"].str.contains("Forest", case=False)].iloc[0]

    if lr_row["precision"] > 0:
        false_alarms_per_100 = (1 - lr_row["precision"]) * 100
        st.warning(
            t("t3_lr_warning").format(
                recall=lr_row["recall"] * 100,
                precision=lr_row["precision"] * 100,
                precision_int=round(lr_row["precision"] * 100),
                false_alarms=false_alarms_per_100,
            )
        )

    st.success(
        t("t3_rf_success").format(
            recall=rf_row["recall"] * 100,
            precision=rf_row["precision"] * 100,
        )
    )

# TAB 4 — Feature Importance
with tab4:
    st.subheader(t("t4_header"))

    feat_imp_sorted = feat_imp.sort_values("importance", ascending=True)
    fig_feat = px.bar(
        feat_imp_sorted,
        x="importance",
        y="feature",
        orientation="h",
        color="importance",
        color_continuous_scale="Viridis",
    )
    fig_feat.update_layout(height=480, title=t("t4_chart_title"))
    st.plotly_chart(fig_feat, width='stretch')

    st.markdown(t("t4_heading"))
    top_n = feat_imp.sort_values("importance", ascending=False).head(6).copy()
    top_n[t("t4_col_meaning")] = top_n["feature"].map(
        lambda f: FEATURE_EXPLANATIONS.get(f, {}).get(LANG, "—")
    )
    top_n["importance"] = (top_n["importance"] * 100).round(1).astype(str) + "%"
    st.dataframe(
        top_n.rename(columns={"feature": t("t4_col_feature"), "importance": t("t4_col_importance")}),
        width='stretch',
        hide_index=True,
    )

# TAB 5 — Business Impact & khám phá giao dịch
with tab5:
    st.subheader(t("t5_header"))

    has_amount = "amount" in predictions.columns
    has_actual = "isFraud_actual" in predictions.columns
    has_pred = "isFraud_predicted_rf" in predictions.columns

    if has_amount and has_actual and has_pred:
        fraud_mask = predictions["isFraud_actual"] == 1
        caught_mask = fraud_mask & (predictions["isFraud_predicted_rf"] == 1)
        missed_mask = fraud_mask & (predictions["isFraud_predicted_rf"] == 0)

        total_fraud_amount = predictions.loc[fraud_mask, "amount"].sum()
        caught_amount = predictions.loc[caught_mask, "amount"].sum()
        missed_amount = predictions.loc[missed_mask, "amount"].sum()
        caught_pct = caught_amount / total_fraud_amount * 100 if total_fraud_amount else 0

        c1, c2, c3 = st.columns(3)
        c1.metric(t("t5_metric_total"), f"{total_fraud_amount:,.0f}")
        c2.metric(
            t("t5_metric_caught"),
            f"{caught_amount:,.0f}",
            delta=t("t5_metric_caught_delta").format(pct=caught_pct),
        )
        c3.metric(t("t5_metric_missed"), f"{missed_amount:,.0f}", delta_color="inverse")

        st.caption(t("t5_caption"))
    else:
        st.info(t("t5_no_data_info"))

    st.divider()
    st.markdown(t("t5_explore_heading"))

    filter_options = [
        t("t5_filter_all"), t("t5_filter_tp"), t("t5_filter_fn"), t("t5_filter_fp")
    ]
    filter_option = st.radio(t("t5_filter_label"), filter_options, horizontal=True)
    filter_idx = filter_options.index(filter_option)  # 0=All, 1=TP, 2=FN, 3=FP

    view = predictions.copy()
    if has_actual and has_pred:
        if filter_idx == 1:
            view = view[(view["isFraud_actual"] == 1) & (view["isFraud_predicted_rf"] == 1)]
        elif filter_idx == 2:
            view = view[(view["isFraud_actual"] == 1) & (view["isFraud_predicted_rf"] == 0)]
        elif filter_idx == 3:
            view = view[(view["isFraud_actual"] == 0) & (view["isFraud_predicted_rf"] == 1)]

    st.dataframe(view, width='stretch', hide_index=True)
    st.caption(t("t5_showing_caption").format(shown=len(view), total=len(predictions)))

# Footer
st.divider()
st.caption(t("footer"))
