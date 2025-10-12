# Scraping Tours SQL

A Python project that **scrapes tour information** from a website, stores it in a **SQLite database**, and sends an **email notification** when new tours are found.  
This project is ideal for keeping track of upcoming events for favorite bands automatically.

---

## Features

- Scrapes tours from [http://programmer100.pythonanywhere.com/tours/](http://programmer100.pythonanywhere.com/tours/)
- Extracts:
  - Band name
  - City
  - Date
- Stores tours in a **SQLite database** (`data.db`) to prevent duplicates.
- Sends **email notifications** for newly discovered tours.
- Runs in a loop to continuously check for new tours.
- Uses **SelectorLib** for robust CSS-based extraction.

---

## Project Structure

.
├── main.py # Main scraping and emailing script
├── extract.yaml # SelectorLib extraction template
├── data.db # SQLite database storing tours (auto-generated)
├── data.txt # Optional example of scraped data
├── README.md

---

## Requirements

- Python 3.7+
- [requests](https://pypi.org/project/requests/)
- [selectorlib](https://pypi.org/project/selectorlib/)
- [sqlite3](https://docs.python.org/3/library/sqlite3.html) (built-in)
- Gmail account for sending emails

Install dependencies with:

```bash
pip install requests selectorlib

Setup
Email configuration:

Set your Gmail password as an environment variable:

Windows (PowerShell):
setx PASSWORD "your_gmail_password"

Note: For Gmail accounts with 2FA, create an App Password.

Update the email settings in main.py if needed:
EMAIL_USERNAME = "your_email@gmail.com"
EMAIL_RECEIVER = "recipient_email@gmail.com"
EMAIL_SUBJECT = "New Tours Found!"

Usage

Run the scraper:
python main.py

The scraper will:
Scrape the website.
Extract tour data using extract.yaml.
Store new tours in data.db.
Send a single email with all new tours found.
Repeat every 2 seconds (configurable).

Stop the script with Ctrl+C.

How It Works

Scraping: requests downloads the HTML from the tours page.
Extraction: SelectorLib parses the HTML based on extract.yaml to extract tour info.
Database: SQLite stores each tour uniquely to avoid duplicates.
Email Notification: Newly found tours are sent via Gmail.

Example Data

data.txt:

Feng Suave, Minimalia City, 5.5.2089
Lions of the IDE, Clone City, 6.5.2088
