import re
import streamlit as st

st.set_page_config(page_title='기부의 새로운 풍경', page_icon='🌱', layout='centered')
st.markdown('''<style>
.block-container{max-width:850px;padding-top:2rem}
.prompt-box{background:#f3f5f7;border-radius:12px;padding:20px 22px;line-height:1.95;margin:12px 0 20px}
.blank{display:inline-block;background:white;border:1px solid #aab4bf;border-radius:5px;padding:0px 15px;font-weight:700}
.small-note{color:#64748b;font-size:.9rem}
</style>''',unsafe_allow_html=True)

MODEL_VIEW='기부는 어렵고 거창한 일이라는 인식에서 벗어나, 우리도 일상생활에서 기부에 적극적으로 참여해야 한다.'
ELEMENTS={
 '세계 기부 지수에 대한 그래프':{
  'model':'표현 요소는 세계 기부 지수에 대한 그래프이고, 그 역할은 여러 국가의 세계 기부 지수와 순위를 막대그래프로 시각적으로 제시하는 것이다. 효과는 국가별 기부 지수의 차이를 한눈에 비교하고 우리나라의 상대적으로 낮은 세계 기부 지수 순위를 강조하는 것이다.',
  'roles':['여러 국가의 세계 기부 지수와 순위를 시각적으로 제시함','국가별 세계 기부 지수와 순위를 막대그래프로 비교하여 나타냄'],
  'effects':['국가별 기부 지수의 차이를 한눈에 비교할 수 있음','우리나라의 세계 기부 지수 순위가 상대적으로 낮음을 강조함'],
  'reject':['기부 지수를 막대로 나타냄 (표현 방식 불충분)','우리나라의 기부 수준을 한눈에 파악할 수 있음 (국가 간 비교·순위 누락)','우리나라의 기부 참여율이 낮음을 강조함 (다른 그래프의 내용)']},
 '기부 참여율과 기부 의향에 대한 그래프':{
  'model':'표현 요소는 기부 참여율과 기부 의향에 대한 그래프이고, 그 역할은 연도별 기부 참여율과 기부 의향의 변화를 꺾은선그래프로 시각적으로 제시하는 것이다. 효과는 변화 추이를 쉽게 파악하고 기부 참여율의 감소를 강조하는 것이다.',
  'roles':['연도별 기부 참여율과 기부 의향의 변화를 시각적으로 제시함','기부 참여율과 기부 의향의 변화 추이를 꺾은선그래프로 나타냄'],
  'effects':['기부 참여율과 기부 의향의 변화 추이를 한눈에 파악할 수 있음','우리나라의 기부 참여율이 낮거나 감소하는 사실을 강조함'],
  'reject':['기부 참여율을 선으로 나타냄 (표현 방식 불충분)','국가별 기부 지수 순위를 비교할 수 있음 (다른 그래프의 내용)']},
 '그림':{
  'model':'표현 요소는 그림이고, 그 역할은 온라인 플랫폼에서 노인에게 소화기를 기부하기 위한 모금이 이루어지는 모습을 시각적으로 제시하는 것이다. 효과는 온라인 기부가 이루어지는 모습을 독자가 직관적이고 생생하게 이해하도록 돕는 것이다.',
  'roles':['온라인 소화기 기부 모금의 모습을 그림으로 제시함','온라인 플랫폼을 통한 기부 모금 장면을 시각적으로 나타냄'],
  'effects':['온라인 기부가 이루어지는 모습을 직관적으로 이해할 수 있음','온라인 기부의 모습을 생생하게 전달함','온라인 기부가 이루어지는 상황을 쉽게 파악할 수 있음'],
  'reject':['기부 사례를 보여 줌 (제시 내용과 방식이 모호함)','실제 사례를 통해 이해할 수 있음 (그림 고유의 효과가 아님)','기부 참여를 독려함 (그림의 직접적 효과로 보기 어려움)']},
 '문자 언어':{
  'model':'표현 요소는 문자 언어이고, 그 역할은 우리나라의 기부 실태와 기부 참여율이 낮은 이유, 기부 참여를 높이기 위한 방안 및 기부의 의미를 자세하게 설명하는 것이다. 효과는 독자가 기부 문화의 현황과 문제점, 개선 방안을 구체적이고 논리적으로 이해하도록 돕는 것이다.',
  'roles':['기부 실태와 기부 참여율이 낮은 이유를 자세하게 설명함','기부 참여를 높이기 위한 방법과 기부의 의미를 구체적으로 설명함','기부 문화의 문제점과 개선 방안을 상세하게 서술함'],
  'effects':['기부 문화의 현황과 문제점을 구체적으로 이해할 수 있음','기부 참여율이 낮은 이유와 개선 방안을 논리적으로 이해할 수 있음','기부의 의미와 필요성을 구체적이고 논리적으로 이해할 수 있음'],
  'reject':['기부에 대해 설명함 (설명 대상이 모호함)','글로 내용을 전달함 (제시 내용이 모호함)','사례를 보여 줌 (내용과 방식이 모호함)']}
}

