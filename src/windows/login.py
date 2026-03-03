from logging import root
from tkinter import *
from tkinter import ttk
from PIL import ImageTk, Image
import os
from src.services.auth_servies import handle_logic


def show_login_window(root):
    # Clear window
    for widget in root.winfo_children():
        widget.destroy()

    def open_register():
        from src.windows.register import show_register_window

        show_register_window(root)

    def open_dashboard():
        from src.windows.dashboard import show_dashboard_window

        show_dashboard_window(root)

    def summit_login():
        form_data = {
            "email": email_input.get().lower(),
            "password": password_input.get(),
        }

        response = handle_logic(form_data)

        if response["status"] == "error":
            message_label.config(text=response["message"], style="Error.TLabel")
        else:
            message_label.config(text=response["message"], style="Success.TLabel")
            root.after(2000, open_dashboard)

        message_frame.pack(fill="x", padx=60, pady=(5, 10), before=form)

    # ---------------- ROOT WINDOW ----------------

    root.title("Login")
    root.geometry("1200x700")
    root.minsize(900, 600)
    root.configure(bg="#F4EEEC")

    # ---------------- STYLE ----------------
    style = ttk.Style()
    style.theme_use("clam")

    style.configure("Card.TFrame", background="white")

    style.configure(
        "Title.TLabel",
        font=("Segoe UI", 22, "bold"),
        foreground="#1F2937",
        background="white",
    )

    style.configure(
        "Label.TLabel", font=("Segoe UI", 11), foreground="#374151", background="white"
    )

    style.configure("TEntry", font=("Segoe UI", 11), padding=10)

    style.configure("Secondary.TButton", font=("Segoe UI", 11), padding=10)

    style.configure(
        "Error.TLabel",
        font=("Segoe UI", 10),
        foreground="#991B1B",
        background="#FEE2E2",
        padding=10,
    )

    style.configure(
        "Success.TLabel",
        font=("Segoe UI", 10),
        foreground="#065F46",
        background="#DCFCE7",
        padding=10,
    )

    # ---------------- CENTER CARD ----------------
    wrapper = Frame(root, bg="#ECEFF4")
    wrapper.pack(fill="both", expand=True)

    card = ttk.Frame(wrapper, style="Card.TFrame")
    card.place(relx=0.5, rely=0.5, anchor="center", width=820)

    # ---------------- LOGO ----------------
    image_path = os.path.join(os.path.dirname(__file__), "../images/logo.ico")
    logo_image = Image.open(image_path).resize((90, 90))
    img = ImageTk.PhotoImage(logo_image)

    logo_label = Label(card, image=img, bg="white")
    logo_label.image = img
    logo_label.pack(pady=(30, 10))

    # ---------------- TITLE ----------------
    ttk.Label(card, text="Welcome back", style="Title.TLabel").pack(pady=(0, 25))
    # -----------------------message div--------------
    message_frame = Frame(card, bg="white")
    message_label = ttk.Label(message_frame, text="", anchor="center")
    message_label.pack(fill="x")
    # (DO NOT PACK YET)
    message_frame.pack_forget()

    # ---------------- FORM ----------------
    form = Frame(card, bg="white")
    form.pack()

    # Email
    email_frame = Frame(form, bg="white")
    email_frame.pack(pady=10)

    ttk.Label(email_frame, text="Email address", style="Label.TLabel").pack(anchor="w")
    email_input = ttk.Entry(email_frame, width=42)
    email_input.pack()

    # Password
    pass_frame = Frame(form, bg="white")
    pass_frame.pack(pady=10)

    ttk.Label(pass_frame, text="Password", style="Label.TLabel").pack(anchor="w")
    password_input = ttk.Entry(pass_frame, width=42, show="•")
    password_input.pack()

    # ---------------- BUTTONS ----------------
    btns = Frame(card, bg="white")
    btns.pack(pady=30)

    # LOGIN
    Button(
        btns,
        text="Login",
        bg="#2563EB",
        fg="white",
        activebackground="#1D4ED8",
        activeforeground="white",
        font=("Segoe UI", 11, "bold"),
        border=0,
        highlightthickness=0,
        padx=30,
        pady=10,
        cursor="hand2",
        command=summit_login,
    ).pack(side=LEFT, padx=10)

    # REGISTER
    Button(
        btns,
        text="Register",
        bg="#22C55E",
        fg="white",
        activebackground="#16A34A",
        activeforeground="white",
        font=("Segoe UI", 11, "bold"),
        border=0,
        highlightthickness=0,
        padx=30,
        pady=10,
        cursor="hand2",
        command=open_register,
    ).pack(side=LEFT, padx=10)
