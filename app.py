import re
import html
import logging
import streamlit as st

st.set_page_config(page_title='기부의 새로운 풍경', page_icon='🌱', layout='centered')
st.markdown('''<style>
.block-container{max-width:850px;padding-top:2rem}
.worksheet{background:#f2f4f7;border:1px solid #e1e5eb;border-radius:12px;padding:20px 24px;line-height:1.95;color:#242b35}
.blank{display:inline-block;background:white;border:1px solid #b9c2cf;border-radius:4px;min-width:78px;text-align:center;padding:0 12px}
.small-note{color:#64748b;font-size:.9rem}
</style>''',unsafe_allow_html=True)

MODELS={
 '세계 기부 지수에 대한 그래프': '표현 요소는 세계 기부 지수에 대한 그래프이고, 그 역할은 여러 국가의 세계 기부 지수와 순위를 막대그래프로 시각적으로 제시하는 것이다. 효과는 국가별 기부 지수의 차이를 한눈에 비교하고 우리나라의 상대적으로 낮은 세계 기부 지수 순위를 강조하는 것이다.',
 '기부 참여율과 기부 의향에 대한 그래프': '표현 요소는 우리나라의 기부 참여율과 기부 의향에 대한 그래프이고, 그 역할은 연도별 기부 참여율과 기부 의향의 변화를 꺾은선그래프로 시각적으로 제시하는 것이다. 효과는 변화 추이를 쉽게 파악하고 기부 참여율의 감소를 강조하는 것이다.',
 '그림': '표현 요소는 그림이고, 그 역할은 온라인 플랫폼을 통한 크라우드 펀딩의 모습을 시각적으로 제시하는 것이다. 효과는 독자가 온라인 기부 방식을 쉽게 이해하도록 돕는 것이다.',
 '문자 언어': '표현 요소는 문자 언어이고, 그 역할은 우리나라의 기부 실태와 기부 참여율이 낮은 이유, 기부 참여를 높이기 위한 방안 및 기부의 의미를 자세하게 설명하는 것이다. 효과는 독자가 기부 문화의 현황과 문제점, 개선 방안을 논리적으로 이해하도록 돕는 것이다.'
}

ACCEPT={
 '세계 기부 지수에 대한 그래프': [('명칭','세계 기부 지수 그래프 / 국가별 기부 지수 비교 그래프'),('역할','국가별 세계 기부 지수와 순위를 시각적으로 제시함 / 막대그래프로 제시함'),('효과','국가별 기부 지수 차이를 비교함 / 한국의 상대적으로 낮은 세계 기부 지수 순위를 강조함')],
 '기부 참여율과 기부 의향에 대한 그래프': [('명칭','기부 참여율과 기부 의향 그래프 / 연도별 기부 참여율 변화 그래프'),('역할','연도별 기부 참여율과 기부 의향 변화를 시각적으로 제시함 / 꺾은선그래프로 제시함'),('효과','변화 추이를 한눈에 파악함 / 기부 참여율이 낮거나 감소함을 강조함')],
 '그림': [('명칭','그림'),('역할','온라인 플랫폼 기부 또는 크라우드 펀딩의 모습을 시각적으로 제시함'),('효과','온라인 기부 방식을 쉽게 이해할 수 있음 / 크라우드 펀딩 방식에 대한 이해를 도움 / 온라인 기부 방식을 직관적으로 전달함')],
 '문자 언어': [('명칭','문자 언어'),('역할','기부 실태·기부 참여율이 낮은 이유·참여 확대 방안·기부의 의미 네 가지를 모두 요약하여 자세하게/구체적으로/상세하게 설명함'),('효과','기부 현황·문제점·개선 방안 세 가지를 모두 논리적으로/구체적으로 이해하도록 도움')]
}
REJECT={
 '세계 기부 지수에 대한 그래프': [('국가별 지수를 막대로 나타냄','시각적으로 제시함 또는 막대그래프로 제시함이 필요'),('우리나라 기부 수준을 한눈에 파악함','국가 간 비교·상대적 순위가 드러나지 않음'),('기부 참여율이 낮음을 강조함','다른 그래프의 내용')],
 '기부 참여율과 기부 의향에 대한 그래프': [('참여율을 선으로 나타냄','시각적으로 제시함 또는 꺾은선그래프로 제시함이 필요'),('국가별 순위를 비교함','다른 그래프의 내용')],
 '그림': [('온라인 기부를 그림으로 제시함','그림으로 제시함만으로는 불인정. 시각적으로 제시함 필요'),('기부 사례를 보여 줌','온라인 기부의 구체적 내용과 시각적 제시 방식 부족'),('생생하게 전달함 / 상황을 쉽게 파악함','온라인 기부 방식에 대한 이해나 직관적 전달이 드러나지 않음'),('실제 사례를 통해 이해함','그림의 표현 효과가 아닌 사례 제시에 초점')],
 '문자 언어': [('기부 실태와 이유를 자세히 설명함','역할의 네 가지 핵심 내용 중 일부 누락'),('기부에 관해 다양하게 설명함','핵심 내용의 요약이 없음'),('기부 문제점을 쉽게 이해함','효과의 현황·문제점·개선 방안 중 일부 누락'),('네 내용을 모두 전달함','자세하게/구체적으로/상세하게 설명한다는 방식 누락')]
}

