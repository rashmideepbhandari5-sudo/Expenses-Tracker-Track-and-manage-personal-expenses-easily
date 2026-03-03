from tkinter import *
from tkinter import ttk
from PIL import ImageTk, Image
from src.services.auth_servies import handle_register
import os


def show_register_window(root):
    for widget in root.winfo_children():
        widget.destroy()

    def open_login():
        from src.windows.login import show_login_window

        show_login_window(root)

    def submit_register():

        form_data = {
            "fullname": name_input.get().lower(),
            "email": email_input.get().lower(),
            "password": password_input.get(),
            "confirm_password": confirm_input.get(),
        }

        response = handle_register(form_data)

        if response["status"] == "error":
            message_label.config(text=response["message"], style="Error.TLabel")
        else:
            message_label.config(text=response["message"], style="Success.TLabel")
            root.after(2000, open_login)

        message_frame.pack(fill="x", padx=60, pady=(5, 10), before=form)

    # ---------------- ROOT WINDOW ----------------
    root.title("Register")
    root.geometry("1200x700")
    root.minsize(900, 600)
    root.configure(bg="#ECEFF4")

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
    ttk.Label(card, text="Create your account", style="Title.TLabel").pack(pady=(0, 25))

    # ---------------- MESSAGE DIV ----------------

    message_frame = Frame(card, bg="white")
    message_label = ttk.Label(message_frame, text="", anchor="center")
    message_label.pack(fill="x")
    # (DO NOT PACK YET)
    message_frame.pack_forget()

    # ---------------- FORM ----------------
    form = Frame(card, bg="white")
    form.pack()

    # Row 1
    row1 = Frame(form, bg="white")
    row1.pack(pady=10)

    name_frame = Frame(row1, bg="white")
    name_frame.pack(side=LEFT, padx=15)

    ttk.Label(name_frame, text="Full name", style="Label.TLabel").pack(anchor="w")
    name_input = ttk.Entry(name_frame, width=35)
    name_input.pack()

    email_frame = Frame(row1, bg="white")
    email_frame.pack(side=LEFT, padx=15)

    ttk.Label(email_frame, text="Email address", style="Label.TLabel").pack(anchor="w")
    email_input = ttk.Entry(email_frame, width=35)
    email_input.pack()

    # Row 2
    row2 = Frame(form, bg="white")
    row2.pack(pady=10)

    pass_frame = Frame(row2, bg="white")
    pass_frame.pack(side=LEFT, padx=15)

    ttk.Label(pass_frame, text="Password", style="Label.TLabel").pack(anchor="w")
    password_input = ttk.Entry(pass_frame, width=35, show="•")
    password_input.pack()

    confirm_frame = Frame(row2, bg="white")
    confirm_frame.pack(side=LEFT, padx=15)

    ttk.Label(confirm_frame, text="Confirm password", style="Label.TLabel").pack(
        anchor="w"
    )
    confirm_input = ttk.Entry(confirm_frame, width=35, show="•")
    confirm_input.pack()

    # ---------------- BUTTONS ----------------
    btns = Frame(card, bg="white")
    btns.pack(pady=35)

    # FLAT GREEN PRIMARY BUTTON (NO BORDER)
    Button(
        btns,
        text="Create account",
        bg="#22C55E",
        fg="white",
        activebackground="#16A34A",
        activeforeground="white",
        font=("Segoe UI", 11, "bold"),
        border=0,
        highlightthickness=0,
        padx=24,
        pady=10,
        cursor="hand2",
        command=submit_register,
    ).pack(side=LEFT, padx=10)

    ttk.Button(
        btns,
        text="Back to login",
        style="Secondary.TButton",
        command=open_login,
        cursor="hand2",
    ).pack(side=LEFT, padx=10)
