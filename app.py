import streamlit as st
import socket
import urllib.request

st.title("🔍 Network & DNS Diagnostic")

if st.button("Run Network Test"):
    # Test 1: Raw IP connection (no DNS needed)
    try:
        socket.create_connection(("8.8.8.8", 53), timeout=3)
        st.success("✅ Raw Internet (8.8.8.8): CONNECTED")
    except Exception as e:
        st.error(f"❌ Raw Internet (8.8.8.8): BLOCKED ({e})")

    # Test 2: Standard Web HTTPS (google.com)
    try:
        urllib.request.urlopen("https://google.com", timeout=3)
        st.success("✅ Standard Web (google.com): CONNECTED")
    except Exception as e:
        st.error(f"❌ Standard Web (google.com): BLOCKED ({e})")

    # Test 3: Gmail IMAP DNS
    try:
        ip = socket.gethostbyname("://gmail.com")
        st.success(f"✅ Gmail IMAP DNS: RESOLVED ({ip})")
    except Exception as e:
        st.error(f"❌ Gmail IMAP DNS: FAILED ({e})")
