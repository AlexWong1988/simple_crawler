#!/usr/bin/env python3
"""
Singapore Scam Crawler - Simple Version
Crawl scams + export to CSV in 5 minutes, no database needed
"""

import requests
from bs4 import BeautifulSoup
import csv
from datetime import datetime
import time

# ============================================================================
# REDDIT CRAWLER (requires API key, but free)
# ============================================================================

def crawl_reddit(subreddit_name="singapore", limit=50):
    """
    Crawl Reddit for scam posts
    
    API key: Get free at https://www.reddit.com/prefs/apps
    Returns: List of scam posts
    """
    print(f"🔍 Crawling Reddit r/{subreddit_name}...")
    
    scams = []
    url = f"https://www.reddit.com/r/{subreddit_name}/new.json"
    
    headers = {
        'User-Agent': 'Mozilla/5.0 ScamCrawler/1.0'
    }
    
    try:
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()
        data = response.json()
        
        for post in data['data']['children'][:limit]:
            post_data = post['data']
            
            # Check if it looks like a scam
            if is_likely_scam(post_data['title'] + ' ' + post_data['selftext']):
                scams.append({
                    'source': 'Reddit',
                    'subreddit': subreddit_name,
                    'title': post_data['title'],
                    'content': post_data['selftext'][:200],
                    'url': f"https://reddit.com{post_data['permalink']}",
                    'author': post_data['author'],
                    'date': datetime.fromtimestamp(post_data['created_utc']).isoformat(),
                    'upvotes': post_data['ups'],
                    'scam_type': categorize_scam(post_data['title'])
                })
        
        print(f"✅ Found {len(scams)} potential scams on Reddit")
        return scams
    
    except Exception as e:
        print(f"❌ Reddit error: {e}")
        return []


# ============================================================================
# CAROUSELL CRAWLER (web scraping, no API needed)
# ============================================================================

def crawl_carousell(keywords=None, limit=30):
    """
    Crawl Carousell for scam listings (web scraping)
    """
    if keywords is None:
        keywords = ['investment', 'crypto', 'job', 'quick cash']
    
    print(f"🔍 Crawling Carousell...")
    
    scams = []
    
    for keyword in keywords:
        try:
            # Carousell search URL
            url = f"https://www.carousell.sg/search/{keyword}/?searchType=ListingCards"
            
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            }
            
            response = requests.get(url, headers=headers, timeout=10)
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Extract listings (adjust selectors based on actual HTML structure)
            listings = soup.find_all('div', class_='ListingCard')[:limit]
            
            for listing in listings:
                try:
                    title_elem = listing.find('a', class_='ListingCard__title')
                    price_elem = listing.find('span', class_='ListingCard__price')
                    
                    if title_elem and is_likely_scam(title_elem.text):
                        scams.append({
                            'source': 'Carousell',
                            'subreddit': keyword,
                            'title': title_elem.text[:100],
                            'content': price_elem.text if price_elem else 'N/A',
                            'url': title_elem['href'] if 'href' in title_elem.attrs else 'N/A',
                            'author': 'Unknown',
                            'date': datetime.now().isoformat(),
                            'upvotes': 0,
                            'scam_type': categorize_scam(title_elem.text)
                        })
                except:
                    continue
            
            time.sleep(0.5)  # Respect server
        
        except Exception as e:
            print(f"⚠️ Carousell search for '{keyword}': {e}")
    
    print(f"✅ Found {len(scams)} potential scams on Carousell")
    return scams


# ============================================================================
# SIMPLE WEBSITE CRAWLER
# ============================================================================

def crawl_websites(urls=None):
    """
    Crawl public scam alert websites
    """
    if urls is None:
        urls = [
            # Add scam alert website URLs here
            # "https://example-scam-alert.sg/latest",
        ]
    
    scams = []
    
    for url in urls:
        try:
            response = requests.get(url, timeout=10)
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Look for common scam alert patterns
            articles = soup.find_all('article')
            
            for article in articles[:10]:
                title = article.find('h2') or article.find('h3')
                content = article.find('p')
                
                if title:
                    scams.append({
                        'source': 'Website',
                        'subreddit': url.split('/')[2],
                        'title': title.text[:100],
                        'content': content.text[:200] if content else 'N/A',
                        'url': url,
                        'author': 'Unknown',
                        'date': datetime.now().isoformat(),
                        'upvotes': 0,
                        'scam_type': categorize_scam(title.text)
                    })
        
        except Exception as e:
            print(f"⚠️ Website crawl error: {e}")
    
    return scams


# ============================================================================
# HELPER FUNCTIONS
# ============================================================================

