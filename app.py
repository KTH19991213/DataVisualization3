"""
케이팝 데몬 헌터스 팬덤 분석 대시보드

학번: C321083
이름: 김태환
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
import networkx as nx
import matplotlib.pyplot as plt
from collections import Counter
from itertools import combinations
from wordcloud import WordCloud
import warnings
import os
warnings.filterwarnings('ignore')

# 페이지 설정
st.set_page_config(
    page_title="케이팝 데몬 헌터스 팬덤 분석",
    page_icon="🎬",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 한글 폰트 설정 (조건부)
import matplotlib.font_manager as fm

def setup_korean_font():
    """한글 폰트 설정"""
    try:
        # 폰트 캐시 새로고침
        fm._load_fontmanager(try_read_cache=False)
        
        # 사용 가능한 폰트 경로 확인
        font_paths = [f.fname for f in fm.fontManager.ttflist]
        
        # Nanum 폰트 찾기
        nanum_fonts = [f for f in font_paths if 'Nanum' in f or 'nanum' in f]
        
        if nanum_fonts:
            # Nanum 폰트 사용
            font_prop = fm.FontProperties(fname=nanum_fonts[0])
            plt.rcParams['font.family'] = font_prop.get_name()
        else:
            # 폰트 이름으로 시도
            font_list = [f.name for f in fm.fontManager.ttflist]
            korean_fonts = ['NanumGothic', 'NanumBarunGothic', 'NanumMyeongjo', 
                          'Malgun Gothic', 'AppleGothic', 'DejaVu Sans']
            
            for font in korean_fonts:
                if font in font_list:
                    plt.rcParams['font.family'] = font
                    break
        
        plt.rcParams['axes.unicode_minus'] = False
        
        # 설정 확인용
        return plt.rcParams['font.family']
    except Exception as e:
        plt.rcParams['axes.unicode_minus'] = False
        return f'error: {str(e)}'

# 폰트 설정 실행
current_font = setup_korean_font()

# 데이터 로드 함수
@st.cache_data
def load_data():
    """데이터 로드 및 전처리"""
    df = pd.read_csv('kpop_demon_hunters_data.csv')
    return df

# 메인 타이틀
st.title("🎬 케이팝 데몬 헌터스 팬덤 분석 대시보드")
st.markdown("### 학번: C321083 | 이름: 김태환")
st.markdown("---")

# 사이드바
st.sidebar.header(" 대시보드 설정")
st.sidebar.markdown("**학번:** C321083")
st.sidebar.markdown("**이름:** 김태환")
st.sidebar.markdown("---")

# 데이터 로드
try:
    data = load_data()
    st.sidebar.success(f" 데이터 로드 완료: {len(data)}개 항목")
except:
    st.error("데이터 파일을 찾을 수 없습니다. 'kpop_demon_hunters_data.csv' 파일을 확인해주세요.")
    st.stop()

# 위젯 1: 데이터 소스 선택 (Sidebar)
st.sidebar.subheader(" 데이터 필터")
data_source = st.sidebar.multiselect(
    "데이터 소스 선택",
    options=["blog", "news"],
    default=["blog", "news"],
    help="분석할 데이터 소스를 선택하세요"
)

# 필터링된 데이터
filtered_data = data[data['source'].isin(data_source)]

# 위젯 2: 토픽 선택 (Sidebar)
topic_keywords = {
    '친구': ['친구', '우정', '동료', '사이', '관계'],
    '감동': ['감동', '눈물', '울다', '느낌', '마음', '감정'],
    '한국문화': ['한국', '전통', '문화', '역사', 'K'],
    '드라마': ['드라마', '시리즈', '넷플릭스', '스토리', '이야기', '내용'],
    '캐릭터': ['캐릭터', '배우', '연기', '역할', '주인공'],
    '주제곡': ['주제곡', '음악', '노래', 'OST', '곡', '사운드']
}

selected_topics = st.sidebar.multiselect(
    "토픽 선택",
    options=list(topic_keywords.keys()),
    default=list(topic_keywords.keys()),
    help="분석할 토픽을 선택하세요"
)

# 위젯 3: 키워드 빈도 필터 (Sidebar)
min_frequency = st.sidebar.slider(
    "최소 키워드 빈도",
    min_value=1,
    max_value=20,
    value=3,
    step=1,
    help="표시할 최소 키워드 출현 빈도"
)

# 위젯 4: 네트워크 엣지 개수 (Sidebar)
edge_count = st.sidebar.slider(
    "네트워크 엣지 개수",
    min_value=10,
    max_value=50,
    value=20,
    step=5,
    help="네트워크 그래프에 표시할 엣지 개수"
)

# 위젯 5: 차트 타입 선택 (Sidebar)
chart_type = st.sidebar.radio(
    "토픽 차트 타입",
    options=["수평 막대 그래프", "수직 막대 그래프", "파이 차트"],
    help="토픽 분석 결과를 표시할 차트 타입"
)

st.sidebar.markdown("---")
st.sidebar.info(" 좌측 설정을 조정하여 대시보드를 인터랙티브하게 탐색하세요!")

# 메인 대시보드
tab1, tab2, tab3, tab4 = st.tabs([" 토픽 분석", " 네트워크 분석", " 워드클라우드", " 통계"])

# 명사 추출 및 빈도 계산
@st.cache_data
def calculate_noun_counts(df):
    """명사 빈도 계산"""
    all_nouns = []
    for nouns_str in df['nouns']:
        # 문자열을 리스트로 변환
        try:
            nouns_list = eval(nouns_str)
            all_nouns.extend(nouns_list)
        except:
            pass
    
    noun_counts = Counter(all_nouns)
    # 한 글자 단어 및 특정 단어 제거
    exclude_words = ['케이팝', '데몬', '헌터스', '케이', '팝']
    noun_counts_filtered = {k: v for k, v in noun_counts.items() if len(k) > 1 and k not in exclude_words}
    return Counter(noun_counts_filtered)

noun_counts = calculate_noun_counts(filtered_data)

# 토픽 빈도 계산
topic_counts = {}
for topic, keywords in topic_keywords.items():
    if topic in selected_topics:
        count = sum([noun_counts.get(k, 0) for k in keywords])
        topic_counts[topic] = count

# Tab 1: 토픽 분석
with tab1:
    st.header("📈 팬덤 형성 토픽별 분석")
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        if topic_counts:
            df_topics = pd.DataFrame(list(topic_counts.items()), columns=['토픽', '빈도'])
            df_topics = df_topics.sort_values('빈도', ascending=False)
            
            if chart_type == "수평 막대 그래프":
                fig = go.Figure(data=[
                    go.Bar(
                        y=df_topics['토픽'],
                        x=df_topics['빈도'],
                        orientation='h',
                        marker=dict(
                            color=df_topics['빈도'],
                            colorscale='Viridis',
                            showscale=True
                        ),
                        text=df_topics['빈도'],
                        textposition='auto'
                    )
                ])
                fig.update_layout(
                    title='팬덤 형성 토픽별 언급 빈도',
                    xaxis_title='언급 빈도',
                    yaxis_title='토픽',
                    height=500
                )
            elif chart_type == "수직 막대 그래프":
                fig = px.bar(df_topics, x='토픽', y='빈도',
                           title='팬덤 형성 토픽별 언급 빈도',
                           color='빈도',
                           color_continuous_scale='Viridis')
                fig.update_layout(height=500)
            else:  # 파이 차트
                fig = px.pie(df_topics, values='빈도', names='토픽',
                           title='팬덤 형성 토픽별 언급 비율',
                           color_discrete_sequence=px.colors.sequential.Viridis)
                fig.update_layout(height=500)
            
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.warning("선택된 토픽이 없습니다.")
    
    with col2:
        st.subheader(" 토픽 통계")
        if topic_counts:
            for topic, count in sorted(topic_counts.items(), key=lambda x: x[1], reverse=True):
                st.metric(topic, f"{count}회")
        
        st.markdown("---")
        st.markdown("**인사이트:**")
        st.markdown("- 드라마 요소가 가장 많은 관심")
        st.markdown("- 캐릭터와 주제곡이 2-3위")
        st.markdown("- 음악적 요소의 중요성")

# Tab 2: 네트워크 분석
with tab2:
    st.header("🕸️ 키워드 네트워크 분석")
    
    network_source = st.selectbox(
        "네트워크 데이터 소스",
        options=["전체", "블로그", "뉴스"],
        help="네트워크 분석에 사용할 데이터 소스"
    )
    
    if network_source == "블로그":
        network_data = filtered_data[filtered_data['source'] == 'blog']
    elif network_source == "뉴스":
        network_data = filtered_data[filtered_data['source'] == 'news']
    else:
        network_data = filtered_data
    
    # 네트워크 생성
    edge_list = []
    for nouns_str in network_data['nouns']:
        try:
            nouns_list = eval(nouns_str)
            if len(nouns_list) > 1:
                edge_list.extend(combinations(sorted(nouns_list), 2))
        except:
            pass
    
    edge_counts = Counter(edge_list)
    top_edges = edge_counts.most_common(edge_count)
    
    if top_edges:
        weighted_edges = [(node1, node2, weight) for (node1, node2), weight in top_edges]
        
        G = nx.Graph()
        G.add_weighted_edges_from(weighted_edges)
        
        fig, ax = plt.subplots(figsize=(14, 10))
        pos = nx.spring_layout(G, k=3.5, iterations=100, seed=42)
        
        node_sizes = [G.degree(node) * 500 for node in G.nodes()]
        
        # 한글 폰트 가져오기
        korean_font = plt.rcParams['font.family']
        if isinstance(korean_font, list):
            korean_font = korean_font[0] if korean_font else 'sans-serif'
        
        nx.draw_networkx_nodes(G, pos, node_size=node_sizes, 
                             node_color='lightblue', alpha=0.8,
                             edgecolors='gray', linewidths=1.5, ax=ax)
        nx.draw_networkx_labels(G, pos, font_size=10, 
                               font_family=korean_font, font_weight='bold', ax=ax)
        nx.draw_networkx_edges(G, pos, width=0.5, alpha=0.3, 
                             edge_color='gray', ax=ax)
        
        ax.set_title(f'{network_source} 키워드 네트워크 (상위 {edge_count}개 엣지)', 
                    fontsize=16, pad=20, fontproperties=fm.FontProperties(family=korean_font))
        ax.axis('off')
        
        st.pyplot(fig)
        
        col1, col2 = st.columns(2)
        with col1:
            st.metric("노드 수", len(G.nodes()))
        with col2:
            st.metric("엣지 수", len(G.edges()))
    else:
        st.warning("네트워크를 생성할 데이터가 부족합니다.")

# Tab 3: 워드클라우드
with tab3:
    st.header(" 인기 요인 키워드 워드클라우드")
    
    # 인기 요인 키워드
    popularity_keywords = {
        '음악성': ['빌보드', '차트', '가사', '음악', '노래', '곡'],
        '타겟층': ['청소년', 'mz', '세대', '젊은'],
        '참여문화': ['커버', 'cover', '댄스', '춤', '챌린지', '따라'],
        '화제성': ['인기', '화제', '이슈', '트렌드', '바이럴', '컬처', '문화', '팬덤']
    }
    
    all_keywords = [k for keywords in popularity_keywords.values() for k in keywords]
    
    keyword_docs = {}
    for keyword in all_keywords:
        count = 0
        for nouns_str in filtered_data['nouns']:
            try:
                nouns_list = eval(nouns_str)
                if keyword in nouns_list:
                    count += 1
            except:
                pass
        if count > 0:
            keyword_docs[keyword] = count
    
    if keyword_docs:
        keyword_freq_sorted = dict(sorted(keyword_docs.items(), key=lambda x: x[1], reverse=True))
        
        # 최소 빈도 필터링
        keyword_freq_filtered = {k: v for k, v in keyword_freq_sorted.items() if v >= min_frequency}
        
        if keyword_freq_filtered:
            # 폰트 설정 (조건부)
            wordcloud_kwargs = {
                'width': 1200,
                'height': 600,
                'background_color': 'white',
                'colormap': 'viridis',
                'relative_scaling': 0.5,
                'min_font_size': 10
            }
            
            # 한글 폰트 찾기
            font_found = False
            
            # 1. malgun.ttf 확인
            if os.path.exists('malgun.ttf'):
                wordcloud_kwargs['font_path'] = 'malgun.ttf'
                font_found = True
            else:
                # 2. Nanum 폰트 경로 찾기
                font_paths = [f.fname for f in fm.fontManager.ttflist]
                nanum_fonts = [f for f in font_paths if 'Nanum' in f or 'nanum' in f]
                
                if nanum_fonts:
                    wordcloud_kwargs['font_path'] = nanum_fonts[0]
                    font_found = True
            
            wordcloud = WordCloud(**wordcloud_kwargs).generate_from_frequencies(keyword_freq_filtered)
            
            # 한글 폰트 가져오기
            korean_font = plt.rcParams['font.family']
            if isinstance(korean_font, list):
                korean_font = korean_font[0] if korean_font else 'sans-serif'
            
            fig, ax = plt.subplots(figsize=(16, 8))
            ax.imshow(wordcloud, interpolation='bilinear')
            ax.axis('off')
            ax.set_title('팬덤 형성 인기 요인 키워드', fontsize=18, pad=20,
                        fontproperties=fm.FontProperties(family=korean_font))
            
            st.pyplot(fig)
            
            # 키워드 카테고리별 통계
            st.subheader(" 카테고리별 통계")
            col1, col2, col3, col4 = st.columns(4)
            
            category_counts = {}
            for category, keywords in popularity_keywords.items():
                count = sum([keyword_docs.get(k, 0) for k in keywords])
                category_counts[category] = count
            
            with col1:
                st.metric("🎵 음악성", f"{category_counts.get('음악성', 0)}회")
            with col2:
                st.metric("👥 타겟층", f"{category_counts.get('타겟층', 0)}회")
            with col3:
                st.metric("🎭 참여문화", f"{category_counts.get('참여문화', 0)}회")
            with col4:
                st.metric("🔥 화제성", f"{category_counts.get('화제성', 0)}회")
        else:
            st.warning(f"최소 빈도 {min_frequency} 이상의 키워드가 없습니다. 필터를 조정해주세요.")
    else:
        st.warning("워드클라우드를 생성할 데이터가 부족합니다.")

# Tab 4: 통계
with tab4:
    st.header(" 전체 데이터 통계")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric("전체 데이터", f"{len(data)}개")
    with col2:
        blog_count = len(data[data['source'] == 'blog'])
        st.metric("블로그 데이터", f"{blog_count}개")
    with col3:
        news_count = len(data[data['source'] == 'news'])
        st.metric("뉴스 데이터", f"{news_count}개")
    
    st.markdown("---")
    
    # 데이터 소스 분포
    st.subheader(" 데이터 소스 분포")
    source_counts = filtered_data['source'].value_counts()
    fig = px.pie(values=source_counts.values, names=source_counts.index,
                title='데이터 소스 분포',
                color_discrete_sequence=['#636EFA', '#EF553B'])
    st.plotly_chart(fig, use_container_width=True)
    
    st.markdown("---")
    
    # 상위 키워드
    st.subheader("🔝 상위 키워드 (작품명 제외)")
    top_nouns = noun_counts.most_common(20)
    
    if top_nouns:
        df_nouns = pd.DataFrame(top_nouns, columns=['키워드', '빈도'])
        
        fig = px.bar(df_nouns, x='빈도', y='키워드',
                   orientation='h',
                   title='상위 20개 키워드',
                   color='빈도',
                   color_continuous_scale='Blues')
        fig.update_layout(height=600)
        st.plotly_chart(fig, use_container_width=True)
    
    st.markdown("---")
    
    # 데이터 샘플 보기
    with st.expander(" 데이터 샘플 보기"):
        st.dataframe(filtered_data[['source', 'title_clean', 'description_clean']].head(10))

# Footer
st.markdown("---")
st.markdown("""
<div style='text-align: center'>
    <p><strong>케이팝 데몬 헌터스 팬덤 분석 대시보드</strong></p>
    <p>학번: C321083 | 이름: 김태환</p>
    <p>데이터 출처: 네이버 검색 API (블로그 + 뉴스)</p>
</div>
""", unsafe_allow_html=True)
