# Gunicorn configuration for production
import multiprocessing
import os

# Server socket
bind = "0.0.0.0:5000"
backlog = 2048

# Worker processes
workers = multiprocessing.cpu_count() * 2 + 1
worker_class = "sync"
worker_connections = 1000
timeout = 60
keepalive = 2

# Logging
accesslog = "-"
errorlog = "-"
loglevel = "info"

# Process naming
proc_name = "model-inference"

# Server mechanics
daemon = False
pidfile = None
umask = 0
user = None
group = None
tmp_upload_dir = None

# SSL (uncomment for production HTTPS)
# keyfile = "/path/to/keyfile.key"
# certfile = "/path/to/certfile.crt"

# Server hooks
def on_starting(server):
    print("Starting Model Inference Server...")

def when_ready(server):
    print("Server is ready. Spawning workers")

def on_exit(server):
    print("Server shutting down")
