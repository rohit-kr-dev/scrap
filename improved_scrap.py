from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException
from webdriver_manager.chrome import ChromeDriverManager
import pandas as pd
import time
import re

def clean(text):
    if text:
        return text.replace("\n", " ").replace("\r", "").strip()
    return "N/A"

def scroll_page(driver, times=6):
    for _ in range(times):
        driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
        time.sleep(2)

# Setup Driver
options = webdriver.ChromeOptions()
options.add_argument("--start-maximized")
options.add_argument("--disable-blink-features=AutomationControlled")

driver = webdriver.Chrome(
    service=Service(ChromeDriverManager().install()),
    options=options
)

wait = WebDriverWait(driver, 15)

# Open Homepage
homepage = "https://www.homznspace.com/"
driver.get(homepage)

wait.until(EC.presence_of_element_located((By.TAG_NAME, "body")))
scroll_page(driver)

# Collect Property Links
print("Collecting property links...")

elements = driver.find_elements(By.TAG_NAME, "a")
all_links = list(set([
    el.get_attribute("href")
    for el in elements
    if el.get_attribute("href")
]))

property_links = []

for link in all_links:
    if (
        link
        and "homznspace.com" in link
        and link.count("/") >= 4
        and not any(word in link.lower() for word in [
            "about", "contact", "privacy", "careers",
            "nri", "tag", "cities", "group-buy"
        ])
    ):
        property_links.append(link)

property_links = list(set(property_links))
print(f"Total Properties Found: {len(property_links)}")

# Extract Data
master_data = []

