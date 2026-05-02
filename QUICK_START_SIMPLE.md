# 🚀 Simple Scam Crawler - Quick Start (5 Minutes)

## Option 1: **NO API KEYS NEEDED** ⭐ (Easiest)

### Step 1: Install Python
```bash
# Check if Python is installed
python3 --version

# If not, download from: https://www.python.org/downloads/
```

### Step 2: Install Dependencies (2 minutes)
```bash
pip install requests beautifulsoup4
```

That's it! Just 2 packages.

### Step 3: Run Crawler
```bash
python3 simple_crawler_no_api.py
```

### Step 4: Check Output
```bash
# A CSV file will appear in the same folder
ls -lh scams_*.csv

# Open it in Excel or Google Sheets
```

**Done!** 🎉

---

## Option 2: **With Reddit (Better Results)**

If you want more data, add Reddit API (free, takes 2 minutes):

### Step 1-2: Same as above

### Step 3: Get Reddit API Key
1. Go to: https://www.reddit.com/prefs/apps
2. Click "Create an App"
3. Fill form (app name: "ScamCrawler", type: "script")
4. Note: `client_id` and `client_secret`

### Step 4: Run Crawler
```bash
python3 simple_crawler.py
```

That's it!

---

## 📊 What You Get

```
CSV File Structure:
source | sub_or_site | title | description | category | url | author | date | engagement

Example:
Reddit | r/singapore | Fake investment offer | High ROI promise | Investment | https://... | user123 | 2024-01-15 | 42
```

---

## 🔧 Customize It

Edit `simple_crawler_no_api.py`:

```python
# Change these:

KEYWORDS = [
    'scam', 'fraud', 'investment',  # Add your keywords
    'crypto', 'job'
]

REDDIT_SUBREDDITS = [
    'singapore',      # Add subreddits to monitor
    'scams',
    'personalfinance'
]
```

---

## ⚡ One-Liners

```bash
# Run and save output
python3 simple_crawler_no_api.py > output.log

# Run daily (Linux/Mac)
# Add to crontab:
0 9 * * * /usr/bin/python3 /path/to/simple_crawler_no_api.py

# Run every 6 hours
0 */6 * * * /usr/bin/python3 /path/to/simple_crawler_no_api.py

# On Windows: Use Task Scheduler
```

---

## 📤 Export Options

**Just export CSV?**
```bash
python3 simple_crawler_no_api.py
# ✅ Auto-saves as scams_YYYYMMDD_HHMMSS.csv
```

**Convert to Excel?**
```bash
pip install openpyxl
python3 -c "import pandas as pd; pd.read_csv('scams_20240115_123456.csv').to_excel('report.xlsx')"
```

**Convert to JSON?**
```bash
python3 -c "import pandas as pd; pd.read_csv('scams_20240115_123456.csv').to_json('report.json', orient='records')"
```

---

## 🎯 Common Tasks

### Task 1: Find only "Investment" scams
```bash
# Use Excel filter or:
python3 -c "
import pandas as pd
df = pd.read_csv('scams_20240115_123456.csv')
investment = df[df['category'] == 'Investment']
investment.to_csv('investment_scams.csv', index=False)
print(f'Found {len(investment)} investment scams')
"
```

### Task 2: Get contact info from descriptions
```bash
python3 -c "
import pandas as pd
import re
df = pd.read_csv('scams_20240115_123456.csv')
df['phones'] = df['description'].str.findall(r'\d{4}-\d{4}')
df['emails'] = df['description'].str.findall(r'[\w.-]+@[\w.-]+\.\w+')
df.to_csv('scams_with_contacts.csv', index=False)
"
```

### Task 3: Count by source
```bash
python3 -c "
import pandas as pd
df = pd.read_csv('scams_20240115_123456.csv')
print(df['source'].value_counts())
"
```

### Task 4: Share with authorities
```bash
# Copy CSV to email
# Recipient addresses:
# - Police: tip.pdp@spf.gov.sg
# - SCAMDOC: report@scamdoc.sg
# - CCCS: contact@cccs.gov.sg
```

---

## ⚠️ Troubleshooting

### "ModuleNotFoundError: No module named 'requests'"
```bash
pip install requests beautifulsoup4
```

### "No data found"
- Check internet connection
- Try a different subreddit
- Wait a minute and retry (rate limiting)

### CSV is empty
- Keywords might be too specific
- Try broader terms like "scam" or "fraud"
- Add more subreddits

### Slow crawling
- Reduce `limit=` parameter in code
- Increase `time.sleep()` value

---

## 📈 Advanced: Automated Daily Reports

Create a script that runs daily and emails you:

```python
# daily_crawler.py
import subprocess
import smtplib
from email.mime.attachment import MIMEAttachment
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from datetime import datetime

# Run crawler
subprocess.run(['python3', 'simple_crawler_no_api.py'])

# Find latest CSV
import glob
latest_csv = max(glob.glob('scams_*.csv'), key=lambda x: x)

# Email it
msg = MIMEMultipart()
msg['From'] = 'your_email@gmail.com'
msg['To'] = 'recipient@org.sg'
msg['Subject'] = f'Daily Scam Report - {datetime.now().strftime("%Y-%m-%d")}'

body = f"Daily scam crawl complete.\nSee attached CSV for {latest_csv}"
msg.attach(MIMEText(body, 'plain'))

with open(latest_csv, 'rb') as attachment:
    part = MIMEAttachment(mime.application, name=latest_csv)
    part.set_payload(attachment.read())
    msg.attach(part)

# Send
server = smtplib.SMTP('smtp.gmail.com', 587)
server.starttls()
server.login('your_email@gmail.com', 'your_app_password')
server.send_message(msg)
server.quit()

print(f"✅ Report emailed: {latest_csv}")
```

Run daily:
```bash
# Linux/Mac: Add to crontab
0 9 * * * /usr/bin/python3 /path/to/daily_crawler.py

# Windows: Task Scheduler
```

---

## 📊 Performance

Typical runtime:

| Source | Time | Results |
|--------|------|---------|
| Reddit (2 subs, 30 posts each) | 5-10 sec | 10-20 scams |
| Carousell (2 keywords) | 10-15 sec | 5-10 listings |
| Web search | 5-10 sec | 5-10 results |
| **Total** | **~30 sec** | **20-40 items** |

---

## ✨ Tips

✅ **Run regularly**: Daily or weekly for best trends  
✅ **Combine sources**: More sources = better coverage  
✅ **Clean data**: Remove false positives before sharing  
✅ **Share results**: Forward to authorities monthly  
✅ **Update keywords**: Add new scam types as they emerge  
✅ **Monitor trends**: Track which categories are most common  

---

## 🤝 Next Steps

1. ✅ Run simple crawler → get CSV
2. 📧 Review & clean CSV
3. 📤 Share with authorities
4. 🔄 Set up daily automation
5. 🎯 Use for awareness campaigns

---

## 📞 Support

**Script doesn't work?**
- Check internet connection
- Verify Python 3.7+
- Check logs: `python3 simple_crawler_no_api.py > debug.log 2>&1`

**Need more features?**
- See: IMPLEMENTATION_GUIDE.md (full system)
- See: crawler_framework.py (advanced version)

**Want to contribute?**
- Add more sources (websites, forums)
- Improve categorization
- Add visualization

---

## 📄 License

MIT - Use freely, modify, share

---

**That's it! You're ready to crawl scams and export CSV in 5 minutes.** 🎉

Happy crawling! 🛡️
