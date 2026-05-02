#!/usr/bin/env python3
"""
Singapore Scam Crawler - ULTRA SIMPLE Version
No API keys needed. Run now. Export CSV.
Just: pip install requests beautifulsoup4
"""

import requests
from bs4 import BeautifulSoup
import csv
from datetime import datetime
import time
import re

print("""
╔════════════════════════════════════════╗
║  🛡️  Singapore Scam Crawler v0.1       ║
║  No API keys. Run now. Export CSV.     ║
╚════════════════════════════════════════╝
""")

# ============================================================================
# QUICK CONFIG - CUSTOMIZE HERE
# ============================================================================

KEYWORDS = [
    'scam', 'fraud', 'investment', 'crypto', 'fake job',
    'quick cash', 'roi', 'work from home', 'romance scam'
]

REDDIT_SUBREDDITS = [
    'singapore',
    'scams',
]

OUTPUT_FILE = f"scams_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"

# ============================================================================
# FUNCTIONS
# ============================================================================

def get_reddit_posts(subreddit, limit=50):
    """Fetch posts from Reddit (public API, no auth needed)"""
    print(f"  🔍 Crawling r/{subreddit}...", end=' ')
    
    posts = []
    url = f"https://www.reddit.com/r/{subreddit}/new.json"
    
    headers = {'User-Agent': 'Mozilla/5.0 ScamCrawler/1.0'}
    
    try:
        response = requests.get(url, headers=headers, timeout=10)
        data = response.json()
        
        for post in data['data']['children'][:limit]:
            p = post['data']
            text = (p['title'] + ' ' + p['selftext']).lower()
            
            # Filter: only include if matches keywords
            if any(kw in text for kw in KEYWORDS):
                posts.append({
                    'source': 'Reddit',
                    'sub_or_site': f"r/{subreddit}",
                    'title': p['title'][:100],
                    'description': p['selftext'][:150],
                    'url': f"https://reddit.com{p['permalink']}",
                    'author': str(p['author'])[:30],
                    'date': datetime.fromtimestamp(p['created_utc']).strftime('%Y-%m-%d %H:%M'),
                    'engagement': p['ups'],
                    'category': categorize(p['title'])
                })
        
        print(f"✅ {len(posts)} posts")
        return posts
    
    except Exception as e:
        print(f"❌ {e}")
        return []


def get_google_results(query, limit=10):
    """Search Google for scam-related content"""
    print(f"  🔍 Searching Google for '{query}'...", end=' ')
    
    results = []
    
    try:
        # Using DuckDuckGo API (no key needed)
        url = "https://html.duckduckgo.com/"
        headers = {'User-Agent': 'Mozilla/5.0'}
        params = {'q': f"site:singapore {query} scam"}
        
        response = requests.get(url, params=params, headers=headers, timeout=10)
        soup = BeautifulSoup(response.content, 'html.parser')
        
        # Extract results
        for result in soup.find_all('a', class_='result__a')[:limit]:
            try:
                title = result.text
                link = result['href']
                
                if any(kw in title.lower() for kw in KEYWORDS):
                    results.append({
                        'source': 'Web Search',
                        'sub_or_site': 'Google/DuckDuckGo',
                        'title': title[:100],
                        'description': '',
                        'url': link,
                        'author': 'Unknown',
                        'date': datetime.now().strftime('%Y-%m-%d'),
                        'engagement': 0,
                        'category': categorize(title)
                    })
            except:
                continue
        
        print(f"✅ {len(results)} results")
        return results
    
    except Exception as e:
        print(f"⚠️ {e}")
        return []


def get_github_scam_lists():
    """Fetch public scam contact lists from GitHub"""
    print(f"  🔍 Checking GitHub scam databases...", end=' ')
    
    results = []
    
    try:
        # Popular scam list repositories (public data)
        repos = [
            "https://raw.githubusercontent.com/scamfighter/scamfighter/main/scams.json",
            # Add more public lists
        ]
        
        for repo_url in repos:
            try:
                response = requests.get(repo_url, timeout=5)
                if response.status_code == 200:
                    # Parse JSON or CSV
                    lines = response.text.split('\n')[:50]
                    for line in lines:
                        if any(kw in line.lower() for kw in KEYWORDS):
                            results.append({
                                'source': 'GitHub Database',
                                'sub_or_site': 'Public Lists',
                                'title': line[:100],
                                'description': '',
                                'url': repo_url,
                                'author': 'Community',
                                'date': datetime.now().strftime('%Y-%m-%d'),
                                'engagement': 0,
                                'category': categorize(line)
                            })
            except:
                pass
        
        print(f"✅ {len(results)} entries")
        return results
    
    except Exception as e:
        print(f"⚠️ {e}")
        return []


def get_twitter_mentions(hashtags=None):
    """Search Twitter for scam mentions (using search.twitter.com, no API)"""
    print(f"  🔍 Searching Twitter...", end=' ')
    
    if hashtags is None:
        hashtags = ['#sgscam', '#scamsg', '#sgfraud']
    
    results = []
    
    try:
        for hashtag in hashtags:
            url = f"https://twitter.com/search?q={hashtag}%20-is%3Aretweet&src=typed_query"
            # Note: Direct scraping Twitter is limited
            # Better to use: https://api.twitter.com/2/tweets/search/recent (requires key)
        
        print(f"⚠️ Limited (use API for full access)")
        return results
    
    except Exception as e:
        print(f"⚠️ {e}")
        return []


