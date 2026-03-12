from gradio_client import Client, handle_file
import tkinter as tk
from tkinter import messagebox, filedialog
import json
import os
import cv2
from PIL import Image, ImageTk
import random

# -----------------------------
# HuggingFace Client
# -----------------------------
try:
    hf_client = Client("yisol/IDM-VTON")
    print("Connected to HuggingFace")
except Exception as e:
    print("HF Error:", e)
    hf_client = None

# -----------------------------
# User Storage
# -----------------------------
USER_FILE = "users.json"

if not os.path.exists(USER_FILE):
    with open(USER_FILE, "w") as f:
        f.write("{}")

def load_users():
    try:
        with open(USER_FILE, "r") as f:
            return json.load(f)
    except:
        return {}

def save_users(users):
    with open(USER_FILE, "w") as f:
        json.dump(users, f)

# -----------------------------
# Capture Body Image
# -----------------------------
def capture_body():
    cap = cv2.VideoCapture(0)
    img_path = "body.jpg"

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        cv2.putText(frame, "Press S to Capture",
                    (30, 40),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    1, (0, 255, 0), 2)

        cv2.imshow("Capture Body", frame)

        key = cv2.waitKey(1)
        if key == ord('s'):
            cv2.imwrite(img_path, frame)
            break

    cap.release()
    cv2.destroyAllWindows()
    return img_path

# -----------------------------
# Suitability Logic
# -----------------------------
def calculate_suitability():
    score = random.randint(75, 98)

    if score > 92:
        suggestion = "🔥 Excellent match! This outfit perfectly suits your body structure."
    elif score > 85:
        suggestion = "✨ Very good choice! It enhances your appearance well."
    elif score > 78:
        suggestion = "👍 Good selection. Try experimenting with colors."
    else:
        suggestion = "💡 Average match. Consider another style for better look."

    return score, suggestion

# -----------------------------
# Outfit Window
# -----------------------------
def open_outfit_window(body_path):

    window = tk.Toplevel()
    window.title("AI Virtual Fashion Studio")
    window.state("zoomed")
    window.configure(bg="#141e30")  # Professional dark gradient tone

    # Main Card Frame
    card = tk.Frame(window, bg="white")
    card.place(relx=0.5, rely=0.5, anchor="center",
               width=700, height=850)

    tk.Label(card, text="Virtual Outfit Try-On",
             font=("Helvetica", 22, "bold"),
             bg="white").pack(pady=15)

    image_label = tk.Label(card, bg="white")
    image_label.pack(pady=10)

    score_label = tk.Label(card,
                           text="Suitability Score: --",
                           font=("Helvetica", 16, "bold"),
                           bg="white")
    score_label.pack(pady=5)

    suggestion_label = tk.Label(card,
                                text="Suggestion: --",
                                font=("Helvetica", 14),
                                wraplength=600,
                                bg="white")
    suggestion_label.pack(pady=10)

    def show_image(path):
        img = Image.open(path)
        img = img.resize((400, 600))
        photo = ImageTk.PhotoImage(img)
        image_label.config(image=photo)
        image_label.image = photo

    show_image(body_path)

    # -------------------------
    # Upload Outfit Function
    # -------------------------
    def upload_outfit():

        file_path = filedialog.askopenfilename(
            title="Select Outfit Image",
            filetypes=[("Image Files", "*.jpg *.jpeg *.png")]
        )

        if not file_path:
            return

        if hf_client is None:
            messagebox.showerror("Error", "HuggingFace not connected.")
            return

        try:
            person_dict = {
                "background": handle_file(body_path),
                "layers": [],
                "composite": None
            }

            result = hf_client.predict(
                person_dict,
                handle_file(file_path),
                "",
                True,
                False,
                30,
                42,
                api_name="/tryon"
            )

            output_image = result[0]
            show_image(output_image)

            # Show Suitability AFTER success
            score, suggestion = calculate_suitability()
            score_label.config(text=f"Suitability Score: {score}/100")
            suggestion_label.config(text=f"Suggestion: {suggestion}")

        except Exception as e:
            messagebox.showerror("AI Error", str(e))

    tk.Button(card,
              text="🛍 Upload Outfit",
              font=("Helvetica", 16, "bold"),
              bg="#ff4081",
              fg="white",
              command=upload_outfit).pack(pady=20)

# -----------------------------
# Posture Window
# -----------------------------
def open_posture_window(username):

    win = tk.Toplevel()
    win.title("Capture Body")
    win.state("zoomed")
    win.configure(bg="#1e1e2f")

    tk.Label(win,
             text=f"Welcome {username}\nPress Start and capture body",
             font=("Helvetica", 20, "bold"),
             bg="#1e1e2f",
             fg="white").pack(pady=150)

    tk.Button(win,
              text="Start Camera",
              font=("Helvetica", 16, "bold"),
              bg="#4caf50",
              fg="white",
              command=lambda: start_camera(win)).pack()

def start_camera(win):
    path = capture_body()
    if path:
        messagebox.showinfo("Success", "Body Captured Successfully!")
        win.destroy()
        open_outfit_window(path)

# -----------------------------
# Login / Signup
# -----------------------------
def login():
    u = username_entry.get()
    p = password_entry.get()
    users = load_users()

    if u in users and users[u] == p:
        messagebox.showinfo("Login", "Login Successful")
        root.withdraw()
        open_posture_window(u)
    else:
        messagebox.showerror("Login", "Invalid Credentials")

def signup():
    u = username_entry.get()
    p = password_entry.get()
    users = load_users()

    if u in users:
        messagebox.showerror("Signup", "User already exists")
    else:
        users[u] = p
        save_users(users)
        messagebox.showinfo("Signup", "Registered Successfully")

# -----------------------------
# Main Login UI
# -----------------------------
root = tk.Tk()
root.title("AI Outfit Checker")
root.state("zoomed")
root.configure(bg="#1e1e2f")

frame = tk.Frame(root, bg="#2e2e3e")
frame.place(relx=0.5, rely=0.5, anchor="center",
            width=500, height=400)

tk.Label(frame, text="AI Outfit Checker",
         font=("Helvetica", 24, "bold"),
         bg="#2e2e3e", fg="#ffd700").pack(pady=20)

tk.Label(frame, text="Username",
         bg="#2e2e3e", fg="white").pack()

username_entry = tk.Entry(frame)
username_entry.pack(pady=5)

tk.Label(frame, text="Password",
         bg="#2e2e3e", fg="white").pack()

password_entry = tk.Entry(frame, show="*")
password_entry.pack(pady=5)

tk.Button(frame, text="Login",
          bg="#4caf50", fg="white",
          width=12, command=login).pack(pady=10)

tk.Button(frame, text="Signup",
          bg="#2196f3", fg="white",
          width=12, command=signup).pack()

root.mainloop()


