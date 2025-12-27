FROM postgis/postgis:16-3.5
#FROM postgis/postgis:17-3.5

RUN apt-get update && apt-get install -y \
    python3 \
    python3-pip \
    python3-dev \
    build-essential \
    git \
    postgresql-server-dev-16

RUN pip --version
RUN pip install setuptools
RUN pip install requests
RUN pip install pandas

# Multicorn2 installieren
RUN git clone https://github.com/pgsql-io/multicorn2.git /tmp/multicorn && \
    cd /tmp/multicorn && \
    make && \
    make install && \
    mkdir -p /usr/share/postgresql/16/extension

# SMART Connect Database
# Copy the script to create the SMART Connect Database
COPY ./connect.sql /docker-entrypoint-initdb.d/20-connect.sql
#COPY ./30-reporting.sql /docker-entrypoint-initdb.d/30-reporting.sql

# FDW
RUN mkdir -p /opt/multicorn_wrappers
COPY ./*.py /opt/multicorn_wrappers

ENV PYTHONPATH=/opt/multicorn_wrappers
 
# Define Volume
VOLUME /var/lib/postgresql/data


