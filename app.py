import base64
import html
from pathlib import Path
from textwrap import dedent

import pandas as pd
import streamlit as st
import streamlit.components.v1 as components

from database.db import get_recent_meals, get_today_nutrition_summary, init_db, save_meal_record
from modules.food_parser import normalize_food_name, parse_food_text_with_details
from modules.image_parser import DEMO_MEAL_IMAGE_TEXT, parse_meal_image
from modules.mock_vision import mock_recognize_foods
from modules.nutrition_calculator import calculate_nutrition, load_nutrition_db
from modules.order_parser import SMART_CANTEEN_ORDER_INFO, parse_smart_canteen_screenshot
from modules.recommendation_engine import generate_recommendation
from styles import APP_CSS


st.set_page_config(page_title="校园均衡饮食助手", layout="wide")

UPLOAD_DIR = Path(__file__).resolve().parent / "storage" / "uploaded_images"
DEMO_ASSET_DIR = Path(__file__).resolve().parent / "assets" / "demo"
SAMPLE_MEAL_IMAGE_PATH = DEMO_ASSET_DIR / "sample-meal.png"
SAMPLE_SMART_ORDER_IMAGE_PATH = DEMO_ASSET_DIR / "sample-smart-canteen-order.jpg"
FOCUS_OPTIONS = ["日常均衡", "少油少负担", "补充蛋白质", "控制主食比例"]


@st.cache_data
def get_nutrition_db():
    return load_nutrition_db()


def init_session_state():
    init_db()
    st.session_state.setdefault("parsed_foods", [])
    st.session_state.setdefault("analysis_results", [])
    st.session_state.setdefault("analysis_totals", None)
    st.session_state.setdefault("analysis_signature", None)
    st.session_state.setdefault("recommendation", None)
    st.session_state.setdefault("unrecognized_foods", [])
    st.session_state.setdefault("raw_text", "")
    st.session_state.setdefault("input_type", "文字记录")
    st.session_state.setdefault("data_source", "文字记录")
    st.session_state.setdefault("selected_input_mode", "文字记录")
    st.session_state.setdefault("previous_input_mode", st.session_state.selected_input_mode)
    st.session_state.setdefault("scroll_to_top_requested", False)
    st.session_state.setdefault("image_path", None)
    st.session_state.setdefault("editor_version", 0)
    st.session_state.setdefault("focus", "日常均衡")
    if st.session_state.focus not in FOCUS_OPTIONS:
        st.session_state.focus = "日常均衡"
    st.session_state.setdefault("saved_meal_message", "")


def render_header():
    today_summary = get_today_nutrition_summary()
    summary_rows = [
        ("总热量", f"{_format_metric(today_summary['calories'])} kcal"),
        ("蛋白质", f"{_format_metric(today_summary['protein'])} g"),
        ("脂肪", f"{_format_metric(today_summary['fat'])} g"),
        ("碳水", f"{_format_metric(today_summary['carbs'])} g"),
    ]
    summary_rows_html = "".join(
        f'<div class="sample-row"><span class="sample-label">{label}</span>'
        f'<span class="sample-value">{value}</span></div>'
        for label, value in summary_rows
    )
    empty_hint_html = (
        '<div class="sample-hint">记录一餐后将自动更新今日摄入。</div>'
        if today_summary["meal_count"] == 0
        else ""
    )

    st.markdown(
        dedent(
            f"""
        <div class="hero">
            <div class="hero-copy">
                <div class="hero-badge">校园食堂 MVP</div>
                <h1>校园均衡饮食助手</h1>
                <p>随手拍 / 随手记 / 智慧食堂截图，快速判断本餐是否均衡</p>
                <p class="hero-note">面向校园食堂场景，帮助用户记录饮食、估算营养结构，并结合今日摄入给出后续均衡饮食建议。</p>
            </div>
            <div class="hero-sample">
                <div class="sample-title">今日摄入汇总</div>
                {summary_rows_html}
                {empty_hint_html}
            </div>
        </div>
        """
        ),
        unsafe_allow_html=True,
    )


