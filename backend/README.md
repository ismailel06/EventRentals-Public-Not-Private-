# EventRentals Platform

A premium P2P event material rental platform built with Django.

## 🚀 Setup Instructions for Local Development

Follow these steps to get the platform running on your own machine.

### 1. Prerequisites
Ensure you have the following installed:
* **Python** (version 3.10 or newer)
* **Git** 

### 2. Clone the Repository
Clone the project and navigate into the `backend` folder where the `manage.py` file is located:
```cmd
git clone https://github.com/ismailel06/EventRental.git
cd EventRental/backend
```

### 3. Set Up a Virtual Environment 
A virtual environment keeps the project's dependencies isolated.
```cmd
# Create the virtual environment (named "env")
python -m venv env

# Activate the virtual environment
# On Windows:
env\Scripts\activate
# On Mac/Linux:
source env/bin/activate
```
*Note: Once activated, you should see `(env)` at the beginning of your terminal prompt.*

### 4. Install Dependencies
Install all required Python packages from the `requirements.txt` file:
```cmd
pip install -r requirements.txt
```

### 5. Run Database Migrations
Django needs to build your local SQLite database based on the existing code structure (ORMs):
```cmd
python manage.py makemigrations
python manage.py migrate
```

### 6. Create a Superuser (Admin)
To access the premium Jazzmin dashboard (`/admin`), you need an admin account:
```cmd
python manage.py createsuperuser
```
Follow the prompts to set your username, email, and password.

### 7. Run the Server
Start the local development server:
```cmd
python manage.py runserver
```

You can now open your browser and visit:
* Main Platform: `http://localhost:8000/`
* Admin Dashboard: `http://localhost:8000/admin/`

---
### 🛑 Troubleshooting missing images?
If the site works but images are missing, this is normal! Since the `.gitignore` ignores user-uploaded files locally to save space, the `media/` folder wasn't pushed to GitHub. Make sure to upload new images for the rental items via the Admin dashboard or by creating a new listing on the site.
