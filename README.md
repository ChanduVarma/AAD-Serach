# ⚡ AAD Agent

Modern AAD management application featuring smart search, autocomplete, and MongoDB persistence.

---

## 🚀 Features

- Smart AAD submission
- Real-time autocomplete search
- Search by:
  - Country
  - AAD Keys
  - AAD Values
- Duplicate entry detection
- MongoDB integration
- Interactive Streamlit UI
- Smart grouped search results

---

## 🛠 Tech Stack

- Python
- Streamlit
- MongoDB
- PyMongo

---

## 📂 Project Structure

```bash
AADAgent/
│
├── app.py
├── database.py
├── agent.py
├── .env
├── requirements.txt
└── README.md
```

---

## ⚙️ Setup Instructions

### 1️⃣ Clone Repository

```bash
git clone https://github.com/ChanduVarma/AAD-Serach.git
```

### 2️⃣ Navigate to Project

```bash
cd AADAgent
```

### 3️⃣ Create Virtual Environment

```bash
python -m venv venv
```

### 4️⃣ Activate Virtual Environment

#### Windows

```bash
venv\Scripts\activate
```

### 5️⃣ Install Dependencies

```bash
pip install -r requirements.txt
```

### 6️⃣ Configure Environment Variables

Create `.env`

```env
MONGO_URI=YOUR_MONGO_URI
DB_NAME=YOUR_DB_NAME
COLLECTION_NAME=YOUR_COLLECTION_NAME
```

### 7️⃣ Run Application

```bash
streamlit run app.py
```

---

## 🔍 Search Capabilities

The application supports:

- Instant autocomplete suggestions
- Fuzzy matching
- Key-based search
- Value-based search
- Country-wise grouped results

---

## 📸 UI Preview
![img.png](img.png)
![img_1.png](img_1.png)


---

## 👩‍💻 Author

Navya Chandrika Allam

- LinkedIn:
  https://www.linkedin.com/in/navya-chandrika-allam-6a79a2112

---