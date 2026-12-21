FROM python:3.13-slim
WORKDIR /app
RUN pip install --no-cache-dir "psycopg[binary]>=3.2,<4"
COPY . .
USER 65534
EXPOSE 3000
CMD ["python","-u","server.py"]
