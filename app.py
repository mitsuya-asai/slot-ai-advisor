import os
import streamlit as st
from PIL import Image
from google import genai
from google.genai import types

st.set_page_config(page_title="スロット立ち回りAI", page_icon="🎰", layout="centered")

st.title("🎰 スロット立ち回りAI")
st.caption("台データのスクショを載せるだけで、最新解析と照らし合わせておすすめ台を提案します。")

api_key = None
if "GEMINI_API_KEY" in st.secrets:
    api_key = st.secrets["GEMINI_API_KEY"]
else:
    api_key = st.sidebar.text_input("Gemini APIキーを入力", type="password")

if not api_key:
    st.warning("APIキーが設定されていません。設定完了後に利用できます。")
    st.stop()

model_name = st.text_input("機種名（例：L炎炎ノ消防隊2）", placeholder="機種名を入力してください")
current_time = st.text_input("現在の時刻（例：19:30）", placeholder="例：19:30（省略可）")
uploaded_file = st.file_uploader("台データ一覧のスクリーンショットを選択", type=["png", "jpg", "jpeg"])

if uploaded_file is not None:
    image = Image.open(uploaded_file)
    st.image(image, caption="アップロードされた台データ", use_container_width=True)

    if st.button("🔍 おすすめの台を診断する", type="primary", use_container_width=True):
        if not model_name:
            st.error("機種名を入力してください！")
        else:
            with st.spinner("最新の解析情報を検索し、全台のデータを計算・分析中..."):
                try:
                    client = genai.Client(api_key=api_key)

                    prompt = f"""
あなたはプロのパチスロ立ち回り・期待値アドバイザーです。
ユーザーから提供された「{model_name}」の店舗台データ一覧のスクリーンショット画像を正確に読み取り、最新の解析情報と照らし合わせて、今打つべきおすすめ台を最大3台まで提案してください。

【現在の状況】
- 機種名：{model_name}
- 現在時刻：{current_time if current_time else "指定なし"}

【分析・思考の手順】
1. まずGoogle検索を行い、「{model_name}」の最新の天井ゲーム数、天井狙い目、ゾーン狙い目、ヤメ時、および設定判別要素（初当たり確率・ART/AT確率など）を正確に調べてください。
2. 画像内の表から、全台の「台番号」「累計スタート」「BB/RB/ART回数」「各種確率」「前日最終スタート」「スタート回数（現在のハマりG数）」を1台ずつ正確に読み取ってください。
3. 「天井・ゾーン狙い（現在ハマり＋前日最終の宵越し考慮）」と「高設定狙い（初当たり確率の軽さや履歴の良さ）」の両方の
