import re
import html
import streamlit as st

st.set_page_config(page_title='기부의 새로운 풍경 | 서답형 연습', page_icon='📝', layout='centered')

st.markdown('''<style>
.block-container {max-width: 850px; padding-top: 2rem;}
.paper-box {background:#f3f4f6;border:1px solid #d8dce2;border-radius:9px;padding:19px 22px;margin:14px 0 20px;line-height:1.85;color:#202733;}
.paper-box .box-title{text-align:center;font-weight:700;margin-bottom:12px;}
.paper-box .section{margin-top:10px;font-weight:650;}
.paper-box .line{margin:2px 0;}
.blank-box{display:inline-flex;align-items:center;justify-content:center;vertical-align:middle;width:220px;height:32px;border:1px solid #8c96a5;border-radius:3px;background:#fff;margin-left:5px;}
.reset-help{font-size:.78rem;color:#64748b;text-align:right;line-height:1.5;}
.center-title{text-align:center;font-size:2.05rem;font-weight:800;letter-spacing:-.035em;margin:4px 0 24px;}
.note-text{font-size:.88rem;color:#475569;line-height:1.7;}
div[data-testid="stButton"] button[kind="secondary"]{font-size:.8rem;}
</style>''', unsafe_allow_html=True)

# 각 조건은 하나의 답안에서 문장 단위로 분리하여 평가합니다.
# 가능한 한 조건 번호를 붙여 쓰면 더 정확히 구분됩니다.

def normalize(s):
    return re.sub(r'\s+', '', s.lower())

def has(s, *terms):
    t = normalize(s)
    return any(normalize(x) in t for x in terms)

def both(s, a, b):
    return has(s, *a) and has(s, *b)

def sentences(s):
    s = re.sub(r'(?m)^\s*(?:[①②③]|[123][.)]|조건\s*[123]\s*[:.)])\s*', '。', s)
    return [x.strip() for x in re.split(r'[\n。.!?]+|(?<=다)\s+(?=[가-힣])', s) if x.strip()]

def sections(answer):
    # 번호 표기가 있으면 각 번호의 내용을 최우선으로 사용합니다.
    found = list(re.finditer(r'(?m)(?:^|\n)\s*(?:([123])[.)]|([①②③])|조건\s*([123])\s*[:.)])\s*', answer))
    if len(found) >= 2:
        result = {}
        nums = {'①':'1','②':'2','③':'3'}
        for i, m in enumerate(found):
            k = m.group(1) or nums.get(m.group(2)) or m.group(3)
            result[k] = answer[m.end():found[i+1].start() if i+1 < len(found) else len(answer)].strip()
        return result
    # 번호 없이 작성했을 때는 내용과 표현 요소를 기준으로 문장을 배정합니다.
    parts = sentences(answer)
    grouped = {'1':[], '2':[], '3':[]}
    for p in parts:
        if has(p,'막대그래프','막대 그래프','꺾은선','꺽은선','선그래프','선 그래프','그림','삽화','사진','이미지','문자언어','문자 언어','텍스트','도표','표현 요소'):
            grouped['3'].append(p)
        elif has(p,'ⓐ','ⓑ','기부에 관심','기부에 무관심','기부에 대한 관심','경제적 부담','돈이 들지','돈을 들이지','비용 부담','부담 없이','부담없는','적은 비용','저비용'):
            grouped['1'].append(p)
        else:
            grouped['2'].append(p)
    return {k:' '.join(v) for k,v in grouped.items()}


