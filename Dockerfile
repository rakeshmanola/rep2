FROM apache/airflow:2.9.1

# Switch to root to install system packages
USER root

RUN apt-get update && \
    apt-get install -y --no-install-recommends \
        openjdk-17-jdk \
        wget \
        libpq-dev \
        build-essential && \
    apt-get clean && \
    rm -rf /var/lib/apt/lists/*

# Set environment variables
ENV JAVA_HOME=/usr/lib/jvm/java-17-openjdk-amd64
ENV PATH="$JAVA_HOME/bin:$PATH"
ENV AIRFLOW_HOME=/opt/airflow

# Ensure Airflow home exists
RUN mkdir -p /opt/airflow && chown airflow: /opt/airflow

# Switch back to airflow user
USER airflow

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

WORKDIR /opt/airflow
