# run.py
from app import app

if __name__ == '__main__':
    print("="*50)
    print("🚀 Healthcare Management System Starting...")
    print("="*50)
    print("📍 Access URL: http://localhost:5000")
    print("📍 Press CTRL+C to stop the server")
    print("="*50)
    
    app.run(
        host='localhost',
        port=5000,
        debug=True
    )