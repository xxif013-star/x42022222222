import requests
import time
from datetime import datetime
import hashlib

WEBHOOK_URL = "https://discord.com/api/webhooks/1432564455669235722/5VIDz2S2ubvlhDM4kKAwXF44v4n3hfoKeUyIXfpBIbuhuF_BDH8Q5Qux6Y50fBlGlrlk"
API_URL = "https://www.x402scan.com/resources"
POLL_INTERVAL = 300  # Check every 5 minutes

seen_content = set()

def get_page_content():
    """Fetch the resources page content."""
    try:
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
        }
        
        response = requests.get(API_URL, headers=headers, timeout=10)
        response.raise_for_status()
        
        # Return both the hash for change detection and the raw HTML
        return response.text
    except Exception as e:
        print(f"Error fetching resources: {e}")
        return None

def send_detailed_notification(change_info=None):
    """Send detailed Discord notification about new resource."""
    try:
        embed = {
            "title": "🔔 NEW RESOURCE ON X402SCAN",
            "description": f"A new resource has been added to the [x402scan.com/resources]({API_URL}) page",
            "color": 0x00ff00,  # Green color
            "timestamp": datetime.utcnow().isoformat(),
            "fields": [
                {
                    "name": "Resource Page",
                    "value": f"[Visit Resources Page]({API_URL})",
                    "inline": False
                },
                {
                    "name": "Platform",
                    "value": "x402scan.com",
                    "inline": True
                },
                {
                    "name": "Detected",
                    "value": datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S UTC"),
                    "inline": True
                },
                {
                    "name": "Info",
                    "value": "Check the link above to view the new resource details. This monitor detects changes to the resources page.",
                    "inline": False
                }
            ],
            "footer": {
                "text": "X402Scan Resources Monitor"
            }
        }
        
        payload = {"embeds": [embed]}
        response = requests.post(WEBHOOK_URL, json=payload, timeout=10)
        return response.status_code == 204
        
    except Exception as e:
        print(f"Error sending notification: {e}")
        return False

def monitor():
    """Main monitoring loop."""
    print("="*60)
    print("X402SCAN RESOURCES MONITOR (Simple Mode)")
    print(f"Monitoring: {API_URL}")
    print(f"Polling every {POLL_INTERVAL} seconds...")
    print("="*60)
    print()
    
    # Initial load
    initial_content = get_page_content()
    if initial_content:
        content_hash = hashlib.md5(initial_content.encode()).hexdigest()
        seen_content.add(content_hash)
        print(f"Initial check complete. Monitoring for changes...")
        print()
    
    while True:
        try:
            current_content = get_page_content()
            
            if current_content:
                content_hash = hashlib.md5(current_content.encode()).hexdigest()
                
                # Check if this is new content
                if content_hash not in seen_content:
                    print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] *** NEW RESOURCE DETECTED ***")
                    print("Content change detected! Sending notification...")
                    
                    if send_detailed_notification():
                        print("✓ Notification sent successfully!")
                    else:
                        print("✗ Failed to send notification")
                    
                    seen_content.add(content_hash)
                    print()
                else:
                    print(f"[{datetime.now().strftime('%H:%M:%S')}] Monitoring... (No changes detected)")
            
        except Exception as e:
            print(f"Error: {e}")
        
        time.sleep(POLL_INTERVAL)

if __name__ == "__main__":
    monitor()
