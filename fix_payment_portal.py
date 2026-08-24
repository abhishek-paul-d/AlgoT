import time 
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
import pyotp
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import urllib
import boto3
import pandas as pd
from io import StringIO, BytesIO
import os
from datetime import datetime, timezone, timedelta
import pytz
import schedule
import requests
import json
from apscheduler.schedulers.background import BackgroundScheduler
import logging
from dotenv import load_dotenv
from webdriver_manager.chrome import ChromeDriverManager
load_dotenv()

logging.basicConfig(level=logging.INFO, 
                    format='%(asctime)s - %(levelname)s - %(message)s')

apiKey = os.getenv('UPSTOX_API_KEY')
secretKey = os.getenv('UPSTOX_API_SECRET')
rurl = urllib.parse.quote('https://127.0.0.1:5000/',safe="")
bucket_name = 'upstox02'

access_token = None

def get_ticker_list_from_s3(bucket_name='upstox02', file_key='Merged_Equities_BSE_NSE.xlsx'):
    try:
        s3_client = boto3.client('s3')
        
        response = s3_client.get_object(Bucket=bucket_name, Key=file_key)
        
        ticker_df = pd.read_excel(BytesIO(response['Body'].read()))

        instrument_mapping = dict(zip(ticker_df['instrument_key'], ticker_df['instrument_key']))

        tickerList = list(instrument_mapping.keys())
        
        logging.info(f"Successfully retrieved {len(tickerList)} tickers from S3")
        return tickerList, instrument_mapping
    
    except Exception as e:
        logging.error(f"Error retrieving ticker list from S3: {e}")
        return [], {}

tickerList, instrument_mapping = get_ticker_list_from_s3()

s3_client = boto3.client('s3')
