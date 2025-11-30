# Deployment Instructions

## Option 1: Render.com (Recommended)
1.  **Push to GitHub**:
    - Initialize a git repo in `d:\المستوئ السادس\Computer vision\try_on`.
    - Commit all files.
    - Push to a new GitHub repository.
2.  **Create Web Service on Render**:
    - Go to [dashboard.render.com](https://dashboard.render.com).
    - Click **New +** -> **Web Service**.
    - Connect your GitHub repository.
3.  **Configure**:
    - **Root Directory**: `project/backend`
    - **Build Command**: `pip install -r requirements.txt`
    - **Start Command**: `uvicorn main:app --host 0.0.0.0 --port $PORT`
4.  **Deploy**: Click **Create Web Service**.
5.  **Access**: Render will provide a URL (e.g., `https://try-on.onrender.com`).

## Option 2: Local Tunnel (Quick Test)
If you want a public URL immediately without deploying:
1.  Install ngrok: [ngrok.com](https://ngrok.com)
2.  Run the app locally: `run.bat`
3.  In a new terminal, run: `ngrok http 8000`
4.  Copy the forwarding URL (e.g., `https://abcd-123.ngrok-free.app`).
5.  Open that URL on your phone or share it.
