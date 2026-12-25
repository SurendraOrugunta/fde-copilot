# 1. Start with a small Linux that has Python
FROM python:3.14-slim

# 2. Work inside this folder in the container
WORKDIR /app

# 3. Install the packages
COPY requirements.txt .
RUN pip install --no-cache-dir torch --index-url https://download.pytorch.org/whl/cpu
RUN pip install --no-cache-dir -r requirements.txt

# 4. Copy my code
COPY . .

# 5. Start the app
EXPOSE 8501
CMD ["streamlit", "run", "app.py", "--server.address", "0.0.0.0"]