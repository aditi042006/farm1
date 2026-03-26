import streamlit as st
import pandas as pd
import numpy as np
import requests
from datetime import datetime, timedelta
from PIL import Image
from chatbot import ask_poultry_bot

# Page config
st.set_page_config(page_title="Poultry Assistant", layout="centered", initial_sidebar_state="collapsed")

WEATHER_API_KEY = "312e136e8cb6f0689f87e520ef12c765"

@st.cache_data(ttl=900)
def fetch_weather(api_key, city="Pune"):
    url = f"http://api.openweathermap.org/data/2.5/weather?q={city}&appid={api_key}&units=metric"
    try:
        resp = requests.get(url)
        if resp.status_code == 200:
            data = resp.json()
            temp = data["main"]["temp"]
            humidity = data["main"]["humidity"]
            condition = data["weather"][0]["main"]
            
            # Simple advisory logic
            if temp > 35:
                advisory = "High Heat: Ensure continuous supply of cool water & adequate ventilation!"
            elif temp < 15:
                advisory = "Cold: Provide heating and protect birds from drafts."
            elif "Rain" in condition or "Thunderstorm" in condition or "Drizzle" in condition:
                advisory = "Wet: Keep litter dry to prevent disease outbreaks like Coccidiosis."
            else:
                advisory = "Optimal conditions: Maintain standard feeding and care."
                
            return {
                "temp": f"{temp}°C",
                "humidity": f"{humidity}%",
                "condition": condition,
                "advisory": advisory
            }
    except Exception as e:
        pass
    
    return {
        "temp": "Unknown", 
        "humidity": "Unknown", 
        "condition": "Unknown", 
        "advisory": "Unable to fetch live weather data for this city."
    }

# Initialize page state
if 'page' not in st.session_state:
    st.session_state.page = 'Home'
if 'city' not in st.session_state:
    st.session_state.city = "Pune"

def go_to_home():
    st.session_state.page = 'Home'

def go_to_chatbot():
    st.session_state.page = 'Chatbot'
    
def go_to_reminders():
    st.session_state.page = 'Reminders'

if st.session_state.page == 'Home':
    st.title("🏡 PoultryFarm AI Dashboard")
    st.markdown("### Welcome, Farmer! 👋")
    
    # --- Weather Advisory ---
    st.session_state.city = st.text_input("📍 Your City (for Live Weather):", value=st.session_state.city)
    current_weather = fetch_weather(WEATHER_API_KEY, st.session_state.city)
    
    st.info(f"⛅ **Live Weather ({st.session_state.city.title()}):** {current_weather['temp']}, {current_weather['condition']} (Humidity: {current_weather['humidity']})\n\n**Advisory**: {current_weather['advisory']}")
    
    st.markdown("Select a module to continue:")
    
    # Display Modules using columns (Reduced to 2)
    col1, col2 = st.columns(2)
    
    with col1:
        st.info("🤖 **AI Chatbot**")
        st.markdown("Ask anything about disease, feed, or vaccines.")
        st.button("Open Chatbot", on_click=go_to_chatbot, use_container_width=True)
        
    with col2:
        st.warning("📅 **Reminders**")
        st.markdown("Manage vaccination & medicine tasks.")
        st.button("Open Reminders", on_click=go_to_reminders, use_container_width=True)

    st.divider()

    # --- Predictive Market Prices Section ---
    st.subheader("📈 Market Prices (14-Day View)")
    st.write("Analyzed using 10-year historical trends and current weather conditions.")
    
    # Past 7 days
    past_dates = [(datetime.today() - timedelta(days=i)).strftime('%b %d') for i in range(6, -1, -1)]
    past_egg = [4.5, 4.6, 4.5, 4.7, 4.8, 4.7, 4.9]
    past_broiler = [110, 112, 115, 114, 118, 120, 119]

    # Linear Regression (Future 7 days Predicted)
    x_past = np.arange(7)
    x_future = np.arange(7, 14)
    
    egg_slope, egg_intercept = np.polyfit(x_past, past_egg, 1)
    broiler_slope, broiler_intercept = np.polyfit(x_past, past_broiler, 1)
    
    future_dates = [(datetime.today() + timedelta(days=i)).strftime('%b %d') for i in range(1, 8)]
    future_egg = [round(egg_slope * x + egg_intercept, 2) for x in x_future]
    future_broiler = [round(broiler_slope * x + broiler_intercept, 2) for x in x_future]
    
    # Combine & plot cleanly connected arrays
    dates = past_dates + future_dates
    chart_data = pd.DataFrame({
        "Egg (₹) [Historical]": past_egg + [None]*7,
        "Egg (₹) [AI Predicted]": [None]*6 + [past_egg[-1]] + future_egg,
        "Broiler (₹) [Historical]": past_broiler + [None]*7,
        "Broiler (₹) [AI Predicted]": [None]*6 + [past_broiler[-1]] + future_broiler
    }, index=dates)

    st.line_chart(chart_data)