def norm(t):
    return re.sub(r'\s+','',t.lower().replace('’',"'").replace('‘',"'"))

def has(t,*patterns):
    return any(re.search(p,t) for p in patterns)

def split_sections(answer):
    # 번호가 있으면 해당 문항을 우선 분리하고, 없으면 전체 답안에서 판단한다.
    matches=list(re.finditer(r'(?m)(?:^|\n)\s*(?:조건\s*)?([123])[.)번:]\s*',answer))
    if len(matches)>=2:
        parts={}
        for i,m in enumerate(matches):
            parts[int(m.group(1))]=answer[m.end():matches[i+1].start() if i+1<len(matches) else len(answer)]
        return [parts.get(i,answer if i not in parts else '') for i in (1,2,3)]
    return [answer]*3

def item(score, feedback, review=False):
    return {'score':int(score),'feedback':feedback,'review':review}

def grade_a(t):
    n=norm(t)
    if has(n,r'필요성.*(?:못느끼|느끼지|없)',r'방법.*(?:모르|몰라)') and not has(n,r'관심|무관심'):
        return item(0,'ⓐ는 기부의 필요성이나 방법이 아니라 기부에 대한 관심 부족을 나타내야 해요.')
    if has(n,r'기부.{0,8}(?:관심.{0,6}(?:없|부족|적|낮|없어)|무관심)',r'기부.{0,8}(?:흥미|관심).{0,5}(?:없|부족)',r'기부에무관심'):
        return item(1,'기부에 대한 관심 부족을 정확히 나타냈어요.')
    return item(0,'ⓐ에는 ‘기부에 관심이 없어서’ 또는 같은 의미의 표현이 필요해요.',bool(n))

def grade_b(t):
    n=norm(t)
    # 단일 방법(소액 기부/크라우드 펀딩)만 제시하면 불인정
    if has(n,r'^(?:ⓑ|b)?(?:소액기부|크라우드펀딩)(?:방식|활성화|확대|늘리기)?$'):
        return item(0,'특정 방법 하나만 제시해서는 부족해요. 경제적 부담을 줄이는 다양한 방법의 확대가 필요해요.')
    money=has(n,r'경제적.{0,7}부담.{0,6}(?:없|적|낮|줄|덜|완화)',r'부담.{0,6}(?:없|적|낮|줄|덜|완화)',r'(?:적은|작은|소액|저렴한|많지않은|돈이많이들지않|비용이들지않|비용없이|돈없이|무료|경제적여유가없어도).{0,9}(?:돈|금액|비용|기부|참여|방법|방식)?',r'비용.{0,6}(?:적|낮|줄|없이|없)')
    variety=has(n,r'(?:다양|여러|여러가지|다채로운|여러형태).{0,14}(?:방법|방식|수단|기회|기부)',r'(?:방법|방식|수단).{0,6}(?:확대|늘|확충|마련|개발|제공|다양화)',r'(?:기부|참여).{0,7}(?:방법|방식).{0,7}(?:확대|늘|마련)')
    if money and variety:
        return item(1,'경제적 부담을 줄이면서 기부 방법을 다양하게 확대한다는 의미가 드러나요.')
    return item(0,'ⓑ에는 경제적 부담 완화와 다양한 기부 방법 확대가 함께 드러나야 해요.',bool(n))

