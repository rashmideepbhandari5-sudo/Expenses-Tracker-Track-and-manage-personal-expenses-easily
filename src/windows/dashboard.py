from tkinter import *
from tkinter import ttk
from tkinter import messagebox
import matplotlib

matplotlib.use("TkAgg")
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import matplotlib.pyplot as plt
from src.services.product_validate_services import (
    validate_discount,
    validate_product_name,
    validate_product_price,
    validate_quantity,
)
from src.services.database_services import (
    check_item_exist,
    delete_item,
    insert_item,
    update_item,
    sell_item,
    get_monthly_sales_stats,
    read_item,
    get_inventory_status,
    get_item_quantities,
    get_monthly_sales_details,
)
from src.utilities.graphs import create_dashboard_charts
import os
from datetime import datetime


def show_dashboard_window(root):
    for widget in root.winfo_children():
        widget.destroy()

    root.title("Dashboard")
    root.geometry("1400x800")
    root.minsize(1000, 700)
    root.configure(bg="#ECEFF4")

    # --- STYLE ---
    style = ttk.Style()
    style.theme_use("clam")

    style.configure("Treeview", font=("Segoe UI", 10), rowheight=35, borderwidth=0)
    style.configure("Treeview.Heading", font=("Segoe UI", 11, "bold"), borderwidth=0)
    style.map("Treeview", background=[("selected", "#2563EB")])
    style.map("Treeview.Heading", background=[("#ECEFF4",)])

    # --- MAIN CONTAINER ---
    container = Frame(root, bg="#ECEFF4")
    container.pack(fill="both", expand=True, padx=20, pady=20)

    # --- HEADER ---
    header = Frame(container, bg="#ECEFF4")
    header.pack(fill="x", pady=(0, 20))

    Label(
        header,
        text="Dashboard",
        font=("Segoe UI", 24, "bold"),
        fg="#1F2937",
        bg="#ECEFF4",
    ).pack(anchor="w")

    # --- STAT CARDS ---
    stats_frame = Frame(container, bg="#ECEFF4")
    stats_frame.pack(fill="x", pady=(0, 20))

    # Fetch real monthly sales stats
    monthly_stats = get_monthly_sales_stats()

    stats = {
        "Total Items": {"value": "0", "color": "#3B82F6"},
        "Total Sales (this month)": {
            "value": "Rs. " + str(monthly_stats["total_revenue"]),
            "color": "#10B981",
        },
        "Items Sold (this month)": {
            "value": str(monthly_stats["items_sold"]),
            "color": "#F59E0B",
        },
    }

    for title, data in stats.items():
        card = Frame(stats_frame, bg="white", highlightthickness=0)
        card.pack(side=LEFT, fill="both", expand=True, padx=10)

        color_bar = Frame(card, bg=data["color"], height=4)
        color_bar.pack(fill="x")

        Label(card, text=title, font=("Segoe UI", 10), fg="#6B7280", bg="white").pack(
            anchor="w", padx=15, pady=(12, 5)
        )
        stat_value_label = Label(
            card,
            text=data["value"],
            font=("Segoe UI", 20, "bold"),
            fg="#1F2937",
            bg="white",
        )
        stat_value_label.pack(anchor="w", padx=15, pady=(0, 12))

        # Store reference for updating later
        if title == "Total Items":
            stats["Total Items"]["label"] = stat_value_label
        elif title == "Total Sales (this month)":
            stats["Total Sales (this month)"]["label"] = stat_value_label
        elif title == "Items Sold (this month)":
            stats["Items Sold (this month)"]["label"] = stat_value_label

    # --- CHARTS SECTION ---
    charts_label = Label(
        container,
        text="Analytics",
        font=("Segoe UI", 14, "bold"),
        fg="#1F2937",
        bg="#ECEFF4",
    )
    charts_label.pack(anchor="w", pady=(10, 10))

    charts_frame = Frame(container, bg="white", highlightthickness=0)
    charts_frame.pack(fill="both", expand=False, pady=(0, 20))

    def refresh_charts():
        """Re-fetch data from database and redraw the charts."""
        # Clear previous chart widgets
        for widget in charts_frame.winfo_children():
            widget.destroy()

        qty_data = get_item_quantities()
        item_names = qty_data["names"] if qty_data["names"] else ["No Data"]
        item_quantities = qty_data["quantities"] if qty_data["quantities"] else [0]

        inv_data = get_inventory_status()
        statuses = inv_data["statuses"]
        status_counts = inv_data["counts"]

        fig = create_dashboard_charts(
            item_names, item_quantities, statuses, status_counts
        )
        chart_canvas = FigureCanvasTkAgg(fig, master=charts_frame)
        chart_canvas.draw()
        chart_canvas.get_tk_widget().pack(fill="both", expand=True)
        plt.close(fig)

    # Initial chart render
    refresh_charts()

    # --- TABLE SECTION ---
    table_label = Label(
        container,
        text="Inventory Details",
        font=("Segoe UI", 14, "bold"),
        fg="#1F2937",
        bg="#ECEFF4",
    )
    table_label.pack(anchor="w", pady=(10, 10))

    # --- ACTION BUTTONS ---
    actions_frame = Frame(container, bg="#ECEFF4")
    actions_frame.pack(fill="x", pady=(0, 10))

    def on_add_product():

        # ================== Add Product Window ==================
        top = Toplevel(root)
        top.title("Add Product")
        top.geometry("500x750")
        top.configure(bg="#FFFFFF")
        top.resizable(False, True)

        # ================== Header ==================
        header_frame = Frame(top, bg="#3B82F6", height=80)
        header_frame.pack(fill="x")

        title = Label(
            header_frame,
            text="➕ Add New Product",
            font=("Segoe UI", 14, "bold"),
            bg="#3B82F6",
            fg="white",
        )
        title.pack(pady=16)

        # ================== Form Frame ==================
        form_frame = Frame(top, bg="#FFFFFF")
        # let form expand vertically so button area doesn't get pushed offscreen
        form_frame.pack(pady=15, padx=30, fill="both", expand=True)

        # ================== Function to create a row ==================
        def create_row(label_text, required=True):
            frame = Frame(form_frame, bg="#FFFFFF")
            frame.pack(pady=12, fill="x")

            label_text_display = label_text + (" *" if required else "")
            label = Label(
                frame,
                text=label_text_display,
                font=("Segoe UI", 11, "bold"),
                bg="#FFFFFF",
                fg="#1F2937",
            )
            label.pack(anchor="w", pady=(0, 5))

            entry = Entry(
                frame, width=35, font=("Segoe UI", 11), border=1, relief="solid"
            )
            entry.pack(fill="x", ipady=8)

            return entry

        # ================== Form Fields ==================
        name_entry = create_row("Product Name")
        price_entry = create_row("Price")
        quantity_entry = create_row("Quantity")
        category_entry = create_row("Category")
        description_entry = create_row("Description", required=False)
        discount_entry = create_row("Discount %", required=False)

        # ================== Save Function ==================
        def save_product():
            formdata = {
                "name": name_entry.get().strip(),
                "price": price_entry.get().strip(),
                "quantity": quantity_entry.get().strip(),
                "category": category_entry.get().strip(),
                "description": description_entry.get().strip(),
                "discount": discount_entry.get().strip() or "0",
            }

            if (
                formdata["name"] == ""
                or formdata["price"] == ""
                or formdata["quantity"] == ""
                or formdata["category"] == ""
                or formdata["discount"] == ""
            ):
                messagebox.showwarning("Warning", "Please fill all required fields!")
            else:
                is_valid = validate_product_name(formdata["name"])
                if is_valid:
                    messagebox.showerror("error", "please enter valid name")
                    return

                is_valid_price = validate_product_price(formdata["price"])
                if is_valid_price:
                    messagebox.showerror("error", "please enter valid price")
                    return

                is_valid_quantity = validate_quantity(formdata["quantity"])
                if is_valid_quantity:
                    messagebox.showerror("error", "please enter valid quantity")
                    return
                is_valid_discount = validate_discount(formdata["discount"])
                if is_valid_discount:
                    messagebox.showerror("error", "please enter valid discount")
                    return

                # VALIDATE PRODUCT
                value = check_item_exist(formdata["name"])
                if value == True:
                    messagebox.showerror("error", " product already exists !!!")

                result = insert_item(formdata)
                if result["status"] == "success":
                    # Reload table with all products from database
                    tree.delete(*tree.get_children())  # Clear existing items

                    reload_result = read_item()
                    if reload_result["status"] == "success":
                        for row in reload_result["data"]:
                            price = row[3]
                            discount_per = row[4]
                            quantity = row[5]
                            discount_amount = float(price) * (discount_per / 100)
                            total_price = "Rs.  " + str(
                                (price - discount_amount) * quantity
                            )
                            item_list = list(row)
                            item_list.append(total_price)
                            converted_item = tuple(item_list)
                            tree.insert("", END, values=converted_item)

                    messagebox.showinfo("Success", "Product Saved Successfully!")

                    # Update total items stat
                    total_count = len(tree.get_children())
                    stats["Total Items"]["value"] = str(total_count)
                    stats["Total Items"]["label"].config(text=str(total_count))

                    refresh_charts()
                    top.destroy()

                else:
                    messagebox.showerror("Error", result["message"])

        # ================== Buttons ==================
        button_frame = Frame(top, bg="#FFFFFF")
        button_frame.pack(pady=20, padx=30, fill="x")

        save_button = Button(
            button_frame,
            text="💾 Save Product",
            font=("Segoe UI", 12, "bold"),
            bg="#22C55E",
            fg="white",
            border=0,
            highlightthickness=0,
            width=20,
            pady=15,
            cursor="hand2",
            command=save_product,
        )
        save_button.pack(side="left", padx=15, expand=True)

        cancel_button = Button(
            button_frame,
            text="❌ Cancel",
            font=("Segoe UI", 12, "bold"),
            bg="#EF4444",
            fg="white",
            border=0,
            highlightthickness=0,
            width=20,
            pady=15,
            cursor="hand2",
            command=top.destroy,
        )
        cancel_button.pack(side="left", padx=15, expand=True)

    def on_sell():

        selected = tree.selection()
        if not selected:
            messagebox.showwarning("No selection", "Please select a product to sell")
            return

        item = tree.item(selected[0])
        product_name = item["values"][1]
        total_stock = int(float(item["values"][5]))  # Quantity is at index 5
        selling_quantity = 0
        discount_percentage = 0

        top = Toplevel(root)
        top.title(f"Sell {product_name}")
        top.geometry("500x680")
        top.configure(bg="#FFFFFF")
        top.resizable(False, False)

        # ================== Header ==================
        header_frame = Frame(top, bg="#3B82F6", height=80)
        header_frame.pack(fill="x")

        title = Label(
            header_frame,
            text=f"💰 Sell {product_name}",
            font=("Segoe UI", 18, "bold"),
            bg="#3B82F6",
            fg="white",
        )
        title.pack(pady=20)

        # ================== Content Frame ==================
        content_frame = Frame(top, bg="#FFFFFF")
        content_frame.pack(pady=15, padx=30, fill="x")

        # Product and stock info
        info_frame = Frame(content_frame, bg="#F0F4F8", relief="solid", bd=1)
        info_frame.pack(fill="x", pady=(0, 15))

        Label(
            info_frame,
            text=f"Total Stock Available: {total_stock} units",
            font=("Segoe UI", 11, "bold"),
            bg="#F0F4F8",
            fg="#1F2937",
        ).pack(anchor="w", padx=15, pady=10)

        # Quantity selector
        qty_label = Label(
            content_frame,
            text="Quantity to Sell",
            font=("Segoe UI", 11, "bold"),
            bg="#FFFFFF",
            fg="#1F2937",
        )
        qty_label.pack(anchor="w", pady=(5, 5))

        product_label = Label(
            content_frame,
            text=f"{selling_quantity} units",
            font=("Segoe UI", 22, "bold"),
            bg="#FFFFFF",
            fg="#3B82F6",
        )
        product_label.pack(pady=8)

        # Quantity buttons
        qty_button_frame = Frame(content_frame, bg="#FFFFFF")
        qty_button_frame.pack(fill="x", pady=(0, 15))

        def increase():
            nonlocal selling_quantity
            if selling_quantity < total_stock:
                selling_quantity += 1
                product_label.config(text=f"{selling_quantity} units")
            else:
                messagebox.showinfo("Info", "Reached maximum stock!")

        def decrease():
            nonlocal selling_quantity
            if selling_quantity > 0:
                selling_quantity -= 1
                product_label.config(text=f"{selling_quantity} units")

        Button(
            qty_button_frame,
            text="➖ Decrease",
            font=("Segoe UI", 10, "bold"),
            bg="#F0764A",
            fg="white",
            border=0,
            highlightthickness=0,
            padx=15,
            pady=10,
            cursor="hand2",
            command=decrease,
        ).pack(side="left", expand=True, padx=(0, 5))

        Button(
            qty_button_frame,
            text="➕ Increase",
            font=("Segoe UI", 10, "bold"),
            bg="#22C55E",
            fg="white",
            border=0,
            highlightthickness=0,
            padx=15,
            pady=10,
            cursor="hand2",
            command=increase,
        ).pack(side="left", expand=True, padx=(5, 0))

        # Confirm sell
        def confirm_sell():
            if selling_quantity == 0:
                messagebox.showwarning("Warning", "Please select a quantity to sell")
                return
            try:
                current_values = tree.item(selected[0])["values"]
                item_id = current_values[0]
                price = float(current_values[3])
                discount_per = float(current_values[4])
                discount_amount = price * (discount_per / 100)
                sale_total = (price - discount_amount) * selling_quantity

                # Persist to database
                result = sell_item(item_id, selling_quantity, sale_total)
                if result["status"] != "success":
                    messagebox.showerror("Error", result["message"])
                    return

                # Refresh the entire table from database
                tree.delete(*tree.get_children())
                reload_result = read_item()
                if reload_result["status"] == "success":
                    for row in reload_result["data"]:
                        r_price = row[3]
                        r_discount = row[4]
                        r_qty = row[5]
                        r_disc_amt = float(r_price) * (r_discount / 100)
                        r_total = "Rs.  " + str((r_price - r_disc_amt) * r_qty)
                        item_list = list(row)
                        item_list.append(r_total)
                        tree.insert("", END, values=tuple(item_list))

                # Update all stat cards
                total_count = len(tree.get_children())
                stats["Total Items"]["label"].config(text=str(total_count))

                updated_monthly = get_monthly_sales_stats()
                stats["Total Sales (this month)"]["label"].config(
                    text="Rs. " + str(updated_monthly["total_revenue"])
                )
                stats["Items Sold (this month)"]["label"].config(
                    text=str(updated_monthly["items_sold"])
                )

                messagebox.showinfo(
                    "Sold",
                    f"Sold {selling_quantity} of {product_name} for Rs. {sale_total}",
                )
                refresh_charts()
                top.destroy()
            except ValueError:
                messagebox.showerror("Error", "An error occurred")

        Button(
            content_frame,
            text="✅ Complete Sale",
            font=("Segoe UI", 12, "bold"),
            bg="#3B82F6",
            fg="white",
            border=0,
            highlightthickness=0,
            padx=20,
            pady=12,
            cursor="hand2",
            command=confirm_sell,
        ).pack(fill="x", pady=(5, 0))

    def on_edit():
        selected = tree.selection()
        if not selected:
            messagebox.showwarning("No selection", "Please select a product to edit")
            return

        # Get selected product info
        item = tree.item(selected[0])
        product_name = item["values"][1]
        prev_discount_str = item["values"][
            4
        ]  # Assuming Discount % is 5th column (index 4)
        # Remove % sign if present
        previous_discount = float(prev_discount_str.replace("%", ""))
        previous_quantity = int(float(item["values"][5]))  # Quantity is at index 5

        # ================== Edit Product Window ==================
        edit_top = Toplevel(root)
        edit_top.title(f"Edit Product: {product_name}")
        edit_top.geometry("500x600")
        edit_top.configure(bg="#FFFFFF")
        edit_top.resizable(False, False)

        # ================== Header ==================
        header_frame = Frame(edit_top, bg="#10B981", height=80)
        header_frame.pack(fill="x")

        title = Label(
            header_frame,
            text=f"✏️ Edit Product: {product_name}",
            font=("Segoe UI", 18, "bold"),
            bg="#10B981",
            fg="white",
        )
        title.pack(pady=20)

        # ================== Content Frame ==================
        content_frame = Frame(edit_top, bg="#FFFFFF")
        content_frame.pack(pady=15, padx=30, fill="x")

        # Current discount info
        info_frame = Frame(content_frame, bg="#F0F4F8", relief="solid", bd=1)
        info_frame.pack(fill="x", pady=(0, 20))

        Label(
            info_frame,
            text="Current Information",
            font=("Segoe UI", 11, "bold"),
            bg="#F0F4F8",
            fg="#1F2937",
        ).pack(anchor="w", padx=15, pady=(10, 5))

        Label(
            info_frame,
            text=f"Current Discount: {previous_discount}%",
            font=("Segoe UI", 11),
            bg="#F0F4F8",
            fg="#4B5563",
        ).pack(anchor="w", padx=15, pady=(0, 5))

        Label(
            info_frame,
            text=f"Current Quantity: {previous_quantity}",
            font=("Segoe UI", 11),
            bg="#F0F4F8",
            fg="#4B5563",
        ).pack(anchor="w", padx=15, pady=(0, 10))

        # New discount entry
        Label(
            content_frame,
            text="New Discount %",
            font=("Segoe UI", 11, "bold"),
            bg="#FFFFFF",
            fg="#1F2937",
        ).pack(anchor="w", pady=(15, 5))

        new_discount_var = StringVar()
        discount_entry = Entry(
            content_frame,
            textvariable=new_discount_var,
            font=("Segoe UI", 12),
            border=1,
            relief="solid",
            justify="center",
        )
        discount_entry.pack(fill="x", ipady=8, pady=(0, 15))
        discount_entry.focus()

        # New quantity entry
        Label(
            content_frame,
            text="New Quantity",
            font=("Segoe UI", 11, "bold"),
            bg="#FFFFFF",
            fg="#1F2937",
        ).pack(anchor="w", pady=(5, 5))

        new_quantity_var = StringVar()
        quantity_entry = Entry(
            content_frame,
            textvariable=new_quantity_var,
            font=("Segoe UI", 12),
            border=1,
            relief="solid",
            justify="center",
        )
        quantity_entry.pack(fill="x", ipady=8, pady=(0, 20))

        # Save Button Function
        def save_discount():
            new_discount = new_discount_var.get().strip()
            new_quantity = new_quantity_var.get().strip()

            if not new_discount and not new_quantity:
                messagebox.showwarning("Warning", "Enter at least one value to update")
                return

            try:
                # Validate discount
                new_discount_val = previous_discount
                if new_discount:
                    new_discount_val = float(new_discount)
                    if new_discount_val < 0 or new_discount_val > 100:
                        messagebox.showerror(
                            "Error", "Discount must be between 0 and 100%"
                        )
                        return

                # Validate quantity
                new_quantity_val = None
                if new_quantity:
                    new_quantity_val = int(new_quantity)
                    if new_quantity_val < 0:
                        messagebox.showerror("Error", "Quantity cannot be negative")
                        return

                current_values = tree.item(selected[0])["values"]
                item_id = current_values[0]
                price = float(current_values[3])
                final_quantity = (
                    new_quantity_val
                    if new_quantity_val is not None
                    else previous_quantity
                )

                # Recalculate total price
                discount_amount = price * (new_discount_val / 100)
                new_total = (price - discount_amount) * final_quantity
                new_total_price = "Rs.  " + str(new_total)

                # Update Discount column
                tree.set(selected[0], column="Discount %", value=new_discount_val)

                # Update Quantity column
                if new_quantity_val is not None:
                    tree.set(selected[0], column="Quantity", value=new_quantity_val)

                # Update Total Price column
                tree.set(selected[0], column="Total Price", value=new_total_price)

                # Update database
                is_updated = update_item(item_id, new_discount_val, new_quantity_val)
                if not is_updated:
                    messagebox.showerror("Error", "Failed to update in database")
                    return

                msg_parts = []
                if new_discount:
                    msg_parts.append(
                        f"Discount: {previous_discount}% → {new_discount_val}%"
                    )
                if new_quantity_val is not None:
                    msg_parts.append(
                        f"Quantity: {previous_quantity} → {new_quantity_val}"
                    )
                messagebox.showinfo("Saved", "\n".join(msg_parts))
                refresh_charts()
                edit_top.destroy()

            except ValueError:
                messagebox.showerror("Error", "Enter valid numbers")

        # Buttons
        button_frame = Frame(content_frame, bg="#FFFFFF")
        button_frame.pack(fill="x", pady=(20, 0))

        # Save Button
        Button(
            button_frame,
            text="💾 Save",
            font=("Segoe UI", 11, "bold"),
            bg="#10B981",
            fg="white",
            border=0,
            highlightthickness=0,
            padx=20,
            pady=10,
            cursor="hand2",
            command=save_discount,
        ).pack(side="left", fill="x", expand=True, padx=(0, 10))

        # Cancel Button
        Button(
            button_frame,
            text="❌ Cancel",
            font=("Segoe UI", 11, "bold"),
            bg="#EF4444",
            fg="white",
            border=0,
            highlightthickness=0,
            padx=20,
            pady=10,
            cursor="hand2",
            command=edit_top.destroy,
        ).pack(side="left", fill="x", expand=True)

    def on_delete():
        selected = tree.selection()
        if selected:
            values = tree.item(selected[0])["values"]
            is_deleted = delete_item(values[0])

            if is_deleted:
                tree.delete(selected[0])
                # Update total items stat
                total_count = len(tree.get_children())
                stats["Total Items"]["value"] = str(total_count)
                stats["Total Items"]["label"].config(text=str(total_count))
                refresh_charts()

            else:
                messagebox.showwarning("Warning", "unable to delete")
        else:
            messagebox.showwarning("Warning", "please select the item to delete")

    Button(
        actions_frame,
        text="➕ Add Product",
        bg="#22C55E",
        fg="white",
        font=("Segoe UI", 10, "bold"),
        border=0,
        highlightthickness=0,
        padx=15,
        pady=8,
        cursor="hand2",
        command=on_add_product,
    ).pack(side=LEFT, padx=5)

    Button(
        actions_frame,
        text="💰 Sell",
        bg="#3B82F6",
        fg="white",
        font=("Segoe UI", 10, "bold"),
        border=0,
        highlightthickness=0,
        padx=15,
        pady=8,
        cursor="hand2",
        command=on_sell,
    ).pack(side=LEFT, padx=5)

    Button(
        actions_frame,
        text="✏️ Edit",
        bg="#10B981",
        fg="white",
        font=("Segoe UI", 10, "bold"),
        border=0,
        highlightthickness=0,
        padx=15,
        pady=8,
        cursor="hand2",
        command=on_edit,
    ).pack(side=LEFT, padx=5)

    Button(
        actions_frame,
        text="🗑️ Delete",
        bg="#EF4444",
        fg="white",
        font=("Segoe UI", 10, "bold"),
        border=0,
        highlightthickness=0,
        padx=15,
        pady=8,
        cursor="hand2",
        command=on_delete,
    ).pack(side=LEFT, padx=5)

    def on_generate_bill():
        result = get_monthly_sales_details()
        if result["status"] != "success" or not result["data"]:
            messagebox.showinfo("No Sales", "No sales found for this month.")
            return

        # Create bill folder if it doesn't exist
        bill_dir = os.path.join(os.getcwd(), "bill")
        os.makedirs(bill_dir, exist_ok=True)

        now = datetime.now()
        month_name = now.strftime("%B_%Y")
        filename = f"bill_{month_name}.txt"
        filepath = os.path.join(bill_dir, filename)

        # Calculate totals
        total_revenue = sum(row[6] for row in result["data"])
        total_items_sold = sum(row[3] for row in result["data"])

        lines = []
        lines.append("=" * 70)
        lines.append(f"{'MONTHLY SALES BILL':^70}")
        lines.append(f"{'Expense Trader':^70}")
        lines.append("=" * 70)
        lines.append(f"  Month       : {now.strftime('%B %Y')}")
        lines.append(f"  Generated   : {now.strftime('%Y-%m-%d %H:%M:%S')}")
        lines.append("=" * 70)
        lines.append("")
        lines.append(
            f"  {'No.':<5} {'Item':<15} {'Category':<12} {'Qty':<6} {'Price':<10} {'Disc%':<7} {'Total':<12} {'Date'}"
        )
        lines.append("  " + "-" * 80)

        for idx, row in enumerate(result["data"], 1):
            sale_id, name, category, qty, price, discount, total, sale_date = row
            sale_date_str = str(sale_date)[:19]
            lines.append(
                f"  {idx:<5} {name:<15} {category:<12} {qty:<6} Rs.{price:<7} {discount:<7} Rs.{total:<9} {sale_date_str}"
            )

        lines.append("  " + "-" * 80)
        lines.append("")
        lines.append(f"  Total Items Sold : {total_items_sold}")
        lines.append(f"  Total Revenue    : Rs. {total_revenue}")
        lines.append("")
        lines.append("=" * 70)
        lines.append(f"{'Thank you for using Expense Trader!':^70}")
        lines.append("=" * 70)

        with open(filepath, "w", encoding="utf-8") as f:
            f.write("\n".join(lines))

        messagebox.showinfo("Bill Generated", f"Bill saved to:\n{filepath}")

    Button(
        actions_frame,
        text="🧾 Generate Bill",
        bg="#8B5CF6",
        fg="white",
        font=("Segoe UI", 10, "bold"),
        border=0,
        highlightthickness=0,
        padx=15,
        pady=8,
        cursor="hand2",
        command=on_generate_bill,
    ).pack(side=LEFT, padx=5)

    # --- SEARCH BAR ---
    search_frame = Frame(container, bg="#ECEFF4")
    search_frame.pack(fill="x", pady=(0, 10))

    Label(
        search_frame,
        text="🔍",
        font=("Segoe UI", 12),
        bg="#ECEFF4",
    ).pack(side=LEFT, padx=(0, 5))

    search_var = StringVar()
    search_entry = Entry(
        search_frame,
        textvariable=search_var,
        font=("Segoe UI", 11),
        border=1,
        relief="solid",
        width=30,
    )
    search_entry.pack(side=LEFT, ipady=6, padx=(0, 10))

    def perform_search(*args):
        query = search_var.get().strip().lower()
        # Clear existing items
        tree.delete(*tree.get_children())
        # Reload from database and filter
        result = read_item()
        if result["status"] == "success":
            for row in result["data"]:
                price = row[3]
                discount_per = row[4]
                quantity = row[5]
                discount_amount = float(price) * (discount_per / 100)
                total_price = "Rs.  " + str((price - discount_amount) * quantity)
                item_list = list(row)
                item_list.append(total_price)
                converted_item = tuple(item_list)

                if query == "":
                    tree.insert("", END, values=converted_item)
                else:
                    # Search across name, category, description
                    name = str(row[1]).lower()
                    category = str(row[2]).lower()
                    description = str(row[6]).lower() if row[6] else ""
                    if query in name or query in category or query in description:
                        tree.insert("", END, values=converted_item)

        # Update total items stat
        total_count = len(tree.get_children())
        stats["Total Items"]["label"].config(text=str(total_count))

    search_var.trace_add("write", perform_search)

    Button(
        search_frame,
        text="Clear",
        font=("Segoe UI", 10, "bold"),
        bg="#6B7280",
        fg="white",
        border=0,
        highlightthickness=0,
        padx=12,
        pady=6,
        cursor="hand2",
        command=lambda: search_var.set(""),
    ).pack(side=LEFT, padx=5)

    # --- TABLE ---
    table_frame = Frame(container, bg="white", highlightthickness=0)
    table_frame.pack(fill="both", expand=True)

    columns = (
        "ID",
        "name",
        "Category",
        "Price",
        "Discount %",
        "Quantity",
        "Description",
        "Total Price",
    )
    tree = ttk.Treeview(table_frame, columns=columns, show="headings", height=8)

    for col in columns:
        tree.heading(col, text=col)
        tree.column(col, anchor="center", width=100)

    result = read_item()
    if result["status"] == "success":
        for row in result["data"]:
            price = row[3]
            discount_per = row[4]
            quantity = row[5]
            discount_amount = float(price) * (discount_per / 100)
            total_price = "Rs.  " + str((price - discount_amount) * quantity)
            item_list = list(row)
            item_list.append(total_price)
            converted_item = tuple(item_list)

            tree.insert("", END, values=converted_item)

    # Update Total Items stat after loading from database
    total_count = len(tree.get_children())
    stats["Total Items"]["value"] = str(total_count)
    stats["Total Items"]["label"].config(text=str(total_count))

    # Scrollbar
    scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=tree.yview)
    tree.configure(yscroll=scrollbar.set)
    scrollbar.pack(side="right", fill="y")
    tree.pack(fill="both", expand=True)
