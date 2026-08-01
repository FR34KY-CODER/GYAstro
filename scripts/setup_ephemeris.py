import os
import urllib.request
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

EPHE_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "ephe")
BASE_URL = "https://github.com/aloistr/swisseph/raw/master/ephe/"

# The essential ephemeris files for 1800-2399 AD
FILES_TO_DOWNLOAD = [
    "sepl_18.se1",  # Planets
    "semo_18.se1",  # Moon
    "seas_18.se1"   # Main asteroids (sometimes required)
]

def download_file(filename: str):
    url = BASE_URL + filename
    dest_path = os.path.join(EPHE_DIR, filename)
    
    if os.path.exists(dest_path):
        logger.info(f"{filename} already exists in {EPHE_DIR}")
        return

    logger.info(f"Downloading {filename} from {url}...")
    try:
        urllib.request.urlretrieve(url, dest_path)
        logger.info(f"Successfully downloaded {filename}")
    except Exception as e:
        logger.error(f"Failed to download {filename}: {e}")

def main():
    if not os.path.exists(EPHE_DIR):
        os.makedirs(EPHE_DIR)
        logger.info(f"Created directory {EPHE_DIR}")
        
    for filename in FILES_TO_DOWNLOAD:
        download_file(filename)
        
    logger.info("Ephemeris setup complete.")

if __name__ == "__main__":
    main()
