# employee_database.py

import os, shutil
from PIL import Image
from database import get_connection   # yahi se DB connection

MEDIA_DIR = os.path.join(os.getcwd(), "media")
PHOTO_DIR_EMP = os.path.join(MEDIA_DIR, "photos", "employees")
PHOTO_DIR_STU = os.path.join(MEDIA_DIR, "photos", "students")
PHOTO_DIRS = {"employee": PHOTO_DIR_EMP, "student": PHOTO_DIR_STU}

os.makedirs(PHOTO_DIR_EMP, exist_ok=True)
os.makedirs(PHOTO_DIR_STU, exist_ok=True)

# yahan pe wahi save_photo(...) function rakho jo pehle tha
