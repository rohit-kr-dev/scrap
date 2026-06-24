from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager
import pandas as pd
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

# Target the specific property
target_url = "https://www.homznspace.com/nvt-a-wonderful-world-villas-sarjapur-attibele-bangalore/"
print("Scraping specific property:", target_url)

try:
    driver.get(target_url)
    wait.until(EC.presence_of_element_located((By.TAG_NAME, "body")))
    time.sleep(3)
    
    # Extract all data for this specific property
    print("Extracting data...")
    
    # Project Name
    try:
        project_name = clean(driver.find_element(By.TAG_NAME, "h1").text)
    except:
        project_name = "N/A"
    
    # Property Type
    property_type = "Villa" if "villa" in project_name.lower() else "Unknown"
    
    # MULTIPLE ADDRESS EXTRACTION STRATEGIES
    
    address = "N/A"
    page_text = driver.find_element(By.TAG_NAME, "body").text
    
    print("Trying multiple address extraction strategies...")
    
    # Strategy 1: Direct regex pattern matching
    address_patterns = [
        r'Address\s*:\s*([A-Z0-9]{4}\+[A-Z0-9]{2},[^\.]+)',
        r'([A-Z0-9]{4}\+[A-Z0-9]{2},\s*[A-Za-z\s,]+,\s*[A-Za-z\s]+,\s*[0-9]{6})',
        r'QQV8\+[A-Z0-9]{2},[^\.]*[0-9]{6}'
    ]
    
    for i, pattern in enumerate(address_patterns):
        matches = re.findall(pattern, page_text, re.IGNORECASE)
        if matches:
            address = clean(matches[0]) if isinstance(matches[0], str) else clean(matches[0][0])
            print(f"Strategy {i+1} SUCCESS: Found address - {address}")
            break
        else:
            print(f"Strategy {i+1} failed")
    
    # Strategy 2: Search for location elements
    if address == "N/A":
        try:
            location_elements = driver.find_elements(By.XPATH, "//*[contains(text(),'Jigala') or contains(text(),'Attibele') or contains(text(),'QQV8')]")
            for el in location_elements:
                parent_text = el.find_element(By.XPATH, "..").text
                if len(parent_text) > 30 and ("QQV8" in parent_text):
                    address = clean(parent_text)
                    print(f"Strategy 2 SUCCESS: Found address - {address}")
                    break
        except Exception as e:
            print(f"Strategy 2 error: {e}")
    
    # Extract other key information
    possession_date = "N/A"
    total_units = "N/A" 
    total_area = "N/A"
    builder_name = "N/A"
    
    # Look for possession date
    possession_matches = re.findall(r'(Dec\s*2030|2030\s*Onwards)', page_text, re.IGNORECASE)
    if possession_matches:
        possession_date = clean(possession_matches[0])
    
    # Look for total units
    unit_matches = re.findall(r'(\d{3}\s*Villas|\d{3}\s*Units)', page_text, re.IGNORECASE)
    if unit_matches:
        total_units = clean(unit_matches[0])
    
    # Look for total area
    area_matches = re.findall(r'(\d+\.?\d*\s*Acres)', page_text, re.IGNORECASE)
    if area_matches:
        total_area = clean(area_matches[0])
    
    # Look for builder name
    if "NVT" in page_text and "Quality Lifestyle" in page_text:
        builder_name = "NVT Quality Lifestyle"
    
    # Extract amenities
    amenities = "N/A"
    try:
        amenity_elements = driver.find_elements(By.XPATH, "//*[contains(text(),'Amenities') or contains(@class,'amen')]")
        amenities_list = []
        for el in amenity_elements:
            try:
                parent_text = el.find_element(By.XPATH, "..").text
                if len(parent_text) > 50:
                    # Extract amenity items
                    amenity_items = re.findall(r'([A-Za-z\s]+?)(?:,|\n|$)', parent_text)
                    amenities_list.extend([clean(item) for item in amenity_items if len(clean(item)) > 3])
            except:
                continue
        if amenities_list:
            amenities = ", ".join(list(set(amenities_list)))[:200]  # Limit length and remove duplicates
    except:
        pass
    
    # Extract price table data
    master_data = []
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
                    
                    # Validate it's a price row
                    if any(x in price.lower() for x in ["₹", "cr", "lac", "lakh", "crore"]):
                        master_data.append({
                            "Project Name": project_name,
                            "Property Type": property_type,
                            "Location": address,
                            "Unit Type (BHK)": unit_type,
                            "Size (Sq.Ft)": size,
                            "Price": price,
                            "Amenities": amenities,
                            "Possession Date": possession_date,
                            "Total Units": total_units,
                            "Total Area": total_area,
                            "Builder Name": builder_name,
                            "Project URL": target_url
                        })
    except Exception as e:
        print(f"Error extracting table data: {e}")
    
    # Save results
    if master_data:
        df = pd.DataFrame(master_data)
        df.to_csv("NVT_WONDERFUL_WORLD_VILLAS_DATA.csv", index=False)
        print(f"\n✅ Successfully extracted {len(master_data)} unit records!")
        print(f"✅ Address found: {address}")
        print(f"✅ Data saved to: NVT_WONDERFUL_WORLD_VILLAS_DATA.csv")
        
        # Show sample data
        print("\n📋 Sample Data:")
        sample_df = df[['Project Name', 'Location', 'Unit Type (BHK)', 'Price']].head()
        print(sample_df.to_string(index=False))
    else:
        print("❌ No data extracted")
        # Save basic info even if no table data
        basic_data = [{
            "Project Name": project_name,
            "Property Type": property_type,
            "Location": address,
            "Unit Type (BHK)": "N/A",
            "Size (Sq.Ft)": "N/A",
            "Price": "N/A",
            "Amenities": amenities,
            "Possession Date": possession_date,
            "Total Units": total_units,
            "Total Area": total_area,
            "Builder Name": builder_name,
            "Project URL": target_url
        }]
        df = pd.DataFrame(basic_data)
        df.to_csv("NVT_WONDERFUL_WORLD_BASIC_INFO.csv", index=False)
        print(f"✅ Basic info saved to: NVT_WONDERFUL_WORLD_BASIC_INFO.csv")
        print(f"Address found: {address}")

except Exception as e:
    print(f"❌ Error: {e}")

driver.quit()