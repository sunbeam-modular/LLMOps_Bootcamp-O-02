"""Day 9: load test the RAG API with Locust.

    locust -f serving/locustfile.py --host http://localhost:8000
    locust -f serving/locustfile.py --host http://localhost:8000 --headless -u 20 -r 5 -t 2m   # CLI mode
"""

import os
import random

from locust import HttpUser, between, task

QUESTIONS = [
    "What is a Docker image?",
    "What does a readiness probe do in Kubernetes?",
    "What is semantic caching in an LLM gateway?",
    "How does vLLM manage the KV cache?",
    "What is a golden dataset?",
    "What is prompt injection?",
]
HEADERS = {"X-API-Key": os.getenv("API_KEY", "")} if os.getenv("API_KEY") else {}


class RagUser(HttpUser):
    wait_time = between(0.5, 2)

    @task(8)
    def chat(self):
        self.client.post("/chat", json={"question": random.choice(QUESTIONS)}, headers=HEADERS, name="/chat")

    @task(1)
    def ready(self):
        self.client.get("/ready", name="/ready")
