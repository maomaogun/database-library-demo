# -*- coding: utf-8 -*-
"""啟動後端並自動開啟瀏覽器"""
import os, sys, threading, webbrowser
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.chdir(os.path.dirname(os.path.abspath(__file__)))
import uvicorn
from backend import app
threading.Timer(2.0, lambda: webbrowser.open("http://127.0.0.1:8000/")).start()
uvicorn.run(app, host="127.0.0.1", port=8000)
