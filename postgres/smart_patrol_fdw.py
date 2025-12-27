from multicorn import ForeignDataWrapper
import requests
import json
import base64
import pandas as pd
import logging
import io
import datetime
import time

logger = logging.getLogger("SmartFDW")
logger.setLevel(logging.DEBUG)  # oder INFO

# Falls noch kein Handler gesetzt wurde
if not logger.hasHandlers():
    handler = logging.StreamHandler()
    formatter = logging.Formatter('%(asctime)s [%(levelname)s] %(message)s')
    handler.setFormatter(formatter)
    logger.addHandler(handler)


class SmartPatrolAPIWrapperOAuth(ForeignDataWrapper):
    def __init__(self, options, columns):
        self.columns = columns
        self.api_url = options.get('url')
        self.token = options.get('token')
        self.max_pages = int(options.get('max_pages', 10))

    def execute(self, quals, columns):
        headers = {
            "Authorization": f"Bearer {self.token}",
            "Accept": "application/json"
        }

        # Extrahiere einfache Filter aus der WHERE-Klausel
        filters = {}
        for qual in quals:
            if qual.operator == '=':
                filters[qual.field_name] = qual.value

        page = 0
        page_size = 50
        while page < self.max_pages:
            payload = {
                "page": page,
                "pageSize": page_size,
                "filter": filters
            }

            response = requests.post(self.api_url, headers=headers, json=payload)
            response.raise_for_status()
            data = response.json()

            rows = data.get("results", [])
            if not rows:
                break

            for row in rows:
                yield {col: row.get(col) for col in columns}

            page += 1




class SmartBasicAuthAPIWrapper(ForeignDataWrapper):
    def __init__(self, options, columns):
        self.columns = columns
        self.api_url = options.get('url')
        self.username = options.get('username')
        self.password = options.get('password')
        self.max_pages = int(options.get('max_pages', 5))

    def execute(self, quals, columns):
        logger.debug('SmartBasicAuthAPIWrapper.execute')
        logger.debug(f'quals: {quals}')
        logger.debug(f'columns: {columns}')
        
        query_uuid = '5f9458ea-53d3-4e1f-a66d-e2da8632461b'
        
        # query_uuids = list(filter(lambda x: x.field_name == 'uuid', quals))
        # logger.debug('query_uuids: %s', query_uuids)
        # if query_uuids:
        #     query_uuid = query_uuids[0].value
        #     logger.debug('Using query_uuid from quals: %s', self.query_uuid)
        # else:
        #     query_uuid = self.query_uuid
        #     logger.debug('Using default query_uuid: %s', self.query_uuid)
        
        
        auth_str = f"{self.username}:{self.password}"
        b64_auth = base64.b64encode(auth_str.encode()).decode()

        headers = {
            "Authorization": f"Basic {b64_auth}",
            "Accept": "application/json"
        }
        url = f'{self.api_url}/{query_uuid}'
        logger.debug(f'url: {url}')
        
        params = {
            #'format': 'geojson',
            'format': 'csv',
            #'date_filter': date_filter,
            #'start_date': f'{start_date} 00:00:00' if start_date else None,
            #'end_date': f'{end_date} 00:00:00' if end_date else None,
            #'include_uuids': True
        }
        
        
        response = requests.get(url, headers=headers, verify=False, params=params)
        logger.debug("API response: %s", response)
        response.raise_for_status()
        
        data = response.json()
        rows = data if isinstance(data, list) else data.get("results", [])
        df = pd.DataFrame(rows)
        
        logger.debug(df.columns)
        logger.debug(df)
        
        #json_keys = {k.lower(): k for k in df.columns}
        
        df['json_data'] = df.apply(lambda x: x.dropna().to_json(), axis=1)
        
        for _, row in df.iterrows():
            logger.debug(row.get('json_data'))
            yield {
                #col: row.get(json_keys.get(col, col)) for col in columns   
                'uuid': query_uuid,
                'json_data': row.get('json_data')
            }

        