def grade(answer):
    chunks = sections(answer)
    a1, a2, a3 = chunks.get('1',''),chunks.get('2',''),chunks.get('3','')
    # 조건 1: 구체적 방법만 적은 답안은 포괄적 개선 방안으로 인정하지 않음.
    a_ok = has(a1,'기부에 관심이 없','기부에 관심 없','기부에 대한 무관심','기부에 무관심','기부에 관심을 갖지','기부에 흥미가 없','기부에 관심이 부족','기부에 대한 관심 부족','기부에 관심 부족')
    b_ok = both(a1, ('기부','참여'), ('경제적 부담 없이','경제적 부담을 줄','경제적 부담을 낮','금전적 부담 없이','금전적 부담을 줄','비용 부담 없이','비용 부담을 줄','돈을 들이지 않고','돈이 들지 않','큰돈을 들이지 않','큰돈 없이','적은 비용으로','적은 돈으로','돈을 많이 쓰지 않','비용이 적게 드')) and has(a1,'방법','방식','형태','수단','기회','다양','확대','늘리','마련','제공','활성화','참여','실천')
    if has(a1,'소액 기부','소액기부','크라우드펀딩','크라우드 펀딩') and not has(a1,'다양한','여러','경제적 부담','금전적 부담','비용 부담','적은 비용','큰돈을 들이지'):
        b_ok = False
    if has(a1,'기부할 필요성을 느끼지','기부의 필요성을 느끼지','기부 방법을 몰라') and not a_ok:
        a_ok = False

    # 조건 2: 기부 인식의 변화와 일상적 참여 독려를 각각 평가.
    misconception = has(a2,'어렵고','거창','특별한','특별하','부담스러운','부담스럽','대단한','큰일','힘든','어려운')
    accessible = has(a2,'쉽게','쉬운','쉽고','가볍게','가벼운','일상','생활 속','생활속','누구나','즐겁게','즐거운','자연스럽게','친근','어렵지 않','거창하지 않','특별하지 않')
    v1 = (misconception and accessible) or has(a2,'기부에 대한 인식을 바','기부에 대한 편견을 바','기부는 어렵지 않','기부는 거창하지 않','기부는 특별하지 않')
    action = has(a2,'기부에 참여','기부를 실천','기부를 하자','기부해야','기부하자','기부할 수 있','기부를 생활화','기부하는 문화','기부를 해 보','기부를 해보','기부를 시작','기부에 동참')
    daily = has(a2,'일상','생활 속','생활속','가볍게','즐겁게','쉽게','누구나','자연스럽게','가까이')
    v2 = action and daily
    # '방법을 제시/마련해야 한다'만으로는 참여 독려 점수를 주지 않음.
    if has(a2,'방법을 제시해야','방법을 마련해야','방법을 제공해야','방식을 확대해야') and not has(a2,'기부에 참여','기부를 실천','기부하자','기부를 하자','기부를 해 보','기부를 해보'):
        v2 = False
    # 사용자 확정 인정 사례: '기부는 ... 일상에서 쉽고 즐겁게 실천할 수 있는 일이다.'
    if has(a2,'기부는') and has(a2,'일상','생활 속','생활속') and has(a2,'실천할 수 있','참여할 수 있') and has(a2,'쉽고','쉽게','즐겁게'):
        v1, v2 = True, True

    # 조건 3: 선택한 표현 요소에 맞는 역할과 효과를 각각 채점.
    candidates = [
        ('막대그래프', ('막대그래프','막대 그래프','막대 도표'), ('국가','나라','세계','국별','국가별','순위','지수','79위'), ('비교','차이','상대적','순위','낮은 순위','낮은 위치','한눈에','우리나라가 낮','한국이 낮')),
        ('꺾은선그래프', ('꺾은선그래프','꺾은선 그래프','꺽은선그래프','꺾은선','선그래프','선 그래프'), ('연도','연도별','해마다','시간','2013','2023','추이','변화','참여율','기부 의향'), ('변화','추이','감소','줄어','낮','한눈에','비교','흐름')),
        ('이미지', ('이미지','사진','그림','삽화'), ('온라인','크라우드','모금','소화기','노인','어르신','기부 사례','기부 과정','플랫폼'), ('구체적','실제','직관적','시각적','이해','생생','쉽게 파악','과정')),
        ('문자 언어', ('문자 언어','문자언어','글자','텍스트','문장'), ('기부','원인','이유','방법','의미','필요','설명','정보'), ('이해','설득','알 수','알려','근거','논리','명확','구체적')),
    ]
    selected = None
    for c in candidates:
        if has(a3,*c[1]):
            selected=c
            break
    name_ok = selected is not None
    # 역할과 효과는 가급적 구분된 절에서 판단합니다.
    role_text, effect_text = a3, a3
    split = re.split(r'(?:효과는|효과로는|효과가|효과를|따라서|이를 통해|그 결과|그로 인해)', a3, maxsplit=1)
    if len(split)>1:
        role_text, effect_text=split[0],split[1]
    role_ok = effect_ok = False
    if selected:
        kind=selected[0]
        if kind=='막대그래프':
            role_ok = has(role_text,'나라','국가','세계','국별','순위','지수','79위') and has(role_text,'제시','보여','나타','표현','시각화','정리','비교','드러')
            effect_ok = has(effect_text,'비교','상대','순위','낮은 위치','우리나라가 낮','한국이 낮','우리나라의 낮은','한국의 낮은') and has(effect_text,'국가','나라','세계','순위','지수','79위','비교')
            if has(effect_text,'참여율이 낮','참여율 감소') and not has(effect_text,'국가','나라','순위','지수','79위'):
                effect_ok=False
        elif kind=='꺾은선그래프':
            role_ok = has(role_text,'참여율','참여','의향','연도','시기','기간','시간','2013','2023') and has(role_text,'변화','추이','연도','시기','기간','흐름','보여','나타','제시')
            effect_ok = has(effect_text,'참여율','참여','의향','기부','변화','추이') and has(effect_text,'변화','추이','감소','줄어','낮','흐름','한눈에','비교')
            if has(effect_text,'국가별 순위','세계 기부 지수 순위'):
                effect_ok=False
        elif kind=='이미지':
            role_ok = has(role_text,'온라인','크라우드','모금','소화기','노인','어르신','플랫폼') and has(role_text,'보여','나타','제시','묘사','표현','담','그려')
            effect_ok = has(effect_text,'온라인','크라우드','모금','과정','사례','방식','기부') and has(effect_text,'구체적','실제','직관적','시각적','이해','생생','쉽게','알 수','파악')
            if has(effect_text,'기부에 참여할 수 있다는 인식','기부 참여 인식을 높') and not has(effect_text,'과정','사례','방식'):
                effect_ok=False
        else:
            role_ok = has(role_text,'기부','원인','이유','방법','의미','필요') and has(role_text,'설명','제시','전달','알려','소개','서술','밝혀')
            effect_ok = has(effect_text,'기부','인식','참여','필요','방법') and has(effect_text,'이해','설득','납득','알 수','명확','구체적','생각','공감')
        # 명시적으로 역할/효과가 분리되어 있지 않으면 같은 구절을 중복 평가하지 않도록
        # 역할과 효과를 나타내는 표현이 모두 있어야 함.

    checks = [
        ('ⓐ 기부에 대한 관심 부족',int(a_ok),'기부에 관심이 없어서 또는 기부에 대한 무관심'),
        ('ⓑ 경제적 부담이 적은 기부 방법 확대',int(b_ok),'경제적 부담 없이 기부할 수 있는 다양한 방법 확대'),
        ('필자의 관점: 기부에 대한 인식 변화',int(v1),'기부는 어렵거나 거창한 일이 아니라 일상에서 쉽게 할 수 있는 일임'),
        ('필자의 관점: 일상 속 기부 참여',int(v2),'일상에서 쉽고 즐겁게 기부에 참여하거나 실천하자는 관점'),
        ('복합양식 표현 요소 제시',int(name_ok),'막대그래프, 꺾은선그래프, 이미지, 문자 언어 중 하나'),
        ('선택한 표현 요소의 역할',int(role_ok),f'{selected[0] if selected else "선택한 요소"}의 자료상 역할을 구체적으로 설명'),
        ('선택한 표현 요소의 효과',int(effect_ok),f'{selected[0] if selected else "선택한 요소"}가 독자의 이해에 미치는 효과를 설명'),
    ]
    return {'score':sum(x[1] for x in checks),'checks':checks,'sections':chunks,'element':selected[0] if selected else None}

