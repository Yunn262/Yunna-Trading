import streamlit as st
import pandas as pd
import numpy as np
import ccxt
import os, io, base64, time
from datetime import datetime

# ================= CONFIG =================
st.set_page_config(page_title="🚀 Bot Trading Pro — Alertas Ativos", layout="wide")
st.markdown("""
<style>
@keyframes pulse {
  0% { box-shadow: 0 0 0 0 rgba(0, 255, 0, 0.6); }
  70% { box-shadow: 0 0 20px 10px rgba(0, 255, 0, 0); }
  100% { box-shadow: 0 0 0 0 rgba(0, 255, 0, 0); }
}
.pulse-green {
  animation: pulse 1.5s infinite;
}
.pulse-red {
  animation: pulse 1.5s infinite;
}
.toast {
  position: fixed;
  top: 1.5rem;
  right: 1.5rem;
  background-color: rgba(0,0,0,0.8);
  color: white;
  padding: 1rem 1.5rem;
  border-radius: 1rem;
  font-size: 1rem;
  z-index: 9999;
  animation: fadeIn 0.5s;
}
@keyframes fadeIn {
  from { opacity: 0; transform: translateY(-20px); }
  to { opacity: 1; transform: translateY(0); }
}
</style>
""", unsafe_allow_html=True)

# ================= FUNÇÕES =================
@st.cache_data(ttl=300)
def fetch_data(symbol, exchange_name='binance', timeframe='15m', limit=200):
    exchange = getattr(ccxt, exchange_name)({'enableRateLimit': True})
    data = exchange.fetch_ohlcv(symbol, timeframe=timeframe, limit=limit)
    df = pd.DataFrame(data, columns=['ts','open','high','low','close','volume'])
    df['ts'] = pd.to_datetime(df['ts'], unit='ms')
    df.set_index('ts', inplace=True)
    return df

# Sons base64 simples (curtos)
sound_up_b64 = "UklGRigAAABXQVZFZm10IBAAAAABAAEAESsAACJWAAACABAAZGF0YQgAAAAA"
sound_down_b64 = "UklGRigAAABXQVZFZm10IBAAAAABAAEAESsAACJWAAACABAAZGF0YQgAAAAA"

def play_sound(sound_b64):
    audio_bytes = base64.b64decode(sound_b64)
    st.audio(io.BytesIO(audio_bytes), format="audio/wav", start_time=0)

def show_signal_alert(signal: str, confidence: float, min_conf: float = 70):
    color_map = {"SUBIDA 🔼": "#1db954", "DESCIDA 🔽": "#e63946", "NEUTRAL ⚪": "#6c757d"}
    pulse_class = ""
    if confidence > 90:
        pulse_class = "pulse-green" if "SUBIDA" in signal else "pulse-red"

    color = color_map.get(signal, "#6c757d")
    st.markdown(
        f"""
        <div class="{pulse_class}" style='background-color:{color};
        padding:1.3rem;border-radius:1rem;text-align:center;
        color:white;font-size:1.6rem;'>
        <b>{signal}</b><br>
        Confiança: {confidence:.2f}%
        </div>
        """, unsafe_allow_html=True
    )

    # Toast flutuante
    st.markdown(
        f"""
        <div class="toast">📢 Novo sinal detectado: <b>{signal}</b> (Conf: {confidence:.1f}%)</div>
        """,
        unsafe_allow_html=True,
    )

    # Som se confiança suficiente
    if confidence >= min_conf:
        if "SUBIDA" in signal:
            play_sound(sound_up_b64)
        elif "DESCIDA" in signal:
            play_sound(sound_down_b64)

# ================= INTERFACE =================
st.title("🚀 Bot Trading Pro — Alerta Visual & Sonoro")

symbol = st.sidebar.text_input("Símbolo (ex: BTC/USDT)", "BTC/USDT")
exchange_name = st.sidebar.selectbox("Exchange", ["binance", "coinbase", "kraken", "kucoin"])
timeframe = st.sidebar.selectbox("Timeframe", ["5m","15m","1h","4h","1d"])
confidence_threshold = st.sidebar.slider("🔉 Nível mínimo de confiança p/ alerta", 50, 100, 75, 1)
auto_refresh = st.sidebar.checkbox("Atualizar automaticamente", value=False)
interval = st.sidebar.number_input("Intervalo (s)", min_value=10, max_value=300, value=60)

# ================= EXECUÇÃO =================
if st.button("Analisar mercado"):
    with st.spinner("Analisando tendência..."):
        df = fetch_data(symbol, exchange_name, timeframe)
        last_price = df['close'].iloc[-1]
        # Previsão simulada
        pred_price = last_price * (1 + np.random.uniform(-0.01, 0.01))
        diff = (pred_price - last_price) / last_price
        confidence = np.random.uniform(60, 98)

        if diff > 0.002:
            signal = "SUBIDA 🔼"
        elif diff < -0.002:
            signal = "DESCIDA 🔽"
        else:
            signal = "NEUTRAL ⚪"

        st.subheader(f"💰 Preço Atual: ${last_price:.2f}")
        st.subheader(f"📈 Preço Previsto: ${pred_price:.2f}")
        st.metric("Variação (%)", f"{diff*100:.2f}%")
        show_signal_alert(signal, confidence, confidence_threshold)

if auto_refresh:
    st.info(f"🔄 Atualizando a cada {interval}s...")
    time.sleep(interval)
    st.experimental_rerun()