def has(t,*words):return any(w in t for w in words)
def all_has(t,groups):return all(has(t,*g) for g in groups)
def compact(s):return re.sub(r'\s+','',s.lower())
def split_answers(raw):
    # Explicit condition numbering takes priority; do not mistake ①② in answer for condition markers.
    pat=re.compile(r'(?m)(?:^|\n)\s*(?:조건\s*)?([123])\s*[.)．:：]\s*')
    matches=list(pat.finditer(raw))
    if len(matches)>=2:
        out={}
        for i,m in enumerate(matches):
            out[int(m.group(1))]=raw[m.end():matches[i+1].start() if i+1<len(matches) else len(raw)].strip()
        return [out.get(i,'') for i in (1,2,3)],False
    # Other accepted numbering formats.
    pat2=re.compile(r'(?m)(?:^|\n)\s*(?:조건\s*)?([123])\s*번\s*[:：.)]?\s*')
    matches=list(pat2.finditer(raw))
    if len(matches)>=2:
        out={}
        for i,m in enumerate(matches):out[int(m.group(1))]=raw[m.end():matches[i+1].start() if i+1<len(matches) else len(raw)].strip()
        return [out.get(i,'') for i in (1,2,3)],False
    # Fallback: paragraph order; mark for teacher review.
    parts=[p.strip() for p in re.split(r'\n\s*\n',raw) if p.strip()]
    if len(parts)>=3:return [parts[0],parts[1],'\n'.join(parts[2:])],True
    return [raw,raw,raw],True

def mark(ok,yes,no):return {'score':int(bool(ok)),'yes':yes,'no':no}
def grade_c1(raw):
    # Parse labelled answers if possible, otherwise inspect entire condition 1 only.
    a=re.search(r'ⓐ\s*(?:는|:|=|에\s*들어갈\s*말은)?\s*[‘\'\"]?(.+?)(?=\s*ⓑ|$)',raw,re.S)
    b=re.search(r'ⓑ\s*(?:는|:|=|에\s*들어갈\s*말은)?\s*[‘\'\"]?(.+)',raw,re.S)
    ta=compact(a.group(1)) if a else compact(raw)
    tb=compact(b.group(1)) if b else compact(raw)
    interest=has(ta,'기부에관심이없','기부에대한관심이없','기부에관심이부족','기부에대한관심이부족','기부에무관심','기부에대한무관심','기부에관심을가지지않','기부에관심을두지않')
    if has(ta,'필요성을느끼지못','방법을몰라','돈이없어서') and not has(ta,'관심'):interest=False
    burden=has(tb,'경제적부담없이','경제적부담을줄','경제적부담이적','경제적부담이없','경제적부담을덜','경제적여유가없어도','경제적여유없이','적은비용','적은금액','돈이많이들지않','비용이들지않','돈을들이지않','금전적부담없이','금전적부담을줄')
    variety=has(tb,'다양한방법','다양한방식','여러방법','여러방식','여러가지방법','여러가지방식','방법확대','방식확대','방법을늘','방식을늘','방법마련','방식마련','방법제공','방식제공','방법확충','방식확충')
    return [mark(interest,'ⓐ 기부에 대한 무관심을 정확히 서술했어요.','ⓐ에는 기부에 대한 관심 부족이 드러나야 해요. 필요성을 못 느끼거나 방법을 모른다는 답은 달라요.'),mark(burden and variety,'ⓑ 경제적 부담 완화와 다양한 방법 확대를 모두 서술했어요.','ⓑ에는 경제적 부담 완화와 여러 기부 방법의 확대가 모두 필요해요. 소액 기부 한 가지나 참여 기회 확대만으로는 부족해요.')]

