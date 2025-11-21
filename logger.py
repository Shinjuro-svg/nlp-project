import pandas as pd
from datetime import datetime
import os

def log_to_csv(user_text, reply_text, is_spam):
    file = "data.csv"

    row = {
        "timestamp": datetime.utcnow().isoformat(),
        "message": user_text,
        "reply": reply_text,
        "spam": is_spam
    }

    if not os.path.exists(file):
        df = pd.DataFrame([row])
        df.to_csv(file, index=False)
    else:
        df = pd.DataFrame([row])
        df.to_csv(file, mode="a", header=False, index=False)