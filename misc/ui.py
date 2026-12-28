"""
Copyright (C) 2024 by Brightskies inc.

This file is part of Hands-On Chatbot.

All rights reserved.
"""
import os
import requests
import streamlit as st

API = os.getenv("API_URL", "http://localhost:8000")
st.image(os.path.join(os.path.dirname(__file__), "logo.png"))
messages = st.session_state.setdefault("messages", [])

for m in messages:
    st.chat_message(m["role"]).markdown(m["content"])

if prompt := st.chat_input("Message Chatbot ..."):
    st.chat_message("user").markdown(prompt)
    r = requests.post(f"{API}/ask", json={"question": prompt, "history": messages[-6:]}, timeout=600)
    if r.ok:
        data = r.json()
        sources = sorted({f"{c['source']} p.{c['page']}" for c in data["citations"]})
        text = data["answer"] + "\n\nSources: " + ", ".join(sources)
        messages += [{"role": "user", "content": prompt}, {"role": "assistant", "content": text}]
        st.chat_message("assistant").markdown(text)
    else:
        st.error(f"API error {r.status_code}. Check /ready.")
