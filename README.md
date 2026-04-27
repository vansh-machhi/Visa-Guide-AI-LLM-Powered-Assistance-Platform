# Visa & Passport Assistance — Flask App

## Project Structure

```
visa_app/
├── app.py                  ← Flask backend (API routes)
├── requirements.txt        ← Python dependencies
├── templates/
│   └── index.html          ← Main HTML page
└── static/
    ├── style.css           ← All styles
    └── app.js              ← Frontend logic (routing, API calls, UI)
```

## Setup & Run

### 1. Activate your virtual environment
```
E:\myvenv\Scripts\activate
```

### 2. Install dependencies
```
pip install -r requirements.txt
```

### 3. Run the app
```
cd visa_app
python app.py
```

### 4. Open in browser
```
http://localhost:5000
```

## API Routes

| Method | Route | Description |
|--------|-------|-------------|
| GET  | `/` | Serve the main page |
| POST | `/api/passport-info` | Get passport documents, price, processing time |
| POST | `/api/visa-info` | Get AI-generated visa info for a section |
| POST | `/api/chat` | Multi-turn AI chat |

## How to Add a New Passport Service

1. Add entry to `PASSPORT_DATA` dict in `app.py`
2. Add a button in `templates/index.html` (inside the passport menu template)
3. Add metadata entry in `PASSPORT_DATA` in `static/app.js`

## How to Add a New Visa Country

Add the country name to the `COUNTRIES` list in both:
- `app.py` → `COUNTRIES`  
- `static/app.js` → `COUNTRIES`