def render_style():
    st.markdown(APP_CSS, unsafe_allow_html=True)


def _format_metric(value):
    number = float(value or 0)
    if number.is_integer():
        return str(int(number))
    return f"{number:.1f}"


def section_title(eyebrow, title, subtitle=None):
    subtitle_html = f'<div class="section-subtitle">{subtitle}</div>' if subtitle else ""
    st.markdown(
        dedent(
            f"""
        <div class="section-eyebrow">{eyebrow}</div>
        <div class="section-title">{title}</div>
        {subtitle_html}
        """
        ),
        unsafe_allow_html=True,
    )


def render_sidebar():
    with st.sidebar:
        st.markdown('<div class="sidebar-title">设置</div>', unsafe_allow_html=True)
        st.session_state.focus = st.selectbox(
            "我的关注方向",
            FOCUS_OPTIONS,
            index=FOCUS_OPTIONS.index(st.session_state.focus),
        )
        input_mode = st.radio(
            "输入方式",
            ["文字记录", "餐食图片", "智慧食堂截图"],
            index=["文字记录", "餐食图片", "智慧食堂截图"].index(st.session_state.selected_input_mode),
            horizontal=False,
            key="selected_input_mode",
        )
        if input_mode != st.session_state.previous_input_mode:
            st.session_state.previous_input_mode = input_mode
            st.session_state.scroll_to_top_requested = True
        st.divider()
        st.markdown(
            dedent(
                """
            <div class="side-note">
                <strong>健康免责声明</strong><br>
                本工具用于日常饮食记录和健康生活方式参考，不提供医疗诊断或治疗建议，
                也不能替代医生、营养师等专业人士的个体化指导。
            </div>
            """
            ),
            unsafe_allow_html=True,
        )
    return input_mode


def scroll_to_top():
    components.html(
        """
        <script>
        setTimeout(function() {
            const doc = window.parent.document;
            const scrollTargets = [
                window.parent,
                doc.documentElement,
                doc.body,
                doc.querySelector('section.main'),
                doc.querySelector('[data-testid="stAppViewContainer"]'),
                doc.querySelector('[data-testid="stVerticalBlock"]')
            ];

            scrollTargets.forEach(function(target) {
                if (!target) return;
                try {
                    if (target.scrollTo) {
                        target.scrollTo({ top: 0, behavior: 'smooth' });
                    } else {
                        target.scrollTop = 0;
                    }
                } catch (e) {}
            });
        }, 100);
        </script>
        """,
        height=0,
    )


def maybe_scroll_to_top():
    if st.session_state.scroll_to_top_requested:
        scroll_to_top()
        st.session_state.scroll_to_top_requested = False


def parse_input(text):
    reset_analysis()
    parsed = parse_food_text_with_details(text)
    st.session_state.parsed_foods = [_with_source(item, "文字记录") for item in parsed["foods"]]
    st.session_state.unrecognized_foods = parsed["unrecognized"]
    st.session_state.raw_text = text
    st.session_state.input_type = "文字记录"
    st.session_state.data_source = "文字记录"
    st.session_state.image_path = None
    st.session_state.editor_version += 1


def reset_analysis():
    st.session_state.parsed_foods = []
    st.session_state.analysis_results = []
    st.session_state.analysis_totals = None
    st.session_state.analysis_signature = None
    st.session_state.recommendation = None
    st.session_state.unrecognized_foods = []


def parse_uploaded_image(uploaded_file):
    reset_analysis()
    image_path = _save_upload(uploaded_file)

    st.session_state.parsed_foods = [_with_source(item, "餐食图片") for item in mock_recognize_foods(uploaded_file.name)]
    st.session_state.unrecognized_foods = []
    st.session_state.raw_text = uploaded_file.name
    st.session_state.input_type = "餐食图片"
    st.session_state.data_source = "餐食图片"
    st.session_state.image_path = str(image_path)
    st.session_state.editor_version += 1