class SmartExecuteQueryWrapper(ForeignDataWrapper):
    def __init__(self, options, columns):
        super(SmartExecuteQueryWrapper, self).__init__(options, columns)
        
        self.columns = columns
        self.server = options.get('server')
        self.api_url = options.get('url')
        self.username = options.get('username')
        self.password = options.get('password')
        self.query_uuid = options.get('query_uuid')
        self.query_type: str = options.get('query_type')

    def execute(self, quals, columns):
        print('SmartBasicAuthAPIWrapper.execute')
        auth_str = f"{self.username}:{self.password}"
        b64_auth = base64.b64encode(auth_str.encode()).decode()
        
        
        logger.debug('username %s', self.username)
        logger.debug(self.columns)
        logger.debug('columns %s', columns)
        logger.debug('quals %s', quals)
        
        # Parse the quals to get the query_uuid 
        query_uuids = list(filter(lambda x: x.field_name == 'query_uuid', quals))
        logger.debug('query_uuids: %s', query_uuids)
        if query_uuids:
            query_uuid = query_uuids[0].value
            logger.debug('Using query_uuid from quals: %s', self.query_uuid)
        else:
            query_uuid = self.query_uuid
            logger.debug('Using default query_uuid: %s', self.query_uuid)
            
        query_types = list(filter(lambda x: x.field_name == 'query_type', quals))
        if query_types:
            query_type = query_types[0].value
            logger.debug('Using query_type from quals: %s', self.query_type)
        else:
            query_type = self.query_type
            logger.debug('Using default query_type: %s', self.query_type)
            
        start_dates = list(filter(lambda x: x.field_name == 'start_date', quals))
        if start_dates:
            start_date = start_dates[0].value
            logger.debug('Using start_date from quals: %s', start_date)
        else:
            start_date = None
            
            
        end_dates = list(filter(lambda x: x.field_name == 'end_date', quals))
        if end_dates:
            end_date = end_dates[0].value
            logger.debug('Using end_date from quals: %s', end_date)
        else:
            end_date = None
        
        # Create a session to handle authentication
        session = requests.Session()
        # Set the authentication for the session
        session.auth = (self.username, self.password)
        
        # tbd: Set the parameters depending on the query type        
        if query_type == 'PatrolObservationQuery':
            logger.debug('Executing PatrolObservationQuery')
            #date_filter = 'waypointdate'
            date_filter = 'patrolstart'
        elif query_type == 'PatrolQuery':
            logger.debug('Executing PatrolQuery')
            date_filter = 'patrolstart'
        elif query_type == 'PatrolSummaryQuery':
            logger.debug('Executing PatrolSummaryQuery')
            date_filter = 'patrolstart'
        elif query_type == 'PatrolGriddedQuery':
            logger.debug('Executing PatrolGriddedQuery')
            date_filter = 'patrolstart'
        elif query_type == 'ObsObservationQuery':
            logger.debug('Executing ObsObservationQuery')
            date_filter = 'waypointdate'
        elif query_type == 'ObservationSummaryQuery':
            logger.debug('Executing ObservationSummaryQuery')
            date_filter = 'waypointdate'
        else:
            raise ValueError(f'Unknown query type: {query_type}')
        
        
        params = {
            #'format': 'geojson',
            'format': 'csv',
            'date_filter': date_filter,
            'start_date': f'{start_date} 00:00:00' if start_date else None,
            'end_date': f'{end_date} 00:00:00' if end_date else None,
            #'include_uuids': True
        }
        
        url = f'https://{self.server}/server/api/query/{query_uuid}'
        logger.debug('url %s', url)
        logger.debug('params %s', params)
        
        try:
            response = session.get(url=url, verify=False, params=params)
        except requests.exceptions.RequestException as e:
            logger.error('Error during request: %s', e)
            return
    
        if response.ok:
            logger.debug('Response OK')
            #logger.debug(response.json())
            df = pd.read_csv(io.StringIO(response.content.decode('utf-8')))
            df['json_data'] = df.apply(lambda x: x.dropna().to_json(), axis=1)
            #df['json_data'] = df.to_json(orient='records', lines=True).splitlines()
            
            #df['waypoint_datetime'] = pd.to_datetime(df['Waypoint Date'] + ' ' + df['Waypoint Time'], errors='coerce')
            
            logger.debug(df.columns)
            #df = pd.DataFrame(response.json()['features'])
            rows = 0
            for _, row in df.iterrows():
                rows += 1
                yield {
                    'query_uuid': query_uuid,
                    'query_type': query_type,
                    #col: row.get(json_keys.get(col, col)) for col in columns
                    #'source': row.get('Source'),
                    #'waypoint_id': row.get('Waypoint ID'),
                    #'waypoint_date': row.get('Waypoint Date'),
                    #'waypoint_time': row.get('Waypoint Time'),
                    #'waypoint_datetime': row.get('waypoint_datetime'),

                    #'x': row.get('X'),
                    #'y': row.get('Y'),
                    'start_date': start_date,
                    'end_date': end_date,
                    'json_data': row.get('json_data')
                }
            logger.info('Yielded %d rows', rows)
            return
        else:
            logger.error('Request failed with status code %s: %s', response.status_code, response.text)
            # Hier
    
        return

        