def grade_c2(raw):
    t=compact(raw)
    change=has(t,'인식에서벗어나','생각에서벗어나','인식을바꾸','인식을개선','생각을바꾸','인식을버리','생각을버리') and has(t,'어렵','거창','특별')
    simple=has(t,'어렵지않','거창하지않','특별하지않','어려운일이아니','거창한일이아니','특별한일이아니','쉽게','쉬운','가볍게','자연스럽게') and has(t,'일상','생활속','평소') and has(t,'기부')
    first=change or simple
    action=has(t,'기부에참여해야','기부에적극적으로참여','기부에참여하자','기부에참여해보','기부를실천해야','기부를실천하자','기부를실천해보','기부해야','기부하자','기부를하자','기부할수있는일','기부를할수있는일','기부에참여할수있는일','기부를실천할수있는일') and has(t,'일상','생활속','평소')
    # Agreed declarative answer scores full marks.
    agreed=has(t,'기부는어렵고거창한일이아니라일상에서쉽고즐겁게실천할수있는일이다','기부는어렵고거창한일이아니라일상에서쉽고즐겁게실천할수있는일')
    action=action or agreed
    # Providing methods is not itself an exhortation.
    if has(t,'방법을제시해야','방법을마련해야','방안을제시해야') and not has(t,'참여해야','참여하자','실천해야','실천하자','기부하자','실천할수있는일','참여할수있는일'):action=False
    return [mark(first,'기부를 어렵고 거창하게 보는 인식에서 벗어나야 한다는 관점이 드러나요.','기부를 어렵고 특별하게 여기는 인식을 바꾸어야 한다는 점을 서술해 보세요.'),mark(action,'일상에서 기부에 참여하자는 관점이 드러나요.','일상에서 실제로 기부에 참여하자는 관점이 필요해요. 기부 방법을 마련해야 한다는 주장만으로는 부족해요.')]

def select_element(raw):
    t=compact(raw)
    # Prefer element-name clauses, then fallback to a distinctive name.
    label=re.search(r'(?:표현요소|사용된요소|요소)는?(.{0,55}?)(?:이고|이며|이다|입니다|,|\.|그역할)',t)
    lead=label.group(1) if label else t[:120]
    if has(lead,'문자언어','문자(언어)','문자','글'):return '문자 언어',True
    if has(lead,'그림','삽화','이미지'):return '그림',True
    if has(lead,'그래프','도표'):
        if has(lead,'세계기부지수','국가별','국가간','순위','막대'):return '세계 기부 지수에 대한 그래프',True
        if has(lead,'기부참여율','기부의향','연도별','연도에따른','꺾은선','변화'):return '기부 참여율과 기부 의향에 대한 그래프',True
        return None,False
    # Unlabelled, clearly identified element
    if has(t,'문자언어'):return '문자 언어',True
    if has(t,'그림','삽화'):return '그림',True
    if has(t,'세계기부지수','국가별기부지수') and has(t,'그래프'):return '세계 기부 지수에 대한 그래프',True
    if has(t,'기부참여율','기부의향') and has(t,'그래프'):return '기부 참여율과 기부 의향에 대한 그래프',True
    return None,False

def role_effect(raw):
    # Explicit labels strongly preferred; otherwise divide at 효과 / 역할.
    t=compact(raw)
    m=re.search(r'(?:효과(?:는|:|가|로는)?|독자(?:는|가)?)(.*)',t)
    if m:
        role=t[:m.start()]
        effect=t[m.start():]
    else:
        role=t
        effect=t
    return role,effect

