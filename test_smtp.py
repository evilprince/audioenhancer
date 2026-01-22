import smtplib
import ssl

smtp_server = "smtp.hostinger.com"
port = 465  # For SSL
sender_email = "admin@autolexica.de"
password = "Oggangs@20.04"

context = ssl.create_default_context()

try:
    print(f"Connecting to {smtp_server}...")
    with smtplib.SMTP_SSL(smtp_server, port, context=context) as server:
        server.set_debuglevel(1) # This shows the raw SMTP dialogue
        print("Attempting Login...")
        server.login(sender_email, password)
        print("Successfully authenticated!")
except Exception as e:
    print(f"\nError occurred: {e}")
