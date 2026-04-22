# /home/pi/elderbot/logger_config.py 

# DEPLOY: Raspberry Pi — imported by all modules 

  

import logging, os 

from datetime import datetime 

  

LOG_DIR = "/home/pi/elderbot/logs" 

os.makedirs(LOG_DIR, exist_ok=True) 

  

def setup_logging(): 

    log_file = os.path.join(LOG_DIR, datetime.now().strftime("%Y-%m-%d") + ".log") 

    logging.basicConfig( 

        level=logging.INFO, 

        format="%(asctime)s [%(name)-20s] %(levelname)s: %(message)s", 

        handlers=[ 

            logging.FileHandler(log_file), 

            logging.StreamHandler() 

        ] 

    ) 

    return logging.getLogger("elderbot") 
