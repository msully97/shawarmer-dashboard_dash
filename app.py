import dash
from dash import dcc, html, Input, Output, State
import dash_bootstrap_components as dbc
import plotly.graph_objects as go
import pandas as pd
import base64
import io

app = dash.Dash(__name__, external_stylesheets=[dbc.themes.BOOTSTRAP])
server = app.server  # للـ deployment

app.index_string = '''
<!DOCTYPE html>
<html>
    <head>
        {%metas%}
        <title>{%title%}</title>
        {%favicon%}
        {%css%}
        <style>
            body {
                font-family: 'Segoe UI', sans-serif;
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                min-height: 100vh;
                padding: 20px;
            }
            .card { 
                background: white; 
                border-radius: 12px; 
                padding: 25px; 
                box-shadow: 0 8px 25px rgba(0,0,0,0.1);
                border-left: 5px solid #667eea;
                margin: 10px;
            }
        </style>
    </head>
    <body>
        {%app_entry%}
        <footer>{%config%}{%scripts%}{%renderer%}</footer>
    </body>
</html>
'''

header = html.Div([
    html.H1("🌯 Shawarmer - Optimizer Dashboard", 
            style={'textAlign': 'center', 'color': 'white'}),
    html.P("Upload your data files", 
           style={'textAlign': 'center', 'color': 'white'})
], style={'background': 'white', 'padding': '30px', 'borderRadius': '15px', 'marginBottom': '20px'})

upload_section = html.Div([
    dbc.Row([
        dbc.Col([
            html.H3("📈 Optimizer Forecast"),
            dcc.Upload(
                id='upload-opt',
                children=html.Button('Choose Files', style={
                    'background': 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
                    'color': 'white',
                    'padding': '12px 30px',
                    'border': 'none',
                    'borderRadius': '8px'
                }),
                multiple=True
            ),
            html.Div(id='opt-list')
        ], md=6),
        dbc.Col([
            html.H3("✅ Actual Sales"),
            dcc.Upload(
                id='upload-act',
                children=html.Button('Choose Files', style={
                    'background': 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
                    'color': 'white',
                    'padding': '12px 30px',
                    'border': 'none',
                    'borderRadius': '8px'
                }),
                multiple=True
            ),
            html.Div(id='act-list')
        ], md=6),
    ]),
    html.Div([
        html.Button('🚀 Generate', id='gen-btn', style={
            'background': 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
            'color': 'white',
            'padding': '15px 50px',
            'border': 'none',
            'borderRadius': '8px',
            'marginTop': '20px'
        })
    ], style={'textAlign': 'center'})
], style={'background': 'white', 'padding': '30px', 'borderRadius': '15px', 'marginBottom': '20px'})

app.layout = html.Div([
    header,
    upload_section,
    html.Div(id='output')
])

def parse_file(contents, filename):
    content_type, content_string = contents.split(',')
    decoded = base64.b64decode(content_string)
    try:
        if 'csv' in filename:
            return pd.read_csv(io.StringIO(decoded.decode('utf-8')))
        else:
            return pd.read_excel(io.BytesIO(decoded))
    except:
        return None

@app.callback(
    Output('opt-list', 'children'),
    Input('upload-opt', 'filename')
)
def update_opt(filenames):
    if filenames:
        return [html.Div(f"📄 {f}", style={'marginTop': '5px'}) for f in filenames]
    return ""

@app.callback(
    Output('act-list', 'children'),
    Input('upload-act', 'filename')
)
def update_act(filenames):
    if filenames:
        return [html.Div(f"📄 {f}", style={'marginTop': '5px'}) for f in filenames]
    return ""

@app.callback(
    Output('output', 'children'),
    Input('gen-btn', 'n_clicks'),
    State('upload-opt', 'contents'),
    State('upload-opt', 'filename'),
    State('upload-act', 'contents'),
    State('upload-act', 'filename'),
    prevent_initial_call=True
)
def generate(n, opt_c, opt_f, act_c, act_f):
    if not opt_c or not act_c:
        return html.Div("⚠️ Please upload files")
    
    opt_dfs = [parse_file(c, f) for c, f in zip(opt_c, opt_f)]
    act_dfs = [parse_file(c, f) for c, f in zip(act_c, act_f)]
    
    opt_df = pd.concat([df for df in opt_dfs if df is not None], ignore_index=True)
    act_df = pd.concat([df for df in act_dfs if df is not None], ignore_index=True)
    
    forecast = float(opt_df.iloc[-1].get('cumsum_production', 0))
    actual = float(act_df['Seekh_Size'].sum() if 'Seekh_Size' in act_df.columns else 0)
    error = actual - forecast
    
    return dbc.Container([
        dbc.Row([
            dbc.Col([
                html.Div([
                    html.H4("📊 FORECAST"),
                    html.H2(f"{forecast:.0f} kg", style={'color': '#667eea'})
                ], className='card')
            ], md=3),
            dbc.Col([
                html.Div([
                    html.H4("✅ ACTUAL"),
                    html.H2(f"{actual:.0f} kg", style={'color': '#667eea'})
                ], className='card')
            ], md=3),
            dbc.Col([
                html.Div([
                    html.H4("⚠️ ERROR"),
                    html.H2(f"{error:+.0f} kg", style={'color': '#4caf50' if error >= 0 else '#f44336'})
                ], className='card')
            ], md=3),
            dbc.Col([
                html.Div([
                    html.H4("📈 ACCURACY"),
                    html.H2(f"{(actual/forecast*100):.1f}%", style={'color': '#667eea'})
                ], className='card')
            ], md=3),
        ])
    ], fluid=True)

if __name__ == '__main__':
    app.run_server(debug=False, host='0.0.0.0', port=8080)
```

**4. Commit changes**

---

### **ج) عدل `requirements.txt`:**

**1. افتح `requirements.txt`**
**2. Edit واستبدله بده:**
```
dash
dash-bootstrap-components
pandas
plotly
openpyxl
gunicorn
```

**3. Commit changes**

---

## 🚀 **الخطوة 2: Deploy على Render**

**1. روح:** https://render.com

**2. اضغط:** "Get Started for Free"

**3. سجل** بـ GitHub

**4. بعد ما تسجل دخول، اضغط:** "New +" → "Web Service"

**5. Connect الـ Repository:**
- اختار `shawarmer-dashboard`
- اضغط "Connect"

**6. املى البيانات:**
- **Name:** `shawarmer-dashboard`
- **Environment:** Python 3
- **Build Command:** `pip install -r requirements.txt`
- **Start Command:** `gunicorn app:server`
- **Instance Type:** Free

**7. اضغط:** "Create Web Service"

---

## ⏳ **استنى 5-10 دقائق**

**هيظهر لك URL:**
```
https://shawarmer-dashboard.onrender.com