def parse_demo_meal_image(uploaded_file=None):
    reset_analysis()
    image_path = _save_upload(uploaded_file) if uploaded_file else None

    st.session_state.parsed_foods = parse_meal_image(uploaded_file, use_demo_sample=True)
    st.session_state.unrecognized_foods = []
    st.session_state.raw_text = DEMO_MEAL_IMAGE_TEXT
    st.session_state.input_type = "餐食图片"
    st.session_state.data_source = "示例餐食图片"
    st.session_state.image_path = str(image_path) if image_path else None
    st.session_state.editor_version += 1


def parse_smart_canteen_image(uploaded_file):
    reset_analysis()
    image_path = _save_upload(uploaded_file)

    st.session_state.parsed_foods = parse_smart_canteen_screenshot(uploaded_file)
    st.session_state.unrecognized_foods = []
    st.session_state.raw_text = "智慧食堂截图导入"
    st.session_state.input_type = "智慧食堂截图"
    st.session_state.data_source = "智慧食堂截图"
    st.session_state.image_path = str(image_path)
    st.session_state.editor_version += 1


def parse_demo_smart_canteen_order():
    reset_analysis()

    st.session_state.parsed_foods = parse_smart_canteen_screenshot(None)
    st.session_state.unrecognized_foods = []
    st.session_state.raw_text = "智慧食堂示例订单截图导入"
    st.session_state.input_type = "智慧食堂截图"
    st.session_state.data_source = "智慧食堂截图"
    st.session_state.image_path = None
    st.session_state.editor_version += 1


def _save_upload(uploaded_file):
    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
    image_path = UPLOAD_DIR / uploaded_file.name
    image_path.write_bytes(uploaded_file.getbuffer())
    return image_path


def _with_source(item, data_source):
    copied = item.copy()
    copied.setdefault("data_source", data_source)
    copied.setdefault("price", None)
    return copied


def run_analysis(food_items, nutrition_db):
    cleaned_items = _clean_food_items(food_items)
    st.session_state.parsed_foods = cleaned_items
    results, totals = calculate_nutrition(cleaned_items, nutrition_db)
    st.session_state.analysis_results = results
    st.session_state.analysis_totals = totals
    st.session_state.analysis_signature = _analysis_signature(cleaned_items)
    st.session_state.recommendation = generate_recommendation(
        totals,
        st.session_state.focus,
        food_items=cleaned_items,
        nutrition_db=nutrition_db,
        today_summary=get_today_nutrition_summary(),
    )


def _clean_food_items(food_items):
    cleaned_items = []
    for item in food_items:
        standard_name = item.get("standard_food_name") or item.get("food_name", "")
        food_name = normalize_food_name(standard_name)
        if not food_name:
            continue
        cleaned_items.append(
            {
                "dish_name": str(item.get("dish_name") or item.get("food_name") or food_name),
                "standard_food_name": food_name,
                "food_name": food_name,
                "amount_g": float(item.get("amount_g", 0) or 0),
                "original_amount": item.get("original_amount"),
                "price": _optional_float(item.get("price")),
                "data_source": str(item.get("data_source") or st.session_state.data_source),
            }
        )
    return cleaned_items


