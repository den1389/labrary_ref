FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

RUN mkdir -p reports/htmlcov

CMD ["python", "-m", "pytest", "tests/", \
     "--junitxml=reports/junit.xml", \
     "--cov=src", \
     "--cov-report=xml:reports/coverage.xml", \
     "--cov-report=html:reports/htmlcov", \
     "--cov-fail-under=70", \
     "-v"]