def grade_view(t):
    n=norm(t)
    # 합의한 2점 인정 문장: 서술형이어도 인정
    if has(n,r'기부는.{0,12}(?:어렵|거창|특별).{0,28}(?:아니|않|벗어나).{0,24}(?:일상|생활속).{0,16}(?:쉽|즐겁|실천|참여)',r'기부는.{0,10}(?:어렵|거창).{0,8}(?:아니|않).{0,25}(?:일상|생활속).{0,15}(?:쉽|즐겁|실천)'):
        if not has(n,r'방법을(?:제시|마련|개발|확대)해야'):
            return [item(1,'기부가 어렵고 거창한 일이라는 인식에서 벗어나야 한다는 관점이 드러나요.'),item(1,'합의된 인정 기준에 따라 일상에서 쉽게 실천할 수 있다는 관점도 참여 촉구로 인정해요.')]
    awareness=has(n,r'(?:기부|기부에대한인식).{0,24}(?:어렵|거창|특별).{0,20}(?:아니|않|벗어나|바꾸|개선|탈피)',r'(?:어렵|거창|특별).{0,20}(?:인식|생각).{0,15}(?:벗어나|바꾸|개선|버려|않)',r'기부.{0,12}(?:쉽|가볍|즐겁|일상적|자연스럽|부담없)')
    action=has(n,r'(?:우리|독자|사람|모두|누구나|자신).{0,20}(?:기부|참여).{0,12}(?:해야|하자|실천|참여|권장|독려|적극)',r'(?:일상|생활속).{0,18}(?:기부|참여).{0,12}(?:해야|하자|실천|참여|권장|독려)',r'기부.{0,10}(?:적극적|즐겁게|가볍게).{0,10}(?:참여|실천)',r'(?:기부에참여|기부를실천)(?:해야|하자|해보자|할필요)')
    if has(n,r'(?:방법|방식).{0,5}(?:제시|마련|개발|확대)해야') and not has(n,r'(?:우리|독자|모두).{0,16}(?:참여|실천)'):
        action=False
    return [item(awareness,'기부에 대한 기존 인식에서 벗어나야 한다는 점이 드러나요.' if awareness else '기부가 어렵고 거창한 일이라는 인식에서 벗어나야 한다는 점을 밝혀 주세요.',bool(n) and not awareness),item(action,'일상생활에서 기부에 참여하자는 관점이 드러나요.' if action else '기부 방법을 마련하자는 주장과 실제 기부 참여를 촉구하는 주장은 구분해야 해요.',bool(n) and not action)]

def choose_element(t):
    n=norm(t)
    if has(n,r'문자언어|글자|문장|텍스트'):
        return '문자 언어'
    if has(n,r'그림|삽화|이미지|일러스트'):
        return '그림'
    if has(n,r'세계기부지수|국가별기부|나라별기부|기부지수순위|막대그래프'):
        return '세계 기부 지수에 대한 그래프'
    if has(n,r'기부의향|기부참여율|기부경험|연도별기부|꺾은선그래프'):
        return '기부 참여율과 기부 의향에 대한 그래프'
    return None

