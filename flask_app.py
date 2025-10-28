from flask import Flask, request, jsonify
from apscheduler.schedulers.background import BackgroundScheduler
from datetime import datetime
import mysql.connector
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import configparser
from dateutil import parser as dateparser

app = Flask(__name__)

# Load config
config = configparser.ConfigParser()
config.read('config.ini')

# MySQL connection
db = mysql.connector.connect(
    host=config['mysql']['host'],
    user=config['mysql']['user'],
    password=config['mysql']['password'],
    database=config['mysql']['database']
)
cursor = db.cursor()

# Email config
sender_email = config['email']['sender_email']
sender_password = config['email']['sender_password']
smtp_server = config['email']['smtp_server']
smtp_port = int(config['email']['smtp_port'])

# APScheduler
scheduler = BackgroundScheduler()
scheduler.start()

def send_email_job(email_id, recipient, subject, body):
    try:
        message = MIMEMultipart()
        message['From'] = sender_email
        message['To'] = recipient
        message['Subject'] = subject
        message.attach(MIMEText(body, 'plain'))

        with smtplib.SMTP(smtp_server, smtp_port) as server:
            server.starttls()
            server.login(sender_email, sender_password)
            server.send_message(message)

        cursor.execute("UPDATE scheduled_emails SET status = 'sent' WHERE id = %s", (email_id,))
        db.commit()
        print(f"✅ Email sent to {recipient}")
    except Exception as e:
        cursor.execute("UPDATE scheduled_emails SET status = 'failed' WHERE id = %s", (email_id,))
        db.commit()
        print(f"❌ Error sending email: {e}")

@app.route('/schedule', methods=['POST'])
def schedule_email():
    data = request.get_json()
    recipient = data['recipient']
    subject = data['subject']
    body = data['body']
    scheduled_time = dateparser.parse(data['scheduled_time'])

    # Store in DB
    cursor.execute(
        "INSERT INTO scheduled_emails (recipient, subject, body, scheduled_time) VALUES (%s, %s, %s, %s)",
        (recipient, subject, body, scheduled_time)
    )
    db.commit()
    email_id = cursor.lastrowid

    # Schedule job
    scheduler.add_job(
        send_email_job,
        'date',
        run_date=scheduled_time,
        args=[email_id, recipient, subject, body]
    )

    return jsonify({"message": "Email scheduled successfully!", "email_id": email_id})

@app.route('/emails', methods=['GET'])
def get_emails():
    cursor.execute("SELECT * FROM scheduled_emails ORDER BY id DESC")
    rows = cursor.fetchall()
    emails = [
        {"id": r[0], "recipient": r[1], "subject": r[2], "body": r[3], "scheduled_time": str(r[4]), "status": r[5]}
        for r in rows
    ]
    return jsonify(emails)

if __name__ == '__main__':
    app.run(debug=True)
