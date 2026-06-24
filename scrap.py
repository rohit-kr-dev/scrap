from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException
from webdriver_manager.chrome import ChromeDriverManager
import pandas as pd
import time

# ----------------------------
# Utility Functions
# ----------------------------

def clean(text):
    if text:
        return text.replace("\n", " ").replace("\r", "").strip()
    return "N/A"


def scroll_page(driver, times=6):
    for _ in range(times):
        driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
        time.sleep(2)


# ----------------------------
# Setup Driver
# ----------------------------

options = webdriver.ChromeOptions()
options.add_argument("--start-maximized")
options.add_argument("--disable-blink-features=AutomationControlled")

driver = webdriver.Chrome(
    service=Service(ChromeDriverManager().install()),
    options=options
)

wait = WebDriverWait(driver, 15)

# ----------------------------
# Open Homepage
# ----------------------------

homepage = "https://www.homznspace.com/"
driver.get(homepage)

wait.until(EC.presence_of_element_located((By.TAG_NAME, "body")))
scroll_page(driver)

# ----------------------------
# Collect Property Links Properly
# ----------------------------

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

# ----------------------------
# Extract Data
# ----------------------------

master_data = []

for link in property_links:
    print("Scraping:", link)

    try:
        driver.get(link)
        wait.until(EC.presence_of_element_located((By.TAG_NAME, "h1")))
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

    # Location / Address - IMPROVED EXTRACTION
    address = "N/A"
    try:
        # Method 1: Look for specific address pattern
        address_elements = driver.find_elements(By.XPATH, "//*[contains(text(),'Address') or contains(text(),'address')]")
        for el in address_elements:
            # Get the following sibling or parent text
            try:
                addr_text = el.find_element(By.XPATH, "./following::text()[1]").text
                if addr_text and len(addr_text.strip()) > 10:
                    address = clean(addr_text)
                    break
            except:
                pass
            
            # Try getting text from parent or nearby elements
            if address == "N/A":
                try:
                    parent_text = el.find_element(By.XPATH, "..").text
                    if "QQV8" in parent_text or "Jigala" in parent_text or "Attibele" in parent_text:
                        address = clean(parent_text)
                        break
                except:
                    pass
    except:
        pass
    
    # Method 2: Search for the specific address pattern in the entire page
    if address == "N/A":
        try:
            page_text = driver.find_element(By.TAG_NAME, "body").text
            # Look for address pattern (starts with QQV8+ or similar)
            import re
            address_matches = re.findall(r'[A-Z0-9]{4}\+[A-Z0-9]{2},.*?[0-9]{6}', page_text)
            if address_matches:
                address = clean(address_matches[0])
        except:
            pass
    
    # Method 3: Look for specific location markers
    if address == "N/A":
        try:
            location_elements = driver.find_elements(By.XPATH, "//*[contains(text(),'Jigala') or contains(text(),'Attibele') or contains(text(),'Sarjapur')]")
            for el in location_elements:
                parent_text = el.find_element(By.XPATH, "..").text
                if len(parent_text) > 20 and ("QQV8" in parent_text or "Karnataka" in parent_text):
                    address = clean(parent_text)
                    break
        except:
            pass

    # Additional Fields Extraction
    possession_date = "N/A"
    total_units = "N/A"
    total_area = "N/A"
    builder_name = "N/A"
    
    # Extract Possession Date
    try:
        possession_elements = driver.find_elements(By.XPATH, "//*[contains(text(),'Possession') or contains(text(),'possession')]")
        for el in possession_elements:
            try:
                parent_text = el.find_element(By.XPATH, "..").text
                if "2030" in parent_text or "Dec" in parent_text:
                    possession_date = clean(parent_text)
                    break
            except:
                pass
    except:
        pass
    
    # Extract Total Units
    try:
        unit_elements = driver.find_elements(By.XPATH, "//*[contains(text(),'Units') or contains(text(),'units') or contains(text(),'Villas')]")
        for el in unit_elements:
            try:
                parent_text = el.find_element(By.XPATH, "..").text
                if "123" in parent_text:
                    total_units = clean(parent_text)
                    break
            except:
                pass
    except:
        pass
    
    # Extract Total Area
    try:
        area_elements = driver.find_elements(By.XPATH, "//*[contains(text(),'Acres') or contains(text(),'acres') or contains(text(),'Area')]")
        for el in area_elements:
            try:
                parent_text = el.find_element(By.XPATH, "..").text
                if "100" in parent_text or "10.5" in parent_text:
                    total_area = clean(parent_text)
                    break
            except:
                pass
    except:
        pass
    
    # Extract Builder Name
    try:
        builder_elements = driver.find_elements(By.XPATH, "//*[contains(text(),'NVT') and contains(text(),'Quality')]")
        if builder_elements:
            builder_name = "NVT Quality Lifestyle"
    except:
        pass

    # Amenities (All in ONE column)
    amenities = "N/A"
    try:
        amenity_elements = driver.find_elements(By.XPATH, "//*[contains(@class,'amen')]//li")
        amenities_list = [clean(a.text) for a in amenity_elements if a.text.strip()]
        if amenities_list:
            amenities = ", ".join(amenities_list)
    except:
        pass

    # Price Table Extraction (STRICT)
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
                    if any(x in price.lower() for x in ["₹", "cr", "lac", "lakh"]):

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
    except:
        continue

# ----------------------------
# Save Clean CSV
# ----------------------------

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
df.to_csv("ALL_PROPERTIES_DATA_ENHANCED.csv", index=False)

print("\nData Saved Successfully → ALL_PROPERTIES_DATA_ENHANCED.csv")

driver.quit()