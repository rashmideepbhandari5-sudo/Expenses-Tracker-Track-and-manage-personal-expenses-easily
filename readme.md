# Expense Tracker

A desktop application built with Python and Tkinter for tracking and managing expenses, with user authentication, a dashboard with visual graphs, and bill generation.

## Features

- User registration & login (with hashed passwords)
- Dashboard with expense tracking
- Visual graphs using Matplotlib
- Bill generation (saved as `.txt` files)

## Tech Stack

- **Python 3**
- **Tkinter** — GUI framework
- **Matplotlib** — Charts and graphs
- **Passlib** — Secure password hashing

## Project Structure

```
main.py              # Application entry point
src/
├── services/        # Auth, database, and validation logic
├── utilities/       # Graphing and helper utilities
├── windows/         # GUI screens (login, register, dashboard)
└── images/          # App icons and images
bill/                # Generated bill files
```

## Getting Started

### Prerequisites

- Python 3.x installed on your system

### Setup

1. Open a terminal in the project directory.

2. Create a virtual environment:
   ```bash
   python -m venv venv
   ```

3. Activate the virtual environment:
   ```bash
   venv\Scripts\activate.bat
   ```

4. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

5. Run the application:
   ```bash
   python main.py
   ```
