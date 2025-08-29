import dash
from dash import html, dcc, Input, Output, State
import dash_bootstrap_components as dbc
import subprocess

# Function to call Ollama locally
def query_ollama(model, prompt):
    try:
        result = subprocess.run(
            ["ollama", "run", model],
            input=prompt.encode("utf-8"),
            capture_output=True,
            check=True
        )
        return result.stdout.decode("utf-8")
    
    except subprocess.CalledProcessError as e:
        return f"Error: {e.stderr.decode('utf-8')}"

# Dash app setup
app = dash.Dash(__name__, external_stylesheets=[dbc.themes.BOOTSTRAP])

app.layout = dbc.Container(
    [
        # Store conversation history
        dcc.Store(id="chat-history", data=[]),

        dbc.Row(
            dbc.Col(
                dbc.Card(
                    id="chat-card",
                    children=[
                        # Header
                        dbc.CardHeader(
                            dbc.Row(
                                [   
                                    dbc.Col(
                                        html.Label("Select a LLM Model:", style={"fontWeight": "bold"}),
                                        width="auto",
                                        align="center"
                                    ),

                                    dbc.Col(
                                        dcc.Dropdown(
                                            id="model-dropdown",
                                            options=[
                                                {"label": "Llama 2 (latest)", "value": "llama2:latest"},
                                                {"label": "Mistral (latest)", "value": "mistral:latest"},
                                            ],
                                            value="llama2:latest",
                                            clearable=False,
                                        ),
                                        width=6,
                                    ),

                                    dbc.Col(
                                        dbc.Button("Generate", id="generate-btn", color="primary", className="w-100"),
                                        width=3,
                                    )
                                ],
                                align="center",
                                justify="start"
                            )
                        ),

                        # Body
                        dbc.CardBody(
                            dcc.Textarea(
                                id="user-input",
                                placeholder="Type your question here...",
                                style={"width": "100%", "height": "120px"},
                            )
                        ),

                        # Footer
                        dbc.CardFooter(
                            html.Div(
                                id="conversation", 
                                style={
                                    "whiteSpace": "pre-wrap", 
                                    "maxHeight": "300px", 
                                    "overflowY": "auto"
                                }
                            )
                        ),
                    ],
                    className="shadow-lg",
                ),
                width=8,
            ),
            justify="center",
            align="center",   # vertical alignment
            style={"height": "100vh"},  # full screen height
        ),
    ],
    fluid=True,
)

# Callback for generating responses and updating history
@app.callback(
    Output("chat-history", "data"),
    Input("generate-btn", "n_clicks"),
    State("model-dropdown", "value"),
    State("user-input", "value"),
    State("chat-history", "data"),
    prevent_initial_call=True,
)

def generate_response(n_clicks, model, user_input, history):
    if not user_input:
        return history

    response = query_ollama(model, user_input)

    # Append to history
    history.append({"role": "user", "text": user_input})
    history.append({"role": "bot", "text": response})

    return history

# Callback to display conversation
@app.callback(
    Output("conversation", "children"),
    Input("chat-history", "data"),
)

def update_conversation(history):
    if not history:
        return "No conversation yet."
    
    messages = []
    for msg in history:
        if msg["role"] == "user":
            messages.append(html.Div(f"🧑 You: {msg['text']}", style={"fontWeight": "bold"}))
        else:
            messages.append(html.Div(f"🤖 Bot: {msg['text']}", style={"marginBottom": "10px"}))

    return messages

# Callback for dark/light mode toggle
@app.callback(
    Output("chat-card", "color"),
    Input("theme-switch", "value"),
)

def toggle_theme(dark_mode):
    return "dark" if dark_mode else "light"

if __name__ == "__main__":
    app.run_server(debug=False)