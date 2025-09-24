import typer, os, requests
app = typer.Typer(help='CLI VM Admin Suite v2')
API_URL = os.environ.get('API_URL', 'http://localhost:8001')
API_KEY = os.environ.get('API_KEY', 'vm-admin-api')
TOKEN = None

@app.command()
def login(email: str, password: str):
    r = requests.post(f"{API_URL}/auth/login", json={'email': email, 'password': password})
    r.raise_for_status()
    data = r.json()
    global TOKEN
    TOKEN = data['access_token']
    typer.echo(f"Logado como {data['name']} ({data['role']})")

@app.command()
def sync_sap(scope: str = 'all'):
    headers={'X-API-Key': API_KEY}
    if TOKEN:
        headers['Authorization'] = f'Bearer {TOKEN}'
    r = requests.post(f"{API_URL}/integrations/sap/sync", json={'scope': scope}, headers=headers)
    typer.echo(r.json())

if __name__ == '__main__':
    app()