if 'answer' not in st.session_state: st.session_state.answer=''
if 'result' not in st.session_state: st.session_state.result=None
if 'submitted' not in st.session_state: st.session_state.submitted=False

st.caption('공통국어 · 서답형 작성 연습')
st.markdown('<div class="center-title">🌱 기부의 새로운 풍경 💌</div>',unsafe_allow_html=True)
left,right=st.columns([5.1,1.5],vertical_alignment='center')
with left:
    st.markdown('<div class="reset-help">답안을 초기화하고 처음부터 다시 풀고 싶다면 다음의 버튼을 누르세요.</div>',unsafe_allow_html=True)
with right:
    if st.button('처음부터 다시 풀기',type='tertiary',use_container_width=True):
        st.session_state.answer=''
        st.session_state.result=None
        st.session_state.submitted=False
        st.rerun()

st.write('[서답형 1] (서술형) 위 복합양식 자료에 담긴 관점과 표현 방법을 〈조건〉에 맞게 서술하시오. [7점, 부분 점수 있음.]')

st.markdown('''<div class="paper-box">
<div class="box-title">〈보기〉</div>
<div class="section">▶ 우리나라의 기부 실태</div>
<div class="line">① 2023년 세계 기부 지수에서 우리나라는 조사 대상 142개국 중 79위임.</div>
<div class="line">② 우리나라의 기부 참여율은 2013년 34.6%에서 2023년 23.7%로 감소함.</div>
<div class="section">▶ 기부 참여율이 낮은 이유</div>
<div class="line">① 경제적 여유가 없어서</div>
<div class="line">② <span class="blank-box">ⓐ</span></div>
<div class="line">③ 기부 단체에 대한 불신</div>
<div class="section">▶ 기부 참여율을 높이기 위한 방안</div>
<div class="line">① 의미와 재미를 찾을 수 있는 기부 방식 확대</div>
<div class="line">② <span class="blank-box">ⓑ</span></div>
<div class="line">③ 기부자와 신뢰를 쌓는 기부 단체의 변화</div>
<div class="section">▶ 기부의 의미</div>
<div class="line">- 기부에 참여하여 기쁨을 느끼고, 다른 사람에게 도움을 주며, 더 나아가 좋은 사회를 만들어 가는 데 이바지할 수 있음. 이러한 변화는 결국 우리 자신에게 돌아옴.</div>
</div>''',unsafe_allow_html=True)

