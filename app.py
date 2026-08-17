from openai import OpenAI
import streamlit as st
import json
from dotenv import load_dotenv
import os

load_dotenv()

api_key = os.getenv("OPENAI_API_KEY")

if api_key:
    st.write("API Key 读取成功")
else:
    st.write("API Key 没有读取到。")

st.title("ES分析 AI")
st.write("日本就职活动 ES 分析工具")

es_type = st.selectbox(
    "请选择 ES 类型：",
    ("志望動機（入社理由）", "自己PR（个人优势）", "学生時代に力を入れたこと（学生时代努力的事情）")
)

if es_type == "志望動機（入社理由）":
    input_label = "请输入你的 志望動機（入社理由）："
elif es_type == "自己PR（个人优势）":
    input_label = "请输入你的 自己PR（个人优势）："
else:
    input_label = "请输入你的 学生時代に力を入れたこと（学生时代努力的事情）："

es_text = st.text_area(
    input_label,
    height=200
)

if es_type == "志望動機（入社理由）":
    analysis_criteria = """
分析这篇志望動機，并且用中文回答我。
以下の点を重点的に評価してください：
1. なぜこの業界を志望するのか
2. なぜこの会社を志望するのか
3. 自分の経験和强项怎么和公司相关联
4. 可以怎么运用自己的强项为公司做贡献
5. 入社后想做的事情
"""

elif es_type == "学生時代に力を入れたこと（学生时代努力的事情）":
    analysis_criteria = """
分析这篇学生时代努力的事情，并且用中文回答我。
以下の点を重点的に評価してください：
1. 何に取り組んだのか
2. どのような課題があったのか
3. 自分がどのように行動したのか
4. どのような結果が出たのか
5. その経験から何を学んだのか
"""

else:
    analysis_criteria = """
分析这篇自己PR，并且用中文回答我。
以下の点を重点的に評価してください：
1. 自分の強みが明確か
2. 強みを裏付ける具体的な経験があるか
3. 行動と結果が具体的に説明されているか
4. その強みを仕事でどう活かせるか
"""

response_format = {
    "type": "json_schema",
    "name": "es_analysis",
    "schema": {
        "type": "object",
        "properties": {
            "score": {
                "type": "integer"
            },
            "strengths": {
                "type": "array",
                "items": {
                    "type": "string"
                }
            },
            "weaknesses": {
                "type": "array",
                "items": {
                    "type": "string"
                }
            },
            "suggestions": {
                "type": "array",
                "items": {
                    "type": "string"
                }
            }
        },
        "required": [
            "score",
            "strengths",
            "weaknesses",
            "suggestions"
        ],
        "additionalProperties": False
    },
    "strict": True
}




if st.button("开始分析"):
    if not es_text.strip():
        st.error("请输入文本后再进行分析。")    
    else:
        try:
            client = OpenAI(api_key=api_key)
            with st.spinner("正在分析中..."):
                response = client.responses.create(
                    model="gpt-5-mini",
                    input=f"""
                    あなたは日本企業の採用担当者です。

                    以下のESを、採用担当者の視点から分析してください。

                    【ESの種類】
                    {es_type}

                    【分析基準】
                    {analysis_criteria}

                    【ES本文】
                     {es_text}

                    【评分标准】

                    100点満点で評価してください。

                    90～100点：非常に優れており、大きな修正は不要。
                    80～89点：良好であり、軽微な修正でさらに改善できる。
                    70～79点：一定の内容はあるが、改善すべき点がある。
                    60～69点：改善点が比較的多く、修正が必要。
                    50～59点：内容に不足が多く、大幅な改善が必要。
                    0～49点：設問への回答として不十分で、大幅な書き直しが必要。

                    以下の4つの項目について分析してください。
                    1. 综合评分
                    2. 优点
                    3. 需要优化的地方
                    4. 优化建议
                    
                    评分和优点、改善点的内容必须保持一致。

                用中文回答我。
                """,
                    text={
                     "format": response_format
                    }
                )            
    
            analysis_result = json.loads(response.output_text)

    
        except Exception as e:
            st.error("发生错误，请稍后再试。")
            st.subheader("测试用文本：ES分析結果")
            if es_type == "志望動機（入社理由）":
                score = 82
                strengths = [
                "志望理由が比較的明確です。",
                "自分の経験を使って説明できています。"
                ]
                weaknesses = [
                "志望企業との関連性が弱いです。",
                "具体的な成果が不足しています。"
                ]
                suggestions = [
                "なぜこの会社を志望するのかを具体的に書きましょう。",
                "行動と結果を数字などで具体化しましょう。"
                ]
            elif es_type == "学生時代に力を入れたこと（学生时代努力的事情）":
                score = 78
                strengths = [
                "具体的な経験が書かれています。",
                "自分の行動がある程度説明されています。"
                ]
                weaknesses = [
                "課題に対する行動が少し曖昧です。",
                "結果が十分に具体化されていません。"
                ]
                suggestions = [
                "自分が何を考えて、どう行動したかを書きましょう。",
                "行動の結果を具体的な数字で示しましょう。"
                ]
            
            else:
                score = 85
                strengths = [
                "自分の強みが比較的明確です。",
                "具体的な経験を使って説明できています。"
                ]
                weaknesses = [
                "仕事でどう活かせるかが少し弱いです。",
                "強みを裏付ける成果をさらに具体化できます。"
                ]
                suggestions = [
                "自分の強みを入社後にどう活かすかを書きましょう。",
                "強みを証明する具体的な経験や成果を追加しましょう。"
                ]

            analysis_result = {
                "score": score,
                "strengths": strengths,
                "weaknesses": weaknesses,
                "suggestions": suggestions
            }

        st.metric("综合评分", f"{analysis_result["score"]} / 100")

        st.write("### ✅ 优点")
        for item in analysis_result["strengths"]:
            st.write(f"- {item}")
        st.write("### ⚠️ 需要优化的地方")
        for item in analysis_result["weaknesses"]:
            st.write(f"- {item}")
        st.write("### 💡 优化建议")
        for item in analysis_result["suggestions"]:
            st.write(f"- {item}")
       