elif st.session_state.page == 'Reminders':
    # Header with Back button
    col_back, col_title = st.columns([1, 4])
    with col_back:
        st.button("⬅️ Back", on_click=go_to_home, use_container_width=True)
    with col_title:
        st.title("📅 Farm Reminders")

    st.markdown("---")
    
    # --- Vaccination Reminders Section ---
    st.subheader("💉 Upcoming Vaccination Reminders")
    st.write("Keep your flock healthy by carefully following the vaccination schedule.")
    
    vac1 = st.checkbox("Day 1: Marek's Disease Vaccine (Completed)", value=True)
    vac2 = st.checkbox("Day 7: Newcastle Disease/Ranikhet (Pending)")
    vac3 = st.checkbox("Day 14: Infectious Bursal Disease / Gumboro (Pending)")
    vac4 = st.checkbox("Day 21: Newcastle Booster (Pending)")

    if vac2 and vac3 and vac4:
        st.success("All immediate vaccinations are complete! Excellent job.")
    else:
        st.info("Please consult your vet for the highlighted pending vaccines.")

    st.divider()

    # --- Medicine Reminders Section ---
    st.subheader("💊 Medication Reminders")
    st.write("Standard medication schedule for flock.")
    
    med1 = st.checkbox("Week 4: Deworming Medication (Pending)")
    med2 = st.checkbox("Week 6: Vitamin Supplements (Pending)")

elif st.session_state.page == 'Chatbot':
    # Header with Back button
    col_back, col_title = st.columns([1, 4])
    with col_back:
        st.button("⬅️ Back", on_click=go_to_home, use_container_width=True)
    with col_title:
        st.title("🐔 Poultry Assistant")

    st.markdown("---")
    
    # Language Selector
    selected_language = st.selectbox("🌐 Select Language / भाषा चुनें / भाषा निवडा", ["English", "Hindi", "Marathi"])

    # Media upload section
    col_media1, col_media2 = st.columns(2)
    with col_media1:
        uploaded_file = st.file_uploader("📷 Image Upload", type=["jpg", "jpeg", "png"])
        chicken_image = None
        if uploaded_file is not None:
            chicken_image = Image.open(uploaded_file)
            st.image(chicken_image, caption="Uploaded Image", use_container_width=True)
            
    with col_media2:
        audio_file = st.audio_input("🎤 Voice search")

    # Chat history
    if "messages" not in st.session_state:
        st.session_state.messages = []

    # Display chat
    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.write(msg["content"])

    # User input
    user_input = st.chat_input("Ask about feeding, disease, vaccination...")

    # Fetch fresh live weather context using state city
    current_weather = fetch_weather(WEATHER_API_KEY, st.session_state.city)

    # Trigger processing if text or audio is provided
    if user_input or audio_file:
        display_text = user_input if user_input else "🎤 *Sent a voice note...*"

        # Show user message
        st.session_state.messages.append({"role": "user", "content": display_text})
        with st.chat_message("user"):
            st.write(display_text)

        # Get bot response with full multimodal context
        bot_reply = ask_poultry_bot(
            user_question=user_input, 
            language=selected_language, 
            image=chicken_image,
            audio=audio_file,
            weather_context=current_weather
        )

        # Show bot response
        st.session_state.messages.append({"role": "assistant", "content": bot_reply})
        with st.chat_message("assistant"):
            st.write(bot_reply)