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

industry = st.text_input(
    "業界（行业）　*任意",
    placeholder="例：IT・通信"
)

job_type = st.text_input(
    "職種（职位）　*任意",
    placeholder="例：システムエンジニア"
)

company = st.text_input(
    "企業名（企业名称）　*任意",
    placeholder="例：NTTデータ"
)

char_limit = st.text_input(
    "字数要求　*任意",
    placeholder="例：400字以内"
)



if es_type == "志望動機（入社理由）":
    input_label = "请输入你的　志望動機（入社理由）："
elif es_type == "自己PR（个人优势）":
    input_label = "请输入你的　自己PR（个人优势）："
else:
    input_label = "请输入你的　学生時代に力を入れたこと（学生时代努力的事情）："

es_text = st.text_area(
    input_label,
    height=200
)

current_length = len(es_text)

st.write(f"字数统计：{current_length}字")


if es_type == "志望動機（入社理由）":
    analysis_criteria = """
分析这篇志望動機，并且用中文回答我。
以下の点を重点的に評価してください：
1. 为什么选择这个行业
2. 为什么选择这家公司
3. 自己的经历与公司/岗位的匹配度
4. 如何运用自己的优势做好这份工作
5. 入职后想实现什么目标
"""

elif es_type == "学生時代に力を入れたこと（学生时代努力的事情）":
    analysis_criteria = """
分析这篇学生时代努力的事情，并且用中文回答我。
以下の点を重点的に評価してください：
1. 学生时代做了什么
2. 遇到了什么问题
3. 自己采取了什么行动
4. 取得了什么结果
5. 从中学到了什么
"""

else:
    analysis_criteria = """
分析这篇自己PR，并且用中文回答我。
以下の点を重点的に評価してください：
1. 是否清楚地说明了自己的优势
2. 是否有具体的经历来证明自己的优势
3. 是否有具体的成果来证明自己的优势
4. 是否说明了如何将自己的优势运用到工作中
"""

