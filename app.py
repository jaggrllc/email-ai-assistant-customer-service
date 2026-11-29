import streamlit as st
import imaplib
import smtplib
import email
from email.message import EmailMessage
import re
import socket
from openai import OpenAI

st.set_page_config(page_title="AI Welcome Assistant", page_icon="🤖")
st.title("🤖 AI Customer Welcome Assistant")
st.write("Checks your Gmail for new Stripe/PayPal payments and sends a custom welcome email.")

with st.sidebar:
    st.header("🔑 Your Secret Keys")
    gmail_user = st.text_input("Your Gmail Address").strip()
    gmail_pass = st.text_input("Gmail App Password", type="password").strip().replace(" ", "")
    openai_key = st.text_input("OpenAI API Key", type="password").strip()

def extract_customer_email(text):
    emails = re.findall(r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}", text)
    for addr in emails:
        if "stripe.com" not in addr.lower() and "paypal.com" not in addr.lower() and addr.lower() != gmail_user.lower():
            return addr
    return None

def generate_welcome_email(client, customer_email):
    prompt = (
        f"Write a warm, friendly, one-time Welcome and Thank You for your order email "
        f"to a new customer ({customer_email}) who just signed up for our online marketing services. "
        f"Keep it upbeat, professional, and clear about next steps."
    )
    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": prompt}]
    )
    return response.choices.pop(0).message.content

def send_gmail(user, password, to_email, body):
    msg = EmailMessage()
    msg["Subject"] = "Welcome! Thank You for Your Order 🎉"
    msg["From"] = user
    msg["To"] = to_email
    msg.set_content(body)

    with smtplib.SMTP_SSL("://gmail.com", 465) as smtp:
        smtp.login(user, password)
        smtp.send_message(msg)

if st.button("🚀 Check for New Payments & Send Welcome"):
    if not (gmail_user and gmail_pass and openai_key):
        st.error("Please fill in your Gmail, App Password, and OpenAI Key in the sidebar first!")
    else:
        step = "1. Testing internet connection to Gmail"
        try:
            socket.gethostbyname("://gmail.com")
            
            step = "2. Logging into Gmail Inbox"
            mail = imaplib.IMAP4_SSL("://gmail.com", 993)
            mail.login(gmail_user, gmail_pass)
            mail.select("inbox")

            step = "3. Searching for Stripe or PayPal emails"
            _, data = mail.search(None, '(UNSEEN (OR FROM "stripe.com" FROM "paypal.com"))')
            raw_ids = data.pop(0)
            mail_ids = raw_ids.split() if raw_ids else []

            if not mail_ids:
                st.info("✅ Connected to Gmail! No new unread Stripe or PayPal payment emails found.")
            else:
                client = OpenAI(api_key=openai_key)
                for num in mail_ids:
                    step = "4. Reading payment email"
                    _, msg_data = mail.fetch(num, "(RFC822)")
                    first_item = msg_data.pop(0)
                    raw_email = first_item.pop(1) if isinstance(first_item, list) else first_item[1]
                    msg = email.message_from_bytes(raw_email)
                    
                    body = ""
                    if msg.is_multipart():
                        for part in msg.walk():
                            if part.get_content_type() == "text/plain":
                                body = part.get_payload(decode=True).decode(errors="ignore")
                                break
                    else:
                        body = msg.get_payload(decode=True).decode(errors="ignore")

                    customer_email = extract_customer_email(body)
                    if customer_email:
                        st.write(f"Found new customer: **{customer_email}**")
                        step = "5. Asking OpenAI to write the welcome email"
                        welcome_text = generate_welcome_email(client, customer_email)
                        
                        step = "6. Sending welcome email via Gmail"
                        send_gmail(gmail_user, gmail_pass, customer_email, welcome_text)
                        st.success(f"✅ Welcome email sent to {customer_email}!")
                    else:
                        st.warning("Found a payment email, but couldn't spot the customer's email address.")
            mail.logout()
        except Exception as e:
            st.error(f"Failed at [{step}]: {e}")
