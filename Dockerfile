FROM python:3.13-slim
WORKDIR /app
RUN pip install --no-cache-dir "psycopg[binary]>=3.2,<4"
COPY . .
USER 65534
EXPOSE 3000
HEALTHCHECK --interval=15s --timeout=4s --start-period=5s --retries=3 CMD ["python","-c","import os,http.client; c=http.client.HTTPConnection('127.0.0.1',int(os.getenv('PORT') or 3000),timeout=3); c.request('GET','/health'); exit(int(c.getresponse().status!=200))"]
CMD ["python","-u","server.py"]
