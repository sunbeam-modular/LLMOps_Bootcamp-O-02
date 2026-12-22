FROM python:3.10-slim
RUN pip install kserve scikit-learn numpy
COPY app.py /app.py
CMD ["python", "/app.py"]