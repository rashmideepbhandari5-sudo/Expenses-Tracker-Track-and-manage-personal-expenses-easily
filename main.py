from tkinter import Tk
from src.windows.login import show_login_window

if __name__ == "__main__":
    root = Tk()
    root.title("Expense Trader")
    root.iconbitmap(r"src/images/logo.ico")
    show_login_window(root)
    root.mainloop()
