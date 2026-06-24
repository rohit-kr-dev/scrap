from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException
from webdriver_manager.chrome import ChromeDriverManager
import time
import re

def clean(text):
    if text:
        return text.replace("\n", " ").replace("\r", "").strip()
    return "N/A"

# Setup Driver
options = webdriver.ChromeOptions()
options.add_argument("--start-maximized")
options.add_argument("--disable-blink-features=AutomationControlled")

driver = webdriver.Chrome(
    service=Service(ChromeDriverManager().install()),
    options=options
)

wait = WebDriverWait(driver, 15)

# Test the specific property URL
test_url = "https://www.homznspace.com/nvt-a-wonderful-world-villas-sarjapur-attibele-bangalore/"

print("Testing address extraction for:", test_url)

try:
    driver.get(test_url)
    wait.until(EC.presence_of_element_located((By.TAG_NAME, "body")))
    time.sleep(3)  # Wait for page to load completely
    
    print("\n=== ADDRESS EXTRACTION ATTEMPTS ===")
    
    # Method 1: Look for specific address pattern
    print("\n1. Looking for 'Address' text elements:")
    address_elements = driver.find_elements(By.XPATH, "//*[contains(text(),'Address') or contains(text(),'address')]")
    print(f"Found {len(address_elements)} elements with 'Address'")
    
    for i, el in enumerate(address_elements[:3]):  # Check first 3
        try:
            print(f"Element {i+1} text: {clean(el.text[:100])}")
            parent_text = el.find_element(By.XPATH, "..").text
            print(f"Parent text: {clean(parent_text[:200])}")
            if "QQV8" in parent_text or "Jigala" in parent_text:
                print(f"FOUND ADDRESS: {clean(parent_text)}")
        except Exception as e:
            print(f"Error with element {i+1}: {e}")
    
    # Method 2: Search entire page text for address pattern
    print("\n2. Searching page text for address pattern:")
    try:
        page_text = driver.find_element(By.TAG_NAME, "body").text
        address_matches = re.findall(r'[A-Z0-9]{4}\+[A-Z0-9]{2},.*?[0-9]{6}', page_text)
        print(f"Found {len(address_matches)} address matches:")
        for match in address_matches:
            print(f"  - {match}")
    except Exception as e:
        print(f"Error searching page text: {e}")
    
    # Method 3: Look for location markers
    print("\n3. Looking for location markers:")
    location_elements = driver.find_elements(By.XPATH, "//*[contains(text(),'Jigala') or contains(text(),'Attibele') or contains(text(),'Sarjapur')]")
    print(f"Found {len(location_elements)} location elements")
    
    for i, el in enumerate(location_elements[:5]):
        try:
            parent_text = el.find_element(By.XPATH, "..").text
            print(f"Element {i+1} parent text: {clean(parent_text[:150])}")
            if len(parent_text) > 20 and ("QQV8" in parent_text or "Karnataka" in parent_text):
                print(f"FOUND ADDRESS: {clean(parent_text)}")
        except Exception as e:
            print(f"Error with element {i+1}: {e}")
    
    # Method 4: Try different XPath approaches
    print("\n4. Trying alternative XPath approaches:")
    try:
        # Look for paragraphs containing address-like text
        paragraphs = driver.find_elements(By.XPATH, "//p[contains(text(),'QQV8') or contains(text(),'Jigala') or contains(text(),'Attibele')]")
        print(f"Found {len(paragraphs)} matching paragraphs:")
        for i, p in enumerate(paragraphs):
            print(f"  Paragraph {i+1}: {clean(p.text[:200])}")
    except Exception as e:
        print(f"Error with paragraph search: {e}")
        
    try:
        # Look for divs with address information
        divs = driver.find_elements(By.XPATH, "//div[contains(text(),'QQV8') or contains(text(),'Jigala') or contains(text(),'Attibele')]")
        print(f"Found {len(divs)} matching divs:")
        for i, d in enumerate(divs):
            print(f"  Div {i+1}: {clean(d.text[:200])}")
    except Exception as e:
        print(f"Error with div search: {e}")
    
    # Method 5: Check all text elements on page
    print("\n5. Checking page structure:")
    try:
        all_text_elements = driver.find_elements(By.XPATH, "//*[text()[contains(.,'QQV8')]]")
        print(f"Found {len(all_text_elements)} elements containing 'QQV8':")
        for i, el in enumerate(all_text_elements[:5]):
            print(f"  Element {i+1}: {el.tag_name} - {clean(el.text[:100])}")
    except Exception as e:
        print(f"Error checking QQV8 elements: {e}")
        
except Exception as e:
    print(f"Error loading page: {e}")

driver.quit()