def _optional_float(value):
    if value in ("", None) or pd.isna(value):
        return None
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def render_food_editor(nutrition_db):
    with st.container(border=True):
        section_title("STEP 02", "识别结果", "你可以确认或调整识别到的菜品和克重")

        if not st.session_state.parsed_foods:
            st.markdown(
                '<div class="empty-block">完成文字记录、餐食图片或智慧食堂截图导入后，这里会显示可编辑的菜品列表。</div>',
                unsafe_allow_html=True,
            )
            return

        food_names = nutrition_db["food_name"].tolist()
        df = pd.DataFrame(st.session_state.parsed_foods)
        if "dish_name" not in df.columns:
            df["dish_name"] = df.get("food_name", "")
        if "standard_food_name" not in df.columns:
            df["standard_food_name"] = df.get("food_name", "")
        df["amount_g"] = pd.to_numeric(df["amount_g"], errors="coerce").fillna(100)
        if "price" not in df.columns:
            df["price"] = None
        if "data_source" not in df.columns:
            df["data_source"] = st.session_state.data_source
        df["price"] = pd.to_numeric(df["price"], errors="coerce")
        df["data_source"] = df["data_source"].fillna(st.session_state.data_source)
        df = df[["dish_name", "standard_food_name", "amount_g", "price", "data_source"]]

        if st.session_state.unrecognized_foods:
            st.warning(
                "有些内容暂时没识别出来，你可以手动补充或修改："
                + "、".join(st.session_state.unrecognized_foods)
            )

        edited_df = st.data_editor(
            df,
            num_rows="dynamic",
            use_container_width=True,
            column_config={
                "dish_name": st.column_config.TextColumn(
                    "原始菜品名称",
                    disabled=st.session_state.input_type == "智慧食堂截图",
                ),
                "standard_food_name": st.column_config.TextColumn(
                    "标准食物名称",
                    required=True,
                    help="输入常见食物名即可，系统会尽量匹配到对应食物。",
                ),
                "amount_g": st.column_config.NumberColumn(
                    "克重（g）",
                    min_value=0,
                    step=10,
                    format="%.1f",
                    required=True,
                ),
                "price": st.column_config.NumberColumn(
                    "价格",
                    min_value=0,
                    step=0.5,
                    format="%.2f",
                    help="价格仅用于订单展示，不参与营养计算。",
                ),
                "data_source": st.column_config.TextColumn(
                    "数据来源",
                    disabled=True,
                ),
            },
            hide_index=True,
            key=f"food_editor_{st.session_state.editor_version}",
        )

        edited_items = _records_from_editor(edited_df)
        edited_signature = _analysis_signature(edited_items)
        needs_analysis = (
            not st.session_state.analysis_totals
            or edited_signature != st.session_state.analysis_signature
        )
        if needs_analysis:
            run_analysis(edited_items, nutrition_db)
            st.rerun()

        manual_unmatched = [
            item["standard_food_name"]
            for item in st.session_state.parsed_foods
            if normalize_food_name(item["standard_food_name"]) not in food_names
        ]
        if manual_unmatched:
            st.warning(
                "该菜品暂未收录，可修改为相近食物或后续补充食物库："
                + "、".join(sorted(set(manual_unmatched)))
            )


def _records_from_editor(edited_df):
    records = []
    for item in edited_df.to_dict("records"):
        records.append(
            {
                "food_name": str(item.get("standard_food_name", "")).strip(),
                "dish_name": str(item.get("dish_name", "")).strip(),
                "standard_food_name": str(item.get("standard_food_name", "")).strip(),
                "amount_g": float(item.get("amount_g", 0) or 0),
                "price": _optional_float(item.get("price")),
                "data_source": str(item.get("data_source") or st.session_state.data_source),
            }
        )
    return records


def _analysis_signature(food_items):
    return tuple(
        (
            str(item.get("standard_food_name") or item.get("food_name") or "").strip(),
            round(float(item.get("amount_g", 0) or 0), 1),
            _optional_float(item.get("price")),
            str(item.get("data_source") or ""),
            str(item.get("dish_name") or ""),
        )
        for item in food_items
    )


def render_results():
    with st.container(border=True):
        section_title("STEP 03", "营养估算结果")

        if not st.session_state.analysis_totals:
            st.markdown(
                '<div class="empty-block">点击“开始分析”后，这里会显示本餐的热量、蛋白质、脂肪和碳水估算。</div>',
                unsafe_allow_html=True,
            )
            return

        totals = st.session_state.analysis_totals

        metric_columns = st.columns(4)
        metric_columns[0].metric("总热量", f"{totals['calories']} kcal")
        metric_columns[1].metric("蛋白质", f"{totals['protein']} g")
        metric_columns[2].metric("脂肪", f"{totals['fat']} g")
        metric_columns[3].metric("碳水", f"{totals['carbs']} g")
        note_columns = st.columns(4)
        note_columns[0].markdown('<div class="metric-note">本餐能量估算</div>', unsafe_allow_html=True)
        note_columns[1].markdown('<div class="metric-note">肌肉修复与饱腹感</div>', unsafe_allow_html=True)
        note_columns[2].markdown('<div class="metric-note">关注烹调油和高脂食材</div>', unsafe_allow_html=True)
        note_columns[3].markdown('<div class="metric-note">主食与水果等来源</div>', unsafe_allow_html=True)

        result_df = pd.DataFrame(st.session_state.analysis_results)
        result_df = result_df.rename(
            columns={
                "dish_name": "原始菜品名称",
                "standard_food_name": "标准食物名称",
                "food_name": "营养匹配名称",
                "amount_g": "克重（g）",
                "price": "价格",
                "data_source": "数据来源",
                "calories": "热量（kcal）",
                "protein": "蛋白质（g）",
                "fat": "脂肪（g）",
                "carbs": "碳水（g）",
                "matched": "已匹配营养库",
            }
        )
        st.dataframe(result_df, use_container_width=True, hide_index=True)

        unmatched = result_df[~result_df["已匹配营养库"]]
        if not unmatched.empty:
            st.warning("有些菜品暂时没有匹配到营养数据，结果可能偏低。请调整为更常见的菜品名称后再试。")


