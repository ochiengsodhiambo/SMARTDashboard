# SMART Connect with Apache Superset and Traefik

## Introduction

## Installation
```
docker compose up -d --build
```

## Initial configuration of Superset
```
docker compose exec -it superset /superset-init.sh
```



## Prepare Data
1. Install SMART Desktop 8
2. Import test conservation area
3. Upload CA to the local SMART Connect Server
4. Data is now available in Superset
5. Install Superset templates
   1. Create the database link
   ```
   ```  
   3. Templates are provided in mounted directory ./superset/templates
   ```
      docker compose exec -it superset "superset import-directory /app/templates --overwrite"
   ```
6. 




# Create Certificate
```
openssl req -x509 -nodes -days 3650 -newkey rsa:2048 -subj "/CN=localhost" -keyout ./traefik/config/certs/cert.key -out ./traefik/config/certs/cert.crt -extensions san -config ./traefik/ssl-config.cfg
```