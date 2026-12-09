# 🍽️ Smart Canteen Management System

\<p align="center">   \<b>A Smart Digital Food Ordering and Canteen Management Platform\</b> \</p>

## 📖 Project Overview

The **Smart Canteen Management System** is a web-based application developed using Python Flask to modernize the traditional college canteen ordering process.

It provides a digital platform where students can browse food items, add items to their cart, place orders, select payment methods, and track their order status.

The system also provides an administrator dashboard to manage food items, categories, student orders, food availability, and sales information.

The main goal is to reduce waiting time, minimize manual work, and make canteen operations more efficient.

## 🎯 Project Objectives

- Digitalize the traditional canteen ordering process.
- Reduce long queues and waiting time.
- Provide easy access to food menus and prices.
- Simplify order placement and tracking.
- Help administrators manage food items and orders.
- Maintain organized records of students, food items, and transactions.

## ✨ Features

### 👨‍🎓 Student Module

- Student registration and login.
- Secure password hashing.
- Browse food items and categories.
- Search and filter food items.
- View food descriptions and prices.
- Add food items to cart.
- Increase or decrease item quantities.
- Remove items from cart.
- Checkout and place orders.
- Choose Cash at Counter or simulated UPI payment.
- View order confirmation.
- Track active and previous orders.
- Manage profile and change password.

### 👨‍💼 Admin Module

- Secure administrator login.
- Admin dashboard with statistics.
- View total students and food items.
- View total orders and sales information.
- Add, edit, and delete food items.
- Upload food images.
- Manage food categories.
- Update food availability.
- View and manage customer orders.
- Update order status.
- Monitor canteen operations.

## 🔄 Order Status Workflow

Orders can move through the following stages:

1. Pending
2. Confirmed
3. Preparing
4. Ready for Pickup
5. Completed

Orders can also be cancelled.

## 🛠️ Technologies Used

| Technology       | Purpose                           |
| ---------------- | --------------------------------- |
| Python           | Backend programming               |
| Flask            | Web application framework         |
| HTML             | Webpage structure                 |
| CSS              | Styling and design                |
| JavaScript       | Frontend interactions             |
| Flask-SQLAlchemy | Database integration              |
| SQLite           | Database storage                  |
| Werkzeug         | Password hashing and security     |
| Git & GitHub     | Version control and collaboration |
| Pytest           | Testing framework dependency      |

## 🏗️ System Architecture

The application follows a modular Flask architecture.

```text
          STUDENT / ADMIN
                 |
                 v
          FRONTEND (HTML)
                 |
                 v
          FLASK APPLICATION
                 |
       ---------------------
       |         |         |
       v         v         v
    AUTH      STUDENT    ADMIN
    ROUTES     ROUTES    ROUTES
       |         |         |
       --------- | ---------
                 |
                 v
           ORDER MANAGEMENT
                 |
                 v
          SQLALCHEMY ORM
                 |
                 v
             SQLITE DB
```

## 📂 Project Structure

```text
Smart-canteen-System/
│
├── app.py
├── config.py
├── models.py
├── seed_data.py
├── requirements.txt
│
├── routes/
│   ├── __init__.py
│   ├── auth.py
│   ├── student.py
│   ├── orders.py
│   └── admin.py
│
├── templates/
│   ├── admin/
│   ├── student/
│   └── other HTML templates
│
├── static/
│   ├── css/
│   ├── js/
│   └── images/
│
├── instance/
│   └── canteen.db
│
└── README.md
```

## ⚙️ Installation and Setup

Follow these steps to run the project locally.

### Step 1: Clone the Repository

```bash
git clone https://github.com/Snehalatha282/Smart-canteen-System.git
```

### Step 2: Navigate to the Project Folder

```bash
cd Smart-canteen-System
```

### Step 3: Create a Virtual Environment

```bash
python -m venv venv
```

### Step 4: Activate the Virtual Environment

For Windows:

```bash
venv\Scripts\activate
```

### Step 5: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 6: Initialize the Database with Sample Data

```bash
python seed_data.py
```

This initializes the database and inserts sample data, as configured in the seed script.

### Step 7: Run the Application

```bash
python app.py
```

### Step 8: Open the Application

Open your browser and visit:

[http://127.0.0.1:5000/](http://127.0.0.1:5000/)

## 🔑 Demo Login Credentials

The following are example demonstration credentials. Verify them against your actual seed data before using them.

**Admin Account**

- Email: [admin@canteen.edu](mailto\:admin@canteen.edu)
- Password: admin123

**Student Account**

- Email: [rahul.cse@college.edu](mailto\:rahul.cse@college.edu)
- Password: student123

These are demonstration credentials only. Change or remove default credentials before deploying the application publicly.

## 💳 Payment Information

The application supports:

- **Cash at Counter:** Payment is recorded for counter collection.
- **UPI Simulation:** Demonstrates the payment flow using simulated payment status.

**Note:** UPI is a simulation and does not process real bank transactions.

## 🧪 Testing

The following functional areas can be tested:

- Student registration and login.
- Admin authentication.
- Food item management.
- Food availability management.
- Cart operations.
- Order placement.
- Payment method selection.
- Order status updates.
- Student order history.
- Database operations.

## 🚀 Future Enhancements

- Real UPI payment gateway integration.
- QR code-based order collection.
- Real-time order notifications.
- Online feedback and rating system.
- AI-based food recommendations.
- Sales analytics and reports.
- Mobile-friendly application enhancements.

## 👥 Team Members

This project is developed collaboratively by:

| Sl. No. | Team Member |
| ------- | ----------- |
| 1       | Snehalatha  |
| 2       | Varsha NG   |
| 3       | Shamitha HS |

## 🎓 Academic Project

Developed as part of an academic project to demonstrate web application development, database management, software engineering, testing, and project management concepts.

## 📌 Conclusion

The Smart Canteen Management System provides a convenient and efficient solution for college canteen operations. By bringing food ordering and administration into a digital platform, it helps save time, reduce manual effort, and improve the overall experience for students and canteen administrators.

---

\<p align="center">
&#x20; \<b>Made with ❤️ by the Smart Canteen Team\</b>
\</p>
