import uvicorn
import sys
import os
# This line tells Python: "also look inside the app/ folder"
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "app"))

if __name__ == '__main__':
    uvicorn.run('app.main:app', host='0.0.0.0', port=8000, reload=True)