st.markdown('''<div class="paper-box">
<div class="box-title">〈조건〉</div>
<div class="line">1. 자료의 주요 내용을 정리한 〈보기〉에서 ⓐ, ⓑ에 들어갈 적절한 말을 찾아 서술할 것. (각 1점, 총 2점)</div>
<div class="line">2. 이 자료에 내재된 ‘기부’에 대한 필자의 관점을 서술할 것. (2점)</div>
<div class="line">3. 이 자료에 사용된 복합양식 표현 요소를 한 가지 제시하고, 해당 표현 요소의 역할과 효과를 서술할 것. (3점)</div>
</div>''',unsafe_allow_html=True)

st.subheader('나의 답안')
st.text_area('답안 작성',key='answer',height=210,label_visibility='collapsed')
if st.button('답안 제출하고 채점하기',type='primary',use_container_width=True,disabled=not st.session_state.answer.strip()):
    st.session_state.result=grade(st.session_state.answer)
    st.session_state.submitted=True

if st.session_state.submitted and st.session_state.result:
    r=st.session_state.result
    st.divider()
    st.subheader('채점 결과')
    st.metric('총점',f'{r["score"]} / 7점')
    st.caption('자동 채점 결과는 참고용입니다. 의미가 맞는데 감점되었다면 교사에게 확인받으세요.')
    st.markdown('#### 조건별 채점 결과')
    import pandas as pd
    feedback_rows=[]
    for title, point, model in r['checks']:
        feedback_rows.append({'평가 요소':title, '점수':f'{point} / 1점', '피드백':'충족' if point else f'보완 필요: {model}'})
    st.dataframe(pd.DataFrame(feedback_rows),hide_index=True,use_container_width=True,
                 column_config={'평가 요소':st.column_config.TextColumn(width='medium'),
                                '점수':st.column_config.TextColumn(width='small'),
                                '피드백':st.column_config.TextColumn(width='large')})
    model_tab,criteria_tab=st.tabs(['모범답안','채점 기준'])
    with model_tab:
        st.markdown('#### 모범답안 예시')
        st.info('ⓐ는 기부에 관심이 없어서이고, ⓑ는 경제적 부담 없이 기부할 수 있는 다양한 방법 확대이다. 필자의 관점은 기부가 어렵고 거창한 일이 아니라 일상에서 쉽고 즐겁게 실천할 수 있는 일이므로 우리도 기부에 참여해야 한다는 것이다. 표현 요소는 꺾은선그래프이고, 그 역할은 연도별 기부 참여율과 기부 의향의 변화를 나타내는 것이다. 효과는 기부 참여율과 기부 의향의 변화 추이를 한눈에 파악하고 기부 참여율이 감소했다는 사실을 강조하는 것이다.')
        st.caption('위 답안은 꺾은선그래프를 선택한 예시입니다. 다른 표현 요소를 선택해도 정확하면 인정합니다.')
        st.markdown('#### 인정 답안 예시')
        accepted_rows=[
            {'평가 요소':'ⓐ 기부에 관심이 없는 이유','인정되는 표현':'기부에 대한 무관심 / 기부에 흥미가 없어서 / 기부에 관심이 부족해서','유의 사항':'기부할 필요성을 느끼지 못해서, 기부 방법을 몰라서는 인정하지 않음'},
            {'평가 요소':'ⓑ 기부 방법의 확대','인정되는 표현':'경제적 부담 없이 기부하는 방법 확대 / 큰돈을 들이지 않고 기부할 수 있는 다양한 방식 마련 / 적은 비용으로 기부할 수 있는 다양한 방법 확대','유의 사항':'소액 기부 확대, 크라우드 펀딩 활성화만으로는 인정하지 않음'},
            {'평가 요소':'필자의 관점: 인식 개선','인정되는 표현':'기부는 거창하거나 어려운 일이 아니라 일상에서 쉽게 실천할 수 있는 일임','유의 사항':'기부의 어려움에 대한 인식 변화가 드러나야 함'},
            {'평가 요소':'필자의 관점: 참여 촉구','인정되는 표현':'일상에서 쉽고 즐겁게 기부에 참여하자는 뜻 / 기부를 생활 속에서 실천할 수 있는 일로 바라보는 관점','유의 사항':'기부 방법을 마련해야 한다는 주장만으로는 인정하지 않음'},
            {'평가 요소':'표현 요소','인정되는 표현':'막대그래프 / 꺾은선그래프 / 이미지(사진·그림) / 문자 언어','유의 사항':'선택한 요소의 역할과 효과가 서로 일치해야 함'},
        ]
        st.dataframe(pd.DataFrame(accepted_rows),hide_index=True,use_container_width=True,
                     column_config={'평가 요소':st.column_config.TextColumn(width='medium'),
                                    '인정되는 표현':st.column_config.TextColumn(width='large'),
                                    '유의 사항':st.column_config.TextColumn(width='large')})
        st.markdown('#### 표현 요소별 모범답안')
        elements=[
            {'표현 요소':'막대그래프','역할':'국가별 세계 기부 지수와 순위를 막대로 나타냄','효과':'여러 나라의 순위를 비교하고 우리나라의 상대적으로 낮은 순위를 강조함'},
            {'표현 요소':'꺾은선그래프','역할':'연도별 기부 참여율과 기부 의향의 변화를 선으로 나타냄','효과':'변화 추이를 한눈에 파악하고 기부 참여율 감소를 강조함'},
            {'표현 요소':'이미지','역할':'온라인 플랫폼을 통한 노인 대상 소화기 기부 모금 사례를 보여 줌','효과':'온라인 기부의 실제 과정과 방식을 구체적으로 이해하게 함'},
            {'표현 요소':'문자 언어','역할':'기부 실태와 원인, 개선 방안, 의미를 설명함','효과':'기부에 대한 인식 변화와 참여 필요성의 근거를 이해하게 함'},
        ]
        st.dataframe(pd.DataFrame(elements),hide_index=True,use_container_width=True,
                     column_config={'표현 요소':st.column_config.TextColumn(width='small'),
                                    '역할':st.column_config.TextColumn(width='large'),
                                    '효과':st.column_config.TextColumn(width='large')})
    with criteria_tab:
        st.markdown('#### 채점 기준표')
        criteria=[
            {'조건':'1. 주요 내용','평가 요소':'ⓐ 기부에 대한 관심 부족','배점':'1점','채점 기준':'기부에 관심이 없다는 의미가 드러나면 인정'},
            {'조건':'1. 주요 내용','평가 요소':'ⓑ 경제적 부담이 적은 다양한 기부 방법 확대','배점':'1점','채점 기준':'경제적 부담 완화와 기부 방법 확대의 의미가 함께 드러나면 인정'},
            {'조건':'2. 필자의 관점','평가 요소':'기부에 대한 인식 개선','배점':'1점','채점 기준':'기부는 어렵고 거창한 일이 아니라 일상에서 쉽게 할 수 있다는 관점'},
            {'조건':'2. 필자의 관점','평가 요소':'일상 속 기부 참여','배점':'1점','채점 기준':'일상에서 쉽고 즐겁게 기부에 참여하거나 실천하자는 관점'},
            {'조건':'3. 표현 방법','평가 요소':'표현 요소 제시','배점':'1점','채점 기준':'자료에 사용된 복합양식 표현 요소 한 가지를 정확히 제시'},
            {'조건':'3. 표현 방법','평가 요소':'표현 요소의 역할','배점':'1점','채점 기준':'선택한 요소가 자료에서 무엇을 나타내는지 설명'},
            {'조건':'3. 표현 방법','평가 요소':'표현 요소의 효과','배점':'1점','채점 기준':'선택한 요소가 독자의 이해에 미치는 효과를 정확히 설명'},
        ]
        st.dataframe(pd.DataFrame(criteria),hide_index=True,use_container_width=True,
                     column_config={'조건':st.column_config.TextColumn(width='small'),
                                    '평가 요소':st.column_config.TextColumn(width='medium'),
                                    '배점':st.column_config.TextColumn(width='small'),
                                    '채점 기준':st.column_config.TextColumn(width='large')})
        st.markdown('#### 채점 시 유의 사항')
        st.write('용어를 그대로 사용하지 않아도 의미가 일치하면 인정합니다. 단, 특정 표현 요소를 선택한 경우에는 그 요소의 고유한 역할과 효과를 정확히 서술해야 합니다.')
        st.write('막대그래프의 효과를 기부 참여율 감소로 설명하거나, 이미지의 효과를 기부 참여 인식 향상으로만 설명한 경우에는 해당 효과 점수를 인정하지 않습니다.')
