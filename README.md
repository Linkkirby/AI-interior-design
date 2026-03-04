# AI Interior Stylist

A full-stack AI web application that reimagines empty room images using generative AI (Stable Diffusion + ControlNet) via ComfyUI.

## Features
- **AI Redesign**: Upload a 2D image of a room and select a design aesthetic.
- **Geometry Preservation**: Uses ControlNet Depth/MLSD to maintain architectural integrity.
- **Real-time Feedback**: Loading states and status polling for a smooth UX.
- **Gallery**: View and browse past generation history.

## Architecture
- **Frontend**: Vanilla JS, HTML5, CSS3 (Modern Glassmorphism Design).
- **Backend**: Python, Flask, SQLAlchemy.
- **Database**: SQLite.
- **AI Engine**: ComfyUI (Running SDXL 1.0 + ControlNet).

## Setup Instructions
1. **Clone the repository**:
   ```bash
   git clone <repo-url>
   cd ai-interior-stylist
   ```
2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```
3. **Start ComfyUI**:
   Ensure ComfyUI is running locally on `http://127.0.0.1:8188`.
4. **Run the Flask App**:
   ```bash
   python app.py
   ```
5. **Access the App**:
   Open `http://127.0.0.1:5000` in your browser.

## Portfolio Significance
This project demonstrates competency in:
- Integrating complex AI workflows into production-ready web apps.
- Managing asynchronous state in a vanilla frontend.
- Scalable backend architecture with relational data persistence.