def grade_element(t):
    n=norm(t)
    selected=choose_element(t)
    if selected is None:
        return None,[item(0,'어떤 표현 요소인지 명확히 제시해 주세요.',bool(n)),item(0,'선택한 표현 요소가 무엇을 어떤 방식으로 제시하는지 서술해 주세요.',bool(n)),item(0,'선택한 표현 요소가 독자에게 주는 효과를 서술해 주세요.',bool(n))]
    # 그래프 명칭은 다루는 내용 중심이어야 함. 그래프 형태 단독 명칭은 검토 표시.
    if selected in list(ELEMENTS)[:2]:
        name_ok=has(n,r'그래프') and (has(n,r'세계기부지수|국가별기부|나라별기부|기부지수순위|기부의향|기부참여율|기부경험|연도별기부') or has(n,r'막대그래프|꺾은선그래프'))
        visual=has(n,r'시각적|시각화|한눈에보이도록|눈으로볼수있도록|막대그래프로|꺾은선그래프로')
        if selected.startswith('세계'):
            content=has(n,r'(?:국가|나라|세계).{0,18}(?:기부지수|기부순위|순위)',r'기부지수.{0,12}(?:국가|나라|순위|비교)')
            effect=has(n,r'(?:국가|나라).{0,14}(?:비교|차이|순위)',r'(?:우리나라|한국).{0,16}(?:순위|상대적|다른나라|국가별)',r'(?:기부지수|기부순위).{0,15}(?:비교|차이|낮|순위)') and has(n,r'비교|한눈에|쉽게|강조|드러|파악|알수|확인|인식')
            wrong=has(n,r'기부참여율.{0,9}(?:낮|감소|줄어)') and not effect
        else:
            content=has(n,r'(?:기부참여율|기부경험|기부의향).{0,23}(?:변화|추이|연도|시기|증감)',r'(?:연도|시간|기간).{0,18}(?:기부참여율|기부경험|기부의향)')
            effect=has(n,r'(?:기부참여율|기부의향|기부경험).{0,20}(?:변화|추이|감소|낮|줄어|하락)',r'(?:변화|추이|감소).{0,14}(?:기부참여율|기부의향)') and has(n,r'한눈에|쉽게|강조|드러|파악|알수|확인|인식|보여')
            wrong=has(n,r'세계기부지수.{0,12}순위') and not effect
        role=bool(content and visual)
        effect=bool(effect and not wrong)
        role_feedback='제시 내용과 시각적 제시 방식이 모두 드러나요.' if role else '역할에는 무엇을 제시하는지와 ‘시각적으로 제시함’ 또는 ‘막대그래프로/꺾은선그래프로 제시함’이 함께 필요해요. ‘막대로/선으로 나타냄’만으로는 부족해요.'
    elif selected=='그림':
        name_ok=True
        content=has(n,r'(?:온라인|플랫폼|크라우드펀딩|소화기|노인|어르신).{0,25}(?:기부|모금|펀딩|소화기)',r'(?:기부|모금).{0,20}(?:온라인|플랫폼|소화기|노인|어르신)')
        manner=has(n,r'시각적|그림으로|삽화로|화면으로|그려|그림을통해|모습을보여|장면을보여')
        role=bool(content and manner)
        effect=has(n,r'직관적|생생|쉽게파악|한눈에|시각적.{0,8}이해') and has(n,r'온라인|기부|모금|펀딩|소화기|과정|상황|모습')
        if has(n,r'실제사례를통해이해') and not has(n,r'직관적|생생|시각적|한눈에'):
            effect=False
        role_feedback='그림이 제시하는 내용과 시각적 방식이 모두 드러나요.' if role else '온라인 기부 모금의 구체적인 모습을 그림이나 시각적 방식으로 제시한다는 점을 밝혀 주세요.'
    else:
        name_ok=True
        content=has(n,r'기부실태|기부참여율|기부의향|기부문화|기부의미|기부필요성|기부방법|기부방식|기부단체|기부하지않는이유|기부참여가낮은이유|기부참여를높')
        manner=has(n,r'자세히|자세하게|상세히|상세하게|구체적|논리적.{0,5}설명|정보.{0,6}설명|사례.{0,7}설명|설명을통해')
        role=bool(content and manner and has(n,r'설명|서술|전달|제시|풀어'))
        effect=has(n,r'구체적|논리적') and has(n,r'이해|파악|알수') and has(n,r'기부|문제|현황|원인|방안|의미|필요성')
        role_feedback='기부 관련 구체적 내용과 자세하게 설명하는 방식이 모두 드러나요.' if role else '기부 실태·원인·방안·의미 중 구체적인 내용을 ‘자세하게/구체적으로 설명함’과 연결해 주세요.'
    name_review=selected in list(ELEMENTS)[:2] and has(n,r'막대그래프|꺾은선그래프') and not has(n,r'세계기부지수|국가별기부|나라별기부|기부의향|기부참여율|기부경험|연도별기부')
    results=[item(name_ok,f'선택한 표현 요소: {selected}' if name_ok else '표현 요소의 명칭을 명확히 밝혀 주세요.',name_review),item(role,role_feedback,bool(n) and not role),item(effect,'선택한 표현 요소의 효과가 적절하게 드러나요.' if effect else '효과는 선택한 표현 요소 자체가 독자의 이해에 주는 영향을 구체적으로 써야 해요.',bool(n) and not effect)]
    return selected,results

