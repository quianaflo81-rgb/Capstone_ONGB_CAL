# Student Performance Dashboard

This is a modularized Streamlit app for student performance visualization and AI-assisted chart analysis.

## Structure

```text
student_dashboard_modular/
├── app.py
├── requirements.txt
├── README.md
├── data/
│   └── student.csv              # put your CSV here
└── src/
    ├── __init__.py
    ├── ai.py
    ├── charts.py
    ├── components.py
    ├── config.py
    ├── data_loader.py
    ├── filters.py
    ├── metrics.py
    └── sidebar.py
```

## Run

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Environment variables

Create a `.env` file in the project root if you want AI chart analysis:

```env
APP_PASSWORD=MACSS
OPENAI_API_KEY=your_api_key_here
```

The app expects your data file at:

```text
./data/student.csv
```