def grade_c3(raw):
    el,recognized=select_element(raw)
    name=mark(recognized,'선택한 표현 요소가 정확해요.','표현 요소를 구체적으로 밝혀야 해요. 그래프는 무엇에 대한 그래프인지 적어 주세요.')
    if not recognized:return [name,mark(False,'','표현 요소를 확인할 수 없어 역할을 채점하기 어려워요.'),mark(False,'','표현 요소를 확인할 수 없어 효과를 채점하기 어려워요.')],None,True
    role,effect=role_effect(raw)
    visual=has(role,'시각적으로제시','시각적으로보여','시각적으로나타','시각화하여','시각화해','시각화한','시각적으로표현')
    if el=='세계 기부 지수에 대한 그래프':
        content=has(role,'세계기부지수','기부지수') and has(role,'국가','나라','순위')
        manner=visual or has(role,'막대그래프로제시','막대그래프로표현','막대그래프로나타','막대그래프로비교')
        role_ok=content and manner
        effect_ok=(has(effect,'국가별','국가간','나라별','여러나라','다른나라') and has(effect,'비교','차이','상대적','순위')) or (has(effect,'우리나라','한국') and has(effect,'낮은순위','순위가낮','상대적으로낮','순위가뒤','79위'))
    elif el=='기부 참여율과 기부 의향에 대한 그래프':
        content=has(role,'기부참여율','기부경험','기부참여','기부율') and has(role,'기부의향','기부의사') and has(role,'연도별','연도에따른','연도','시간','변화','추이')
        manner=visual or has(role,'꺾은선그래프로제시','꺾은선그래프로나타','꺾은선그래프로표현')
        role_ok=content and manner
        effect_ok=has(effect,'기부참여율','기부율','기부참여') and has(effect,'변화','추이','감소','낮다','낮은','낮음','떨어','줄어','하락')
    elif el=='그림':
        content=has(role,'온라인','플랫폼','크라우드펀딩','크라우드') and has(role,'기부','모금','펀딩')
        role_ok=content and visual
        effect_ok=(has(effect,'온라인','플랫폼','크라우드펀딩','크라우드') and has(effect,'기부방식','기부방법','펀딩방식','펀딩방법','모금방식','모금방법') and (has(effect,'이해','알수있','알게되') or (has(effect,'직관적으로','직관적') and has(effect,'전달','보여','제시'))))
    else:
        # All four content groups required for role.
        role_groups=[('기부실태','기부현황','기부문화현황','기부참여현황'),('기부참여율이낮은이유','기부율이낮은이유','기부참여율이낮은원인','기부하지않는이유','기부율이낮은원인','기부참여가저조한이유'),('기부참여를높이기위한방안','기부참여를높이는방안','기부참여율을높이는방법','기부활성화방안','기부참여확대방안','기부율을높이는방법','기부를늘리는방법'),('기부의의미','기부의가치','기부의의의')]
        role_ok=all_has(role,role_groups) and has(role,'자세하게설명','구체적으로설명','상세하게설명','자세히설명','상세히설명','자세하게서술','구체적으로서술','상세하게서술')
        effect_groups=[('기부현황','기부실태','기부문화의현황','기부문화현황'),('문제점','문제','원인'),('개선방안','개선방향','해결방안','해결방법','개선방법','개선책')]
        effect_ok=all_has(effect,effect_groups) and has(effect,'논리적으로이해','구체적으로이해','논리적으로파악','구체적으로파악','논리적이해','구체적이해')
    role_feedback={
      '세계 기부 지수에 대한 그래프':'국가별 기부 지수와 순위를 무엇에 대한 그래프인지 밝히고, 시각적으로 또는 막대그래프로 제시한다고 서술해야 해요.',
      '기부 참여율과 기부 의향에 대한 그래프':'연도별 기부 참여율과 기부 의향의 변화, 그리고 시각적 제시 또는 꺾은선그래프 제시 방식이 모두 필요해요.',
      '그림':'온라인 플랫폼 기부(크라우드 펀딩)의 모습을 ‘시각적으로 제시함’이라고 서술해야 해요. ‘그림으로 제시함’만으로는 인정하지 않아요.',
      '문자 언어':'기부 실태·참여율이 낮은 이유·참여 확대 방안·기부의 의미 네 가지를 모두 요약하고, 자세하게/구체적으로/상세하게 설명한다고 서술해야 해요.'
    }
    effect_feedback={
      '세계 기부 지수에 대한 그래프':'국가별 기부 지수를 비교하거나 우리나라의 상대적으로 낮은 세계 기부 지수 순위를 강조하는 효과를 서술해요.',
      '기부 참여율과 기부 의향에 대한 그래프':'기부 참여율과 기부 의향의 변화 추이를 파악하거나 참여율이 낮고 감소함을 강조하는 효과를 서술해요.',
      '그림':'온라인 기부 방식(크라우드 펀딩 방식)을 쉽게 이해하도록 돕거나 직관적으로 전달하는 효과가 필요해요. 생생함이나 사례 제시만으로는 인정하지 않아요.',
      '문자 언어':'기부 현황·문제점·개선 방안 세 가지를 모두 논리적 또는 구체적으로 이해하는 효과가 필요해요.'
    }
    return [name,mark(role_ok,'선택한 표현 요소의 내용과 제시 방식을 정확히 설명했어요.',role_feedback[el]),mark(effect_ok,'선택한 표현 요소의 효과를 정확히 설명했어요.',effect_feedback[el])],el,False

