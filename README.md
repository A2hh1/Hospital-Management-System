# Hospital Management System

This repository contains a hospital management system prototype developed for academic and demonstration purposes.

It includes two parts:

- a **Python desktop application** built with `customtkinter`
- a **web login mockup** built with HTML, Tailwind CSS, and JavaScript

## Project Overview

The system simulates several hospital-related workflows through separate interface modules.

### Reception Module
- patient registration
- patient directory
- patient history
- order creation for pharmacy

### Pharmacy Module
- medication order management
- order status updates
- pharmacist notes

### Billing Module
- invoice generation
- payment tracking
- billing overview

## Repository Structure
HospitalManagementSystem/
├── desktop_app/
│   └── hospital_management_system.py
├── web_mockup/
│   └── index.html
│   └── pages/
│       ├── reception.html
│       ├── pharmacist.html
│       └── billing.html
├── requirements.txt
├── README.md
└── .gitignore

## Technologies Used
- Python
- customtkinter
- Tkinter
- HTML
- Tailwind CSS
- JavaScript

## How to Run the Desktop App
1. Install Python
2. Install the required package:
- pip install -r requirements.txt
3. Run the desktop application:
- python desktop_app/hospital_management_system.py

## Demo Login
The desktop application uses a simple demo login for local testing and UI navigation.

## Demo usernames
- reception
- pharmacy
- billing

## Demo password
- 123456

## Web Mockup
The web_mockup folder contains a front-end mockup of the hospital management system.
It includes:
a login page
reception page
pharmacist page
billing page

This part is included for interface demonstration and is not connected to a backend.

## Notes
- This project is intended for educational use
- Data is stored in memory during runtime and is not connected to a database
- Some features are simplified and included as prototypes