for link in property_links:
    print("Scraping:", link)
    
    try:
        driver.get(link)
        wait.until(EC.presence_of_element_located((By.TAG_NAME, "h1")))
        time.sleep(2)  # Extra wait for dynamic content
    except TimeoutException:
        print("Skipped (timeout)")
        continue

    # Project Name
    try:
        project_name = clean(driver.find_element(By.TAG_NAME, "h1").text)
    except:
        project_name = "N/A"

    # Property Type
    lower_name = project_name.lower()
    if "villa" in lower_name:
        property_type = "Villa"
    elif "apartment" in lower_name:
        property_type = "Apartment"
    elif "plot" in lower_name:
        property_type = "Plot"
    else:
        property_type = "Unknown"

    # IMPROVED ADDRESS EXTRACTION - Multiple Strategies
    address = "N/A"
    
    # Strategy 1: Look for the exact text pattern from the website
    try:
        page_source = driver.page_source
        # Look for the specific address format
        address_pattern = r'NVT A Wonderful World Villas Address\s*:\s*([A-Z0-9]{4}\+[A-Z0-9]{2},[^<]+)'
        matches = re.findall(address_pattern, page_source, re.IGNORECASE)
        if matches:
            address = clean(matches[0])
    except Exception as e:
        print(f"Strategy 1 failed: {e}")
    
    # Strategy 2: Search for QQV8 pattern in visible text
    if address == "N/A":
        try:
            body_text = driver.find_element(By.TAG_NAME, "body").text
            qqv8_matches = re.findall(r'(QQV8\+[A-Z0-9]{2},[^\.]+)', body_text)
            if qqv8_matches:
                address = clean(qqv8_matches[0])
        except Exception as e:
            print(f"Strategy 2 failed: {e}")
    
    # Strategy 3: Look for specific address elements
    if address == "N/A":
        try:
            # Look for elements containing the address components
            address_elements = driver.find_elements(By.XPATH, "//*[contains(text(),'QQV8') or contains(text(),'Jigala') or contains(text(),'Attibele')]")
            for el in address_elements:
                try:
                    element_text = clean(el.text)
                    if len(element_text) > 20 and ("QQV8" in element_text or "Jigala" in element_text):
                        address = element_text
                        break
                except:
                    continue
        except Exception as e:
            print(f"Strategy 3 failed: {e}")
    
    # Strategy 4: Check for "Address :" pattern
    if address == "N/A":
        try:
            address_elements = driver.find_elements(By.XPATH, "//*[contains(text(),'Address') or contains(text(),'address')]")
            for el in address_elements:
                try:
                    # Get text from parent or nearby elements
                    parent_text = el.find_element(By.XPATH, "..").text
                    if "QQV8" in parent_text:
                        # Extract the address part after "Address :"
                        address_match = re.search(r'Address\s*:\s*([A-Z0-9]{4}\+[A-Z0-9]{2},[^\.]+)', parent_text)
                        if address_match:
                            address = clean(address_match.group(1))
                            break
                except:
                    continue
        except Exception as e:
            print(f"Strategy 4 failed: {e}")

    # Additional Fields Extraction
    possession_date = "N/A"
    total_units = "N/A"
    total_area = "N/A"
    builder_name = "N/A"
    
    # Extract Possession Date
    try:
        body_text = driver.find_element(By.TAG_NAME, "body").text
        possession_matches = re.findall(r'(Dec\s*2030|2030\s*Onwards)', body_text, re.IGNORECASE)
        if possession_matches:
            possession_date = clean(possession_matches[0])
    except:
        pass
    
    # Extract Total Units
    try:
        unit_matches = re.findall(r'(\d{3}\s*Villas|\d{3}\s*Units)', body_text, re.IGNORECASE)
        if unit_matches:
            total_units = clean(unit_matches[0])
    except:
        pass
    
    # Extract Total Area
    try:
        area_matches = re.findall(r'(\d+\.?\d*\s*Acres)', body_text, re.IGNORECASE)
        if area_matches:
            total_area = clean(area_matches[0])
    except:
        pass
    
    # Extract Builder Name
    try:
        if "NVT" in body_text and "Quality Lifestyle" in body_text:
            builder_name = "NVT Quality Lifestyle"
    except:
        pass

    # Amenities (All in ONE column)
    amenities = "N/A"
    try:
        amenity_elements = driver.find_elements(By.XPATH, "//*[contains(@class,'amen') or contains(text(),'Amenities')]//following::*[self::li or self::p]")
        amenities_list = [clean(a.text) for a in amenity_elements if a.text.strip() and len(a.text.strip()) > 3]
        if amenities_list:
            amenities = ", ".join(amenities_list[:10])  # Limit to first 10 amenities
    except:
        pass

    # Price Table Extraction
    try:
        tables = driver.find_elements(By.TAG_NAME, "table")
        
        for table in tables:
            rows = table.find_elements(By.TAG_NAME, "tr")
            
            for row in rows:
                cols = row.find_elements(By.TAG_NAME, "td")
                
                if len(cols) >= 3:
                    unit_type = clean(cols[0].text)
                    size = clean(cols[1].text)
                    price = clean(cols[2].text)
                    
                    # Validate row (avoid garbage rows)
                    if any(x in price.lower() for x in ["₹", "cr", "lac", "lakh", "crore"]):
                        master_data.append([
                            project_name,
                            property_type,
                            address,
                            unit_type,
                            size,
                            price,
                            amenities,
                            possession_date,
                            total_units,
                            total_area,
                            builder_name,
                            link
                        ])
    except Exception as e:
        print(f"Error extracting table data: {e}")
        continue

# Save Enhanced CSV
columns = [
    "Project Name",
    "Property Type", 
    "Location",
    "Unit Type (BHK)",
    "Size (Sq.Ft)",
    "Price",
    "Amenities",
    "Possession Date",
    "Total Units",
    "Total Area",
    "Builder Name",
    "Project URL"
]

df = pd.DataFrame(master_data, columns=columns)
df.drop_duplicates(inplace=True)
df.to_csv("ALL_PROPERTIES_DATA_PERFECT.csv", index=False)

print(f"\nData Saved Successfully → ALL_PROPERTIES_DATA_PERFECT.csv")
print(f"Total Records: {len(df)}")

# Show sample of data with addresses found
address_found = df[df['Location'] != 'N/A']
print(f"Records with addresses found: {len(address_found)}")
if len(address_found) > 0:
    print("\nSample records with addresses:")
    print(address_found[['Project Name', 'Location']].head())

driver.quit()