def render_recommendation():
    with st.container(border=True):
        section_title("AI REPORT", "AI均衡饮食分析")

        if not st.session_state.recommendation:
            st.markdown(
                '<div class="empty-block">完成营养估算后，我们会判断本餐是否均衡，并结合今日摄入给出后续饮食建议。</div>',
                unsafe_allow_html=True,
            )
            return

        recommendation = st.session_state.recommendation

        st.markdown(
            dedent(
                f"""
            <div class="advice-grid">
                <div class="advice-card">
                    <h4>本餐均衡性评价</h4>
                    <p>{recommendation['structure']}</p>
                </div>
                <div class="advice-card reasoning">
                    <h4>判断依据</h4>
                    <p>{recommendation['reasoning']}</p>
                </div>
                <div class="advice-card suggestion">
                    <h4>后续餐建议</h4>
                    <p>{recommendation['suggestion']}</p>
                </div>
                <div class="advice-card">
                    <h4>健康免责声明</h4>
                    <p>{recommendation['disclaimer']}</p>
                </div>
            </div>
            <div class="disclaimer-card">本内容仅供日常饮食管理参考，不提供医疗诊断或治疗建议，也不能替代专业人士的个体化指导。</div>
            """
            ),
            unsafe_allow_html=True,
        )


def render_feedback_and_save():
    with st.container(border=True):
        section_title("FEEDBACK", "本次建议反馈")

        if st.session_state.saved_meal_message:
            st.success(st.session_state.saved_meal_message)
            st.session_state.saved_meal_message = ""

        if not st.session_state.analysis_totals:
            st.markdown(
                '<div class="empty-block">分析完成后，你可以告诉我们识别是否准确、建议是否有帮助。</div>',
                unsafe_allow_html=True,
            )
            return

        feedback_col_1, feedback_col_2 = st.columns(2)
        with feedback_col_1:
            recognition_feedback = st.radio(
                "食物识别结果",
                ["识别正确", "识别错误"],
                horizontal=True,
            )
        with feedback_col_2:
            advice_feedback = st.radio(
                "饮食建议是否有帮助",
                ["建议有帮助", "建议不适合我"],
                horizontal=True,
            )
        comment_col, _ = st.columns([0.72, 0.28])
        with comment_col:
            comment = st.text_input("补充备注", placeholder="可选，例如：青菜实际吃得更多")

        if st.button("保存本次记录"):
            meal_id = save_meal_record(
                raw_text=st.session_state.raw_text,
                goal=st.session_state.focus,
                focus=st.session_state.focus,
                food_records=st.session_state.analysis_results,
                totals=st.session_state.analysis_totals,
                feedback={
                    "recognition_feedback": recognition_feedback,
                    "advice_feedback": advice_feedback,
                    "comment": comment,
                },
                input_type=st.session_state.input_type,
                data_source=st.session_state.data_source,
                image_path=st.session_state.image_path,
                recommendation=st.session_state.recommendation,
            )
            st.session_state.saved_meal_message = "已保存本次饮食记录。"
            st.rerun()


