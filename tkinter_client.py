import tkinter as tk
from tkinter import messagebox
import requests
from datetime import datetime

def schedule_email():
    recipient = recipient_entry.get()
    subject = subject_entry.get()
    body = body_text.get("1.0", tk.END).strip()
    scheduled_time = time_entry.get()

    if not (recipient and subject and body and scheduled_time):
        messagebox.showerror("Error", "Please fill all fields.")
        return

    data = {
        "recipient": recipient,
        "subject": subject,
        "body": body,
        "scheduled_time": scheduled_time
    }

    try:
        response = requests.post("http://127.0.0.1:5000/schedule", json=data)
        messagebox.showinfo("Success", response.json().get("message", "Scheduled!"))
    except Exception as e:
        messagebox.showerror("Error", f"Could not connect to server: {e}")

root = tk.Tk()
root.title("📧 Email Scheduler")
root.geometry("400x500")

tk.Label(root, text="Recipient Email").pack(pady=5)
recipient_entry = tk.Entry(root, width=40)
recipient_entry.pack()

tk.Label(root, text="Subject").pack(pady=5)
subject_entry = tk.Entry(root, width=40)
subject_entry.pack()

tk.Label(root, text="Body").pack(pady=5)
body_text = tk.Text(root, height=10, width=40)
body_text.pack()

tk.Label(root, text="Schedule Time (YYYY-MM-DD HH:MM)").pack(pady=5)
time_entry = tk.Entry(root, width=40)
time_entry.pack()

tk.Button(root, text="Schedule Email", command=schedule_email, bg="#0078D7", fg="white").pack(pady=20)

root.mainloop()