def grade(answer):
    p1,p2,p3=split_sections(answer)
    # 조건1이 번호로 구분되어 있다면 그 범위 안에서 ⓐ, ⓑ를 우선 추출
    a,b=p1,p1
    ma=re.search(r'(?:ⓐ|\ba\s*[):.=]|ㄱ\s*[):.=])\s*(.*?)(?=(?:ⓑ|\bb\s*[):.=]|ㄴ\s*[):.=])|$)',p1,re.I|re.S)
    mb=re.search(r'(?:ⓑ|\bb\s*[):.=]|ㄴ\s*[):.=])\s*(.*)',p1,re.I|re.S)
    if ma:a=ma.group(1)
    if mb:b=mb.group(1)
    r1=[grade_a(a),grade_b(b)]
    r2=grade_view(p2)
    selected,r3=grade_element(p3)
    return [r1,r2,r3],selected

def show_table(rows):
    st.table(rows)

def feedback_group(title,labels,results):
    subtotal=sum(r['score'] for r in results)
    st.markdown(f'#### {title}　{subtotal} / {len(results)}점')
    for label,r in zip(labels,results):
        symbol='✅' if r['score'] else '🔸'
        st.markdown(f'**{symbol} {label} — {r["score"]} / 1점**')
        st.caption(r['feedback'])
    if any(r['review'] for r in results):
        st.info('일부 표현은 자동 판정에 한계가 있어 교사의 확인이 필요할 수 있어요.')

st.markdown('<h1 style="text-align:center">🌱 기부의 새로운 풍경 💌</h1>',unsafe_allow_html=True)
st.write('**[서답형 1] (서술형)** 위 복합양식 자료에 담긴 관점과 표현 방법을 〈조건〉에 맞게 서술하시오. **[7점, 부분 점수 있음.]**')
st.markdown('''<div class="prompt-box"><b>〈보기〉</b><br>
<b>▶ 우리나라의 기부 실태</b><br>
① 2023년 세계 기부 지수에서 우리나라는 조사 대상 142개국 중 79위임.<br>
② 우리나라의 기부 참여율은 2013년 34.6%에서 2023년 23.7%로 감소함.<br>
<b>▶ 기부 참여율이 낮은 이유</b><br>
① 경제적 여유가 없어서<br>
② <span class="blank">ⓐ</span><br>
③ 기부 단체에 대한 불신<br>
<b>▶ 기부 참여율을 높이기 위한 방안</b><br>
① 의미와 재미를 찾을 수 있는 기부 방식 확대<br>
② <span class="blank">ⓑ</span><br>
③ 기부자와 신뢰를 쌓는 기부 단체의 변화<br>
<b>▶ 기부의 의미</b><br>
- 기부에 참여하여 기쁨을 느끼고, 다른 사람에게 도움을 주며, 더 나아가 좋은 사회를 만들어 가는 데 이바지할 수 있음. 이러한 변화는 결국 우리 자신에게 돌아옴.
</div>''',unsafe_allow_html=True)
st.markdown('''<div class="prompt-box"><b>〈조건〉</b><br>
1. 자료의 주요 내용을 정리한 〈보기〉에서 ⓐ, ⓑ에 들어갈 적절한 말을 찾아 서술할 것. (각 1점, 총 2점)<br>
2. 이 자료에 내재된 ‘기부’에 대한 필자의 관점을 서술할 것. (2점)<br>
3. 이 자료에 사용된 복합양식 표현 요소를 한 가지 제시하고, 해당 표현 요소의 역할과 효과를 서술할 것. (3점)
</div>''',unsafe_allow_html=True)
st.caption('답안을 하나의 입력창에 작성하되, 조건 1·2·3을 번호로 구분하고 조건 1에는 ⓐ·ⓑ를 표시해 주세요.')
if 'answer' not in st.session_state:st.session_state.answer=''
if 'submitted' not in st.session_state:st.session_state.submitted=False
answer=st.text_area('나의 답안',key='answer',height=220,placeholder='')
if st.button('답안 제출 및 채점',type='primary',use_container_width=True):
    if not answer.strip():st.warning('답안을 작성한 뒤 제출해 주세요.')
    else:st.session_state.submitted=True
