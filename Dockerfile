FROM python:3.11-slim

WORKDIR /app

# Копіюємо залежності окремо — для кешування шарів
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Копіюємо весь проєкт
COPY . .

# Навчаємо модель при збірці образу
RUN python ml/train.py

EXPOSE 8000

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]