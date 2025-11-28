# 🧑‍💻 SkillMatchAI: AI-Powered Resume Analyzer

## 🌟 Overview

**SkillMatchAI** is a web-based application designed to help job seekers bypass the initial screening stage of hiring—the **Applicant Tracking System (ATS)**.

The application allows users to upload their resume and paste a specific job description (JD). It then generates a comprehensive analysis report that includes an **ATS Compatibility Score**, a list of **Missing Skills** (categorized), and **Actionable Recommendations** for optimizing the resume to fit the JD and pass the automated filter.

## ✨ Features

* **Secure Authentication:** User registration and login managed securely with password hashing (**Werkzeug** and **Flask-Login**).
* **Document Processing:** Reliable text extraction from uploaded **PDF (.pdf)** and **Microsoft Word (.docx)** files (**PyMuPDF**, **python-docx**).
* **Expert Analysis Engine:** A **rule-based mock analysis engine** (implemented in `services.py`) that uses keyword matching and a pre-defined knowledge base to generate realistic and dynamic reports. (Note: The core analysis is offline, not using a live AI API).
* **Dashboard:** Personalized user dashboard to view submission forms and manage a history of all saved reports.
* **Report Management:** Features to **View**, **Delete**, and **Download** analysis reports as clean, client-side-generated PDF documents.
* **User Interface:** Modern, responsive dark theme built using **Tailwind CSS**, enhanced with dynamic particle effects.
* **Support:** Integrated **FAQ Chatbot** for immediate user assistance.

## 🛠️ Technology Stack

| Component | Technology | Description |
| :--- | :--- | :--- |
| **Backend** | **Python 3.9+** | Core programming language. |
| **Web Framework** | **Flask** | Lightweight microframework for routing and handling requests. |
| **Database** | **MongoDB** | NoSQL document database for flexible storage of user profiles and complex report data. |
| **Database Connector** | **Flask-PyMongo** | Handles the connection and operations with MongoDB. |
| **Frontend** | **HTML5, Jinja2, JavaScript** | Structure, dynamic content rendering, and client-side logic. |
| **Styling** | **Tailwind CSS** | Utility-first framework used for rapid, responsive dark theme design. |
| **Auth** | **Flask-Login, Werkzeug** | Session management and secure password hashing. |

## 🚀 Setup and Run Locally

Follow these steps to get a development copy of SkillMatchAI running on your local machine.

### 1. Prerequisites

* **Python 3.9+** (Installed and added to PATH)
* **MongoDB** (Community Server running locally, typically on port 27017)
* **Git**

### 2. Clone the Repository

```bash


3. Setup Virtual Environment
It is highly recommended to use a virtual environment to manage dependencies.

Bash

# Create the environment
python -m venv venv

# Activate the environment:
# Windows
venv\Scripts\activate
# macOS/Linux
source venv/bin/activate
4. Install Dependencies
Install all required Python packages:

Bash

pip install -r requirements.txt
5. Configure Environment Variables
Create a file named .env in the root directory of your project and add the following configuration settings:

# .env file content
SECRET_KEY='your_long_and_secret_key_here'
MONGO_URI='mongodb://localhost:27017/skillmatchai_db' 
(Note: Change skillmatchai_db if you want a different database name.)

6. Run the Application
Start the Flask development server:

Bash

python app.py
The application will now be running. Open your web browser and navigate to:

http://127.0.0.1:5000
# Clone the project (assuming you pushed to 'main')
git clone [https://github.com/yourusername/skillmatchai.git](https://github.com/yourusername/skillmatchai.git)
cd skillmatchai