if st.session_state.submitted and answer.strip():
    groups,selected=grade(answer)
    total=sum(x['score'] for group in groups for x in group)
    st.divider()
    st.subheader(f'채점 결과　{total} / 7점')
    feedback_group('조건 1. 〈보기〉의 빈칸 채우기',['ⓐ 기부 참여율이 낮은 이유','ⓑ 기부 참여율을 높이는 방안'],groups[0])
    st.divider()
    feedback_group('조건 2. 필자의 관점',['기부에 대한 인식 개선','일상 속 기부 참여 촉구'],groups[1])
    st.divider()
    feedback_group('조건 3. 복합양식 표현 요소의 역할과 효과',['표현 요소 제시','표현 요소의 역할','표현 요소의 효과'],groups[2])
    st.caption('이 점수는 규칙 기반 자동 채점의 예상 결과입니다. 의미가 비슷하지만 표현이 다른 답안, 복수 요소가 섞인 답안 등은 교사의 최종 확인이 필요합니다.')
    st.divider()
    tab1,tab2=st.tabs(['모범답안 · 인정 답안','채점 기준'])
    with tab1:
        st.markdown('### 조건 1. 〈보기〉의 빈칸 채우기 (2점)')
        st.info('ⓐ는 ‘기부에 관심이 없어서’이고, ⓑ는 ‘경제적 부담 없이 기부할 수 있는 다양한 방법 확대’이다.')
        show_table([{'항목':'ⓐ','인정 답안':'기부에 대한 관심 부족 / 기부에 대한 무관심 / 기부에 관심이 없어서'}, {'항목':'ⓑ','인정 답안':'적은 비용으로 기부할 수 있는 다양한 방법 확대 / 경제적 여유가 없어도 참여할 수 있는 여러 기부 방식 마련 / 돈이 많이 들지 않는 다양한 기부 방법 확대'}])
        st.markdown('### 조건 2. 필자의 관점 (2점)')
        st.info(MODEL_VIEW)
        show_table([{'평가 요소':'인식 개선','인정 답안':'기부는 어렵거나 특별한 일이 아니라는 인식 / 기부는 일상에서 쉽고 즐겁게 실천할 수 있는 일이라는 인식'}, {'평가 요소':'참여 촉구','인정 답안':'일상생활에서 기부에 적극적으로 참여해야 함 / 일상에서 가볍고 즐겁게 기부를 실천하자'}])
        st.caption('특별 인정: “기부는 어렵고 거창한 일이 아니라 일상에서 쉽고 즐겁게 실천할 수 있는 일이다.”는 합의된 기준에 따라 2점으로 인정합니다.')
        st.markdown('### 조건 3. 복합양식 표현 요소의 역할과 효과 (3점)')
        for name,details in ELEMENTS.items():
            with st.expander(name,expanded=(name==selected)):
                st.markdown('**모범답안**')
                st.info(details['model'])
                st.markdown('**인정 답안 — 역할**')
                for x in details['roles']:st.write('• '+x)
                st.markdown('**인정 답안 — 효과**')
                for x in details['effects']:st.write('• '+x)
    with tab2:
        st.markdown('### 조건 1. 〈보기〉의 빈칸 채우기 (2점)')
        show_table([{'평가 요소':'ⓐ 기부 참여율이 낮은 이유','배점':'1점','인정 기준':'기부에 대한 관심 부족 또는 무관심'}, {'평가 요소':'ⓑ 기부 참여율을 높이는 방안','배점':'1점','인정 기준':'경제적 부담 완화 + 다양한 기부 방법 확대'}])
        st.markdown('**불인정 사례**')
        show_table([{'항목':'ⓐ','불인정 답안':'기부할 필요성을 느끼지 못해서 / 기부 방법을 몰라서'}, {'항목':'ⓑ','불인정 답안':'소액 기부 방식 확대 / 크라우드 펀딩 활성화 / 기부 참여 기회 확대'}])
        st.markdown('### 조건 2. 필자의 관점 (2점)')
        show_table([{'평가 요소':'기부에 대한 인식 개선','배점':'1점','인정 기준':'어렵고 거창한 일이라는 인식에서 벗어나야 함'}, {'평가 요소':'일상 속 기부 참여 촉구','배점':'1점','인정 기준':'독자가 일상에서 기부에 실제로 참여하도록 권유·독려함'}])
        show_table([{'답안 예시':'기부는 어렵고 거창한 일이 아니라 일상에서 쉽고 즐겁게 실천할 수 있는 일이다.','점수':'2점','이유':'별도 합의한 2점 인정 사례'}, {'답안 예시':'기부가 특별하거나 어려운 행동이라고 생각하지 않도록 일상에서 자연스럽게 기부할 수 있는 방법을 제시해야 한다.','점수':'1점','이유':'인식 개선만 인정, 참여 촉구 아님'}, {'답안 예시':'기부 단체는 다양한 기부 방법을 마련해야 한다.','점수':'0점','이유':'방법 마련만 제시'}])
        st.markdown('### 조건 3. 복합양식 표현 요소의 역할과 효과 (3점)')
        show_table([{'평가 요소':'표현 요소','배점':'1점','인정 기준':'내용을 특정한 그래프 명칭, 그림 또는 문자 언어'}, {'평가 요소':'역할','배점':'1점','인정 기준':'무엇을 + 어떤 방식으로 제시하는지 모두 서술'}, {'평가 요소':'효과','배점':'1점','인정 기준':'선택한 표현 요소가 독자의 이해에 주는 효과를 적절히 서술'}])
        st.caption('그래프 역할: 정확한 내용과 함께 “시각적으로 제시함” 또는 “막대그래프로/꺾은선그래프로 제시함”을 인정합니다. “막대로/선으로 나타냄”만으로는 인정하지 않습니다.')
        for name,details in ELEMENTS.items():
            with st.expander(f'{name} — 인정·불인정 세부 기준'):
                st.markdown('**역할 인정**')
                for x in details['roles']:st.write('• '+x)
                st.markdown('**효과 인정**')
                for x in details['effects']:st.write('• '+x)
                st.markdown('**불인정 사례**')
                for x in details['reject']:st.write('• '+x)
        st.warning('역할과 효과는 동일한 표현 요소를 기준으로 판단합니다. 서로 다른 그래프의 특성을 섞으면 해당 부분은 인정하지 않습니다. 자동 채점은 교사의 최종 판정을 대신하지 않습니다.')
    st.divider()
left,right=st.columns([5,1.4],vertical_alignment='center')
with left:st.caption('답안을 초기화하고 처음부터 다시 풀고 싶다면 다음의 버튼을 누르세요.')
with right:
    if st.button('처음부터 다시 풀기',use_container_width=True):
        st.session_state.answer=''
        st.session_state.submitted=False
        st.rerun()
