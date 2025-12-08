from dash import Dash, html, dcc
import plotly.express as px
import pandas as pd
import redis
import json
import time
from dash.dependencies import Input, Output
# importing os module  
import os 

REDIS_PORT = os.getenv('REDIS_PORT', '6379')
REDIS_HOST = os.getenv('REDIS_HOST', 'localhost')
DASHBORD_PORT = os.getenv('DASHBOARD_PORT', '50127')

# print(f"REDIS_HOST: {REDIS_HOST}")

app = Dash(__name__)
r = redis.Redis(host=REDIS_HOST, port=REDIS_PORT, db=0)

app.layout = html.Div([
    html.H1('Dashboard', style={'textAlign': 'center'}),

    dcc.Graph(id='cpu-graph'),
    dcc.Graph(id='egress-graph'),
    dcc.Graph(id='memory-graph'),

    dcc.Interval(
        id='interval-component',
        interval=5*1000,   # 5 segundos
        n_intervals=0
    )
])

@app.callback(
    [
    Output('cpu-graph', 'figure'),
    Output('egress-graph', 'figure'),
    Output('memory-graph', 'figure')
     ],
    [Input('interval-component', 'n_intervals')]
)
def update_graphs(n):

    retrieved_bytes = r.get('2020085547-proj3-output')
    if not retrieved_bytes:
        return {}, {}, {}

    result = json.loads(retrieved_bytes.decode('utf-8'))

    cpu_cores = {key.split("-")[2]: result[key]
                 for key in result if key.startswith("avg-util-cpu")}

    df_cpu = pd.DataFrame(list(cpu_cores.items()), columns=['Core', 'Avg Usage'])
    fig_cpu = px.bar(df_cpu, x="Core", y="Avg Usage", title='Average CPU Usage per Core')

    df_egress = pd.DataFrame({
        "Egress_Traffic": ["VM1"],
        "percentage": [result["percent-network-egress"]]
    })
    fig_egress = px.bar(df_egress, x="percentage", y="Egress_Traffic", orientation='h', title='Percent Network Egress')

    df_memory_cached = pd.DataFrame({
        "Cache Memory Usage": ["VM1"],
        "percentage": [result["percent-memory-cached"]]
    })
    fig_memory = px.bar(df_memory_cached, x="percentage", y="Cache Memory Usage", orientation='h', title='Percent Memory Cached')

    fig_egress.update_layout(height=200)
    fig_memory.update_layout(height=200)

    fig_egress.update_yaxes(title_text='', showticklabels=False)
    fig_memory.update_yaxes(title_text='', showticklabels=False)

    fig_cpu.update_yaxes(range=[0, 100])   # valor m�ximo = 100
    fig_egress.update_xaxes(range=[0, 100])   # valor máximo = 100
    fig_memory.update_xaxes(range=[0, 100])   # valor máximo = 100

    return fig_cpu, fig_egress, fig_memory


if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=DASHBORD_PORT)
