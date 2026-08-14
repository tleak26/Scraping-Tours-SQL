import requests
import selectorlib
import smtplib, ssl
import os
import time
import sqlite3

# -------------------- CONFIG --------------------
URL = "http://programmer100.pythonanywhere.com/tours/"
HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_10_1) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/39.0.2171.95 Safari/537.36'
}
DB_FILE = "data.db"
EXTRACT_YAML = "extract.yaml"

# Read email settings from environment variables instead of hardcoding a
# personal address in source:
#   export EMAIL_USERNAME="you@gmail.com"   (macOS/Linux)
#   export PASSWORD="your-app-password"
#   $env:EMAIL_USERNAME = "you@gmail.com"     (Windows PowerShell)
#   $env:PASSWORD = "your-app-password"
EMAIL_USERNAME = os.getenv("EMAIL_USERNAME")
EMAIL_PASSWORD = os.getenv("PASSWORD")  # Set this environment variable
EMAIL_RECEIVER = EMAIL_USERNAME
EMAIL_SUBJECT = "New Tours Found!"

# -------------------- DATABASE --------------------
connection = sqlite3.connect(DB_FILE)
cursor = connection.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS events (
    band TEXT,
    city TEXT,
    date TEXT
)
""")
connection.commit()

# -------------------- FUNCTIONS --------------------
def scrape(url):
    response = requests.get(url, headers=HEADERS)
    return response.text

def extract(source):
    extractor = selectorlib.Extractor.from_yaml_file(EXTRACT_YAML)
    data = extractor.extract(source)
    if isinstance(data, list):
        return data
    elif isinstance(data, dict):
        return [data]
    else:
        return []

def read(row):
    band, city, date = row
    cursor.execute(
        "SELECT * FROM events WHERE band=? AND city=? AND date=?",
        (band, city, date)
    )
    return cursor.fetchall()

def store(row):
    cursor.execute("INSERT INTO events VALUES(?,?,?)", row)
    connection.commit()

def send_email(new_tours):
    if not new_tours or not EMAIL_USERNAME or not EMAIL_PASSWORD:
        print("No new tours to email, or email credentials not set.")
        return

    message = f"Subject: {EMAIL_SUBJECT}\n\nNew tours found:\n" + "\n".join(new_tours)
    context = ssl.create_default_context()

    try:
        with smtplib.SMTP_SSL("smtp.gmail.com", 465, context=context) as server:
            server.login(EMAIL_USERNAME, EMAIL_PASSWORD)
            server.sendmail(EMAIL_USERNAME, EMAIL_RECEIVER, message)
    except Exception as e:
        print("Error sending email:", e)
    else:
        print(f"Email sent for {len(new_tours)} new tours!")

# -------------------- MAIN LOOP --------------------
if __name__ == "__main__":
    while True:
        try:
            # Scrape the page
            scraped = scrape(URL)

            # Extract tours using selectorlib
            extracted = extract(scraped)

            # Filter out invalid entries
            tours = [
                t for t in extracted
                if isinstance(t, dict) and t.get("band") and t.get("city") and t.get("date")
            ]

            if not tours:
                print("No tours found on this scrape.")
            else:
                print(f"Found {len(tours)} tour(s).")

            new_tours_to_email = []

            for tour in tours:
                row = [tour["band"].strip(), tour["city"].strip(), tour["date"].strip()]

                if not read(row):
                    store(row)
                    new_tours_to_email.append(f"{row[0]}, {row[1]}, {row[2]}")
                    print("New tour added:", row)
                else:
                    print("Tour already exists in DB:", row)

            # Send one summary email for all new tours
            if new_tours_to_email:
                send_email(new_tours_to_email)
            else:
                print("No new tours to email.")

            # Sleep before next iteration
            time.sleep(2)

        except KeyboardInterrupt:
            print("Scraper stopped by user.")
            break
        except Exception as e:
            print("Error during scraping loop:", e)
            time.sleep(5)  # wait before retrying