def is_likely_scam(text):
    """Check if text contains common scam keywords"""
    scam_keywords = [
        'investment', 'guaranteed return', 'quick cash', 'no risk',
        'roi', 'crypto', 'forex', 'job offer', 'work from home',
        'romance', 'dating scam', 'verify account', 'update password',
        'fake', 'scam', 'fraud', 'loan', 'cash advance',
        'casino', 'gambling', 'loan shark', 'illegal',
        'deposit', 'payment', 'fake seller', 'impersonation'
    ]
    
    text_lower = text.lower()
    return any(keyword in text_lower for keyword in scam_keywords)


def categorize_scam(text):
    """Categorize scam type"""
    text_lower = text.lower()
    
    if any(w in text_lower for w in ['investment', 'crypto', 'forex', 'roi', 'guaranteed']):
        return 'Investment'
    elif any(w in text_lower for w in ['job', 'hiring', 'work from home', 'remote']):
        return 'Fake Job'
    elif any(w in text_lower for w in ['dating', 'romance', 'love', 'lonely']):
        return 'Romance'
    elif any(w in text_lower for w in ['police', 'bank', 'cpf', 'iras', 'verify']):
        return 'Impersonation'
    elif any(w in text_lower for w in ['seller', 'product', 'delivery', 'payment']):
        return 'Seller Fraud'
    elif any(w in text_lower for w in ['link', 'click', 'password', 'phishing']):
        return 'Phishing'
    elif any(w in text_lower for w in ['loan', 'cash', 'borrow', 'credit']):
        return 'Loan'
    elif any(w in text_lower for w in ['casino', 'bet', 'gamble', 'toto']):
        return 'Gambling'
    else:
        return 'Other'


def extract_contacts(text):
    """Extract phone numbers and emails from text"""
    import re
    
    # Simple patterns
    phones = re.findall(r'(\+?65)?[\s-]?(\d{4}[\s-]?\d{4})', text)
    emails = re.findall(r'[\w\.-]+@[\w\.-]+\.\w+', text)
    
    return {
        'phones': [p for p in phones if p],
        'emails': emails
    }


# ============================================================================
# MAIN EXECUTION
# ============================================================================

def main():
    print("""
    ╔════════════════════════════════════════╗
    ║   Singapore Scam Crawler - Quick v1.0  ║
    ╚════════════════════════════════════════╝
    """)
    
    all_scams = []
    
    # 1. Crawl Reddit (easiest, no auth needed for public)
    reddit_scams = crawl_reddit(subreddit_name="singapore", limit=50)
    all_scams.extend(reddit_scams)
    
    # 2. Crawl more subreddits
    reddit_scams2 = crawl_reddit(subreddit_name="scams", limit=30)
    all_scams.extend(reddit_scams2)
    
    # 3. Carousell
    carousell_scams = crawl_carousell(keywords=['investment', 'crypto', 'job'], limit=20)
    all_scams.extend(carousell_scams)
    
    # 4. Optional: Custom websites (add your URLs)
    # website_scams = crawl_websites(urls=["https://your-scam-alert-site.sg"])
    # all_scams.extend(website_scams)
    
    # ========================================================================
    # EXPORT TO CSV
    # ========================================================================
    
    if all_scams:
        filename = f"scam_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
        
        # Write to CSV
        with open(filename, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=[
                'source', 'subreddit', 'title', 'content', 'url', 
                'author', 'date', 'upvotes', 'scam_type'
            ])
            writer.writeheader()
            writer.writerows(all_scams)
        
        # Print summary
        print(f"""
    ✅ CRAWL COMPLETE!
    
    📊 SUMMARY:
    ├─ Total scams found: {len(all_scams)}
    ├─ From Reddit: {len(reddit_scams) + len(reddit_scams2)}
    ├─ From Carousell: {len(carousell_scams)}
    └─ CSV saved: {filename}
    
    🏆 SCAM TYPES:
    """)
        
        # Count by type
        types = {}
        for scam in all_scams:
            t = scam['scam_type']
            types[t] = types.get(t, 0) + 1
        
        for scam_type, count in sorted(types.items(), key=lambda x: x[1], reverse=True):
            print(f"    • {scam_type}: {count}")
        
        print(f"""
    📍 SOURCES:
    """)
        
        # Count by source
        sources = {}
        for scam in all_scams:
            s = scam['source']
            sources[s] = sources.get(s, 0) + 1
        
        for source, count in sorted(sources.items(), key=lambda x: x[1], reverse=True):
            print(f"    • {source}: {count}")
        
        print(f"""
    📥 NEXT STEPS:
    1. Open {filename} in Excel/Google Sheets
    2. Review & categorize manually
    3. Share with authorities
    4. Update scam awareness campaigns
    
    🔗 Share with:
    • Police: crime.gov.sg
    • SCAMDOC: www.scamdoc.sg
    • CCCS: https://www.cccs.gov.sg/
    """)
    
    else:
        print("❌ No scams found. Try different keywords or subreddits.")


if __name__ == '__main__':
    main()