def render_history_preview():
    with st.expander("查看最近饮食记录", expanded=False):
        section_title("HISTORY", "最近记录")
        st.markdown('<div class="history-hint">这里会显示最近 5 条饮食记录，方便你回顾近期饮食情况。</div>', unsafe_allow_html=True)
        recent_meals = get_recent_meals(limit=5)
        if not recent_meals:
            st.markdown(
                '<div class="empty-block">暂无记录：保存分析结果后，这里会展示最近 5 条饮食记录。</div>',
                unsafe_allow_html=True,
            )
            return

        history_df = pd.DataFrame(recent_meals)
        history_df["input_type"] = history_df["input_type"].map(
            {"text": "文字记录", "image": "餐食图片"}
        ).fillna(history_df["input_type"])
        history_df["data_source"] = history_df["data_source"].fillna(history_df["input_type"])
        history_df["raw_text"] = history_df.apply(_display_input_content, axis=1)
        history_df["raw_text"] = history_df["raw_text"].apply(_truncate_text)
        history_df["feedback"] = (
            history_df["recognition_feedback"].fillna("未反馈")
            + " / "
            + history_df["advice_feedback"].fillna("未反馈")
        )
        history_df["created_at"] = history_df["created_at"].astype(str).str.replace("T", " ", regex=False)
        history_df["created_at"] = history_df["created_at"].str.slice(0, 16)
        compact_df = history_df[
            [
                "created_at",
                "input_type",
                "data_source",
                "goal",
                "total_calories",
                "total_protein",
                "total_fat",
                "total_carbs",
                "feedback",
            ]
        ].rename(
            columns={
                "created_at": "时间",
                "input_type": "输入方式",
                "data_source": "来源",
                "goal": "关注方向",
                "total_calories": "总热量",
                "total_protein": "蛋白质",
                "total_fat": "脂肪",
                "total_carbs": "碳水",
                "feedback": "反馈",
            }
        )
        st.dataframe(compact_df, use_container_width=True, hide_index=True)

        st.caption("输入内容摘要")
        detail_df = history_df[["created_at", "raw_text"]].rename(
            columns={"created_at": "时间", "raw_text": "原始输入"}
        )
        st.dataframe(detail_df, use_container_width=True, hide_index=True)


def _display_input_content(row):
    if row.get("input_type") in ("餐食图片", "智慧食堂截图"):
        return row.get("raw_text") or row.get("input_type")
    return row.get("raw_text") or ""


def _truncate_text(value, max_length=28):
    text = str(value or "")
    if len(text) <= max_length:
        return text
    return text[:max_length] + "..."


def image_to_base64(image_path):
    return base64.b64encode(Path(image_path).read_bytes()).decode("utf-8")


def _image_mime_type(image_path):
    suffix = Path(image_path).suffix.lower()
    if suffix in (".jpg", ".jpeg"):
        return "image/jpeg"
    if suffix == ".webp":
        return "image/webp"
    return "image/png"


