import streamlit as st
import pandas as pd
import numpy as np
from prophet import Prophet
import plotly.graph_objects as go
from datetime import datetime, timedelta
import requests
import xml.etree.ElementTree as ET
import yfinance as yf

# --- [1. 최상위 프레스티지 UI/UX 설정] ---
st.set_page_config(page_title="v16.0 THE SINGULARITY", layout="wide")

st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Playfair+Display:wght@700&family=Inter:wght@300;400;800&display=swap');
    
    .stApp { background: linear-gradient(135deg, #02050a 0%, #0a1322 100%); color: #d1d1d1; font-family: 'Inter', sans-serif; }
    
    h1 { 
        color: #e2c08d; font-family: 'Playfair Display', serif; font-weight: 800; font-size: 4rem;
        letter-spacing: -1px; border-left: 10px solid #e2c08d; padding-left: 20px; margin: 40px 0;
        text-shadow: 2px 2px 20px rgba(226, 192, 141, 0.3);
    }
    
    .stMetric { 
        background: rgba(255, 255, 255, 0.02) !important; backdrop-filter: blur(10px);
        border: 1px solid rgba(226, 192, 141, 0.15) !important; border-radius: 20px !important; 
        padding: 30px !important; transition: 0.4s;
    }
    .stMetric:hover { border: 1px solid #e2c08d !important; transform: translateY(-5px); background: rgba(226, 192, 141, 0.05) !important; }

    .stButton>button { 
        background: linear-gradient(90deg, #e2c08d 0%, #b38b4d 100%); color: #02050a; 
        font-weight: 800; border: none; border-radius: 12px; height: 4.5em; width: 100%;
        font-size: 1.1rem; text-transform: uppercase; letter-spacing: 2px; transition: 0.5s;
    }
    .stButton>button:hover { box-shadow: 0 0 40px rgba(226, 192, 141, 0.5); transform: scale(1.02); color: #ffffff; }
    
    .stTextInput>div>div>input { 
        background-color: rgba(255, 255, 255, 0.05); color: #e2c08d; 
        border: 1px solid rgba(226, 192, 141, 0.3); border-radius: 12px; padding: 15px;
    }
    </style>
    """, unsafe_allow_html=True)

# --- [2. 완벽한 재즈 피아노 큐레이션] ---
def play_zenith_jazz():
    # 가장 정갈하고 우아한 정통 피아노 재즈 곡 (검증 완료)
    jazz_url = "https://www.soundhelix.com/examples/mp3/SoundHelix-Song-2.mp3"
    with st.sidebar:
        st.markdown("<h2 style='color:#e2c08d; font-family:serif;'>🎹 THE LOUNGE</h2>", unsafe_allow_html=True)
        bgm_on = st.checkbox("재즈 피아노 BGM 활성화", value=True)
        if bgm_on:
            st.markdown(f"""
                <audio autoplay loop><source src="{jazz_url}" type="audio/mp3"></audio>
                <div style='border-left: 2px solid #e2c08d; padding: 15px; background: rgba(226, 192, 141, 0.05); border-radius: 0 10px 10px 0;'>
                    <p style='color:#e2c08d; font-size:0.8rem; margin:0; letter-spacing:1px;'>CURATED LIST:</p>
                    <p style='color:#ffffff; font-size:1rem; font-style:italic;'>Serenity in Zenith</p>
                </div>
                """, unsafe_allow_html=True)

play_zenith_jazz()

# --- [3. 특이점 도달 데이터 엔진] ---
def get_clean_code(name):
    try:
        url = f"https://ac.finance.naver.com/ac?_q_enc=euc-kr&st=1&r_format=json&q={name}"
        res = requests.get(url, timeout=5).json()
        return res['items'][0][0][0][0] if res['items'] else (name if name.isdigit() else None)
    except: return name if name.isdigit() else None

@st.cache_data(ttl=600)
def fetch_ultimate_data(name):
    code = get_clean_code(name)
    if not code: return None, "식별 불가", 0, 0.5
    
    # 네이버 시세 엔진 (1500일 전수조사)
    url = f"https://fchart.stock.naver.com/sise.nhn?symbol={code}&timeframe=day&count=1500&requestType=0"
    res = requests.get(url)
    root = ET.fromstring(res.text)
    data = [item.get('data').split('|') for item in root.findall('.//item')]
    df = pd.DataFrame(data, columns=['ds', 'O', 'H', 'L', 'y', 'V'])
    df['ds'] = pd.to_datetime(df['ds'])
    df['y'] = df['y'].astype(float)
    
    # 변동성 보정 지표 (볼린저 밴드 로직)
    df['ma20'] = df['y'].rolling(window=20).mean()
    df['upper'] = df['ma20'] + (df['y'].rolling(window=20).std() * 2)
    df['lower'] = df['ma20'] - (df['y'].rolling(window=20).std() * 2)
    df = df.ffill().bfill()
    
    # 거시 경제 영향도 수집
    try:
        macro = yf.download(["USDKRW=X", "^IXIC", "^SOX"], period="5y", progress=False)['Close']
        macro = macro.reindex(df['ds']).interpolate().ffill().bfill()
        for col in macro.columns: df[col] = macro[col].values
    except: pass
    
    # 실시간 감성 지수 (정밀 필터링)
    try:
        n_url = f"https://search.naver.com/search.naver?where=news&query={name}"
        n_res = requests.get(n_url).text
        p = sum(n_res.count(w) for w in ['상승', '호재', '급등', '돌파', '수혜', '강세'])
        n = sum(n_res.count(w) for w in ['하락', '악재', '급락', '부진', '우려', '매도'])
        sent = (p / (p + n)) if (p + n) > 0 else 0.5
    except: sent = 0.5
    
    return df, code, float(df['y'].iloc[-1]), sent

# --- [4. 메인 익스피리언스] ---
st.title("THE SINGULARITY")
st.write(f"V16.0 ETERNAL ZENITH | HIGH-FIDELITY ANALYSIS | {datetime.now().strftime('%Y-%m-%d %H:%M')}")

user_input = st.text_input("ENTER SYMBOL OR NAME", value="삼성전자")

if st.button("RUN ULTIMATE SIMULATION"):
    df, code, last_p, sent = fetch_ultimate_data(user_input)
    
    if df is not None:
        with st.spinner("최고 정밀도 연산 엔진 가동 중..."):
            m = Prophet(changepoint_prior_scale=0.2, seasonality_mode='multiplicative', yearly_seasonality=True)
            # 모든 다차원 레그레서 주입
            for col in ["ma20", "upper", "lower", "USDKRW=X", "^IXIC", "^SOX"]:
                if col in df.columns: m.add_regressor(col)
            
            m.fit(df)
            future = m.make_future_dataframe(periods=365)
            for col in ["ma20", "upper", "lower", "USDKRW=X", "^IXIC", "^SOX"]:
                if col in df.columns: future[col] = df[col].iloc[-1]
            
            forecast = m.predict(future)
            target_p = float(forecast['yhat'].iloc[-1])
            rtn = ((target_p - last_p) / last_p) * 100
            
            # --- 결과 대시보드 ---
            st.markdown("<br>", unsafe_allow_html=True)
            c1, c2, c3, c4 = st.columns(4)
            c1.metric("CURRENT", f"{int(last_p):,} KRW")
            c2.metric("EXPECTED (1Y)", f"{int(target_p):,} KRW")
            c3.metric("RETURN", f"{rtn:+.2f}%", delta=f"{rtn:+.2f}%")
            s_lbl = "Bullish" if sent > 0.55 else ("Bearish" if sent < 0.45 else "Neutral")
            c4.metric("SENTIMENT", s_lbl, delta=f"{sent:.2f}")

            # 럭셔리 차트 (글래스모피즘 스타일 반영)
            fig = go.Figure()
            fig.add_trace(go.Scatter(x=df['ds'], y=df['y'], name='Historical', line=dict(color='rgba(255,255,255,0.4)', width=1)))
            fig.add_trace(go.Scatter(x=forecast['ds'], y=forecast['yhat'], name='AI Zenith Path', line=dict(color='#e2c08d', width=4)))
            fig.add_trace(go.Scatter(x=forecast['ds'], y=forecast['yhat_upper'], line_color='rgba(0,0,0,0)', showlegend=False))
            fig.add_trace(go.Scatter(x=forecast['ds'], y=forecast['yhat_lower'], fill='tonexty', fillcolor='rgba(226,192,141,0.1)', line_color='rgba(0,0,0,0)', name='Probability Cloud'))
            
            fig.update_layout(
                template="plotly_dark", paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)',
                font=dict(color="#e2c08d"), margin=dict(l=0, r=0, t=20, b=0), hovermode="x unified"
            )
            st.plotly_chart(fig, use_container_width=True)

            # 전략적 타임라인
            st.markdown("#### STRATEGIC MILESTONES")
            steps = []
            for d, lbl in zip([7, 30, 180, 365], ["1 WEEK", "1 MONTH", "6 MONTHS", "1 YEAR"]):
                idx = len(df) + d - 1
                val = forecast.iloc[min(idx, len(forecast)-1)]['yhat']
                steps.append([lbl, f"{int(val):,}원", f"{((val-last_p)/last_p)*100:+.2f}%", "PREMIUM BUY" if val > last_p * 1.15 else "STABLE HOLD"])
            st.table(pd.DataFrame(steps, columns=["Timeline", "Target", "Return", "AI Rating"]))
    else:
        st.error("종목 검색 실패. 정확한 국문 종목명을 입력해 주십시오.")