st.markdown('<h1 style="text-align:center">🌱 기부의 새로운 풍경 💌</h1>',unsafe_allow_html=True)
st.write('**[서답형 1]** 위 복합양식 자료에 담긴 관점과 표현 방법을 〈조건〉에 맞게 서술하시오. **[7점, 부분 점수 있음.]**')
st.markdown('''<div class="worksheet"><b>〈보기〉</b><br>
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
st.write('')
st.markdown('''<div class="worksheet"><b>〈조건〉</b><br>
1. 자료의 주요 내용을 정리한 〈보기〉에서 ⓐ, ⓑ에 들어갈 적절한 말을 찾아 서술할 것. (각 1점, 총 2점)<br>
2. 이 자료에 내재된 ‘기부’에 대한 필자의 관점을 서술할 것. (2점)<br>
3. 이 자료에 사용된 복합양식 표현 요소를 한 가지 제시하고, 해당 표현 요소의 역할과 효과를 서술할 것. (3점)
</div>''',unsafe_allow_html=True)
st.write('')
st.caption('답안은 하나의 입력창에 작성하되, 조건 1·2·3을 구분하여 적어 주세요. 예: 1. … / 2. … / 3. …')
if 'answer' not in st.session_state:st.session_state.answer=''
if 'result' not in st.session_state:st.session_state.result=None
st.text_area('나의 답안',key='answer',height=240,placeholder='')
if st.button('답안 제출 및 채점',type='primary',use_container_width=True):
    raw=st.session_state.answer.strip()
    if not raw:st.warning('답안을 먼저 작성해 주세요.')
    else:
        st.session_state.result=None
        st.session_state.attempted=True
        try:
            sections,ambiguous=split_answers(raw)
            c1=grade_c1(sections[0]);c2=grade_c2(sections[1]);c3,element,uncertain=grade_c3(sections[2])
            st.session_state.result={'groups':[c1,c2,c3],'element':element,'review':ambiguous or uncertain,'parts':sections}
        except Exception:
            logging.exception('Grading failed')
            st.warning('자동 채점 중 문제가 발생했습니다. 답안은 유지되며 아래에서 모범답안을 확인할 수 있습니다.')

if st.session_state.result:
    r=st.session_state.result
    groups=r['groups'];scores=[sum(x['score'] for x in g) for g in groups]
    st.divider();st.subheader('채점 결과');st.metric('총점',f'{sum(scores)} / 7점')
    labels=[('조건 1. 〈보기〉의 빈칸 채우기',['ⓐ 기부 참여율이 낮은 이유','ⓑ 기부 참여율을 높이는 방안'],2),('조건 2. 필자의 관점',['기부에 대한 인식 개선','일상 속 기부 참여 촉구'],2),('조건 3. 복합양식 표현 요소의 역할과 효과',['표현 요소 제시','표현 요소의 역할','표현 요소의 효과'],3)]
    for i,(heading,items,maximum) in enumerate(labels):
        st.markdown(f'#### {heading} — {scores[i]} / {maximum}점')
        for label,g in zip(items,groups[i]):
            st.write(f'**{label} — {g["score"]} / 1점**')
            if g['score']:st.success(g['yes'])
            else:st.info(g['no'])
    if r['review']:st.warning('조건 구분 또는 표현 요소 명칭이 모호하여 교사의 확인이 필요할 수 있습니다. 조건별로 1. / 2. / 3.을 붙여 다시 작성해 보세요.')
    st.caption('이 점수는 규칙 기반 연습용 자동 채점 결과입니다. 의미가 같은 새로운 표현이나 복합 문장은 잘못 판정될 수 있으므로 최종 점수는 교사가 확인해야 합니다.')
    st.divider()
if st.session_state.get('attempted',False) or st.session_state.result:
    r=st.session_state.result or {'element':None}
    tab1,tab2=st.tabs(['모범답안 · 인정 답안','채점 기준 · 불인정 답안'])
    with tab1:
        st.markdown('### 조건 1. 〈보기〉의 빈칸 채우기 (2점)')
        st.info('ⓐ는 ‘기부에 관심이 없어서’이고, ⓑ는 ‘경제적 부담 없이 기부할 수 있는 다양한 방법 확대’이다.')
        st.table([{'항목':'ⓐ','인정 답안':'기부에 대한 무관심 / 기부에 대한 관심 부족'}, {'항목':'ⓑ','인정 답안':'적은 비용으로 기부할 수 있는 다양한 방법 확대 / 경제적 여유가 없어도 참여할 수 있는 여러 기부 방식 마련'}])
        st.markdown('### 조건 2. 필자의 관점 (2점)')
        st.info('기부는 어렵고 거창한 일이라는 인식에서 벗어나, 우리도 일상생활에서 기부에 적극적으로 참여해야 한다.')
        st.table([{'평가 요소':'인식 개선','인정 답안':'기부를 특별하고 어려운 일로 여기는 인식에서 벗어나야 함'}, {'평가 요소':'참여 촉구','인정 답안':'일상에서 가볍고 즐겁게 기부에 참여해야 함'}])
        st.caption('별도 합의에 따라 “기부는 어렵고 거창한 일이 아니라 일상에서 쉽고 즐겁게 실천할 수 있는 일이다.”는 2점으로 인정합니다.')
        st.markdown('### 조건 3. 복합양식 표현 요소 (3점)')
        for name,model in MODELS.items():
            with st.expander(name,expanded=(name==r['element'])):
                st.info(model)
                st.table([{'평가 요소':k,'인정 답안':v} for k,v in ACCEPT[name]])
    with tab2:
        st.markdown('### 조건 1. 〈보기〉의 빈칸 채우기 (2점)')
        st.table([{'항목':'ⓐ (1점)','인정 기준':'기부에 대한 관심 부족','불인정 예':'기부할 필요성을 느끼지 못해서 / 기부 방법을 몰라서'}, {'항목':'ⓑ (1점)','인정 기준':'경제적 부담 완화 + 다양한 기부 방법 확대 모두 필요','불인정 예':'소액 기부 방식 확대 / 크라우드 펀딩 활성화 / 기부 참여 기회 확대'}])
        st.markdown('### 조건 2. 필자의 관점 (2점)')
        st.table([{'항목':'인식 개선 (1점)','인정 기준':'기부가 어렵고 거창한 일이라는 인식에서 벗어나야 함'}, {'항목':'참여 촉구 (1점)','인정 기준':'독자가 일상에서 실제로 기부에 참여하도록 촉구함'}])
        st.caption('“기부가 특별하거나 어려운 행동이라고 생각하지 않도록 일상에서 자연스럽게 기부할 수 있는 방법을 제시해야 한다.”는 1점입니다. 방법 제시만으로는 참여 촉구 점수를 주지 않습니다.')
        st.markdown('### 조건 3. 복합양식 표현 요소 (3점)')
        st.write('표현 요소 명칭 1점 + 역할 1점 + 효과 1점. 역할은 반드시 무엇을 어떤 방식으로 제시하는지 밝혀야 하며, 효과는 선택한 동일한 표현 요소에 맞아야 합니다.')
        for name in MODELS:
            with st.expander(name,expanded=(name==r['element'])):
                st.write('**인정 기준**')
                st.table([{'항목':k,'인정 기준':v} for k,v in ACCEPT[name]])
                st.write('**불인정 답안과 이유**')
                st.table([{'불인정 답안':k,'이유':v} for k,v in REJECT[name]])
                if name=='문자 언어':st.caption('역할은 네 가지 핵심 내용을 모두 요약해야 합니다. 효과는 기부 현황·문제점·개선 방안 세 가지를 모두 논리적 또는 구체적으로 이해한다는 의미가 필요합니다. 하나라도 누락하면 해당 항목은 0점입니다.')
                if name=='그림':st.caption('‘온라인 플랫폼 기부’와 ‘크라우드 펀딩’은 같은 의미로 인정합니다. ‘그림으로 제시함’만으로는 역할 점수를 인정하지 않습니다.')

st.write('')
left,right=st.columns([5,2],vertical_alignment='center')
with left:st.caption('답안을 초기화하고 처음부터 다시 풀고 싶다면 다음의 버튼을 누르세요.')
def reset_answer():
    st.session_state.answer=''
    st.session_state.result=None
    st.session_state.attempted=False

with right:
    st.button('처음부터 다시 풀기',use_container_width=True,on_click=reset_answer)