def render_hover_preview_image(image_path, caption, thumb_max_width="360px", thumb_max_height="240px"):
    if not image_path.exists():
        st.caption("示例图片待补充。")
        return

    img_base64 = image_to_base64(image_path)
    mime_type = _image_mime_type(image_path)
    safe_caption = html.escape(caption)
    preview_id = "preview-" + "".join(char if char.isalnum() else "-" for char in Path(image_path).stem)
    st.markdown(
        f"""
        <style>
        .preview-wrapper {{
            display: flex;
            flex-direction: column;
            align-items: center;
            gap: 8px;
            margin: 12px 0 16px 0;
            overflow: visible;
        }}

        .thumb-img {{
            max-width: {thumb_max_width};
            max-height: {thumb_max_height};
            width: auto;
            height: auto;
            object-fit: contain;
            border-radius: 12px;
            border: 1px solid #e5e7eb;
            cursor: zoom-in;
            box-shadow: 0 4px 12px rgba(0,0,0,0.06);
            background: #fff;
        }}

        .preview-toggle {{
            display: none;
        }}

        .preview-caption {{
            font-size: 14px;
            color: #6B7C76;
            text-align: center;
        }}

        .hover-overlay {{
            display: none;
            position: fixed;
            z-index: 9999;
            inset: 0;
            background: rgba(0,0,0,0.45);
            align-items: center;
            justify-content: center;
            padding: 32px;
        }}

        .preview-toggle:checked ~ .hover-overlay {{
            display: flex;
        }}

        .overlay-backdrop {{
            position: absolute;
            inset: 0;
            cursor: zoom-out;
        }}

        .overlay-close {{
            position: fixed;
            top: 24px;
            right: 28px;
            width: 38px;
            height: 38px;
            border-radius: 999px;
            background: rgba(255,255,255,0.92);
            color: #1F2D2A;
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 24px;
            line-height: 1;
            cursor: zoom-out;
            box-shadow: 0 8px 24px rgba(0,0,0,0.18);
            z-index: 10001;
        }}

        .hover-overlay img {{
            max-width: 80vw;
            max-height: 80vh;
            object-fit: contain;
            border-radius: 12px;
            background: #fff;
            box-shadow: 0 12px 40px rgba(0,0,0,0.25);
            z-index: 10000;
        }}
        </style>

        <div class="preview-wrapper">
            <input class="preview-toggle" type="checkbox" id="{preview_id}" />
            <label for="{preview_id}">
                <img class="thumb-img" src="data:{mime_type};base64,{img_base64}" alt="{safe_caption}" />
            </label>
            <div class="preview-caption">{safe_caption}</div>
            <div class="hover-overlay">
                <label class="overlay-backdrop" for="{preview_id}"></label>
                <label class="overlay-close" for="{preview_id}">×</label>
                <img src="data:{mime_type};base64,{img_base64}" alt="{safe_caption}" />
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_sample_image_card(image_path, title, caption, button_label, on_use_sample, nutrition_db):
    st.markdown(title)

    if not image_path.exists():
        st.caption("示例图片暂未上传，仍可点击按钮体验示例分析流程。")
    elif image_path == SAMPLE_SMART_ORDER_IMAGE_PATH:
        render_hover_preview_image(image_path, caption, thumb_max_width="280px", thumb_max_height="360px")
    else:
        render_hover_preview_image(image_path, caption, thumb_max_width="360px", thumb_max_height="240px")

    if st.button(button_label, type="primary"):
        on_use_sample()
        run_analysis(st.session_state.parsed_foods, nutrition_db)
        st.success("已生成菜品列表、营养估算和均衡性建议。")


def render_input_area(input_mode, nutrition_db):
    with st.container(border=True):
        section_title(
            "STEP 01",
            "记录一餐",
            "选择记录来源，系统会生成可确认的菜品列表",
        )

        if input_mode == "文字记录":
            text = st.text_area(
                "饮食描述",
                placeholder="例如：午餐吃了米饭一碗、鸡胸肉100g、青菜一份",
                height=110,
            )

            if st.button("开始分析", type="primary"):
                parse_input(text)
                if not st.session_state.parsed_foods:
                    st.warning("暂时没有识别到食物。你可以换一种说法，例如“米饭一碗、鸡胸肉100g”。")
                else:
                    run_analysis(st.session_state.parsed_foods, nutrition_db)
            return

        if input_mode == "智慧食堂截图":
            uploaded_file = st.file_uploader(
                "上传智慧食堂订单截图",
                type=["jpg", "jpeg", "png"],
                help="上传智慧食堂订单截图，系统将提取菜品和克重，并生成营养分析。",
            )

            render_sample_image_card(
                SAMPLE_SMART_ORDER_IMAGE_PATH,
                "示例订单：吉大南校基础园智慧餐厅，午餐，2026/06/28 12:13。",
                "示例订单截图",
                "使用示例订单截图",
                parse_demo_smart_canteen_order,
                nutrition_db,
            )

            if uploaded_file:
                preview_col, action_col = st.columns([1, 1])
                with preview_col:
                    st.image(uploaded_file, caption="智慧食堂截图预览", use_container_width=True)
                with action_col:
                    _render_smart_canteen_order_info()
                    st.markdown("上传智慧食堂订单截图，系统将提取菜品和克重，并生成营养分析。")
                    st.caption("当前版本用于 MVP 流程验证，截图解析模块后续可替换为 OCR 或学校系统接口。")
                    if st.button("导入并分析", type="primary"):
                        parse_smart_canteen_image(uploaded_file)
                        run_analysis(st.session_state.parsed_foods, nutrition_db)
                        st.success("已生成菜品列表、营养估算和均衡性建议，请确认结果是否准确。")
            return

        uploaded_file = st.file_uploader(
            "选择一张餐食图片",
            type=["jpg", "jpeg", "png"],
        )

        if uploaded_file:
            preview_col, action_col = st.columns([1, 1])
            with preview_col:
                st.image(uploaded_file, caption="餐食图片预览", use_container_width=True)
            with action_col:
                st.info("当前 MVP 版本暂未接入真实图片识别模型，可使用示例识别结果验证产品流程，或在下方手动修改食物名称和重量。")
                st.markdown("示例餐食：晚餐，一碗米饭，西兰花炒肉，可乐鸡翅。")
                if st.button("使用示例餐食图片", type="primary"):
                    parse_demo_meal_image(uploaded_file)
                    run_analysis(st.session_state.parsed_foods, nutrition_db)
                    st.success("已生成示例食物列表、营养估算和均衡性建议，请确认结果是否准确。")
            return

        render_sample_image_card(
            SAMPLE_MEAL_IMAGE_PATH,
            "示例餐食：晚餐，一碗米饭，西兰花炒肉，可乐鸡翅。",
            "示例餐食图片",
            "使用示例餐食图片",
            parse_demo_meal_image,
            nutrition_db,
        )


def _render_smart_canteen_order_info():
    st.markdown(
        dedent(
            f"""
            <div class="empty-block">
                <strong>订单来源</strong><br>
                食堂：{SMART_CANTEEN_ORDER_INFO['canteen']}<br>
                餐次：{SMART_CANTEEN_ORDER_INFO['meal_type']}<br>
                下单时间：{SMART_CANTEEN_ORDER_INFO['order_time']}<br>
                订单金额：{SMART_CANTEEN_ORDER_INFO['total_price']} 元<br>
                共 {SMART_CANTEEN_ORDER_INFO['item_count']} 件
            </div>
            """
        ),
        unsafe_allow_html=True,
    )


def render_flow_status(input_mode):
    recognized_count = len(st.session_state.parsed_foods)
    has_analysis = st.session_state.analysis_totals is not None
    has_advice = st.session_state.recommendation is not None
    has_input = recognized_count > 0
    steps = [
        ("1", "记录一餐", True),
        ("2", "确认菜品", has_input),
        ("3", "营养估算", has_analysis),
        ("4", "均衡建议", has_advice),
        ("5", "保存反馈", False),
    ]
    with st.container(border=True):
        section_title("PROGRESS", "流程进度")
        for number, label, done in steps:
            dot_class = "step-dot done" if done else "step-dot"
            status = "已完成" if done else "待完成"
            st.markdown(
                dedent(
                    f"""
                <div class="step-row">
                    <span class="{dot_class}">{number}</span>
                    <div>
                        <div class="step-label">{label}</div>
                        <div class="step-muted">{status}</div>
                    </div>
                </div>
                """
                ),
                unsafe_allow_html=True,
            )

        summary_col_1, summary_col_2 = st.columns(2)
        summary_col_1.metric("关注方向", st.session_state.focus)
        summary_col_2.metric("已识别菜品", f"{recognized_count} 种")


def main():
    init_session_state()
    nutrition_db = get_nutrition_db()

    render_style()
    render_header()
    input_mode = render_sidebar()

    input_col, status_col = st.columns([1.4, 0.9])
    with input_col:
        render_input_area(input_mode, nutrition_db)
    with status_col:
        render_flow_status(input_mode)

    render_food_editor(nutrition_db)
    render_results()
    render_recommendation()
    render_feedback_and_save()
    render_history_preview()
    maybe_scroll_to_top()


if __name__ == "__main__":
    main()
