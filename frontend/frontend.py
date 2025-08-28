# frontend.py
import streamlit as st
import requests

BACKEND_URL = "http://127.0.0.1:9000"

st.set_page_config(page_title="Daily Motivation Buddy", page_icon="🌟")

st.title("🌟 Daily Motivation Buddy")
st.write("Your AI-powered mental wellness & productivity assistant.")

# Input form
mood = st.text_input("How are you feeling today?")
goal = st.text_input("What's your main goal for today?")

if st.button("Generate Motivation"):
    if mood and goal:
        response = requests.post(f"{BACKEND_URL}/generate", json={"mood": mood, "goal": goal})
        if response.status_code == 200:
            data = response.json()
            st.subheader("💬 Quote")
            st.write(data["quote"])

            st.subheader("📋 Plan")
            st.write(data["plan"])

            st.subheader("💡 Tip")
            st.write(data["tip"])
        else:
            st.error("Something went wrong: " + response.text)
    else:
        st.warning("Please enter both mood and goal.")

# Show history
st.subheader("📜 Past Motivations")
history_resp = requests.get(f"{BACKEND_URL}/history")
if history_resp.status_code == 200:
    history = history_resp.json()
    for entry in history:
        with st.expander(f"🕒 {entry['created_at']} | Mood: {entry['mood']} | Goal: {entry['goal']}"):
            st.write("💬 Quote:", entry["quote"])
            st.write("📋 Plan:", entry["plan"])
            st.write("💡 Tip:", entry["tip"])
