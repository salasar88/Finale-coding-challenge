FROM python:3.12-slim

WORKDIR /app

# install certificates first
RUN apt-get update && apt-get install -y ca-certificates

# copy requirements
COPY requirements.txt .

# copy certificate
COPY LepidaRootCA.crt /usr/local/share/ca-certificates/

RUN update-ca-certificates


# install python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# copy the whole project (including pages/)
COPY . .

COPY v_istat_comuni_202603041536.csv .



EXPOSE 8501

CMD ["streamlit", "run", "app.py", "--server.address=0.0.0.0"]