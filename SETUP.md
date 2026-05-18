# Sora Backend Setup

1. Create a Python virtual environment and activate it:
   python -m venv venv
   
2. Install dependencies:
   pip install -r requirements.txt

3. Initialize the database:
   python init_db.py

4. Start the FastAPI server:
   uvicorn main:app --reload --host 0.0.0.0 --port 8000

# Sora Frontend Setup

1. Navigate to the frontend directory:
   cd frontend

2. Install Node.js dependencies:
   npm install

3. Start the development server:
   npm start

# gork Setup (for LLM)

- Download and install gork from its official repository.
- Download a compatible open-source LLM (e.g., Llama.cpp, Mistral, etc.).
- Configure backend to communicate with gork for AI features.

# Access
- Open http://localhost:3000 in your browser for the frontend.
- The backend runs on http://localhost:8000

# Notes
- All tools and libraries used are free and open-source.
- For mobile access, use your phone’s browser on the same network.
