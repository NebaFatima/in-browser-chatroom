# In-Browser Chatroom

Zero-install chat platform with role-based access. Admins create rooms and view member details; members join via link and remain anonymous (DeptID only).

## Tech Stack

**Backend:** Python, Flask, Flask-SocketIO  
**Frontend:** HTML, CSS, JavaScript (Socket.IO)  
**Storage:** In-memory (dicts), no external DB

## Features

- Admin registration and login (email-based)
- Room creation with UUID-based shareable links
- Member join via link (name, DeptID, roll number)
- Real-time messaging via WebSocket
- Role-based visibility: admin sees full member details, members see only DeptID
- Admin can end/close any room

## Run Locally

```bash
venv\Scripts\python app.py
```

Server starts on `http://0.0.0.0:5000`. Open the printed IP in a browser.

Works within the same **LAN** — any device (phone, tablet, laptop) connected to the same WiFi can access the chat via the admin's local IP.