response_format = {
    "type": "json_schema",
    "name": "es_analysis",
    "schema": {
        "type": "object",
        "properties": {            
            "type_match": {
                "type": "boolean"
            },
            "actual_type": {
                "type": "string"
            },
            "criteria_evaluation": {
                "type": "array",
                "items": {
                    "type": "object",
                    "properties": {
                        "criterion": {
                            "type": "string"
                        },
                        "level": {
                            "type": "string"
                        },
                        "comment": {
                            "type": "string"
                        }
                    },
                    "required": [
                        "criterion",
                        "level",
                        "comment"
                    ],
                    "additionalProperties": False
                }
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
            "type_match",
            "actual_type",
            "criteria_evaluation",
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

                    【業界】
                    {industry}

                    【職種】
                    {job_type}

                    【企業名】
                    {company}

                    【字数要求】
                    {char_limit}

                    【現在の文字数】
                    {current_length}字

                    【分析基準】
                    {analysis_criteria}

                    【各项分析标准的完成度】
                    请严格根据上面的【分析基準】，逐条判断这篇ES对每一项基准的达成程度。
                    不要脱离【分析基準】自行增加评价项目。
                    对于【分析基準】中的每一项，请分别输出：
                    1. criterion：该项分析基准的内容。（criterion 字段只填写分析基准本身，不要添加序号、编号或项目符号。）
                    2. level：该项基准的达成程度
                    3. comment：说明为什么判断为该程度，并结合ES正文中的具体内容进行说明
                    达成程度只能使用以下四个等级：
                    「充分满足」：
                    正文已经较充分地满足该项基准，内容具体、清楚，并且具有较强的说服力。
                    「基本满足」：
                    正文已经涉及该项基准，但内容仍有一定的具体化或说服力提升空间。
                    「部分满足」：
                    正文仅涉及该项基准的一部分，或者虽然提到了相关内容，但说明比较薄弱。
                   「不足」：
                    正文基本没有体现该项基准，或者相关内容非常不足。
                    请注意：
                    不要仅仅因为正文中出现了相关关键词，就判断为「充分满足」。
                    请根据内容的具体程度、逻辑关联性、说服力以及与用户提供的业界、职种、企业名等信息的匹配程度进行判断。
                    如果企业名没有填写，则不要评价“为什么选择该公司”这一项，也不要因为缺少公司相关内容而降低该项评价。
                    如果字数要求已经填写，请同时考虑正文是否充分利用了规定的字数空间，但不要仅仅因为字数较少就直接判定内容不足。

                    【ES本文】
                    {es_text}

                    【ES类型一致性检查】
                    分析正式内容之前，必须先进行ES类型检查。
                    第一步，请根据ES正文的整体内容，判断这篇ES实际上最接近以下哪一种类型：
                    1. 志望動機（入社理由）
                    2. 自己PR（个人优势）
                    3. 学生時代に力を入れたこと（学生时代努力的事情）
                    4. 其他
                    请重点根据正文的主要目的和内容进行判断，而不是只根据关键词判断.
                    例如：
                    如果正文主要是在说明“自己的优势是什么、通过什么经历证明这个优势、自己采取了什么行动、取得了什么结果”，则更接近“自己PR（个人优势）”。
                    如果正文主要是在说明“为什么想进入这个行业、为什么想进入这家公司、为什么想从事这个工作、入社后想实现什么”，则更接近“志望動機（入社理由）”。
                    如果正文主要是在说明“学生时代做了什么、遇到了什么问题、自己采取了什么行动、取得了什么结果、从中学到了什么”，则更接近“学生時代に力を入れたこと（学生时代努力的事情）”。
                    然后，将你的判断结果填写到 actual_type 中。
                    如果 actual_type 与用户选择的ES类型一致，则将 type_match 设置为 true。
                    如果正文的主要内容明显属于其他类型，则将 type_match 设置为 false。
                    只有在正文的主要内容明显与用户选择的ES类型不一致时，才判断为 false。
                    不要因为文章中偶尔出现其他类型的内容，就判断为类型不匹配。
                    请根据整篇文章的主要目的、结构和内容进行判断。
                    
                    类型不匹配时的处理：
                    如果 type_match 为 false，则不要按照用户选择的ES类型继续进行正常评分。
                    此时 score 必须设置为 0。
                    strengths、weaknesses、suggestions 应主要用于说明类型不匹配的问题，并告诉用户应该选择什么类型。
                    例如：
                    用户选择“志望動機（入社理由）”，但正文主要是在介绍自己的优势和经历。
                    此时应返回：
                    type_match: false
                    actual_type: "自己PR（个人优势）"
                    score: 0
                    并明确告诉用户：
                    “当前ES内容更接近自己PR（个人优势），而不是志望動機（入社理由）。请确认ES类型后重新分析。”
                    只有 type_match 为 true 时，才按照【分析基准】对ES进行正常评价并给出综合评分。    
                    如果类型匹配，请将 type_match 设置为 true。如果类型明显不匹配，请将 type_match 设置为 false。

                   【改善点の評価方法】
                    改善点は、上記の分析基準のうち、十分に満たしていない項目を中心に指摘してください。
                    単に一般的な改善点を挙げるのではなく、ES本文の具体的な内容を根拠として指摘してください。
                    また、改善点と評価結果に矛盾がないようにしてください。

                    基于以上信息从以下4个方面进行分析：
                    1. 各项分析标准完成度
                    2. 优点
                    3. 需要优化的地方
                    4. 优化建议
                    
                    各项分析标准的完成度和优点、改善点的内容必须保持一致。
                    另外，在分析志望動機时，如果有明确的企业名称，请在分析中考虑公司特点和与公司的关联度以及志望度。从这家公司的人事角度进行分析，并给出相应的优化建议。
                    如果没有明确的企业名称，就不需要考虑企业特点和与企业的关联度以及志望度。从行业和岗位的角度进行分析即可。
                    同时，如果有明确的字数要求，请在分析中考虑字数要求，并给出相应的优化建议。例如，如果字数要求较少的情况下，基于在有限的字数内更好地表达自己的观点和经历这一点给出优化建议，不强行建议用户写太多内容。
                    如果没有填写企业名称，则不要评价「为什么选择这家公司」，也不要将缺少企业相关内容作为改善点。
                    



                    用中文回答我。
                    """,
                    text={
                     "format": response_format
                    }
                )            
    
            analysis_result = json.loads(response.output_text)
            if not analysis_result["type_match"]:
                st.warning("⚠️ 选择的 ES 类型与输入内容可能不一致，请确认 ES 类型。")
    
            else:                
                st.write("### 📊 各项分析标准的完成度")
                
                level_progress = {
                    "充分满足": 1.0,
                    "基本满足": 0.75,
                    "部分满足": 0.5,
                    "不足": 0.25
                }
                
                for i, item in enumerate(analysis_result["criteria_evaluation"], 1):
                    st.markdown(
                        f"<div style='font-size: 20px; font-weight: bold;'>{i}. {item['criterion']}</div>",
                        unsafe_allow_html=True
                    )                  
                    level = item["level"]
                    progress = level_progress.get(level, 0)
                    st.write(f"达成程度：{level}")
                    st.progress(progress)
                    st.write(f"评价：{item['comment']}")

                st.write("### ✅ 优点")
                for item in analysis_result["strengths"]:
                    st.write(f"- {item}")
                
                st.write("### ⚠️ 需要优化的地方")
                for item in analysis_result["weaknesses"]:
                    st.write(f"- {item}")
                
                st.write("### 💡 优化建议")
                for item in analysis_result["suggestions"]:
                    st.write(f"- {item}")

        except Exception as e:
            st.error(f"发生错误：{e}")
            st.subheader("以下显示测试用文本：ES分析結果")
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

       