def get_carousell_listings(keywords=None, limit=10):
    """Crawl Carousell classifieds (Singapore specific)"""
    print(f"  🔍 Crawling Carousell...", end=' ')
    
    if keywords is None:
        keywords = ['investment', 'crypto', 'quick cash']
    
    results = []
    
    try:
        for keyword in keywords:
            url = f"https://www.carousell.sg/search/{keyword}"
            headers = {'User-Agent': 'Mozilla/5.0'}
            
            response = requests.get(url, headers=headers, timeout=10)
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Try to extract listings (selectors may vary)
            listings = soup.find_all('div', limit=limit)
            
            for listing in listings:
                text = listing.get_text()
                if any(kw in text.lower() for kw in KEYWORDS):
                    results.append({
                        'source': 'Carousell',
                        'sub_or_site': keyword,
                        'title': text[:100],
                        'description': text[100:200],
                        'url': url,
                        'author': 'Unknown',
                        'date': datetime.now().strftime('%Y-%m-%d'),
                        'engagement': 0,
                        'category': categorize(text)
                    })
            
            time.sleep(0.5)  # Be respectful
        
        print(f"✅ {len(results)} listings")
        return results
    
    except Exception as e:
        print(f"⚠️ {e}")
        return []


def categorize(text):
    """Categorize scam type"""
    text = text.lower()
    
    if any(w in text for w in ['investment', 'roi', 'crypto', 'forex', 'stock']):
        return 'Investment'
    elif any(w in text for w in ['job', 'work from home', 'hiring', 'recruitment']):
        return 'Fake Job'
    elif any(w in text for w in ['dating', 'romance', 'love', 'relationship']):
        return 'Romance'
    elif any(w in text for w in ['bank', 'cpf', 'iras', 'police', 'verify']):
        return 'Impersonation'
    elif any(w in text for w in ['loan', 'cash', 'borrow', 'credit advance']):
        return 'Loan Scam'
    elif any(w in text for w in ['seller', 'product', 'delivery', 'payment']):
        return 'Seller Fraud'
    elif any(w in text for w in ['password', 'link', 'click', 'confirm']):
        return 'Phishing'
    else:
        return 'Other'


# ============================================================================
# MAIN
# ============================================================================

print("\n⏳ Crawling sources...\n")

all_data = []

# 1. Reddit
print("📍 REDDIT:")
for sub in REDDIT_SUBREDDITS:
    posts = get_reddit_posts(sub, limit=30)
    all_data.extend(posts)

# 2. Web search
print("\n📍 WEB SEARCH:")
for keyword in ['singapore scam', 'singapore fraud']:
    results = get_google_results(keyword, limit=5)
    all_data.extend(results)

# 3. Carousell
print("\n📍 CAROUSELL:")
listings = get_carousell_listings(keywords=['investment', 'job'], limit=5)
all_data.extend(listings)

# 4. GitHub
print("\n📍 PUBLIC DATABASES:")
github = get_github_scam_lists()
all_data.extend(github)

# ============================================================================
# EXPORT
# ============================================================================

print(f"\n{'='*50}")

if all_data:
    # Remove duplicates
    unique = {d['url']: d for d in all_data}.values()
    all_data = list(unique)
    
    # Write CSV
    with open(OUTPUT_FILE, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=[
            'source', 'sub_or_site', 'title', 'description', 'category',
            'url', 'author', 'date', 'engagement'
        ])
        writer.writeheader()
        writer.writerows(all_data)
    
    # Stats
    categories = {}
    sources = {}
    for item in all_data:
        c = item['category']
        s = item['source']
        categories[c] = categories.get(c, 0) + 1
        sources[s] = sources.get(s, 0) + 1
    
    print(f"""
✅ CRAWL COMPLETE!

📊 RESULTS:
├─ Total items: {len(all_data)}
├─ CSV file: {OUTPUT_FILE}
└─ Deduped: {len(all_data)} unique items

🏆 BY CATEGORY:
""")
    for cat, count in sorted(categories.items(), key=lambda x: x[1], reverse=True):
        print(f"  • {cat}: {count}")
    
    print(f"\n📍 BY SOURCE:")
    for src, count in sorted(sources.items(), key=lambda x: x[1], reverse=True):
        print(f"  • {src}: {count}")
    
    print(f"""
✨ NEXT STEPS:
1. Open {OUTPUT_FILE} in Excel/Sheets
2. Review & clean data
3. Share with authorities:
   - Police: crime.gov.sg
   - SCAMDOC: www.scamdoc.sg
   - CCCS: https://www.cccs.gov.sg/
4. Use for awareness campaigns

💡 TIP: Run this daily with:
  python3 simple_crawler.py
""")

else:
    print("❌ No data found. Check internet connection and try again.")

print(f"\n{'='*50}\n")
